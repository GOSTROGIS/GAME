"""Orel Thorn • Grafter of halos. Blender 4.3 -- model.glb."""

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
    "Orel Thorn", bpy.data.armatures.new("The Order of the Last Bed")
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
rng = random.Random(8721)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.022, 2.061))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.138, 0, 1.154))
    knee = V((s * 0.16, -0.059, 0.615))
    ankle = V((s * 0.199, 0.019 + s * 0.087, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.272, 0, 1.713))
    elbow = V((s * 0.354, -0.132, 1.353))
    wrist = V((-0.471, -0.544, 1.697)) if s < 0 else V((0.372, -0.162, 0.98))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    spur = shoulder + V((s * 0.599, 0.231, 0.369 if s < 0 else 0.277))
    joint(f"Wing.{s}", shoulder + 0.073 * Y, spur, "Chest")
    joint(f"Vane.{s}", spur, spur + V((s * 0.217, 0.23, -1.263)), f"Wing.{s}")
    joint(f"Stole.{s}", elbow, elbow - 0.654 * Z, f"Forearm.{s}")
joint("Halo", head, head + 0.271 * Y, "Head")
joint("Collar", head - 0.331 * Z, head - 0.131 * Z, "Chest")
grip = arms[-1][2] + V((-0.009, -0.071, 0.007))
joint("Branch", grip, grip + 0.456 * Z, "Hand.-1")
graft = grip + 0.167 * Z - 0.038 * X
joint("Briar", graft, graft + 0.173 * F, "Branch")
watch = V((-0.181, -0.219, 1.257))
joint("Watch", watch, watch - 0.314 * Z, "Root")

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
eye = finish("Hazel", (0.106, 0.059, 0.023), 0.13, 0.33)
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


skin = finish("Vellum skin", (0.395, 0.241, 0.139))
blush = finish("Warm ochre", (0.241, 0.098, 0.059))
fold = finish("Folds", (0.093, 0.024, 0.008))
hair = finish("Ash locks", (0.042, 0.022, 0.013))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("Ivory", (0.19, 0.158, 0.133))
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
    (-270, 49, -132, 74),
    (-242, 98, -98, 112),
    (-207, 139, -67, 149),
    (-173, 142, -39, 175),
    (-121, 159, -18, 195),
    (-79, 177, -3, 213),
    (-41, 179, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the grafter’s prominent cheekbones and deep brow.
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
        + 36 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 31, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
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


# Fit a separate complexion atlas to Orel. Fine pores and liver spots wrap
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
for j in range(45):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.711, 0.594, 0.446]
pix[:, :, 0] += 0.061 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Orel • weathered cheeks", width=W, height=D)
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


