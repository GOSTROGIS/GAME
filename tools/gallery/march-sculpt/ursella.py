"""Ursella Finch • Presiding justice of the balance. Blender 4.3 -- model.glb."""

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
    "Ursella Finch", bpy.data.armatures.new("The Assize of Weights")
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
rng = random.Random(9387)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.034, 1.858))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.125, 0, 1.05))
    knee = V((s * 0.154, -0.055, 0.578))
    ankle = V((s * 0.177, 0.026 + s * 0.081, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.254, 0, 1.589))
    elbow = V((s * 0.371, -0.112, 1.281))
    wrist = V((-0.483, -0.507, 1.458)) if s < 0 else V((0.363, -0.472, 1.176))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    joint(f"Mantle.{s}", shoulder, shoulder + s * 0.16 * X - 0.289 * Z, "Chest")
joint("Bib", V((0, -0.133, 1.696)), V((0, -0.268, 1.332)), "Chest")
joint("Oath", arms[1][2], arms[1][2] + F * 0.155, "Hand.1")
grip = arms[-1][2] + V((0.014, -0.067, 0.004))
pivot = grip - 0.111 * Z
joint("Handle", grip, pivot, "Hand.-1")
joint("Beam", pivot, pivot + 0.279 * X, "Handle")
for s in sides:
    hook = pivot + 0.273 * s * X
    joint(f"Pan.{s}", hook, hook - 0.278 * Z, "Beam")
stamp = pivot + 0.273 * X - 0.276 * Z
joint("Writ", stamp, stamp + 0.18 * F, "Pan.1")
mouse = pivot - 0.273 * X - 0.253 * Z
joint("Witness", mouse, mouse + 0.093 * X, "Pan.-1")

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
eye = finish("Hazel", (0.064, 0.113, 0.068), 0.13, 0.33)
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


