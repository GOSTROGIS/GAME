"""Istel Hake • Captain of the public chain. Blender 4.3 -- model.glb."""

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
    "Istel Hake", bpy.data.armatures.new("The Chain Divers")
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
rng = random.Random(7791)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.054, 1.906))
bones["Root"].head = root
bones["Root"].tail = chest

joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.141, 0, 1.05))
    knee = V((s * 0.171, -0.061, 0.578))
    ankle = V((s * 0.198, 0.019 + s * 0.101, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.268, 0, 1.617))
    elbow = V((s * 0.389, -0.075, 1.279))
    wrist = V((-0.467, -0.409, 1.17)) if s < 0 else V((0.449, -0.429, 1.452))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    joint(f"Pad.{s}", shoulder, shoulder + s * 0.16 * X - 0.289 * Z, "Chest")
    joint(f"Air.{s}", head + 0.17 * s * X, shoulder + 0.142 * s * X, "Chest")
joint("Rag", chest + 0.237 * F + 0.39 * Z, chest + 0.29 * F + 0.06 * Z, "Chest")
joint("Hood", head, head + 0.194 * Z, "Head")
grip = arms[-1][2] + V((0.012, -0.083, -0.067))
joint("Bail", grip + 0.066 * Z, grip, "Hand.-1")
n = 7
for j in range(n):
    p = grip - 0.063 * j * Z
    joint(f"Cable.{j}", p, p - 0.063 * Z, f"Cable.{j-1}" if j else "Bail")
clapper = grip - 0.063 * n * Z
joint("Tongue", clapper, clapper - 0.274 * Z, f"Cable.{n-1}")
joint("Toll", clapper - 0.324 * Z, clapper - 0.48 * Z, "Tongue")
pane = arms[1][2] + V((0.009, -0.081, 0.141))
joint("Salt", pane, pane + 0.119 * Z, "Hand.1")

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
eye = finish("Hazel", (0.099, 0.172, 0.166), 0.13, 0.33)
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


