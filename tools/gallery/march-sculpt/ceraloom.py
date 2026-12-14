"""Cera Loom • Suture mistress. Blender 4.3 -- model.glb."""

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
    "Cera Loom", bpy.data.armatures.new("The Order of the Last Bed")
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
rng = random.Random(9133)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.019, 2.018))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.119, 0, 1.091))
    knee = V((s * 0.131, -0.071, 0.586))
    ankle = V((s * 0.147, 0.019 + s * 0.089, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.204, 0, 1.666))
    elbow = V((s * 0.371, -0.055, 1.279))
    wrist = V((-0.391, -0.458, 1.321)) if s < 0 else V((0.428, -0.228, 1.784))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    spur = shoulder + V((s * 0.434, 0.176, 0.417))
    joint(f"Wing.{s}", shoulder + 0.073 * Y, spur, "Chest")
    joint(f"Vane.{s}", spur, spur + V((s * 0.45, 0.195, -1.47)), f"Wing.{s}")
    joint(f"Stole.{s}", elbow, elbow - 0.718 * Z, f"Forearm.{s}")
joint("Halo", head, head + 0.271 * Y, "Head")
braid = head + V((-0.106, -0.036, -0.04))
joint("Braid", braid, braid + 0.564 * F - 0.47 * Z, "Head")
pole = arms[-1][2] + V((0.002, -0.067, 0.014))
joint("Spindle", pole, pole + 0.638 * Z, "Hand.-1")
spool = pole + 0.362 * Z
joint("Silk", spool, spool + 0.261 * Z, "Spindle")
pinch = arms[1][2] + V((-0.121, -0.064, 0.081))
joint("Pinch", pinch, pinch + 0.037 * F, "Hand.1")
joint("Seam", pinch, pinch + 0.146 * F, "Pinch")
# Two constraints share the same fingertip. The brighter thread holds
# the throat stitch and the fine line passes between the parted lips.
lipAnchor = V((0, -0.137, 1.936))
scar = V((0.001, -0.101, 1.795))
joint("Lip", lipAnchor, lipAnchor + 0.027 * F, "Head")
joint("Throat", scar, scar + 0.027 * F, "Chest")
joint("Thread", lipAnchor, pinch, "Root")
joint("Suture", scar, pinch, "Root")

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
eye = finish("Hazel", (0.096, 0.047, 0.032), 0.13, 0.33)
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