skin = finish("Vellum skin", (0.236, 0.119, 0.073))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.104, 0.043, 0.023))
hair = finish("Ash locks", (0.08, 0.069, 0.063))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("Ivory", (0.167, 0.139, 0.113))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000523


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 65, -132, 74),
    (-242, 119, -98, 112),
    (-207, 147, -67, 149),
    (-173, 171, -39, 175),
    (-121, 181, -18, 195),
    (-79, 189, -3, 213),
    (-41, 194, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the judge’s broad jaw, soft chin and heavier brow.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + -18 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        17 * g(x, z - 16, 22, 69)
        + 31 * g(x, z + 38, 35, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 34, z + 96, 21, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.42 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Ursella. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.598, 0.431, 0.334]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ursella • weathered cheeks", width=W, height=D)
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


grid(117, 137, lambda u, v: (skull(u, v), H, (v, u)), complexion)

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -6 + 9 * u + sin(pi * u) * (-11 + 27 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.473 + s * 0.007, 0.521)
    for r, d, m in [(0.0087, 0.0019, eye), (0.0053, 0.0032, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0023 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.00145 if k else 0.0006, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 32 + 19 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0014 * (1.1 - t),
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
            lambda t: 0.00042 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 33, -104, 2.9), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 182 * (u - 0.5)
    z = (
        -168
        - 7 * abs(2 * u - 1) ** 2
        + ((3 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -23) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.532, 0.368, 0.283]) + grad * np.array(
    [-0.087, -0.206, -0.112]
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
ash = finish("Thread of grey", (0.321, 0.306, 0.273))
raven = finish("Parting", (0.035, 0.024, 0.023))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.158, 0.119, 0.083))
smoke = finish("Claret shadow", (0.018, 0.019, 0.023), 0.11, 0.66)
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
# Broken lattice damask with a four-grain repeat. Independent of concept art.
cream = finish("Courthouse linen", (0.73, 0.626, 0.488), 0.014, 0.811)
fur = finish("Winter sable", (0.025, 0.018, 0.016))
mink = finish("Guard fur", (0.087, 0.061, 0.049))
goldleaf = finish("Gilded bronze", (0.659, 0.406, 0.148), 0.742, 0.203)
carmine = finish("Mulled claret", (0.121, 0.014, 0.022), 0.06, 0.713)
silver = finish("Pearl barley", (0.68, 0.539, 0.358), 0.07, 0.288)
iron = finish("Darkened bronze", (0.117, 0.059, 0.033), 0.618, 0.389)
panel = mesh.front = finish("Claret barley damask", (0.131, 0.034, 0.029))
panel.use_nodes = True
tree = panel.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.655
y, x = np.mgrid[-pi:pi:344j, -pi:pi:344j]
v = np.cos(x) * np.cos(y)
k = np.abs(np.sin(x) * np.sin(y))
field = (
    0.673
    + 0.069 * v
    + 0.107 * np.sin(x + y)
    + 0.201 * np.exp(-(((v - 0.138) / 0.237) ** 2))
)
grain = np.random.default_rng(69).normal(0.987, 0.064, x.shape) + 0.031 * np.cos(y * 65)
barley = (
    np.exp(-(((v - 0.207 - 0.419 * k) / 0.074) ** 2))
    + np.exp(-(((v - 0.71) / 0.071) ** 2))
    + 0.83 * np.exp(-(((v + 0.297 - 0.411 * k) / 0.073) ** 2))
)
rgb = np.ones((344, 344, 4), np.float32)
rgb[:, :, :3] = (
    field[:, :, None] * [0.503, 0.125, 0.133]
    + barley[:, :, None] * [0.167, 0.126, 0.081]
) * grain[:, :, None]
im = bpy.data.images.new("Barley and husk", width=344, height=344)
im.pixels.foreach_set(rgb.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
# The border uses a repeating knot drafted in the same proportions as
# the pans. Its silver stitches follow the panel under motion.
braid = finish("Knotted gold tape", (0.354, 0.286, 0.206))
braid.use_nodes = True
tree = braid.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.637
bs.inputs["Metallic"].default_value = 0.212
y, x = np.mgrid[0:1:256j, -1:1:192j]
line = np.minimum(np.abs(abs(x) - 0.785), np.abs(abs(x) - 0.939))
a = np.abs(abs(x) - 0.54 * np.sin(y * pi))
b = np.abs(abs(x) - 0.405 * np.sin(y * pi * 2) ** 2)
d = np.sqrt((x * 0.81) ** 2 + ((y - 0.5) * 1.49) ** 2)
orn = np.minimum.reduce((a, b, line, np.abs(d - 0.134)))
threading = np.exp(-((orn / 0.046) ** 2))
grain = np.random.default_rng(46).normal(0.967, 0.055, x.shape) + 0.039 * np.cos(
    tau * y * 43
)
rgb = np.ones((256, 192, 4), np.float32)
rgb[:, :, :3] = (
    np.array([0.221, 0.099, 0.056]) + threading[:, :, None] * [0.685, 0.522, 0.27]
) * grain[:, :, None]
im = bpy.data.images.new("Frame of the court", width=192, height=256)
im.pixels.foreach_set(rgb.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


def tape(fn, w, l):
    grid(36, 16, lambda t, v: (fn(t, v), w(t, v), (v, t * l)), braid)
    for v in [0, 1]:
        tube(lambda t: fn(t, v), 0.0021, lambda t: w(t, v), thread, 36, 4)


def pin(p, w, r):
    for i, m in enumerate([iron, brass, goldleaf]):
        ring(
            p + 0.0027 * i * F,
            r * (1 - 0.147 * i) * X,
            r * (1 - 0.147 * i) * Z,
            r * 0.092,
            w,
            m,
            30,
            5,
        )
    for j in range(8):
        a = tau * j / 8
        d = X * cos(a) + Z * sin(a)
        c = -X * sin(a) + Z * cos(a)
        oval(
            p + 0.451 * r * d + 0.005 * F,
            d * 0.318 * r,
            c * 0.139 * r,
            0.091 * r * F,
            goldleaf,
            w,
            9,
            6,
        )
    bead(p + 0.012 * F, 0.163 * r, w, silver)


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


# Exposed grey waves sweep behind the ears, under a flat-crowned velvet hat.
for s in sides:
    center = head + V((s * 0.107, 0.042, -0.017))
    oval(center, 0.043 * X, 0.071 * Y, 0.076 * Z, raven, H)
    for i in range(27):
        a0 = 0.031 + i * 0.053

        def slick(t):
            a = a0 + t * (2.913 - a0)
            return scalp(
                0.14 * sin(t * pi) + 0.172 * t + i * 0.004,
                a * s,
                0.008 + 0.003 * sin(12 * t + i * 0.28),
            )

        tube(
            slick,
            lambda t: (0.004 + 0.004 * sin(pi * t)) * (1 - 0.321 * t),
            H,
            rng.choice([raven, hair, hair, ash]),
            21,
            5,
        )
        if i % 2 == 0:
            tube(lambda t: slick(t) + 0.006 * Z, 0.0011, H, ash, 19, 4)
    for j in range(3):

        def plait(t):
            a = t * tau
            b = a * 7 + j * tau / 3
            return (
                center
                + (0.028 + 0.011 * sin(b)) * X * s
                + (0.067 + 0.01 * cos(b)) * sin(a) * Y
                + (0.074 + 0.01 * cos(b)) * cos(a) * Z
            )

        tube(plait, 0.013, H, [hair, ash, hair][j], 92, 7)
        tube(lambda t: plait(t) + 0.012 * s * X, 0.0018, H, ash, 91, 4)
    for i in range(4):
        ring(
            center + s * X * 0.042,
            Y * (0.021 + 0.01 * i),
            Z * (0.024 + 0.009 * i),
            0.0064,
            H,
            hair if i % 2 else raven,
            31,
            7,
        )
    pinloc = center + s * 0.053 * X
    ring(pinloc, Y * 0.021, Z * 0.021, 0.004, H, goldleaf)
    bead(pinloc, 0.013, H, silver)
    w = group(f"Temple.{s}")
    ear = pt(s * 203, -68, -108)
    ring(ear + 0.019 * X * s, 0.013 * X, 0.019 * Z, 0.0028, w, goldleaf)
    for j in range(4):
        bead(
            ear + s * 0.019 * X - (0.018 + j * 0.008) * Z,
            0.005,
            w,
            silver if j != 2 else brass,
        )
    oval(ear + s * 0.019 * X - 0.061 * Z, 0.008 * X, 0.008 * Y, 0.016 * Z, pearl, w)
    for i in range(4):
        arc(
            [
                pt(s * (169 + i * 5), -107, 25),
                pt(202 * s, -132, -15),
                pt((194 + i * 4) * s, -119, -57),
                pt(s * 192, -108, -94),
            ],
            lambda t: 0.004 * (1.11 - t),
            H,
            raven if i % 2 else hair,
            12,
        )


def cap(t, v, r=0):
    a = v * tau
    x, d, z = profile(
        [
            (0.101, 0.126, 0.061),
            (0.124, 0.141, 0.073),
            (0.129, 0.149, 0.092),
            (0.139, 0.159, 0.117),
            (0.181, 0.178, 0.138),
            (0.171, 0.176, 0.171),
            (0.123, 0.138, 0.178),
            (0.001, 0.001, 0.193),
        ],
        t,
    )
    f = 0.012 * sin(12 * a + 0.931 * t) * sin(pi * t) ** 2 + r
    return head + V(
        (
            (x + f) * sin(a) + 0.031 * t,
            (d + f) * (-cos(a)) + 0.061 * t,
            z + 0.016 * sin(a + 0.4) * sin(pi * t),
        )
    )


grid(33, 98, lambda t, v: (cap(t, v), H, (v * 4, t)), fur)
for i in [0.072, 0.129, 0.263, 0.325, 0.688]:
    tube(
        lambda t: cap(i, t, 0.0024),
        0.0037,
        H,
        goldleaf if i in [0.129, 0.263] else brass,
        88,
        6,
    )
grid(5, 76, lambda t, v: (cap(0.139 + t * 0.124, v, 0.003), H, (t, v * 23)), braid)
for i in range(24):
    a = i / 24
    tube(
        lambda t: cap(0.331 + 0.668 * t, a + 0.013 * sin(pi * t), 0.002),
        0.0021,
        H,
        mink,
        23,
        4,
    )
    bead(cap(0.201, a, 0.009), 0.0047, H, silver)
pin(cap(0.208, 0.0, 0.009), H, 0.023)
# Upright ears of barley held by a single bloodstone.
for i in range(3):
    c = cap(0.226, 0.091, 0.017)
    d = Z + 0.329 * (i + 1) * X - 0.038 * F
    tube(lambda t: c + (0.14 - 0.017 * i) * d * t, 0.0023, H, goldleaf)
    for j in range(10):
        v = (-1) ** j
        p = c + (0.036 + 0.009 * j) * d
        oval(
            p + 0.006 * v * X,
            0.0042 * X,
            0.005 * Y,
            0.013 * (Z + (0.261 * i + 0.511 * v) * X),
            goldleaf,
            H,
            9,
            5,
        )
bead(cap(0.226, 0.091, 0.023), 0.012, H, carmine)
# Pinned rope gather closes the seam between the two temple rolls.
center = head + 0.121 * Y - 0.021 * Z
oval(center, 0.097 * X, 0.046 * Y, 0.069 * Z, raven, H, 26, 15)
for i in range(19):
    v = (i - 9) / 9

    def roll(t):
        a = (t - 0.5) * pi
        return center + V(
            (
                0.091 * v + 0.011 * sin(a * 2 + v * pi),
                (0.049 * cos(a) + 0.004) * sqrt(1 - 0.85 * v * v),
                0.071 * sin(a) * sqrt(1 - 0.52 * v * v),
            )
        )

    tube(roll, 0.008, H, rng.choice([hair, hair, ash]), 17, 6)
    tube(lambda t: roll(t) + 0.008 * Y, 0.0017, H, ash, 17, 4)
ring(center + 0.051 * Y, 0.017 * X, 0.017 * Z, 0.003, H, goldleaf)
bead(center + 0.054 * Y, 0.011, H, silver)
for s in sides:
    tube(
        lambda t: center
        + 0.052 * Y
        + 0.117 * t * s * X
        + 0.056 * t * Z
        - 0.065 * t * t * Y,
        0.003,
        H,
        brass,
    )
    bead(center - 0.013 * Y + 0.117 * s * X + 0.056 * Z, 0.007, H, pearl)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.313, 0.226, 0.912),
            (0.285, 0.221, 1.087),
            (0.226, 0.184, 1.279),
            (0.268, 0.197, 1.411),
            (0.285, 0.222, 1.471),
            (0.277, 0.182, 1.554),
            (0.213, 0.139, 1.615),
            (0.089, 0.109, 1.684),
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
        (v * 7, u * 3),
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


# Overlapping robes fall in carved box folds, the lighter hem lifted by the knees.
def train(t, v, outer=1):
    a = 0.377 + (tau - 0.754) * v if outer else tau * v
    w, d, z = profile(
        [
            (0.521, 0.472, 0.223),
            (0.486, 0.429, 0.457),
            (0.401, 0.364, 0.774),
            (0.346, 0.294, 1.011),
            (0.282, 0.235, 1.198),
            (0.239, 0.219, 1.311),
        ],
        t,
    )
    f = (
        0.027 * sin(19 * a - 2 * t)
        + 0.013 * sin(39 * a + 7 * t)
        + 0.008 * sin(11 * a + 2 * t)
    ) * (1 - 0.681 * t) - (0.061 + 0.037 * (1 - t)) * (1 - outer)
    return V(
        (
            (w + f) * sin(a),
            -(d + f) * cos(a) + 0.027 - 0.053 * t,
            z
            + (0.042 * cos(3 * a) + 0.081 * cos(a) + 0.022 * (1 - outer))
            * (1 - t) ** 4,
        )
    )


def dressweight(t, v, outer=1):
    if outer:
        b = ease((0.722 - t) * 1.871) * ease(17 * abs(v - 0.5))
        return mix("Root", "Tail.1" if v < 0.5 else "Tail.-1", b)
    return mix(
        "Root", "Hem", ease((0.833 - t) * 1.92) * ease((abs(v - 0.5) - 0.182) * 4)
    )


for i in (0, 1):
    grid(
        37,
        132,
        lambda t, v: (train(t, v, i), dressweight(t, v, i), (v * 12, t * 4)),
        panel if i else smoke,
    )
    for j in [0.014, 0.032, 0.105]:
        tube(
            lambda v: train(j, v, i),
            0.007,
            lambda v: dressweight(j, v, i),
            goldleaf if j == 0.032 else brass,
            127,
            6,
        )
    for k in range(26):
        v = (k + 0.5) / 26
        p = train(0.068, v, i)
        oval(p, 0.012 * X, 0.012 * Y, 0.022 * Z, brass, dressweight(0.068, v, i), 7, 5)
for s in sides:

    def edge(t, v):
        a = 0.021 * v if s > 0 else 1 - 0.021 * v
        return train(t, a) + 0.01 * (F + 0.413 * X * s)

    tape(edge, lambda t, v: dressweight(t, 0 if s > 0 else 1), 11)
    tube(
        lambda t: edge(t, 0.006),
        0.013,
        lambda t: dressweight(t, 0 if s > 0 else 1),
        fur,
        43,
        7,
    )
for i in range(3):
    tube(
        lambda t: train(0.837 + i * 0.031, t, 0) * 1.001
        + 0.049 * (X * sin(tau * t) + F * cos(tau * t)),
        0.024,
        waist,
        leather if i != 1 else brass,
        82,
        9,
    )
pin(V((0, -0.278, 1.207)), waist, 0.069)
for j in [-1, 0, 1]:

    def fob(t):
        return V((0.038 * j * (1 + t), -0.279 - 0.098 * t, 0.0)) + Z * (
            1.167 - (0.202 - 0.066 * abs(j)) * t
        )

    tube(fob, 0.005, waist, brass, 11, 5)
    oval(fob(1), 0.011 * X, 0.011 * Y, 0.022 * Z, silver, waist)


# Fur tippet cut from shoulder to shoulder, complete rear yoke and chains.
def cape(t, v, r=0):
    a = tau * v
    x, d, z = profile(
        [
            (0.412, 0.276, 1.457),
            (0.396, 0.258, 1.521),
            (0.349, 0.219, 1.596),
            (0.245, 0.187, 1.658),
            (0.126, 0.141, 1.711),
            (0.096, 0.109, 1.701),
        ],
        t,
    )
    f = 0.009 * cos(a * 18 - 1.398 * t) + 0.008 * cos(a * 28) + r
    return V(
        (
            (x + f) * sin(a),
            -(d + f) * cos(a) - 0.023,
            z + 0.037 * cos(4 * a) * (1 - t) ** 3 + 0.065 * cos(a) * (1 - t) ** 4,
        )
    )


grid(31, 112, lambda t, v: (cape(t, v), torso, (v, t)), fur)
for i in range(250):
    t = rand(0.174, 0.949)
    v = rand(0, 1)
    tube(
        lambda u: cape(t - u * 0.214, v + 0.004 * sin(u * pi), 0.002 + 0.019 * u),
        lambda u: 0.011 * (1.03 - u),
        torso,
        rng.choice([mink, fur, fur, raven]),
        5,
        4,
    )
for i in [0.041, 0.107, 0.691, 0.776]:
    tube(
        lambda v: cape(i, v, 0.009),
        0.0048,
        torso,
        brass if i in [0.041, 0.776] else goldleaf,
        97,
        6,
    )
for s in sides:

    def chain(t):
        return cape(0.317 + 0.322 * t - 0.123 * sin(t * pi), 0.5 + s * 0.383 * t, 0.024)

    tube(chain, 0.004, torso, goldleaf, 37, 5)
    for i in range(20):
        c = chain(i / 20)
        bead(c, 0.009, torso, silver if i % 2 else goldleaf)
        if i % 3 == 0:
            oval(c - 0.024 * Z, 0.006 * X, 0.008 * Y, 0.02 * Z, goldleaf, torso, 8, 5)
    pin(cape(0.413, 0.091 * s, 0.028), torso, 0.039)
pin(cape(0.312, 0.5, 0.034), torso, 0.051)
# A crisp double linen fall, gathered at the throat and edged with drawn work.
w = group("Bib")
for j in [0, 1]:

    def linenfold(t, v):
        a = v * 2 - 1
        y, z = profile(
            [
                (-0.132, 1.739),
                (-0.203, 1.666),
                (-0.291, 1.556),
                (-0.314, 1.452),
                (-0.306, 1.312),
            ],
            t,
        )
        return V(
            (
                a * (0.056 + 0.082 * t - 0.021 * j),
                y + 0.033 * a * a + 0.006 * cos(8 * pi * a) - 0.015 * j,
                z + 0.043 * a * a * t + 0.073 * j * t,
            )
        )

    grid(25, 64, lambda t, v: (linenfold(t, v), w, (t, v)), cream if j else parchment)
    for i in [0.903, 0.951, 0.996]:
        tube(
            lambda t: linenfold(i, t) + 0.002 * F,
            0.0021,
            w,
            brass if i == 0.951 else silver,
            52,
            5,
        )
    for i in range(17):
        tube(
            lambda t: linenfold(0.944 + 0.046 * sin(t * pi), 0.0585 * (t + i))
            + 0.003 * F,
            0.0016,
            w,
            silver,
            9,
            4,
        )
    for k in [0, 1]:
        tube(lambda t: linenfold(t, k), 0.003, w, silver, 15, 5)
pin(V((0, -0.215, 1.671)), w, 0.039)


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
        [0.104, 0.098, 0.092, 0.088, 0.075, 0.083, 0.066, 0.056, 0.055],
        lambda u, v: uv(285 + 14 * sin(tau * v), 515 + 211 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), leather, 32)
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
        lambda u, v: (boot(u, v), shoe, uv(249 + 12 * sin(tau * v), 968 - u * 62)),
        leather,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (249, 883))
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
        [0.122, 0.133, 0.127, 0.095, 0.073, 0.066, 0.062, 0.065, 0.042],
        lambda u, v: uv(
            1890 * v,
            3020 * u,
        ),
    )
    textile(
        a - 0.016 * Z - 0.013 * X * s,
        0.087 * X,
        0.098 * Y,
        0.081 * Z,
        group(upper),
        (222, 258),
    )
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(207, 258 if i < 0.55 else 322, 14, 17),
        )
    oval(h, 0.045 * X, 0.046 * Y, 0.047 * Z, skin, group(lower), 18, 11)
    # Deep ermine cuffs and scalloped court sleeves.
    grid(
        15,
        34,
        lambda u, v: (
            sleeve(0.737 + 0.216 * u, v)
            + 0.011
            * (
                sleeve(0.737 + 0.216 * u, v) - path([a, k, h], 0.737 + 0.216 * u)
            ).normalized(),
            sw(0.83),
            uv(247 + 22 * sin(v * tau) + 34 * u, 383 + 34 * u),
        ),
        cream,
    )
    for i in [0.738, 0.766, 0.927, 0.953]:
        tube(
            lambda t: sleeve(i, t)
            + 0.01 * (sleeve(i, t) - path([a, k, h], i)).normalized(),
            0.0045,
            sw(i),
            goldleaf,
            34,
        )
    for i in [0.698, 0.733, 0.935]:
        tube(lambda v: leg(i, v), 0.007, lw(i), leather, 32)
    # Laces cross down the tongue, finished with two brass eyelets per row.
    for i in range(6):
        q = leg(0.787 + i * 0.028, 0.5) + F * 0.003
        for side in sides:
            p = q + side * 0.031 * X
            bead(p, 0.0047, lw(0.862), brass)
            arc(
                [p, q + V((0, -0.013, -0.012)), q + V((-0.031 * side, -0.004, -0.026))],
                0.0029,
                lw(0.862),
                tar,
                6,
            )

    w = group(f"Mantle.{s}")
    p = a + 0.023 * s * X - 0.034 * Z
    oval(p, 0.132 * X, 0.147 * Y, 0.123 * Z, panel, w, 24, 15)
    for j in range(13):
        u = j * tau / 13
        tube(
            lambda t: p
            + 0.132 * X * cos(u) * sin(pi * t)
            + 0.147 * Y * sin(u) * sin(pi * t)
            + 0.121 * Z * cos(pi * t),
            0.004,
            w,
            brass,
            17,
            5,
        )
    for i in [0.276, 0.449, 0.71]:
        tube(lambda t: sleeve(i, t), 0.008, sw(i), goldleaf, 31, 6)
    for j in range(10):
        p = sleeve(0.854, j / 10)
        oval(p, 0.014 * X, 0.014 * Y, 0.016 * Z, fur, sw(0.854), 8, 5)