grid(108, 128, lambda u, v: (skull(u, v), H, (v, u)), complexion)

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -3 + 13 * u + sin(pi * u) * (-9 + 23 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.478 + s * 0.003, 0.532)
    for r, d, m in [(0.0083, 0.0021, eye), (0.0048, 0.0032, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0021 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.00145 if k else 0.0006, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 27 + 24 * sin(i * pi / 24) + s * 3 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0024 * (1.1 - t),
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
    oval(facepos(s * 31, -104, 2.9), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 147 * (u - 0.5)
    z = (
        -168
        - 8 * abs(2 * u - 1) ** 2
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.642, 0.487, 0.379]) + grad * np.array(
    [-0.14, -0.221, -0.168]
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
            (0.129, 0.119, -0.387),
            (0.078, 0.079, -0.295),
            (0.064, 0.068, -0.204),
            (0.071, 0.075, -0.125),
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
ash = finish("Thread of grey", (0.144, 0.072, 0.041))
raven = finish("Parting", (0.019, 0.007, 0.005))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.158, 0.119, 0.083))
smoke = finish("Dark root", (0.018, 0.019, 0.023), 0.11, 0.66)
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
parchment = finish("Linen shade", (0.407, 0.285, 0.196))
cream = finish("Crib linen", (0.657, 0.503, 0.368), rough=0.814)
silk = finish("Moth silk", (0.784, 0.641, 0.522), 0.026, 0.437)
stole = finish("Stained hem", (0.251, 0.142, 0.083), rough=0.802)
vein = finish("Veins in ivory", (0.372, 0.179, 0.077), 0.172, 0.551)
ivory = finish("Old ivory", (0.524, 0.331, 0.222), 0.065, 0.418)
nacre = finish("Pearlescent shell", (0.624, 0.446, 0.377), 0.143, 0.276)
cavity = finish("Recess", (0.058, 0.022, 0.011))
leaf = finish("Gilded brass", (0.587, 0.329, 0.139), 0.747, 0.301)
flash = finish("Mothlight", (0.841, 0.579, 0.316), glow=1.02)
# The robe is woven independently of the painting so that every fold
# continues round the body without importing a second figure's features.
panel = mesh.front = finish("Ward gown", (0.4, 0.25, 0.161))
panel.use_nodes = True
tree = panel.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.841
y, x = np.mgrid[0:tau:384j, 0:tau:384j]
noise = np.random.default_rng(77).normal(0.842, 0.091, x.shape)
for i in range(38):
    noise += 0.027 * np.cos(x * rand(-15, 15) + y * rand(-6, 6))
noise += 0.031 * np.sin(x * 138) * np.cos(y * 106)
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = noise[:, :, None] * [0.808, 0.682, 0.548]
im = bpy.data.images.new("Linen cross thread", width=384, height=384)
im.pixels.foreach_set(rgba.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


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


def feather(p, q, d, r, w, mat):
    axis = (q - p).normalized()
    d = (d - axis * d.dot(axis)).normalized()
    n = axis.cross(d)

    def barb(t, v):
        k = 2 * v - 1
        f = sin(t * pi) ** 0.573 * (1 - 0.353 * t)
        return (
            p.lerp(q, t)
            + r
            * f
            * (d * k + n * (0.319 - 0.343 * abs(k) + 0.058 * sin(62 * t - 6 * abs(k))))
            - 0.034 * Y * sin(pi * t)
        )

    grid(15, 6, lambda t, v: (barb(t, v), w, (t, v)), mat)
    tube(lambda t: barb(t, 0.5), lambda t: 0.004 * (1.039 - t), w, ivory, 13, 4)


def boss(p, w, r):
    oval(p, r * X, 0.01 * Y, r * Z, nacre, w, 17, 11)
    ring(p + 0.009 * F, r * X, r * Z, r * 0.067, w, leaf)
    for j in range(7):
        a = j * tau / 7
        d = X * cos(a) + Z * sin(a)
        oval(
            p + 0.63 * r * d + 0.011 * F,
            0.092 * r * X,
            0.12 * r * F,
            0.119 * r * Z,
            leaf,
            w,
            8,
            5,
        )
    bead(p + 0.014 * F, 0.231 * r, w, silk)


for s in sides:
    ear = pt(194 * s, -21, -57)
    tip = pt(509 * s, 71, 72)

    def e(t, v):
        a = v * tau
        return (
            ear.lerp(tip, t)
            + (0.028 * Y * cos(a) + 0.045 * Z * sin(a)) * (1.003 - t) ** 0.716
            + 0.014 * Z * sin(t * pi)
        )

    grid(23, 18, lambda t, v: (e(t, v), H, (t, v)), skin)
    for j in [0.319, 0.473, 0.671]:
        tube(lambda t: e(j, t), 0.0022, H, leaf, 17, 5)
    arc(
        [ear + 0.02 * F, ear + 0.028 * s * X + 0.011 * F + 0.018 * Z, tip],
        lambda t: 0.005 * (1 - t),
        H,
        blush,
        13,
        5,
    )
    w = group(f"Temple.{s}")
    p = ear - 0.031 * Z
    ring(p, 0.014 * X, 0.019 * Z, 0.003, w, leaf)
    for j in range(3):
        bead(p - (0.021 + 0.008 * j) * Z, 0.0043, w, pearl if j % 2 else leaf)
    oval(p - 0.051 * Z, 0.006 * X, 0.006 * Y, 0.018 * Z, silk, w)
    for i in range(21):

        def sweep(t):
            a = 0.021 + 2.801 * t
            return scalp(
                0.011 + 0.042 * i * (1 - 0.519 * t) + 0.019 * sin(16 * t + i * 0.36),
                a * s,
                0.018 + 0.008 * cos(11 * t + i * 0.543),
            )

        tube(sweep, 0.011, H, rng.choice([raven, raven, hair]), 23, 6)
        if i % 2:
            tube(lambda t: sweep(t) + 0.009 * Z, 0.0014, H, ash, 19, 4)
    for j in range(18):
        a = j * pi / 18
        x = 0.099 * s * (1.026 + 0.069 * sin(j))
        p = head + V((x, 0.016 + 0.064 * cos(a), 0.111 - 0.009 * j))

        def twist(t):
            b = t * tau * 1.24 + j
            return p + V(
                (
                    s * (0.026 * cos(b) + 0.014),
                    0.043 * sin(b),
                    0.037 * cos(b + 0.211) - 0.037 * t,
                )
            )

        tube(
            twist,
            lambda t: 0.012 * (1.22 - 0.701 * t),
            H,
            raven if j % 4 else hair,
            24,
            6,
        )
        tube(lambda t: twist(t) + 0.011 * Z, 0.0011, H, ash, 21, 4)
    for i in range(4):

        def tendril(t):
            a = t * (13 + i) + 1.311 * i
            return head + V(
                (
                    s * (0.111 + 0.016 * sin(a)),
                    -0.06 + 0.022 * cos(a) + 0.137 * t,
                    0.039 - 0.23 * t - 0.018 * i,
                )
            )

        tube(tendril, lambda t: 0.009 * (1.018 - t), w, hair if i % 2 else raven, 24)
    for i in range(3):
        p = pt(s * (166 + 8 * i), -64, 109 - 23 * i)
        bead(p, 0.013, H, leaf)
    tube(
        lambda t: facepos(s * (19 + 104 * t), -9 + 21 * t + 13 * sin(t * pi), 4),
        0.001,
        H,
        raven,
        18,
    )
# A sweep of short, uneven ringlets.
for j in range(19):
    a = j * 0.421
    p = head + V((0.089 * cos(a), -0.083 + 0.028 * sin(a), 0.139 + 0.017 * sin(3 * a)))

    def curl(t):
        b = a + t * tau * 1.366
        return p + V(
            (
                0.036 * cos(b),
                -0.029 * sin(b),
                0.016 * cos(b * 0.773) - (0.063 + 0.012 * sin(j * 2)) * t,
            )
        )

    tube(
        curl,
        lambda t: 0.013 * (1.094 - 0.713 * t),
        H,
        hair if j % 4 == 0 else raven,
        27,
        6,
    )
    if j % 2 == 0:
        tube(lambda t: curl(t) + 0.009 * Z, 0.0016, H, ash, 22, 4)
p = head + 0.107 * Y + 0.014 * Z
oval(p, 0.117 * X, 0.071 * Y, 0.113 * Z, raven, H, 21, 13)
for j in range(22):
    a = j * 2.39
    q = p + 0.083 * X * cos(a) + 0.051 * Y + 0.097 * Z * sin(a)
    tube(
        lambda t: q
        + 0.033 * X * sin(t * tau + a)
        + 0.038 * Z * cos(t * tau + a)
        + 0.014 * Y * sin(t * pi),
        0.014,
        H,
        raven if j % 2 else hair,
        21,
        6,
    )
# The grafted halo comprises enamel tiles around a broken amber ring.
w = group("Halo")
center = head + 0.166 * Y + 0.041 * Z
for r in [0.203, 0.218, 0.314, 0.327, 0.417]:
    ring(center, r * X, r * Z, 0.005, w, leaf if r != 0.417 else brass, 79)
for j in range(24):
    a = j * tau / 24
    d = X * sin(a) + Z * cos(a)
    arc(
        [center + 0.19 * d, center + (0.449 if j % 3 else 0.491) * d],
        lambda t: 0.004 * (1.034 - t),
        w,
        leaf,
        6,
        5,
    )
    bead(center + 0.327 * d, 0.008, w, leaf)
    bead(center + 0.416 * d, 0.006, w, leaf)
    if j in [3, 12, 19]:
        continue

    def tile(t, v):
        b = a + (0.016 + 0.938 * v) * tau / 24
        return (
            center
            + (0.219 + 0.094 * t) * (X * sin(b) + Z * cos(b))
            + 0.008 * F * sin(v * pi) * sin(t * pi)
        )

    grid(5, 6, lambda t, v: (tile(t, v), w, (t, v)), nacre if j % 3 else silk)
    bead(tile(0.5, 0.5) + 0.004 * F, 0.008, w, pearl)
for s in sides:
    arc(
        [
            head + 0.067 * Y + 0.08 * s * X,
            center + 0.164 * s * X,
            center + 0.213 * s * X,
        ],
        0.006,
        w,
        brass,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.286, 0.189, 0.922),
            (0.253, 0.181, 1.087),
            (0.193, 0.151, 1.279),
            (0.219, 0.159, 1.493),
            (0.247, 0.171, 1.581),
            (0.261, 0.144, 1.669),
            (0.204, 0.118, 1.756),
            (0.086, 0.082, 1.839),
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


# Weighted chapel robe. Each exposed edge is hemmed twice and the front
# follows the leading knee without affecting the fabric across the back.
def skirt(t, v):
    a = tau * v
    x, d, z = profile(
        [
            (0.581, 0.547, 0.194),
            (0.381, 0.389, 0.536),
            (0.341, 0.326, 0.813),
            (0.294, 0.231, 1.091),
            (0.244, 0.208, 1.273),
            (0.208, 0.177, 1.379),
        ],
        t,
    )
    f = (
        0.025 * sin(23 * a - 5 * t)
        + 0.014 * cos(31 * a + 9 * t)
        + 0.008 * sin(62 * a - 5 * t)
    ) * (1 - 0.742 * t)
    return V(
        (
            (x + f) * sin(a),
            -(d + f) * cos(a) + 0.052 - 0.081 * t,
            z
            + (0.016 * cos(4 * a) + 0.023 * cos(a) + 0.021 * sin(27 * a))
            * (1 - t) ** 4,
        )
    )


def drape(t, v):
    a = ease((t - 0.537) * 3.494)
    b = (1 - a) * ease((abs(v - 0.5) - 0.276) * 5)
    c = (1 - a - b) * ease(abs(v - 0.5) * 14)
    return (("Root", 1 - b - c), ("Hem", b), ("Tail.1" if v < 0.5 else "Tail.-1", c))


grid(44, 131, lambda t, v: (skirt(t, v), drape(t, v), (6 * v, 2 * t)), panel)
for j in [0.009, 0.042, 0.067, 0.79, 0.858, 0.909, 0.98]:
    tube(
        lambda v: skirt(j, v),
        0.005,
        lambda v: drape(j, v),
        cream if j < 0.07 else vein,
        129,
        5,
    )
for j in range(15):
    v = j / 15
    tube(
        lambda t: skirt(t, v) + 0.003 * (X * sin(tau * v) + F * cos(tau * v)),
        lambda t: 0.0041 * (1 - 0.631 * t),
        lambda t: drape(t, v),
        stole,
        29,
        4,
    )
for s in sides:

    def overlap(t, v):
        q = skirt(t, 0.09 * s + 0.197 * (v - 0.5) * s)
        return q + V((0.014 * s, -0.023, -0.049 * v * (1 - t)))

    def ww(t):
        return drape(t, 0.09 if s > 0 else 0.91)

    grid(34, 21, lambda t, v: (overlap(t, v), ww(t), (v, t * 2)), panel)
    for i in [0.033, 0.121, 0.926]:
        tube(lambda t: overlap(t, i), 0.0037, ww, ivory, 31, 5)
    for i in range(13):
        p = overlap(0, i / 13)
        tube(
            lambda t: p - 0.021 * Z * t + 0.007 * X * sin(t * pi),
            0.0017,
            ww(0),
            stole,
            7,
            4,
        )
# The pearl cap is one continuous section over the socket. A separate
# lower rim overlaps the upper sleeve through the arm lift.
for s in sides:
    p = arms[s][0] + 0.031 * s * X
    w = torso
    oval(p, 0.14 * X, 0.162 * Y, 0.129 * Z, nacre, w, 29, 19)
    for i in range(3):

        def cap(t, v):
            a = tau * v
            z = (
                0.114
                - 0.051 * i
                - 0.111 * t
                - 0.054 * s * sin(a) * t
                + 0.014 * cos(3 * a)
            )
            r = 0.079 + 0.019 * i + 0.072 * t
            return p + V((s * 0.021 * i + r * sin(a), -1.08 * r * cos(a), z))

        grid(14, 48, lambda t, v: (cap(t, v), w, (t, v)), nacre if i != 1 else ivory)
        for t in [0.853, 1]:
            tube(lambda v: cap(t, v), 0.0049, w, leaf, 46)
        for j in range(9):
            bead(cap(0.92, j / 9), 0.0064, w, leaf)
            tube(lambda t: cap(t, j / 9), 0.0024, w, leaf, 11, 4)
    boss(p + 0.192 * F, w, 0.044)

    # Sash framing the enamel breast clasp.
    def sash(t, v):
        a = s * (0.931 - 0.514 * t + 0.117 * v)
        return jerkin(0.234 + 0.569 * t, a, 0.023)

    grid(25, 9, lambda t, v: (sash(t, v), jw(0.234 + 0.569 * t), (v, t)), leather)
    for v in [0, 1]:
        tube(lambda t: sash(t, v), 0.003, lambda t: jw(0.234 + 0.569 * t), leaf, 21)
    for j in range(5):
        bead(sash((j + 0.5) / 5, 0.5), 0.008, jw(0.234 + 0.569 * (j + 0.5) / 5), leaf)
    for j in range(3):
        tube(
            lambda t: jerkin(
                0.747 + 0.051 * j - 0.093 * sin(t * pi), s * (1.438 * t), 0.036
            ),
            0.0036,
            torso,
            leaf,
            26,
        )
    for j in range(8):
        t = 0.108 + 0.096 * j
        p = skirt(t, 0.071 * s) + 0.026 * s * X + 0.021 * F
        oval(
            p,
            0.052 * X,
            0.021 * Y,
            0.089 * Z,
            nacre,
            drape(t, 0.071 if s > 0 else 0.929),
            13,
            9,
        )
        ring(
            p + 0.017 * F,
            0.047 * X,
            0.077 * Z,
            0.004,
            drape(t, 0.071 if s > 0 else 0.929),
            leaf,
            18,
            5,
        )
        bead(p + 0.029 * F, 0.008, drape(t, 0.071 if s > 0 else 0.929), pearl)
for j in range(4):

    def belt(t):
        a = t * tau
        return V(
            (
                (0.241 + 0.007 * j) * sin(a),
                -0.032 - (0.21 + 0.004 * j) * cos(a),
                1.229 + 0.032 * j + 0.053 * sin(a + j * 1.708),
            )
        )

    tube(belt, 0.026, waist, leather, 49, 6)
    tube(lambda t: belt(t) + 0.026 * Z, 0.004, waist, leaf, 49)
boss(V((0, -0.253, 1.271)), waist, 0.049)
boss(V((0, -0.196, 1.659)), torso, 0.059)
w = group("Collar")


def band(t, v):
    a = 0.221 + (tau - 0.442) * v
    f = 0.017 * cos(11 * a)
    return head + V(
        (
            (0.138 - 0.014 * t + f) * sin(a),
            -(0.129 - 0.019 * t + f) * cos(a),
            -0.336 + 0.173 * t + 0.021 * sin(a * 9) * t,
        )
    )


grid(21, 75, lambda t, v: (band(t, v), w, (v * 3, t)), panel)
for j in [0.031, 0.116, 0.971]:
    tube(lambda t: band(j, t), 0.005, w, leaf, 68)
for j in range(12):
    tube(lambda t: band(t, j / 11), 0.003, w, brass, 17, 4)
# His pocket reliquary and a pair of empty holders for halo cuttings.
w = group("Watch")
for j in range(13):
    ring(
        watch - 0.023 * j * Z + 0.009 * j * F,
        0.014 * (X if j % 2 else Y),
        0.018 * Z,
        0.0036,
        w,
        leaf,
        13,
        5,
    )
p = watch - 0.339 * Z + 0.121 * F
arc([watch - 0.277 * Z + 0.107 * F, p], 0.008, w, leaf)
boss(p, w, 0.069)
for i in range(2):
    a = watch + (0.068 + 0.063 * i) * X + 0.017 * F
    b = a - 0.281 * Z + 0.119 * F
    arc([a, b], 0.005, w, leather)
    ring(b, 0.033 * X, 0.046 * Z, 0.006, w, leaf)

# A single body carries two stages of the same transformation. Feather
# barbs on the left remain whole. On the right, islands of old membrane
# wrap around the ribs and leave irregular openings between them.
membrane = finish("Amber membrane", (0.247, 0.126, 0.084), 0.114, 0.521)
for s in sides:
    shoulder = arms[s][0] + 0.073 * Y
    rootwing = shoulder + V((s * 0.599, 0.231, 0.369 if s < 0 else 0.277))
    w = group(f"Wing.{s}")
    seq = [
        shoulder,
        shoulder + 0.216 * s * X + 0.032 * Y + 0.123 * Z,
        rootwing - 0.063 * X * s - 0.16 * Z,
        rootwing,
    ]
    arc(seq, lambda t: 0.082 - 0.047 * t, w, ivory, 26, 8)
    if s == -1:
        for j in range(11):
            t = (j + 0.04) / 11
            a = path(seq, t)
            feather(a, a + V((-0.139, 0.119, -0.442 + 0.233 * t)), X, 0.072, w, cream)
    w = group(f"Vane.{s}")
    oval(rootwing, 0.064 * X, 0.054 * Y, 0.063 * Z, nacre, w, 17, 9)

    def rim(t):
        return rootwing + V(
            (s * (0.255 * t + 0.076 * sin(t * pi)), 0.216 * t, -0.747 * t**1.354)
        )

    tube(rim, lambda t: 0.049 * (1 - 0.877 * t), w, ivory, 29, 8)
    if s == -1:
        for i in range(4):
            for j in range(13):
                t = (j + i * 0.207) / 13
                a = rim(t) + 0.036 * i * F
                b = a + V(
                    (
                        -0.082 - 0.041 * sin(t * pi),
                        0.293 - 0.091 * i,
                        -1.123 + 0.148 * t + 0.196 * i + 0.052 * cos(j * 2.31),
                    )
                )
                feather(
                    a, b, X, 0.083 - 0.007 * i, w, [parchment, cream, silk, nacre][i]
                )
        for j in range(8):
            a = rim(j / 9)
            feather(a, a - 0.203 * X + 0.066 * Y - 0.251 * Z, Z, 0.047, w, nacre)
    else:

        def rib(t, j):
            p = rim(j * 0.154)
            d = V((-0.19 + 0.043 * j, 0.061 + 0.096 * t, -(0.557 + 0.081 * j)))
            return p + t * d + 0.077 * sin(t * pi) * X + 0.041 * cos(t * pi * 3) * t * Y

        for j in range(6):
            tube(lambda t: rib(t, j), lambda t: 0.024 * (1.013 - t), w, ivory, 27, 6)
            for i in range(6):
                p = rib(0.112 + i * 0.133, j)
                arc(
                    [p, p + 0.043 * X - 0.037 * Z, p + 0.053 * X - 0.111 * Z],
                    lambda t: 0.009 * (1.031 - t),
                    w,
                    vein,
                    8,
                    4,
                )
            if j >= 5:
                continue

            def hide(t, v):
                a = abs(2 * v - 1)
                u = t * (
                    0.596
                    + 0.34 * a**3
                    + 0.067 * sin(17 * v + j)
                    + 0.039 * cos(19 * v - j)
                )
                return rib(u, j).lerp(rib(u, j + 1), v) + Y * 0.02 * sin(
                    8 * v + 4 * t
                ) * sin(v * pi)

            # Split each panel around an irregular elliptical hole.
            for side in [0, 1]:

                def pierced(t, v):
                    gap = (
                        0.087
                        * sqrt(max(0, 1 - ((v - 0.47) / 0.289) ** 2))
                        * (1 + 0.073 * sin(34 * v))
                    )
                    u = (
                        (0.43 - gap) * t
                        if side == 0
                        else (0.43 + gap) + (0.57 - gap) * t
                    )
                    return hide(u, v)

                grid(15, 31, lambda t, v: (pierced(t, v), w, (v, t)), membrane)
                tube(lambda t: pierced(1 - side, t), 0.003, w, vein, 32, 4)
            tube(lambda t: hide(1, t), 0.0032, w, ivory, 43, 5)
            for i in range(9):
                bead(hide(1, (i + 0.5) / 9), 0.0045, w, leaf)
    if s < 0:
        for j in range(7):
            p = rim(j / 9) + 0.098 * F - 0.10 * Z
            oval(p, 0.031 * X, 0.018 * Y, 0.052 * Z, nacre, w, 14, 9)
            ring(p + 0.013 * F, 0.031 * X, 0.052 * Z, 0.004, w, leaf)
            bead(p + 0.022 * F, 0.008, w, pearl)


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
            + 0.0018 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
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
        [0.119, 0.109, 0.093, 0.082, 0.074, 0.083, 0.064, 0.052, 0.043],
        lambda u, v: uv(285 + 14 * sin(tau * v), 515 + 211 * u),
    )

    def boot(t, v):
        a = tau * v
        q = 1 - 0.535 * t * t
        return h + V(
            (
                0.083 * sin(a) * q,
                -(0.167 * q * cos(a) + 0.069 - 0.04 * t),
                -0.1026 + 0.164 * t - 0.057 * t * max(0, cos(a)),
            )
        )

    grid(11, 34, lambda t, v: (boot(t, v), shoe, (t, v)), leather)
    oval(h - 0.068 * Y - 0.094 * Z, 0.082 * X, 0.164 * Y, 0.0084 * Z, wood, shoe, 24, 8)
    for j in [0.041, 0.123, 0.783]:
        tube(lambda t: boot(j, t), 0.004, shoe, brass, 31)
    oval(h - 0.189 * Y - 0.056 * Z, 0.066 * X, 0.062 * Y, 0.034 * Z, brass, shoe)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, armw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.106, 0.114, 0.101, 0.084, 0.072, 0.068, 0.051, 0.041, 0.035],
        lambda t, v: (v, t),
    )
    oval(h, 0.029 * X, 0.031 * Y, 0.033 * Z, skin, armw(1))
    oval(a, 0.078 * X, 0.091 * Y, 0.083 * Z, nacre, group(upper), 18, 13)
    for i in [0.08, 0.113, 0.733, 0.829, 0.904]:
        tube(
            lambda t: sleeve(i + 0.009 * sin(12 * t), t),
            0.0038,
            armw(i),
            ivory if i < 0.8 else vein,
            28,
        )
    w = group(f"Stole.{s}")

    def strip(t, v):
        a = tau * v
        f = 0.012 * sin(9 * a + 5 * t) + 0.009 * cos(14 * a)
        return k + V(
            (
                s * (0.034 + 0.092 * t) + (0.141 + f) * sin(a),
                -0.012 + 0.097 * t + (0.104 + f) * cos(a),
                0.149 - 0.827 * t + 0.138 * t * cos(a) + 0.027 * sin(7 * a),
            )
        )

    grid(24, 45, lambda t, v: (strip(t, v), w, (v, t)), panel)
    for i in [0.017, 0.063, 0.13, 0.926, 0.956]:
        tube(lambda t: strip(i, t), 0.004, w, cream if i < 0.9 else ivory, 44, 5)
    for j in range(16):
        p = strip(0.963, j / 16)
        arc([p, p - 0.058 * Z + 0.006 * X, p - 0.089 * Z], 0.0015, w, parchment, 7, 4)
    for j in range(8):
        tube(lambda t: strip(t, j / 8), 0.0021, w, leaf, 27, 4)
    for j in [0, 1]:
        arc(
            [
                sleeve(0.336, 0.31 * j),
                sleeve(0.459, 0.264 * j),
                k + 0.156 * s * X - 0.321 * Z,
                k + 0.193 * s * X - 0.68 * Z,
            ],
            0.004,
            w,
            leaf,
            19,
            5,
        )
    for j in range(6):
        u = 0.664 + j * 0.053
        tube(lambda t: sleeve(u, t), 0.008, armw(u), leaf if j % 2 else ivory, 26)
        for i in range(6):
            bead(sleeve(u, i / 6), 0.009, armw(u), leaf)