skin = finish("Vellum skin", (0.481, 0.266, 0.184))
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
mm = 0.000484


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 44, -132, 74),
    (-242, 84, -98, 112),
    (-207, 113, -67, 149),
    (-173, 131, -39, 175),
    (-121, 145, -18, 195),
    (-79, 175, -3, 213),
    (-41, 179, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the saint’s fine chin and high arched brows.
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
        + 41 * g(x, z + 38, 24, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 26, z + 96, 15, 19) + 19 * g(x, z + 104, 18, 14)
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


# Fit a separate complexion atlas to Cera. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.795, 0.621, 0.524]
pix[:, :, 0] += 0.061 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Cera • weathered cheeks", width=W, height=D)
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
            -9 + 21 * u + sin(pi * u) * (-9 + 23 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.494 + s * 0.002, 0.597)
    for r, d, m in [(0.0077, 0.0021, eye), (0.0048, 0.0032, sable)]:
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
        z = 39 + 19 * sin(i * pi / 24) + s * 3 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00134 * (1.1 - t),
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
    oval(facepos(s * 24, -104, 2.9), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 143 * (u - 0.5)
    z = (
        -168
        - 8 * abs(2 * u - 1) ** 2
        + ((8 if k else -11) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -29) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.688, 0.51, 0.416]) + grad * np.array(
    [-0.118, -0.292, -0.273]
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


ochre = finish("Unspun thread", (0.673, 0.341, 0.103), 0.511, 0.248)
blood = finish("Throat seam", (0.184, 0.017, 0.009))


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
    tip = pt(384 * s, 113, -8)

    def e(t, v):
        a = v * tau
        return (
            ear.lerp(tip, t)
            + (0.021 * Y * cos(a) + 0.041 * Z * sin(a)) * (1.003 - t) ** 0.716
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
    ring(p, 0.012 * X, 0.023 * Z, 0.003, w, leaf)
    for j in range(6):
        bead(p - (0.021 + 0.008 * j) * Z, 0.0043, w, pearl if j % 2 else leaf)
    oval(p - 0.081 * Z, 0.006 * X, 0.006 * Y, 0.018 * Z, silk, w)
    for j in range(24):

        def locks(t):
            a0 = 0.017 + j * 0.062
            a = a0 + (3.023 - a0) * t
            return scalp(
                j * 0.006 + 0.235 * t + 0.118 * sin(pi * t),
                s * a,
                0.01 + 0.005 * sin(t * 13 + j * 0.246),
            )

        tube(locks, 0.007, H, rng.choice([hair, raven, raven, ash]), 19, 6)
        if j % 3 == 0:
            tube(lambda t: locks(t) + 0.005 * Z, 0.0012, H, ash, 21, 4)
    for j in range(6):

        def tendril(t):
            a = (12 + 1.221 * j) * t + 0.721 * j
            return head + V(
                (
                    s * (0.083 + 0.015 * sin(a) + j * 0.006),
                    -0.087 + 0.036 * cos(a) + 0.162 * t,
                    -0.034 - 0.267 * t - 0.012 * j,
                )
            )

        tube(tendril, lambda t: 0.0051 * (1.08 - t), w, hair if j % 2 else raven, 29, 5)
    for j in range(3):
        p = pt(s * (146 + 27 * j), -146 + 39 * j, 84 - 22 * j)
        boss(p, H, 0.018 + 0.004 * j)
    arc(
        [facepos(131 * s, -3, 3), facepos(139 * s, -76, 3), facepos(101 * s, -186, 3)],
        0.0018,
        H,
        ochre,
        16,
        5,
    )
    for j in range(5):
        p = facepos(s * (118 + 6 * sin(j)), -34 - 25 * j, 4)
        bead(p, 0.0029, H, leaf)
    tube(
        lambda t: facepos(s * (35 + 89 * t), -7 + 21 * t + 13 * sin(t * pi), 4),
        0.0011,
        H,
        sable,
        19,
    )
# Curls interlace above the nape. Side fall is articulated separately.
bun = head + V((-0.014, 0.107, -0.046))
oval(bun, 0.119 * X, 0.079 * Y, 0.111 * Z, raven, H, 21, 14)
for j in range(14):

    def curl(t):
        a = t * tau
        return bun + V(
            (
                (0.109 - 0.004 * j) * sin(a),
                0.042 + 0.021 * cos(4 * a + j),
                0.104 * cos(a) - 0.008 * j,
            )
        )

    tube(curl, 0.012, H, rng.choice([hair, raven, ash]), 33, 5)
w = group("Braid")
for i in range(3):

    def fall(t):
        p = path(
            [
                braid,
                V((-0.143, -0.088, 1.801)),
                V((-0.173, -0.154, 1.691)),
                V((-0.194, -0.202, 1.479)),
                V((-0.129, -0.207, 1.253)),
            ],
            t,
        )
        a = i * tau / 3 + 7 * tau * t
        return p + 0.016 * X * sin(a) + 0.018 * Y * cos(a)

    tube(fall, lambda t: 0.018 * (1 - 0.674 * t), w, hair if i != 1 else raven, 87, 6)
    tube(lambda t: fall(t) + 0.016 * F, 0.0026, w, ash, 87, 4)
    for j in range(8):
        bead(fall(j * 0.114 + 0.069) + 0.016 * F, 0.005, w, leaf)
# Suture mistress wears a small open aureole on two curved pins.
w = group("Halo")
center = head + 0.161 * Y + 0.012 * Z
ring(center, 0.237 * X, 0.244 * Z, 0.0033, w, leaf, 69, 5)
for j in range(24):
    d = Z * cos(j * tau / 24) + X * sin(j * tau / 24)
    arc(
        [center + 0.217 * d, center + (0.266 if j % 3 else 0.294) * d],
        lambda t: 0.0027 * (1.06 - t),
        w,
        leaf,
        4,
        4,
    )
    bead(center + 0.239 * d, 0.005, w, leaf)
for s in sides:
    arc(
        [
            head + s * 0.091 * X + 0.031 * Y,
            center + 0.17 * s * X + 0.031 * Z,
            center + 0.234 * s * X,
        ],
        0.0039,
        w,
        leaf,
    )
# Anchor the thread at the lip cleft and at one open stitch in the throat.
arc(
    [scar - 0.043 * X + 0.01 * Y, scar + 0.002 * F, scar + 0.039 * X + 0.011 * Y],
    0.0029,
    torso,
    blood,
)
for j in range(5):
    p = scar + (0.017 * j - 0.036) * X
    arc([p - 0.011 * Z, p + 0.004 * F, p + 0.013 * Z], 0.0018, torso, leaf)
bead(lipAnchor, 0.002, group("Lip"), leaf)
bead(scar, 0.003, group("Throat"), blood)
# Split crown. Each sweep leaves the part at a different point and follows
# the changing skull radius across the temple toward the gathered roll.
for s in sides:
    for i in range(24):

        def crown(t):
            a0 = 0.027 + 0.022 * sin(i * 0.57)
            u = i / 23
            a = a0 + (2.927 - a0) * t
            return scalp(
                0.074 + 0.812 * u * (1 - 0.431 * t) + 0.059 * sin(7 * t + i * 0.269),
                s * a,
                0.013 + 0.005 * cos(18 * t + u * 5),
            )

        tube(
            crown,
            lambda t: 0.0093 * (1 - 0.328 * t),
            H,
            rng.choice([raven, raven, hair, hair]),
            29,
            6,
        )
        if i % 2 == 0:
            tube(lambda t: crown(t) + 0.008 * Z, 0.0016, H, ash, 24, 4)
    for j in range(4):

        def wisp(t):
            p = path(
                [
                    pt(s * 24, -218, 134),
                    pt(s * 104, -219, 152),
                    pt(s * 159, -141, 117),
                    pt(189 * s, -84, 62),
                    pt(197 * s, -82, -28),
                ],
                t,
            )
            return (
                p
                + 0.007 * j * Z
                + 0.005 * sin(16 * t + j) * X
                + 0.018 * F * sin(t * pi)
            )

        tube(wisp, lambda t: 0.006 * (1.012 - t), H, hair if j % 2 else raven, 22, 6)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.239, 0.16, 0.921),
            (0.207, 0.148, 1.087),
            (0.144, 0.098, 1.279),
            (0.168, 0.114, 1.454),
            (0.214, 0.148, 1.521),
            (0.193, 0.104, 1.607),
            (0.147, 0.089, 1.696),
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


# Weighted chapel robe. Each exposed edge is hemmed twice and the front
# follows the leading knee without affecting the fabric across the back.
def skirt(t, v):
    a = tau * v
    x, d, z = profile(
        [
            (0.474, 0.493, 0.187),
            (0.381, 0.389, 0.536),
            (0.341, 0.326, 0.813),
            (0.251, 0.206, 1.057),
            (0.171, 0.14, 1.258),
            (0.146, 0.127, 1.348),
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
        q = skirt(t, 0.09 * s + 0.086 * (v - 0.5) * s)
        return q + V((0.011 * s, -0.019, -0.049 * v * (1 - t)))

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


# The repaired seam continues across the skirt in small golden staples.
def stitchline(t, v):
    return skirt(0.061 + 0.858 * t, 0.019 * t + 0.01 * v) + 0.009 * F


tube(
    lambda t: stitchline(t, 0),
    0.004,
    lambda t: drape(0.061 + 0.858 * t, 0.01),
    vein,
    36,
)
for j in range(26):
    t = (j + 0.5) / 26
    arc(
        [stitchline(t, -1), stitchline(t, 0) + 0.007 * F, stitchline(t, 1)],
        0.0026,
        drape(0.061 + 0.858 * t, 0.01),
        leaf,
        5,
        4,
    )
for s in sides:

    def shoulder(t, v):
        a = tau * v
        return (
            V((0.203 * s, -0.029, 1.667))
            + 0.085 * Z * cos(t * pi)
            + sin(t * pi) * (0.103 * X * sin(a) + 0.116 * Y * cos(a))
        )

    grid(14, 26, lambda t, v: (shoulder(t, v), torso, (t, v)), nacre)
    for j in [0.431, 0.571]:
        tube(lambda t: shoulder(j, t), 0.004, torso, leaf, 31)

    def band(t, v):
        a = s * (0.99 - 1.96 * t) * 0.81 + 0.188 * (v - 0.5)
        return jerkin(0.784 - 0.518 * t, a, 0.024 + 0.009 * s)

    grid(
        34,
        9,
        lambda t, v: (band(t, v), jw(0.784 - 0.518 * t), (v, t)),
        silk if s == 1 else parchment,
    )
    for v in [0, 1]:
        tube(lambda t: band(t, v), 0.004, lambda t: jw(0.784 - 0.518 * t), leaf, 34)
    for i in range(8):
        p = band((i + 0.5) / 8, 0.487)
        bead(p + 0.007 * F, 0.005, jw(0.784 - 0.518 * (i + 0.5) / 8), leaf)
    for j in range(3):
        tube(
            lambda t: jerkin(
                0.72 + 0.042 * j - 0.127 * sin(pi * t), s * (1.64 * t), 0.033
            ),
            0.003,
            torso,
            leaf,
            28,
        )
    boss(band(0.068, 0.44) + 0.014 * F, torso, 0.029)
    for j in range(3):
        tube(
            lambda t: skirt(0.846 + 0.023 * j + 0.033 * cos(t * tau * 3), t)
            + 0.012 * (X * sin(t * tau) + F * cos(t * tau)),
            0.004,
            waist,
            leaf,
            69,
        )
boss(V((0, -0.196, 1.267)), waist, 0.034)
for s in sides:
    # Gold filigree follows the line of the wing socket to the shoulder.
    for j in range(3):

        def mantle(t):
            a = t * tau
            return V(
                (0.212 * s, -0.016 - 0.116 * cos(a), 1.634 - 0.018 * j)
            ) + 0.124 * X * sin(a)

        tube(mantle, 0.0038, torso, leaf, 27, 5)
        if j == 1:
            for i in range(12):
                bead(mantle(i / 12), 0.006, torso, pearl)
    p = V((0.197 * s, -0.177, 1.094))
    for j in range(4):
        q = p - 0.076 * j * Z + 0.013 * X * s * j
        oval(q, 0.077 * X, 0.034 * Y, 0.092 * Z, nacre, waist, 16, 11)
        ring(q + 0.029 * F, 0.056 * X, 0.058 * Z, 0.004, waist, leaf, 21, 5)
        bead(q + 0.036 * F, 0.008, waist, leaf)

# A single body carries two stages of the same transformation. Feather
# barbs on the left remain whole. On the right, islands of old membrane
# wrap around the ribs and leave irregular openings between them.
membrane = finish("Amber membrane", (0.247, 0.126, 0.084), 0.114, 0.521)
for s in sides:
    shoulder = arms[s][0] + 0.073 * Y
    rootwing = shoulder + V((s * 0.434, 0.176, 0.417))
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
            (s * (0.377 * t + 0.083 * sin(t * pi)), 0.216 * t, -0.786 * t**1.417)
        )

    tube(rim, lambda t: 0.049 * (1 - 0.877 * t), w, ivory, 29, 8)
    if s == -1:
        for i in range(4):
            for j in range(13):
                t = (j + i * 0.207) / 13
                a = rim(t) + 0.036 * i * F
                b = a + V(
                    (
                        -0.141 - 0.067 * sin(t * pi),
                        0.293 - 0.091 * i,
                        -1.146 + 0.231 * t + 0.24 * i + 0.052 * cos(j * 2.31),
                    )
                )
                feather(
                    a, b, X, 0.076 - 0.007 * i, w, [parchment, cream, silk, nacre][i]
                )
        for j in range(8):
            a = rim(j / 9)
            feather(a, a - 0.203 * X + 0.066 * Y - 0.251 * Z, Z, 0.047, w, nacre)
    else:

        def rib(t, j):
            p = rim(j * 0.154)
            d = V((-0.19 + 0.043 * j, 0.061 + 0.096 * t, -(0.782 + 0.134 * j)))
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
                    0.403
                    + 0.42 * a**3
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
                        0.181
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
        [0.101, 0.091, 0.087, 0.074, 0.064, 0.071, 0.057, 0.041, 0.038],
        lambda u, v: uv(285 + 14 * sin(tau * v), 515 + 211 * u),
    )

    # Bare toes shorten toward the
    # outer edge of each foot.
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
            ivory if j != 1 else leaf,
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
        [0.071, 0.073, 0.064, 0.046, 0.044, 0.054, 0.042, 0.028, 0.026],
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
                s * (0.034 + 0.092 * t) + (0.113 + f) * sin(a),
                -0.012 + 0.097 * t + (0.104 + f) * cos(a),
                0.137 - 0.811 * t + 0.138 * t * cos(a) + 0.027 * sin(7 * a),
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
a = pole - 0.032 * X + 0.018 * Y
oval(a, 0.03 * X, 0.046 * Y, 0.052 * Z, skin, w)
for j in range(4):
    b = pole + (0.027 - 0.021 * j) * Z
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
        pole + 0.044 * Y,
        pole + 0.021 * X + 0.03 * Y + 0.014 * Z,
        pole + 0.034 * X + 0.033 * Z,
        pole + 0.013 * X + 0.026 * F + 0.031 * Z,
    ],
    w,
    0.015,
)
w = group("Hand.1")
a = arms[1][2]
oval(
    a - 0.037 * X + 0.031 * Z + 0.023 * F,
    0.056 * X,
    0.034 * Y,
    0.038 * Z,
    skin,
    w,
    19,
    13,
)
finger(
    [
        a + 0.019 * F,
        a - 0.059 * X + 0.043 * F + 0.033 * Z,
        pinch + 0.021 * X - 0.016 * Z,
        pinch - 0.004 * Z + 0.003 * F,
    ],
    w,
    0.013,
)
finger(
    [
        a - 0.058 * X + 0.061 * Z + 0.041 * F,
        pinch + 0.041 * X + 0.017 * Z,
        pinch + 0.011 * X + 0.014 * Z,
        pinch + 0.006 * Z + 0.003 * Y,
    ],
    w,
    0.0103,
)
for j in range(3):
    b = a - 0.04 * X + 0.059 * Z + (0.028 - 0.018 * j) * F
    finger(
        [
            b,
            b - 0.019 * X + 0.029 * Z,
            b - 0.058 * X + 0.032 * Z,
            b - 0.076 * X + 0.014 * Z,
        ],
        w,
        0.011 - 0.0009 * j,
    )
    ring(b - 0.029 * X + 0.029 * Z, 0.011 * Y, 0.012 * Z, 0.0023, w, leaf)