nail = finish("Nail", (0.343, 0.208, 0.149))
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


# Palms are cupped at different angles for the balance and the promised loaf.
w = group("Hand.-1")
oval(grip - 0.031 * X + 0.013 * Y, 0.031 * X, 0.046 * Y, 0.052 * Z, skin, w)
for i in range(4):
    p = grip + (0.032 - i * 0.022) * Z
    finger(
        [
            p - 0.023 * X + 0.017 * Y,
            p - 0.036 * X + 0.009 * F,
            p - 0.013 * X + 0.031 * F,
            p + 0.017 * X + 0.023 * F,
            p + 0.026 * X,
        ],
        w,
        0.0113 - 0.0006 * (i > 2),
    )
finger(
    [
        grip + 0.043 * Y,
        grip + 0.034 * Y + 0.023 * X + 0.016 * Z,
        grip + 0.037 * X + 0.045 * Z,
        grip + 0.017 * X + 0.029 * F + 0.031 * Z,
    ],
    w,
    0.015,
)
ring(grip - 0.013 * X + 0.031 * F - 0.012 * Z, 0.014 * Z, 0.014 * F, 0.002, w, goldleaf)
w = group("Hand.1")
p = arms[1][2] + 0.063 * F
oval(p, 0.063 * X, 0.074 * F, 0.028 * Z, skin, w)
for i in range(4):
    b = p + (-0.033 + 0.026 * i) * X
    finger(
        [
            b + 0.032 * F,
            b + 0.077 * F,
            b + 0.112 * F + 0.021 * Z,
            b + 0.114 * F + 0.047 * Z,
        ],
        w,
        0.012,
    )