nail = finish("Nail", (0.51, 0.291, 0.189))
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


w = group("Hand.-1")
a = grip - 0.032 * X + 0.018 * Y
oval(a, 0.03 * X, 0.046 * Y, 0.052 * Z, skin, w)
for j in range(4):
    b = grip + (0.027 - 0.021 * j) * Z
    finger(
        [
            b - 0.023 * X + 0.022 * Y,
            b - 0.037 * X + 0.011 * F,
            b - 0.016 * X + 0.031 * F,
            b + 0.011 * X + 0.028 * F,
            b + 0.025 * X + 0.01 * F,
        ],
        w,
        0.0115 - 0.0005 * j,
    )
finger(
    [
        grip + 0.044 * Y,
        grip + 0.021 * X + 0.03 * Y + 0.014 * Z,
        grip + 0.034 * X + 0.033 * Z,
        grip + 0.013 * X + 0.026 * F + 0.031 * Z,
    ],
    w,
    0.015,
)
w = group("Hand.1")
p = arms[1][2]
oval(p + 0.051 * F - 0.027 * Z, 0.049 * X, 0.069 * Y, 0.036 * Z, skin, w, 21, 13)
for j in range(4):
    a = p + (0.038 - 0.023 * j) * X + 0.071 * F
    finger(
        [
            a - 0.032 * Z,
            a - 0.064 * Z + 0.041 * F,
            a - 0.113 * Z + 0.039 * F,
            a - 0.135 * Z + 0.021 * F,
        ],
        w,
        0.0124 - 0.00067 * j,
    )
    if j == 1:
        ring(a - 0.071 * Z + 0.041 * F, 0.013 * X, 0.014 * Y, 0.003, w, leaf)