w = group("Pinch")
bead(pinch, 0.004, w, leaf)
arc(
    [
        pinch,
        pinch - 0.029 * X - 0.069 * Z,
        pinch - 0.003 * X - 0.169 * Z,
        pinch - 0.021 * X - 0.221 * Z,
    ],
    0.0012,
    w,
    ochre,
    18,
    4,
)
for name, start, m, r in [
    ("Thread", lipAnchor, leaf, 0.00143),
    ("Suture", scar, flash, 0.00213),
]:
    arc([start, pinch], r, group(name), m, 9, 6)

# Distaff, double spindle and the separate cage of two turning rings.
w = group("Spindle")
beam(pole - 0.969 * Z, pole + 0.819 * Z, 0.013, 0.016, w, brass)
for j in [
    -0.943,
    -0.901,
    -0.831,
    -0.191,
    -0.086,
    0.073,
    0.125,
    0.157,
    0.597,
    0.731,
    0.788,
]:
    ring(pole + j * Z, 0.021 * X, 0.021 * Y, 0.006, w, leaf)
    oval(pole + (j + 0.018) * Z, 0.018 * X, 0.018 * Y, 0.034 * Z, brass, w, 11, 8)
for s in sides:
    p = spool + 0.143 * Z * s
    oval(p, 0.101 * X, 0.102 * Y, 0.018 * Z, brass, w, 21, 9)
    ring(p, 0.103 * X, 0.103 * Y, 0.005, w, leaf, 28)
    oval(p + 0.032 * Z * s, 0.038 * X, 0.038 * Y, 0.032 * Z, leaf, w, 17, 9)