finger(
    [
        p - 0.041 * X,
        p - 0.071 * X + 0.021 * Z,
        p - 0.089 * X + 0.041 * Z + 0.028 * F,
        p - 0.094 * X + 0.063 * Z + 0.049 * F,
    ],
    w,
    0.016,
)
# A bite has removed the upper corner of the rye. Separate crumb, crust,
# flour cuts and toasted grain along the scored surface.
w = group("Oath")
bread = p + 0.031 * F + 0.093 * Z
crust = finish("Chestnut rye", (0.261, 0.082, 0.028), rough=0.862)
cut = finish("Leaven", (0.563, 0.301, 0.141), rough=0.93)
grain = finish("Burnt edges", (0.136, 0.029, 0.008), rough=0.9)


def loaf(t, u, r=0):
    a = u * tau
    x = -0.155 + t * 0.304
    d = max(0, sin(t * pi)) ** 0.397
    z = 0.094 * d * cos(a)
    f = 0.099 * d * sin(a)
    notch = exp(-(((x - 0.106) / 0.061) ** 4)) * max(0, cos(a)) ** 0.39
    z -= notch * (0.061 + 0.006 * sin(194 * x) + 0.004 * cos(171 * f)) + 0.012 * t
    return (
        bread
        + V((x, f, z + 0.003 * sin(x * 86 + a * 7)))
        + r * (Z * cos(a) + Y * sin(a))
    )