finger(
    [
        p + 0.04 * F - 0.027 * X,
        p + 0.077 * F - 0.053 * X,
        p + 0.116 * F - 0.059 * X - 0.032 * Z,
        p + 0.121 * F - 0.047 * X - 0.063 * Z,
    ],
    w,
    0.015,
)

# The wrist graft still shows through the two discontinuities in the cuff.
w = group("Forearm.-1")
p = arms[-1][2]
d = (p - arms[-1][1]).normalized()
u = d.cross(Z).normalized()
for j in range(2):
    c = p - d * (0.076 + 0.033 * j)
    ring(c, 0.077 * u, 0.077 * d.cross(u), 0.005, w, leaf, 27)
    for i in range(7):
        a = i * tau / 7
        r = u * sin(a) + d.cross(u) * cos(a)
        bead(c + 0.078 * r, 0.006, w, silk)
# A lacquered graft cane leans out from the wing. Each new sprout follows
# the curve before diverging into two bright thorn tips.
w = group("Branch")


def stave(t):
    return grip + V((0.195 - 0.251 * t, 0.013 * sin(pi * t), -1.473 + 1.876 * t))


tube(stave, lambda t: 0.018 + 0.003 * sin(12 * t), w, wood, 31, 8)
for i in range(28):
    t = i / 29
    p = stave(t)
    if i in [21, 22, 23]:
        continue
    ring(p, 0.023 * X, 0.023 * Y, 0.004, w, leaf if i % 4 == 0 else brass, 13, 5)
    a = i * 2.342
    d = X * sin(a) + Y * cos(a)
    arc(
        [p, p + 0.041 * d + 0.013 * Z, p + 0.068 * d + 0.064 * Z],
        lambda t: 0.007 * (1.061 - t),
        w,
        leaf,
        8,
        4,
    )