skin = finish("Vellum skin", (0.305, 0.177, 0.097))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.104, 0.043, 0.023))
hair = finish("Ash locks", (0.093, 0.035, 0.021))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("Ivory", (0.182, 0.153, 0.121))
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
    (-270, 74, -132, 74),
    (-242, 128, -98, 112),
    (-207, 169, -67, 149),
    (-173, 177, -39, 175),
    (-121, 174, -18, 195),
    (-79, 184, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the diver’s angular chin and square jaw.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 4 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        17 * g(x, z - 16, 22, 69)
        + 34 * g(x, z + 38, 24, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 33, z + 96, 17, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 4 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.16 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Istel. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.68, 0.512, 0.381]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Istel • weathered cheeks", width=W, height=D)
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


grid(121, 139, lambda u, v: (skull(u, v), H, (v, u)), complexion)

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -6 + 9 * u + sin(pi * u) * (-11 + 27 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.455 + s * 0.001, 0.499)
    for r, d, m in [(0.0088, 0.0019, eye), (0.0056, 0.0032, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0019 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.00145 if k else 0.0006, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 28 + 27 * sin(i * pi / 26) + s * 5 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0021 * (1.1 - t),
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
            lambda t: 0.00031 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 32, -104, 2.9), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 149 * (u - 0.5)
    z = (
        -168
        - -7 * abs(2 * u - 1) ** 2
        + ((4 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((18 if k else -25) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.618, 0.458, 0.349]) + grad * np.array(
    [-0.142, -0.232, -0.193]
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
ash = finish("Thread of grey", (0.364, 0.241, 0.159))
raven = finish("Parting", (0.034, 0.012, 0.008))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.158, 0.119, 0.083))
smoke = finish("Silt", (0.018, 0.019, 0.023), 0.11, 0.66)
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


# Salt pitting and rubbed verdigris around the hollow plates. Both the
# oxide and the oilcloth are small, tiled packed textures.
def aged(name, base, metal):
    mat = finish(name, base)
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.413 if metal else 0.727
    bs.inputs["Metallic"].default_value = 0.746 if metal else 0.019
    y, x = np.mgrid[0:tau:352j, 0:tau:352j]
    r = np.random.default_rng(812 if metal else 325)
    cloud = np.zeros_like(x)
    for j in range(54):
        f = 2 ** (j / 11)
        cloud += (
            np.sin(
                x * round(f * rand(-1, 1)) + y * round(f * rand(-1, 1)) + rand(-pi, pi)
            )
            * 0.056
            / f**0.252
        )
    k = (
        r.normal(0.895, 0.097, x.shape)
        + cloud
        + 0.057 * np.cos(x * 144) * np.cos(y * 139)
    )
    rgb = np.ones((352, 352, 4), np.float32)
    if metal:
        a = np.clip((cloud + 0.124) * 9, 0, 1)[:, :, None]
        rgb[:, :, :3] = k[:, :, None] * (
            np.array(base) * a + np.array([0.237, 0.563, 0.532]) * (1 - a)
        )
    else:
        rgb[:, :, :3] = k[:, :, None] * base
    im = bpy.data.images.new(name, width=352, height=352)
    im.pixels.foreach_set(rgb.ravel())
    im.pack()
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = im
    tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return mat


panel = mesh.front = aged("Waxed bottle canvas", (0.189, 0.342, 0.303), False)
plate = aged("Salvaged copper", (0.834, 0.442, 0.216), True)
rim = finish("Brushed copper", (0.476, 0.183, 0.058), 0.71, 0.243)
iron = finish("Submerged iron", (0.061, 0.073, 0.077), 0.646, 0.361)
patina = finish("Green seam", (0.023, 0.113, 0.101), 0.319, 0.532)
sea = finish("Harbour fire", (0.086, 0.563, 0.489), glow=0.96)
chalk = finish("Old sail", (0.524, 0.482, 0.341), rough=0.931)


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


# Wind burn, freckles, a pale rope scar through the left brow, salt-white lashes.
for i in range(79):
    x = rng.choice(sides) * rand(29, 141)
    z = rand(-88, -38)
    p = facepos(x, z, 1)
    oval(p, 0.0012 * X, 0.00033 * Y, 0.00093 * Z, blush, H, 6, 4)
for l, h in [(66, 101), (-58, -19)]:
    tube(
        lambda t: facepos(-88 - 0.216 * (l + h * t), l + (h - l) * t, 2),
        0.0011,
        H,
        linen,
        11,
        4,
    )
for s in sides:
    for i in range(26):

        def lock(t):
            v = 0.043 + i * 0.054
            return scalp(
                0.036 * sin(t * pi) + 0.102 * i / 26 + t * 0.213,
                s * (v + (2.642 - v) * t),
                0.003 * sin(18 * t + i * 0.369) + 0.007,
            )

        tube(
            lock,
            lambda t: 0.006 * (1 - 0.627 * t),
            H,
            rng.choice([raven, hair, hair, ash]),
            24,
            5,
        )
    w = group(f"Temple.{s}")
    for j in range(7):
        arc(
            [
                pt(s * (156 + 4 * j), -143, 71),
                pt(s * (168 + 4 * j), -142, -26),
                pt(s * (182 + 5 * j), -153, -107),
                pt(s * (169 + 5 * j), -139, -214),
            ],
            lambda t: 0.006 * (1.06 - t),
            w,
            rng.choice([hair, raven, ash]),
            18,
        )
    for j in range(2):
        ring(pt(s * 193, -149, -139 - j * 24), 0.019 * X, 0.011 * Y, 0.0034, w, rim)
for i in range(11):
    arc(
        [
            pt(-99 + 9 * i, -143, 151),
            pt(-61 + 11 * i, -226, 122),
            pt(61 + 5 * i, -219, 88 + i * 3),
            pt(131 + 3 * i, -151, 41),
        ],
        lambda t: 0.0067 * (1.014 - t),
        H,
        rng.choice([hair, hair, raven, ash]),
        21,
        6,
    )
w = group("Hood")


# Open copper shell. Each half terminates in its own brass flange,
# leaving the central break visible over the crown and down the nape.
def shell(t, v, s, r=0):
    a = tau * (v - 0.5) * 0.5
    b = 0.765 + 2.372 * t
    gap = 0.012 + 0.004 * t
    return head + V(
        (
            s * ((0.208 + r) * cos(a) * sin(b) + gap),
            0.012 - (0.244 + r) * cos(b),
            (0.221 + r) * sin(a) * sin(b),
        )
    )


for s in sides:
    for i in [0, 1]:
        grid(
            43,
            40,
            lambda t, v: (shell(t, v, s, -0.014 * i), w, (1.75 * v, 1.417 * t)),
            plate if i == 0 else iron,
        )
    for j in [0, 1]:
        tube(lambda t: shell(t, j, s), 0.009, w, rim, 51)
        for i in range(13):
            bead(shell((i + 0.39) / 13, j * 0.944 + 0.028, s, 0.004), 0.0058, w, brass)
    for d, m, r in [
        (0, iron, 0.014),
        (0.012, rim, 0.006),
        (0.043, brass, 0.005),
        (0.311, copper, 0.008),
        (0.34, rim, 0.004),
        (0.724, patina, 0.005),
        (0.742, rim, 0.006),
    ]:
        tube(lambda v: shell(d, v, s, 0.002), r, w, m, 39, 7)
    for v in [0.224, 0.711, 0.925]:
        tube(lambda t: shell(t, v, s, 0.004), 0.005, w, brass, 36, 5)
    for j in range(17):
        p = shell(0.026, (j + 0.5) / 17, s, 0.004)
        bead(p, 0.007, w, iron)
        bead(p + 0.004 * F, 0.004, w, brass)
    p = head + 0.203 * s * X + 0.008 * Y
    oval(p, 0.038 * X, 0.102 * Y, 0.095 * Z, plate, w, 28, 16)
    for j in range(4):
        ring(
            p + s * X * (0.019 + 0.009 * j),
            (0.077 - 0.011 * j) * Y,
            (0.077 - 0.011 * j) * Z,
            0.007,
            w,
            [iron, rim, brass, patina][j],
        )
    oval(p + 0.046 * s * X, 0.012 * X, 0.049 * Y, 0.049 * Z, iron, w)
    for j in range(-2, 3):
        arc(
            [p + s * 0.058 * X + j * 0.014 * Y + k * 0.041 * Z for k in sides],
            0.003,
            w,
            brass,
        )
    for j in range(9):
        bead(
            p + 0.032 * s * X + 0.077 * (Z * sin(tau * j / 9) + Y * cos(tau * j / 9)),
            0.007,
            w,
            rim,
        )
# A heavy rear valve and its four spokes.
p = head + 0.251 * Y
oval(p, 0.117 * X, 0.039 * Y, 0.104 * Z, plate, w, 24, 11)
for j in range(4):
    ring(
        p + (0.022 + 0.011 * j) * Y,
        (0.104 - 0.014 * j) * X,
        (0.104 - 0.014 * j) * Z,
        0.008,
        w,
        iron if j % 2 else rim,
        29,
    )
for i in range(6):
    a = tau * i / 6
    v = Z * sin(a) + X * cos(a)
    arc([p + 0.059 * Y, p + 0.059 * Y + 0.062 * v], 0.007, w, brass, 4, 6)
    bead(p + 0.029 * Y + 0.092 * v, 0.009, w, brass)
bead(p + 0.072 * Y, 0.024, w, rim)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.297, 0.207, 0.91),
            (0.264, 0.185, 1.087),
            (0.219, 0.172, 1.279),
            (0.264, 0.194, 1.411),
            (0.287, 0.216, 1.471),
            (0.303, 0.181, 1.584),
            (0.258, 0.141, 1.668),
            (0.094, 0.128, 1.763),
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
        (v * 3, u * 2),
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


def disk(p, w, r, m=plate):
    oval(p, r * X, 0.018 * Y, r * Z, m, w, 28, 13)
    ring(p + 0.013 * F, r * X, r * Z, 0.008, w, rim, 33, 6)
    for i in range(8):
        a = tau * i / 8
        bead(p + 0.019 * F + r * (X * sin(a) + Z * cos(a)), 0.006, w, brass)


def anchor(p, w, r):
    arc([p + r * 0.368 * Z, p - r * 0.67 * Z], r * 0.083, w, brass)
    arc(
        [p + r * 0.38 * X + 0.217 * r * Z, p - r * 0.38 * X + 0.217 * r * Z],
        r * 0.084,
        w,
        brass,
    )
    ring(p + 0.521 * r * Z, 0.199 * r * X, 0.221 * r * Z, 0.064 * r, w, brass)
    tube(
        lambda t: p
        + r
        * (
            0.753 * X * sin((t - 0.5) * pi)
            - 0.608 * Z * cos((t - 0.5) * pi)
            - 0.047 * Z
        ),
        r * 0.089,
        w,
        brass,
        23,
    )
    for s in sides:
        for k in sides:
            arc(
                [
                    p + 0.738 * r * s * X,
                    p + r * ((0.74 + 0.18 * k) * s * X - 0.214 * Z),
                ],
                0.076 * r,
                w,
                brass,
            )


# A thick rubber neck gasket, receiving ring, canvas mouth strip pulled
# under her chin and pressure gauge on the left breast.
def collar(t, v):
    a = tau * v
    x, d, z = profile(
        [
            (0.334, 0.247, 1.534),
            (0.372, 0.243, 1.607),
            (0.332, 0.225, 1.671),
            (0.226, 0.222, 1.731),
            (0.197, 0.219, 1.761),
        ],
        t,
    )
    return V(
        (x * sin(a), -0.036 - d * cos(a), z - 0.062 * max(0, cos(a)) * (1 - t) ** 2)
    )


grid(23, 76, lambda t, v: (collar(t, v), torso, (2 * v, t)), plate)
for t in [0, 0.09, 0.827, 0.914, 0.992]:
    tube(
        lambda v: collar(t, v), 0.013, torso, iron if t == 0 or t > 0.98 else rim, 67, 7
    )
for j in range(18):
    bead(collar(0.18, j / 18), 0.012, torso, brass)
for j in range(5):
    ring(head - (0.153 + j * 0.014) * Z, 0.157 * X, 0.165 * Y, 0.018, torso, iron)


def scarf(u, v):
    a = v * tau
    f = 0.009 * sin(15 * u + 7 * a) + 0.007 * cos(26 * u - 4 * a)
    return head + V(
        (
            (0.146 + 0.05 * u + f) * sin(a),
            -(0.143 + 0.068 * u + f) * cos(a),
            -0.132 - 0.071 * u - 0.019 * cos(a) - 0.019 * sin(a * 2 + 1),
        )
    )


grid(25, 71, lambda t, v: (scarf(t, v), torso, (v, t)), chalk)
for u in [0.13, 0.211, 0.936]:
    tube(lambda t: scarf(u, t), 0.0027, torso, straw, 61, 5)
w = group("Rag")
for i in range(2):

    def rag(t, v):
        return V(
            (
                -0.127 - 0.054 * t + 0.066 * v - i * 0.041 * t,
                -0.211
                - 0.091 * sin(0.75 * pi * t)
                - 0.024 * t
                + 0.008 * sin(14 * v + 7 * t)
                - 0.017 * i,
                1.756 - (0.367 - 0.094 * i) * t + 0.013 * cos(39 * v) * t**5,
            )
        )

    grid(19, 25, lambda t, v: (rag(t, v), w, (v, t)), chalk if i == 0 else parchment)
    for v in [0.098, 0.912]:
        tube(lambda t: rag(t, v), 0.002, w, straw, 17, 5)
    for j in range(12):
        p = rag(1, j / 12)
        arc([p, p - 0.029 * Z + 0.006 * X], 0.0011, w, linen)
p = V((0.094, -0.289, 1.57))
disk(p, torso, 0.089, iron)
oval(p + 0.017 * F, 0.071 * X, 0.006 * Y, 0.071 * Z, parchment, torso, 29, 7)
for i in range(23):
    a = (i - 11) * 0.195
    d = X * sin(a) + Z * cos(a)
    arc(
        [
            p + 0.024 * F + 0.063 * d,
            p + 0.024 * F + (0.043 if i % 4 == 0 else 0.052) * d,
        ],
        0.002,
        torso,
        iron,
        3,
    )
arc([p + 0.025 * F, p + 0.026 * F - 0.034 * X + 0.045 * Z], 0.0038, torso, copper)
bead(p + 0.031 * F, 0.009, torso, iron)
for s in sides:
    w = group(f"Air.{s}")
    start = head + 0.236 * s * X + 0.031 * Y - 0.058 * Z
    seq = [
        start,
        start + 0.113 * Y + 0.081 * X * s - 0.081 * Z,
        V((s * 0.357, 0.238, 1.565)),
        V((s * 0.193, 0.272, 1.499)),
    ]

    def hose(t):
        return mix("Hood", f"Air.{s}", ease(t * 1.431))

    arc(seq, 0.031, hose, iron, 24, 8)
    for i in range(16):
        u = (i + 0.5) / 16
        arc(
            [path(seq, u - 0.021), path(seq, u + 0.021)],
            0.037,
            hose(u),
            rim if i % 5 == 0 else tar,
            3,
            8,
        )
    p = V((0.116 * s, 0.254, 1.409))
    oval(p, 0.092 * X, 0.091 * Y, 0.311 * Z, plate, torso, 21, 15)
    for j in [-1, 0, 1]:
        ring(p + j * 0.169 * Z, 0.089 * X, 0.086 * Y, 0.015, torso, brass)

    def web(t, v):
        a = (0.782 + 0.164 * v) * s
        return jerkin(0.154 + 0.484 * t, a, 0.027)

    grid(22, 6, lambda t, v: (web(t, v), jw(0.154 + 0.484 * t), (v, t)), leather)
    for v in [0, 1]:
        stitch(lambda t: web(t, v), lambda t: jw(0.154 + 0.484 * t), straw, 23, 0.0019)
    buckle(web(0.438, 0.5) + 0.014 * F, 0.159 * s, torso, 0.03)
disk(V((0, 0.348, 1.413)), torso, 0.094, iron)
anchor(V((0, 0.379, 1.413)), torso, 0.086)


# The crew's gift. Alternate cast links pass through the previous link,
# while the spare length hangs in a loop at her hip.
def belt(a):
    return V((0.279 * sin(a), -0.029 - 0.219 * cos(a), 1.139 + 0.025 * sin(2 * a)))


for j in range(4):
    tube(lambda t: belt(t * tau) + 0.026 * (j - 1.5) * Z, 0.028, waist, leather, 63, 6)
for j in range(28):
    a = j * tau / 28
    d = X * cos(a) - F * sin(a)
    out = X * sin(a) + F * cos(a)
    ring(
        belt(a) + 0.035 * out,
        0.048 * d,
        0.029 * (Z if j % 2 == 0 else out),
        0.009,
        waist,
        brass if j % 2 else iron,
        21,
        6,
    )
disk(belt(0) + 0.06 * F, waist, 0.069, iron)
anchor(belt(0) + 0.081 * F, waist, 0.061)
for s in sides:
    w = group(f"Tail.{s}")
    p = belt(s * 1.16) + 0.041 * X * s
    beam(p + 0.067 * Z, p - 0.134 * Z, 0.069, 0.061, w, leather)
    beam(p + 0.061 * Z + 0.067 * F, p - 0.041 * Z + 0.067 * F, 0.075, 0.012, w, wood)
    buckle(p + 0.084 * F, 0.07 * s, w, 0.024)
    for j in range(10):
        a = j * pi / 9
        ring(
            p - 0.112 * Y * cos(a) - 0.212 * Z * sin(a) + 0.061 * X * s,
            0.053 * (Z * cos(a) + Y * sin(a)),
            0.028 * (X if j % 2 else Y * cos(a) - Z * sin(a)),
            0.009,
            w,
            brass if j % 3 == 0 else iron,
            22,
            5,
        )
# Vertical seams and a pressed cloth border where the tunic overlaps the belt.
for i in [0.008, 0.043, 0.073]:
    tube(
        lambda v: jerkin(i, v * tau, 0.003),
        0.004,
        waist,
        leather if i != 0.043 else brass,
        93,
        5,
    )
for s in sides:
    tube(
        lambda t: jerkin(0.211 + 0.392 * t, 0.067 * s, 0.007),
        0.004,
        lambda t: jw(0.211 + 0.392 * t),
        leather,
        21,
    )
for i in range(5):
    t = 0.217 + 0.069 * i
    bead(jerkin(t, 0, 0.008), 0.009, jw(t), rim)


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
        [0.136, 0.138, 0.126, 0.12, 0.093, 0.096, 0.092, 0.089, 0.077],
        lambda u, v: uv(1540 * v, 3380 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.009, lw(i), leather, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.101 * sin(a) * q,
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
    oval(h - 0.056 * Y - 0.101 * Z, 0.101 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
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
        [0.127, 0.129, 0.123, 0.098, 0.092, 0.098, 0.081, 0.074, 0.061],
        lambda u, v: uv(
            1490 * v,
            2070 * u,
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
    oval(h, 0.053 * X, 0.053 * Y, 0.053 * Z, leather, group(lower), 18, 11)

    w = group(f"Pad.{s}")
    p = a + 0.043 * X * s - 0.043 * Z
    oval(p, 0.126 * X, 0.156 * Y, 0.149 * Z, plate, w, 21, 17)
    for i in [-1, 1]:
        ring(p + 0.041 * i * X, 0.149 * Y, 0.143 * Z, 0.009, w, rim)
    disk(p + 0.141 * F, w, 0.062, iron)
    anchor(p + 0.168 * F, w, 0.051)
    for i in [0.31, 0.361, 0.519, 0.645, 0.711]:
        tube(
            lambda t: sleeve(i + 0.007 * sin(t * tau), t),
            0.009,
            sw(i),
            leather if i < 0.61 else brass,
            29,
        )

    def cuff(t, v):
        u = 0.739 + t * 0.193
        return sleeve(u, v) + 0.016 * (sleeve(u, v) - path([a, k, h], u)).normalized()

    grid(13, 31, lambda t, v: (cuff(t, v), sw(0.864), (v, t)), plate)
    for j in [0, 0.143, 0.813, 1]:
        tube(
            lambda t: cuff(j, t), 0.009, sw(0.862), iron if j in [0, 1] else rim, 32, 6
        )
    for i in range(11):
        bead(cuff(0.404, i / 11), 0.0064, sw(0.84), brass)
    # Riveted knee cups and lead-soled boots, matched to the ankle tracks.
    foot = legs[s][2]
    p = legs[s][1] + 0.096 * F
    oval(p, 0.099 * X, 0.062 * Y, 0.093 * Z, plate, lw(0.51), 19, 13)
    disk(p + 0.063 * F, lw(0.51), 0.049, iron)
    for i in [0.234, 0.296, 0.419, 0.576, 0.659, 0.746, 0.938]:
        tube(lambda t: leg(i, t), 0.011, lw(i), iron if i < 0.63 else leather, 31)
    for j in range(3):
        tube(
            lambda t: boot(0.071 + 0.077 * j, t) + foot - h,
            0.005,
            shoe,
            iron if j != 1 else rim,
            36,
        )
    for j in range(6):
        p = leg(0.667 + 0.046 * j, 0.5) - 0.01 * F
        arc([p - 0.044 * X, p + 0.013 * F, p + 0.044 * X], 0.009, lw(0.834), leather)
        for i in sides:
            bead(p + 0.044 * X * i, 0.011, lw(0.834), brass)
    oval(
        foot + 0.159 * F - 0.059 * Z,
        0.086 * X,
        0.067 * Y,
        0.044 * Z,
        plate,
        shoe,
        22,
        11,
    )

nail = finish("Nail", (0.084, 0.052, 0.037))
stain = finish("Indigo stain", (0.036, 0.029, 0.033))


def finger(pts, w, r=0.012):
    arc(pts, lambda t: r * (1.12 - 0.301 * t), w, leather, 16, 9)
    p = pts[-1]
    oval(p, X * r * 0.842, Y * r * 0.911, Z * r * 0.839, leather, w, 12, 7)
    axis = (p - pts[-2]).normalized()
    cross = axis.cross(F).normalized()
    oval(p + 0.012 * F, 0.006 * axis, 0.005 * cross, 0.0015 * F, nail, w, 10, 6)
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
            thread,
            4,
            4,
        )


# Reinforced diving mitts. Each hand curls round an iron stock that ends
# in a different piece of salvage.
for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2] + 0.078 * F - 0.002 * Z
    oval(p + 0.028 * X * s + 0.017 * Y, 0.039 * X, 0.054 * Y, 0.061 * Z, leather, w)
    for i in range(4):
        a = p + (0.039 - 0.025 * i) * Z
        finger(
            [
                a + 0.026 * s * X + 0.021 * Y,
                a + 0.043 * s * X + 0.019 * F,
                a + 0.021 * X * s + 0.039 * F,
                a - 0.013 * X * s + 0.041 * F,
                a - 0.034 * X * s + 0.017 * F,
            ],
            w,
            0.014,
        )
        bead(a + 0.037 * F + 0.031 * X * s, 0.007, w, brass)
    finger(
        [
            p + 0.051 * Y,
            p + 0.027 * Y - 0.031 * X * s + 0.024 * Z,
            p - 0.041 * X * s + 0.043 * Z,
            p - 0.023 * X * s + 0.039 * F + 0.038 * Z,
        ],
        w,
        0.018,
    )
    for j in range(3):
        arc(
            [
                p + 0.059 * X * s + 0.024 * (j - 1) * Z,
                p + 0.039 * X * s + 0.081 * Y + 0.024 * (j - 1) * Z,
            ],
            0.006,
            w,
            wood,
        )
    w = group("Bail" if s < 0 else "Salt")
    beam(p - 0.086 * Z, p + 0.094 * Z, 0.021, 0.021, w, iron)
    for j in [-1, 1]:
        ring(p + 0.066 * j * Z, 0.024 * X, 0.024 * Y, 0.007, w, rim)
        bead(p + 0.087 * j * Z, 0.022, w, brass)
# The reflected bell with a tiny figure trapped in its mouth.
w = group("Salt")
p = pane + 0.031 * Z
glass = finish("Smoked salt", (0.021, 0.095, 0.088), 0.533, 0.197)
disk(p, w, 0.114, iron)
oval(p + 0.018 * F, 0.102 * X, 0.019 * Y, 0.101 * Z, glass, w, 27, 13)
for j in range(2):
    ring(
        p + 0.027 * F,
        (0.095 + 0.008 * j) * X,
        (0.095 + 0.008 * j) * Z,
        0.003,
        w,
        patina if j else sea,
        33,
        6,
    )
for s in sides:
    arc(
        [
            p + 0.041 * F + 0.063 * Z,
            p + 0.041 * F + 0.036 * s * X + 0.039 * Z,
            p + 0.041 * F + 0.048 * s * X - 0.026 * Z,
            p + 0.041 * F + 0.061 * s * X - 0.041 * Z,
        ],
        0.005,
        w,
        brass,
        18,
    )
    arc(
        [
            p + 0.043 * F - 0.006 * Z,
            p + 0.043 * F + 0.028 * X * s + 0.021 * Z,
            p + 0.043 * F + 0.019 * X * s + 0.039 * Z,
        ],
        0.0028,
        w,
        sea,
    )
arc(
    [p + 0.04 * F - 0.041 * Z - 0.061 * X, p + 0.04 * F - 0.041 * Z + 0.061 * X],
    0.004,
    w,
    rim,
)
bead(p + 0.041 * F + 0.014 * Z, 0.009, w, sea)
oval(p + 0.041 * F - 0.013 * Z, 0.014 * X, 0.004 * Y, 0.023 * Z, sea, w, 12, 7)
for j in range(4):
    ring(p - 0.021 * F, (0.079 - 0.02 * j) * X, (0.079 - 0.02 * j) * Z, 0.006, w, rim)

# Seven separately driven links carry the submerged bell tongue. The
# acoustic wave grows from the ferrule after the last link straightens.
ring(grip, 0.034 * X, 0.036 * Z, 0.009, group("Bail"), brass)
for j in range(n):
    w = group(f"Cable.{j}")
    p = grip - 0.063 * (j + 0.5) * Z
    ring(
        p,
        0.029 * (X if j % 2 else Y),
        0.047 * Z,
        0.009,
        w,
        iron if j % 3 else rim,
        23,
        6,
    )
w = group("Tongue")
p = clapper
ring(p, 0.046 * X, 0.045 * Z, 0.014, w, iron)


def casting(t, v):
    a = v * tau
    r, z = profile(
        [
            (0.018, 0.023),
            (0.043, 0.051),
            (0.059, 0.069),
            (0.043, 0.103),
            (0.037, 0.176),
            (0.056, 0.211),
            (0.073, 0.23),
            (0.103, 0.272),
            (0.102, 0.336),
            (0.062, 0.379),
            (0.003, 0.401),
        ],
        t,
    )
    r += 0.004 * cos(12 * a) * sin(pi * t)
    return p + r * (X * sin(a) + F * cos(a)) - z * Z


grid(37, 41, lambda t, v: (casting(t, v), w, (v, t)), iron)
for i in [0.172, 0.212, 0.46, 0.513, 0.559, 0.768, 0.82, 0.926]:
    tube(lambda t: casting(i, t), 0.007, w, rim if i != 0.82 else patina, 39, 6)
for j in range(12):
    bead(casting(0.73, j / 12), 0.008, w, brass)
for i in sides:
    anchor(p + 0.103 * F * i - 0.293 * Z, w, 0.064)
w = group("Toll")
c = p - 0.324 * Z
for j in range(4):
    d = c + (0.11 + 0.205 * j) * Z
    r = 0.139 + 0.123 * j
    ring(d, r * X, r * Y, 0.007, w, sea, 47, 5)
    for s in sides:
        tube(
            lambda t: d
            - (0.031 + 0.017 * j) * Z
            + (r + 0.031) * (X * cos((t + s) * 1.19) + Y * sin((t + s) * 1.19)),
            0.005,
            w,
            sea,
            17,
            4,
        )
mesh.finish("The Fallow at low water")
counts = dict(Idle=128, Move=54, Attack=88, Hit=28, Victory=117, Yield=89)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    inhale = cue(1, 16, 23, 42)
    coil = cue(11, 26, 30, 42)
    vent = cue(23, 42, 42.01, 69)
    recover = cue(48, 59, 67, 88)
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
            -0.008 * breath + 0.089 * inhale - 0.147 * vent + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.052 * vent
            - 0.054 * back
            - 0.128 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.114 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    turn = Q(
        Z,
        0.033 * breath
        - 0.116 * step * sin(p)
        + -0.339 * inhale
        + 0.356 * vent
        - 0.217 * hit
        + 0.295 * trace,
    ) @ Q(
        X,
        0.019 * sin(p)
        + 0.087 * step
        - 0.124 * inhale
        + 0.268 * vent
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
            + 0.264 * bow,
        ),
    )
    key("Hood", Q())
    key(
        "Rag",
        Q(X, -0.019 + 0.047 * breath - 0.193 * vent - 0.168 * bow - 0.093 * step)
        @ Q(Y, 0.194 * step * sin(p) + 0.13 * recover - 0.269 * hit),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Temple.{s}",
            Q(
                X,
                0.047 * breath
                + 0.129 * step
                - 0.117 * inhale
                - 0.209 * vent
                + 0.126 * hit
                - 0.161 * trace,
            )
            @ Q(Y, 0.033 * breath - 0.078 * bow),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.035
                    + 0.022 * sin(2 * p + s)
                    + 0.031 * step
                    + 0.201 * kneel
                    + 0.067 * hit
                    + 0.102 * vent
                    + 0.039 * inhale
                ),
            )
            @ Q(
                X,
                0.007
                + 0.046 * cos(2 * p + s)
                - 0.117 * step * s * cos(p)
                - 0.113 * vent,
            ),
        )
        key(
            f"Air.{s}",
            Q(
                Y,
                0.028 * breath
                - 0.047 * step
                + 0.109 * vent
                - 0.069 * hit
                + 0.093 * trace,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            disp = V(
                (
                    -0.017 * breath
                    - 0.058 * step
                    - 0.324 * inhale
                    + 0.454 * vent
                    - 0.154 * hit
                    - 0.179 * bow,
                    -0.031 * breath
                    - 0.104 * step * cos(p)
                    + 0.192 * inhale
                    - 0.773 * vent
                    - 0.083 * hit
                    - 0.268 * trace
                    - 0.137 * kneel,
                    0.028 * breath
                    + 0.059 * step
                    + 0.37 * inhale
                    + 0.216 * coil
                    + 0.069 * vent
                    + 0.209 * hit
                    + 0.714 * trace
                    - 0.089 * kneel,
                )
            )
            hand = Q(Z, 0.276 * inhale + 0.12 * vent) @ Q(
                X,
                0.023 * breath
                - 0.183 * step * cos(p)
                - 0.339 * inhale
                - 0.797 * vent
                - 0.445 * hit
                - 0.126 * back
                - 0.073 * trace
                - 0.189 * kneel,
            )
        else:
            disp = V(
                (
                    0.011
                    + 0.016 * breath
                    + 0.109 * step
                    - 0.371 * inhale
                    + 0.206 * vent
                    + 0.087 * hit
                    + 0.105 * kneel,
                    -0.019 * breath
                    + 0.126 * step * cos(p)
                    - 0.071 * inhale
                    + 0.312 * vent
                    - 0.028 * back
                    - 0.173 * listen
                    - 0.053 * kneel,
                    0.011 * breath
                    - 0.157 * step
                    + 0.148 * inhale
                    - 0.256 * vent
                    + 0.143 * hit
                    + 0.13 * back
                    + 0.37 * listen
                    - 0.382 * kneel,
                )
            )
            hand = Q(Y, -0.13 - 0.486 * inhale + 0.166 * vent - 0.304 * listen) @ Q(
                X,
                -0.042 * breath
                + 0.156 * step * cos(p)
                - 0.308 * inhale
                - 0.117 * vent
                - 0.368 * hit
                - 0.113 * back
                - 0.203 * listen
                - 0.471 * kneel,
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.913 * X + 0.623 * Y - 0.687 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Pad.{s}", turn.inverted() @ top.slerp(turn, 0.31))
        key(f"Hand.{s}", hand, target - h)
        if s < 0:
            key("Bail", Q())
            mat = hand
            for j in range(n + 1):
                wave = cue(20 + j * 1.63, 42, 42.01 + j * 0.22, 59 + j * 1.731)
                free = 1 - wave
                lean = (
                    0.058 * sin(2 * p - j * 0.15)
                    + 0.291 * step * cos(p - 0.096 * j)
                    + 0.641 * inhale
                    + 0.391 * coil
                    - 0.489 * hit
                    - 0.223 * bow
                    - 0.14 * recover
                    + 0.271 * trace
                )
                side = (
                    0.061 * cos(p - 0.11 * j)
                    + 0.053 * step
                    + 0.418 * inhale
                    - 0.126 * recover
                    + 0.152 * bow
                    + 0.271 * trace
                )
                swing = Q(Y, side * free) @ Q(X, lean * free - 1.571 * wave)
                key(f"Cable.{j}" if j < n else "Tongue", mat.inverted() @ swing)
                mat = swing
            key("Toll", mat.inverted() @ Q(X, pi * 0.5))
            b = rig.pose.bones["Toll"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(33, 42, 42.01, 55))
            b.keyframe_insert("scale", frame=round(t * counts[name]))
        else:
            key("Salt", Q())


bake(rig, tuple(counts.values()), pose)