grid(61, 45, lambda t, v: (loaf(t, v), w, (t, v)), crust)
for j in sides:
    grid(
        21,
        15,
        lambda t, v: (loaf(0.714 + 0.255 * t, j * 0.201 * v, 0.002), w, (t, v)),
        cut,
    )
    for i in range(33):
        bead(
            loaf(rand(0.758, 0.953), j * rand(0.023, 0.174), 0.0027),
            rand(0.001, 0.004),
            w,
            floss,
        )
for i in range(3):
    tube(
        lambda u: loaf(0.169 + 0.172 * i + 0.135 * u, -0.199 + 0.342 * u, 0.002),
        lambda u: 0.011 * sin(pi * u),
        w,
        cut,
        27,
        6,
    )
    tube(
        lambda u: loaf(0.181 + 0.172 * i + 0.135 * u, -0.199 + 0.342 * u, 0.008),
        lambda u: 0.007 * sin(pi * u),
        w,
        grain,
        27,
        6,
    )
for i in range(128):
    a = loaf(rand(0.063, 0.716), rand(-0.31, 0.31), 0.0017)
    oval(a, 0.0023 * X, 0.003 * Y, 0.002 * Z, rng.choice([grain, cut]), w, 6, 4)

w = group("Handle")
beam(pivot, grip + 0.093 * Z, 0.014, 0.014, w, iron)
for i in [-0.057, 0.054]:
    ring(grip + Z * i, 0.022 * X, 0.022 * Y, 0.004, w, goldleaf)