for i in range(2):
    tube(
        lambda t: stave(t)
        + 0.021 * (X * cos(t * 42 + i * pi) + Y * sin(t * 42 + i * pi)),
        0.0027,
        w,
        leaf,
        66,
        5,
    )
base = grip - 0.008 * X + 0.257 * Z
arc([stave(0.884), base, base - 0.017 * X + 0.081 * Z], 0.021, w, brass, 9, 7)


def crook(t):
    return path(
        [
            base,
            base + 0.021 * X + 0.131 * Z,
            base - 0.026 * X + 0.231 * Z,
            base - 0.117 * X + 0.369 * Z,
            base - 0.203 * X + 0.536 * Z,
        ],
        t,
    )


tube(crook, lambda t: 0.031 * (1.023 - t), w, leaf, 26, 8)
for i in range(3):
    start = crook(0.047 + 0.196 * i)

    def thorn(t):
        return start + V(
            (-0.193 * t - 0.017 * i * t, 0, 0.134 * sin(t * pi) + 0.123 * t)
        )

    tube(thorn, lambda t: 0.014 * (1.02 - t), w, leaf, 24, 6)
    for j in range(5):
        p = thorn(0.137 + j * 0.173)
        arc(
            [p, p - 0.009 * X + 0.038 * Z, p - 0.053 * X + 0.069 * Z],
            lambda t: 0.007 * (1.029 - t),
            w,
            leaf,
            8,
        )
    p = crook(0.183 + 0.238 * i)
    arc(
        [p, p + 0.06 * X + 0.078 * Z, p + 0.034 * X + 0.129 * Z],
        lambda t: 0.012 * (1.026 - t),
        w,
        leaf,
    )