tube(
    lambda t: pole + (0.797 + 0.131 * t) * Z, lambda t: 0.015 * (1.016 - t), w, leaf, 11
)
w = group("Silk")
for j in range(41):
    z = (j - 20) * 0.007
    r = 0.064 + 0.004 * cos(17 * j)
    ring(spool + z * Z, r * X, r * Y, 0.0051, w, silk if j % 3 else cream, 17, 4)
for j in range(3):
    d = X * cos(j * 0.763) + Y * sin(j * 0.763)
    ring(
        spool, (0.156 + 0.017 * j) * d, (0.211 + 0.039 * j) * Z, 0.0034, w, leaf, 47, 5
    )
    for k in range(8):
        a = k * tau / 8
        bead(
            spool + (0.156 + 0.017 * j) * d * sin(a) + (0.211 + 0.039 * j) * Z * cos(a),
            0.0061,
            w,
            leaf,
        )
w = group("Seam")
# A closing suture animates around a single blood-red cord.
for s in sides:
    tube(
        lambda t: pinch
        + 2.058 * t * F
        + (0.06 + 0.391 * t) * X * s
        + 0.088 * sin(8 * t) * Z,
        0.005,
        w,
        flash,
        43,
        5,
    )
tube(lambda t: pinch + 2.19 * t * F + 0.087 * sin(8 * t) * Z, 0.014, w, blood, 43, 6)
for i in range(13):
    t = (i + 0.9) / 13
    a = pinch + 2.058 * t * F + 0.088 * sin(8 * t) * Z
    arc(
        [a - (0.06 + 0.391 * t) * X, a + 0.093 * Z, a + (0.06 + 0.391 * t) * X],
        0.006,
        w,
        flash,
        13,
        4,
    )