ring(grip + 0.102 * Z, 0.042 * X, 0.052 * Z, 0.008, w, brass)
pin(pivot + 0.029 * F, w, 0.041)
w = group("Beam")
for s in sides:
    end = pivot + 0.273 * s * X
    beam(pivot, end, 0.012, 0.011, w, goldleaf)
    arc(
        [
            pivot - 0.063 * Z,
            pivot + 0.118 * s * X - 0.039 * Z,
            end - 0.041 * s * X + 0.037 * Z,
            end,
        ],
        0.007,
        w,
        brass,
        29,
    )
    ring(end, 0.021 * X, 0.021 * Z, 0.006, w, goldleaf)
    for j in range(9):
        bead(pivot + 0.027 * (j + 1) * X * s + 0.013 * F, 0.004, w, silver)
    pw = group(f"Pan.{s}")
    center = end - 0.276 * Z
    for j in range(3):
        a = tau * j / 3 + pi / 2
        pt = center + 0.111 * (X * sin(a) + Y * cos(a))
        arc([end, pt], 0.0027, pw, goldleaf, 6, 5)
        for i in range(10):
            ring(
                end.lerp(pt, (i + 0.5) / 10),
                0.004 * X,
                0.009 * Z,
                0.0018,
                pw,
                brass,
                8,
                4,
            )
    for j in [0, 0.004]:
        grid(
            12,
            41,
            lambda t, v: (
                center
                + (t * 0.111) * (X * sin(v * tau) + Y * cos(v * tau))
                - (0.028 * (1 - t**2) + j) * Z,
                pw,
                (t, v),
            ),
            brass,
        )
    ring(center, 0.112 * X, 0.112 * Y, 0.006, pw, goldleaf, 37)
    ring(center - 0.014 * Z, 0.085 * X, 0.085 * Y, 0.004, pw, goldleaf, 33)
    bead(center - 0.034 * Z, 0.014, pw, goldleaf)
    oval(center - 0.054 * Z, 0.007 * X, 0.007 * Y, 0.016 * Z, silver, pw)