for j in range(8):
    p = crook(0.059 + 0.079 * j)
    oval(p, 0.031 * X, 0.013 * Y, 0.041 * Z, nacre, w, 14, 8)
    ring(p + 0.01 * F, 0.033 * X, 0.038 * Z, 0.004, w, leaf, 17, 5)
# On his final beat, the new ring grows out of the graft.
w = group("Briar")
c = graft + 2.066 * F
for j in [0, 1]:
    ring(c, (0.488 + 0.071 * j) * X, (0.488 + 0.071 * j) * Z, 0.007, w, flash, 49, 5)
for i in range(20):
    a = tau * i / 20
    d = X * sin(a) + Z * cos(a)
    t = X * cos(a) - Z * sin(a)
    p = c + 0.525 * d
    arc(
        [p, p - 0.043 * t - 0.097 * d, p - 0.027 * t - 0.232 * d],
        lambda t: 0.017 * (1.02 - t),
        w,
        flash,
        7,
        6,
    )
    bead(p, 0.016, w, leaf)
for s in sides:
    tube(
        lambda t: graft.lerp(c, t)
        + s * (0.128 + 0.351 * t) * (X * cos(t * 13) + Z * sin(t * 13)),
        0.004,
        w,
        flash,
        41,
        5,
    )
mesh.finish("A cure remembered")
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
            -0.008 * breath + 0.089 * inhale - 0.11 * vent + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.052 * vent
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
        0.033 * breath
        - 0.116 * step * sin(p)
        - 0.244 * inhale
        + 0.297 * vent
        - 0.217 * hit
        + 0.295 * trace,
    ) @ Q(
        X,
        0.019 * sin(p)
        + 0.087 * step
        - 0.124 * inhale
        + 0.193 * vent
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
            -0.447
            + 0.066 * breath
            - 0.121 * inhale
            + 0.21 * vent
            + 0.19 * recover
            + 0.147 * hit
            - 0.193 * trace,
        )
        @ Q(
            X,
            -0.247
            + 0.042 * sin(2 * p)
            + 0.122 * inhale
            + 0.143 * vent
            - 0.167 * trace
            + 0.18 * back
            + 0.597 * bow,
        ),
    )
    key("Halo", Q())
    key("Collar", Q(X, 0.014 * breath - 0.062 * vent - 0.073 * bow))
    key(
        "Watch",
        Q(
            Y,
            0.077
            + 0.053 * breath
            + 0.137 * step
            + 0.239 * kneel
            + 0.218 * hit
            + 0.061 * vent,
        )
        @ Q(X, -0.046 * step * cos(p) - 0.146 * kneel - 0.109 * back),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Temple.{s}",
            Q(
                X,
                0.057 * breath
                + 0.128 * step
                - 0.106 * inhale
                - 0.137 * vent
                + 0.119 * hit
                - 0.171 * trace,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.021 * sin(p + s)
                    + 0.097 * step
                    + 0.133 * kneel
                    + 0.079 * hit
                    + 0.124 * vent
                    + 0.036 * inhale
                ),
            )
            @ Q(X, 0.034 + 0.023 * cos(2 * p + s) - 0.063 * step - 0.018 * vent),
        )
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.046 * sin(p)
                    + 0.123 * step
                    + 0.099 * inhale
                    + 0.193 * vent
                    + 0.134 * hit
                    + 0.203 * trace
                    - 0.121 * bow
                ),
            )
            @ Q(Z, s * (0.019 + 0.058 * breath + 0.179 * inhale - 0.109 * vent)),
        )
        key(
            f"Vane.{s}",
            Q(
                Y,
                -s
                * (
                    0.039
                    + 0.069 * sin(p - 0.891)
                    + 0.127 * step
                    + 0.078 * inhale
                    + 0.191 * vent
                    + 0.139 * trace
                    - 0.117 * bow
                ),
            )
            @ Q(X, 0.073 * cos(2 * p) + 0.211 * step + 0.119 * hit),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            disp = V(
                (
                    -0.014 * breath
                    - 0.067 * step
                    + 0.259 * inhale
                    + 0.394 * vent
                    + 0.136 * hit
                    - 0.056 * bow,
                    -0.039 * breath
                    - 0.071 * step * cos(p)
                    - 0.083 * inhale
                    - 0.816 * vent
                    - 0.046 * hit
                    - 0.154 * trace
                    - 0.121 * kneel,
                    0.036 * breath
                    + 0.013 * step
                    + 0.221 * inhale
                    + 0.13 * sweep
                    - 0.026 * vent
                    + 0.163 * hit
                    + 0.436 * trace
                    - 0.296 * kneel,
                )
            )
            hand = Q(
                Y,
                0.021
                + 0.013 * breath
                - 0.026 * step
                + 0.117 * inhale
                + 0.124 * vent
                - 0.047 * hit,
            ) @ Q(
                X,
                0.014
                + 0.043 * breath
                - 0.117 * step * cos(p)
                - 0.419 * inhale
                + 0.387 * vent
                - 0.113 * hit
                - 0.136 * back
                - 0.257 * trace
                - 0.607 * kneel,
            )
        else:
            disp = V(
                (
                    0.018
                    + 0.014 * breath
                    + 0.073 * step
                    - 0.398 * inhale
                    + 0.373 * vent
                    + 0.119 * hit
                    + 0.074 * kneel,
                    -0.027 * breath
                    + 0.119 * step * cos(p)
                    - 0.393 * inhale
                    - 0.163 * sweep
                    + 0.11 * vent
                    - 0.22 * back
                    - 0.524 * listen
                    - 0.412 * kneel,
                    0.021 * breath
                    + 0.024 * step
                    + 0.388 * inhale
                    + 0.23 * vent
                    + 0.237 * hit
                    + 0.14 * back
                    + 0.733 * listen
                    + 0.171 * kneel,
                )
            )
            hand = Q(Y, 0.046 - 0.274 * inhale + 0.211 * vent - 0.297 * listen) @ Q(
                X,
                -0.036 * breath
                + 0.156 * step * cos(p)
                - 1.415 * inhale
                - 0.537 * vent
                - 0.496 * hit
                - 0.226 * back
                - 1.546 * listen
                - 0.723 * kneel,
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.862 * X + 0.53 * Y - 0.711 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Stole.{s}",
            bottom.inverted()
            @ Q(
                Y,
                -s
                * (
                    0.153
                    + 0.065 * breath
                    + 0.169 * step
                    + 0.314 * kneel
                    + 0.187 * hit
                    + 0.168 * vent
                ),
            )
            @ Q(X, 0.069 + 0.084 * cos(p + s) + 0.135 * step - 0.046 * vent),
        )
        if s < 0:
            key("Branch", Q())
            key("Briar", hand.inverted())
            b = rig.pose.bones["Briar"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(35, 49, 49.01, 65))
            b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