mesh.finish("One stitch left open")
counts = dict(Idle=124, Move=51, Attack=93, Hit=23, Victory=115, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 93, b / 93, c / 93, d / 93)

    step = float(name == "Move")
    inhale = cue(1, 17, 26, 45)
    sweep = cue(13, 24, 36, 57)
    vent = cue(27, 45, 45.01, 68)
    recover = cue(49, 58, 69, 93)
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
        to = h + 0.179 * step * cos(phase) * F + 0.116 * swing**2 * Z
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
        + +0.211 * inhale
        - 0.263 * vent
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
    face = Q(
        Z,
        0.611
        + 0.065 * breath
        + 0.167 * inhale
        - 0.451 * vent
        + 0.246 * recover
        + 0.126 * hit
        - 0.216 * trace,
    ) @ Q(
        X,
        -0.259
        + 0.044 * sin(2 * p)
        + 0.134 * inhale
        + 0.258 * vent
        - 0.169 * trace
        + 0.232 * back
        + 0.604 * bow,
    )
    key("Head", face)
    key("Halo", Q())
    key("Lip", Q())
    key("Throat", Q())
    key(
        "Braid",
        face.inverted()
        @ Q(
            X,
            0.069
            + 0.039 * sin(p)
            - 0.076 * step
            - 0.068 * vent
            - 0.084 * hit
            - 0.127 * bow,
        )
        @ Q(Y, 0.074 * cos(p) + 0.164 * vent - 0.133 * trace),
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
                    + 0.207 * vent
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
                    + 0.251 * vent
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
                    -0.013 * breath
                    - 0.069 * step
                    + 0.174 * inhale
                    - 0.271 * vent
                    - 0.189 * hit
                    - 0.073 * bow,
                    -0.033 * breath
                    - 0.087 * step * cos(p)
                    - 0.137 * inhale
                    + 0.128 * vent
                    - 0.159 * hit
                    - 0.224 * trace
                    - 0.223 * kneel,
                    0.019 * breath
                    + 0.029 * step
                    + 0.33 * inhale
                    + 0.144 * sweep
                    + 0.071 * vent
                    + 0.115 * hit
                    + 0.397 * trace
                    - 0.094 * kneel,
                )
            )
            hand = Q(
                Y,
                -0.051
                + 0.042 * breath
                - 0.157 * step
                + 0.17 * inhale
                - 0.251 * vent
                - 0.267 * hit,
            ) @ Q(
                X,
                0.043 * breath
                - 0.148 * step * cos(p)
                - 0.312 * inhale
                - 0.119 * vent
                - 0.178 * hit
                - 0.139 * back
                - 0.071 * trace
                - 0.591 * kneel,
            )
        else:
            disp = V(
                (
                    0.013
                    + 0.011 * breath
                    + 0.078 * step
                    + 0.35 * inhale
                    - 0.246 * vent
                    + 0.114 * hit
                    + 0.103 * kneel,
                    -0.017 * breath
                    + 0.019 * step * cos(p)
                    - 0.114 * inhale
                    - 0.088 * sweep
                    - 0.912 * vent
                    - 0.116 * back
                    - 0.166 * listen
                    - 0.236 * kneel,
                    0.021 * breath
                    + 0.037 * step
                    + 0.106 * inhale
                    - 0.279 * vent
                    + 0.119 * hit
                    + 0.171 * back
                    + 0.423 * listen
                    - 0.48 * kneel,
                )
            )
            hand = Q(Y, 0.076 - 0.331 * inhale + 0.187 * vent - 0.216 * listen) @ Q(
                X,
                -0.038 * breath
                + 0.123 * step * cos(p)
                - 0.26 * inhale
                - 0.297 * vent
                - 0.313 * hit
                - 0.186 * back
                - 0.492 * listen
                - 0.361 * kneel,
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
            key("Spindle", Q())
            key(
                "Silk",
                Q(
                    Z,
                    0.314 * sin(p)
                    + 0.31 * step
                    + 2.441 * inhale
                    + 5.21 * vent
                    + 2.4 * trace
                    + 0.42 * hit,
                ),
            )
        else:
            key("Pinch", Q())
            key("Seam", hand.inverted())
            b = rig.pose.bones["Seam"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(31, 45, 45.01, 59))
            b.keyframe_insert("scale", frame=round(t * counts[name]))
            end = target + hand @ (pinch - h)
            for label, origin, source in [
                (
                    "Thread",
                    lipAnchor,
                    chest + turn @ (head - chest + face @ (lipAnchor - head)),
                ),
                ("Suture", scar, chest + turn @ (scar - chest)),
            ]:
                key(
                    label,
                    (pinch - origin).rotation_difference(end - source),
                    source - origin,
                )
                b = rig.pose.bones[label]
                b.scale = V((1, (end - source).length / (pinch - origin).length, 1))
                b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