w = group("Pan.1")
wax = finish("Yellow wax", (0.638, 0.322, 0.027), 0.044, 0.366)
p = stamp + 0.046 * Z
oval(p, 0.074 * X, 0.031 * Y, 0.072 * Z, wax, w, 32, 15)
ring(p + 0.018 * F, 0.062 * X, 0.062 * Z, 0.009, w, wax, 32)


def paw(p, w, scale, mat):
    oval(
        p - 0.013 * scale * Z,
        0.027 * scale * X,
        0.009 * scale * Y,
        0.019 * scale * Z,
        mat,
        w,
    )
    for i in [-1.5, -0.5, 0.5, 1.5]:
        oval(
            p + 0.019 * i * scale * X + (0.032 - 0.011 * abs(i)) * scale * Z,
            0.008 * scale * X,
            0.007 * scale * Y,
            0.014 * scale * Z,
            mat,
            w,
            9,
            6,
        )


paw(p + 0.031 * F, w, 1, grain)
w = group("Witness")
# A grey field mouse, ears tipped towards the evidence.
m = mouse
oval(m - 0.018 * X, 0.057 * X, 0.039 * Y, 0.042 * Z, ash, w)
p = m + 0.031 * X + 0.024 * Z
oval(p, 0.044 * X, 0.031 * Y, 0.029 * Z, hair, w)
for s in sides:
    ear = p + 0.024 * s * Y - 0.011 * X + 0.028 * Z
    oval(ear, 0.011 * X, 0.018 * Y, 0.021 * Z, raven, w)
    oval(ear + 0.004 * X, 0.01 * X, 0.016 * Y, 0.018 * Z, blush, w)
    bead(p + 0.018 * X + 0.026 * Y * s + 0.005 * Z, 0.006, w, tear)
    bead(p + 0.021 * X + 0.03 * Y * s + 0.008 * Z, 0.0019, w, pearl)
    arc(
        [
            m + 0.022 * X + 0.021 * s * Y,
            m + 0.036 * X + 0.02 * s * Y - 0.033 * Z,
            m + 0.059 * X + 0.026 * s * Y - 0.031 * Z,
        ],
        0.006,
        w,
        skin,
    )
    for j in range(3):
        arc(
            [p + 0.031 * X, p + 0.034 * X + 0.055 * s * Y + 0.007 * (j - 1) * Z],
            0.0006,
            w,
            parchment,
            3,
            4,
        )
bead(p + 0.043 * X, 0.007, w, blush)
arc(
    [
        m - 0.053 * X,
        m - 0.082 * X + 0.032 * F,
        m - 0.128 * X + 0.049 * F - 0.009 * Z,
        m - 0.118 * X + 0.072 * F - 0.082 * Z,
        m - 0.087 * X + 0.061 * F - 0.094 * Z,
    ],
    lambda t: 0.005 * (1.1 - t),
    w,
    blush,
    29,
)
# The seal advances to its full reach at the verdict.
w = group("Writ")
flash = finish("Dawn decree", (0.93, 0.462, 0.062), glow=1.41)
c = stamp + 1.967 * F
for i in [0, 1]:
    ring(c, (0.488 + i * 0.043) * X, (0.488 + i * 0.043) * Z, 0.008, w, flash, 56)
paw(c, w, 10, flash)
for i in range(24):
    d = Z * sin(i * tau / 24) + X * cos(i * tau / 24)
    arc([c + 0.412 * d, c + 0.508 * d], 0.008, w, flash, 4, 5)
mesh.finish("The weight of a promise")
counts = dict(Idle=114, Move=48, Attack=98, Hit=26, Victory=109, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    step = float(name == "Move")
    inhale = cue(1, 19, 32, 48)
    open_roof = cue(9, 26, 39, 56)
    vent = cue(31, 49, 49.01, 72)
    recover = cue(52, 64, 71, 98)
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
            -0.008 * breath + 0.089 * inhale - 0.135 * vent + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.052 * vent
            - 0.054 * back
            - 0.049 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.188 * step * cos(phase) * F + 0.101 * swing**2 * Z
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
        + -0.162 * inhale
        + 0.196 * vent
        - 0.217 * hit
        + 0.295 * trace,
    ) @ Q(
        X,
        0.019 * sin(p)
        + 0.087 * step
        - 0.124 * inhale
        + 0.237 * vent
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
            + 0.426 * bow,
        ),
    )
    key(
        "Bib",
        Q(X, -0.004 + 0.037 * breath - 0.213 * vent - 0.194 * bow - 0.081 * step)
        @ Q(Y, 0.041 * step * sin(p) + 0.079 * recover),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Temple.{s}",
            Q(
                X,
                0.042 * breath
                + 0.126 * step
                - 0.091 * inhale
                - 0.207 * vent
                + 0.133 * hit
                - 0.167 * trace,
            )
            @ Q(Y, 0.034 * breath - 0.144 * bow),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.025
                    + 0.014 * sin(2 * p + s)
                    + 0.082 * step
                    + 0.106 * kneel
                    + 0.047 * hit
                    + 0.084 * vent
                    + 0.039 * inhale
                ),
            )
            @ Q(X, 0.023 + 0.029 * cos(2 * p + s) - 0.058 * step - 0.023 * vent),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            disp = V(
                (
                    -0.011 * breath
                    - 0.049 * step
                    - 0.051 * inhale
                    + 0.283 * vent
                    - 0.036 * hit
                    - 0.111 * bow,
                    -0.023 * breath
                    - 0.042 * step * cos(p)
                    - 0.012 * open_roof
                    - 0.382 * vent
                    - 0.164 * hit
                    - 0.121 * trace
                    - 0.063 * kneel,
                    0.016 * breath
                    + 0.047 * step
                    + 0.423 * inhale
                    + 0.056 * open_roof
                    - 0.017 * vent
                    + 0.184 * hit
                    + 0.431 * trace
                    - 0.316 * kneel,
                )
            )
            hand = Q(Z, 0.091 * inhale + 0.077 * vent) @ Q(
                X,
                0.037 * breath
                - 0.107 * step * cos(p)
                - 0.128 * inhale
                - 0.137 * vent
                - 0.071 * hit
                - 0.144 * back
                - 0.102 * trace
                - 0.232 * kneel,
            )
        else:
            disp = V(
                (
                    0.013
                    + 0.015 * breath
                    + 0.068 * step
                    - 0.21 * inhale
                    + 0.179 * vent
                    + 0.149 * hit
                    + 0.044 * kneel,
                    -0.013 * breath
                    + 0.078 * step * cos(p)
                    - 0.075 * inhale
                    + 0.212 * vent
                    - 0.033 * back
                    - 0.089 * listen
                    - 0.034 * kneel,
                    0.017 * breath
                    + 0.044 * step
                    + 0.357 * inhale
                    - 0.054 * vent
                    + 0.17 * hit
                    + 0.121 * back
                    + 0.553 * listen
                    - 0.209 * kneel,
                )
            )
            hand = Q(Y, -0.058 - 0.241 * inhale + 0.232 * vent - 0.219 * listen) @ Q(
                X,
                -0.023 * breath
                + 0.063 * step * cos(p)
                - 0.146 * inhale
                - 0.127 * vent
                - 0.154 * hit
                - 0.101 * back
                - 0.314 * listen
                - 0.121 * kneel,
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.887 * X + 0.58 * Y - 0.639 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Mantle.{s}", turn.inverted() @ top.slerp(turn, 0.36))
        key(f"Hand.{s}", hand, target - h)
        if s < 0:
            key("Handle", Q())
            tilt = Q(
                Y,
                0.121 * sin(2 * p)
                - 0.286 * inhale
                + 0.396 * vent
                - 0.262 * recover
                + 0.236 * hit
                + 0.104 * step
                - 0.283 * listen
                + 0.21 * bow,
            )
            key("Beam", tilt)
            swing = Q(
                X,
                0.041 * breath
                - 0.133 * step * cos(p)
                - 0.128 * vent
                + 0.077 * recover
                - 0.126 * back,
            )
            for j in sides:
                key(f"Pan.{j}", tilt.inverted() @ hand.inverted() @ swing)
            key(
                "Witness",
                Q(
                    Z,
                    -0.111
                    + 0.219 * sin(3 * p)
                    - 0.393 * step
                    + 0.194 * vent
                    - 0.291 * hit,
                ),
            )
            key("Writ", swing.inverted())
            b = rig.pose.bones["Writ"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(37, 49, 49.01, 61))
            b.keyframe_insert("scale", frame=round(t * counts[name]))
        else:
            key("Oath", Q())


bake(rig, tuple(counts.values()), pose)
