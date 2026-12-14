"""Aurel Seam • Measurer of shrouds. Blender 4.3 -- model.glb."""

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
    "Aurel Seam", bpy.data.armatures.new("The Order of the Last Bed")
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
rng = random.Random(7538)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.033, 2.062))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.142, 0, 1.132))
    knee = V((s * 0.156, -0.065, 0.618))
    ankle = V((s * 0.181, 0.024 + s * 0.103, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.263, 0, 1.736))
    elbow = V((s * 0.398, -0.054, 1.322))
    wrist = V((-0.471, -0.198, 0.948)) if s < 0 else V((0.671, -0.364, 1.531))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    spur = shoulder + V((s * 0.411, 0.142, 0.373))
    joint(f"Wing.{s}", shoulder + 0.073 * Y, spur, "Chest")
    joint(f"Vane.{s}", spur, spur + V((s * 0.48, 0.173, -1.27)), f"Wing.{s}")
    joint(f"Stole.{s}", elbow, elbow - 0.654 * Z, f"Forearm.{s}")
joint("Halo", head, head + 0.271 * Y, "Head")
scissors = arms[-1][2] + V((-0.017, -0.057, -0.127))
joint("Shears", scissors, scissors - 0.531 * Z, "Hand.-1")
pinch = arms[1][2] + V((0.096, -0.053, -0.059))
joint("Pinch", pinch, pinch + 0.037 * F, "Hand.1")
joint("Pall", pinch, pinch + 0.169 * F, "Pinch")
knot = V((0.113, -0.241, 1.247))
joint("Girdle", knot, knot + 0.087 * F, "Root")
N = 16


def drape_edge(end, u, weight=0.0, flutter=0.0):
    return knot.lerp(end, u) + V(
        (
            0.014 * sin(pi * u),
            -0.104 * sin(pi * u) + 0.029 * flutter * sin(u * tau),
            -(0.331 + weight) * sin(pi * u),
        )
    )


for j in range(N + 1):
    p = drape_edge(pinch, j / N)
    joint(f"Fold.{j}", p, p - 0.536 * Z, "Root")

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
eye = finish("Hazel", (0.067, 0.083, 0.081), 0.13, 0.33)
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


skin = finish("Vellum skin", (0.432, 0.253, 0.177))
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
mm = 0.000529


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 56, -132, 74),
    (-242, 109, -98, 112),
    (-207, 136, -67, 149),
    (-173, 154, -39, 175),
    (-121, 166, -18, 195),
    (-79, 182, -3, 213),
    (-41, 179, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the tailor’s tapered cheeks, dimpled chin and broad nose.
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
        + 43 * g(x, z + 38, 32, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 31, z + 96, 18, 19) + 19 * g(x, z + 104, 18, 14)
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


# Fit a separate complexion atlas to Aurel. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.739, 0.587, 0.466]
pix[:, :, 0] += 0.061 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Aurel • weathered cheeks", width=W, height=D)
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
            -5 + 11 * u + sin(pi * u) * (-9 + 23 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.452 + s * 0.009, 0.478)
    for r, d, m in [(0.0087, 0.0021, eye), (0.0048, 0.0032, sable)]:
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
        z = 31 + 19 * sin(i * pi / 24) + s * 3 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0022 * (1.1 - t),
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
    x = 156 * (u - 0.5)
    z = (
        -168
        - 8 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.633, 0.462, 0.36]) + grad * np.array(
    [-0.131, -0.19, -0.164]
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
    tip = pt(428 * s, 126, 11)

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
    ring(p, 0.014 * X, 0.019 * Z, 0.003, w, leaf)
    for j in range(3):
        bead(p - (0.021 + 0.008 * j) * Z, 0.0043, w, pearl if j % 2 else leaf)
    oval(p - 0.051 * Z, 0.006 * X, 0.006 * Y, 0.018 * Z, silk, w)
    for i in range(21):

        def sweep(t):
            a = 0.026 + 2.801 * t
            return scalp(
                0.011 + 0.042 * i * (1 - 0.519 * t) + 0.019 * sin(16 * t + i * 0.36),
                a * s,
                0.018 + 0.008 * cos(11 * t + i * 0.543),
            )

        tube(sweep, 0.011, H, rng.choice([raven, raven, hair]), 23, 6)
        if i % 2:
            tube(lambda t: sweep(t) + 0.009 * Z, 0.0014, H, ash, 19, 4)
    for i in range(13):
        p = head + V(
            (
                s * (0.11 + 0.013 * cos(i * 0.469)),
                0.031 + 0.063 * sin(i * 0.689),
                0.083 - 0.012 * i,
            )
        )

        def wave(t):
            a = t * tau * 1.231 + i
            return p + V(
                (s * 0.02 * cos(a), 0.037 * sin(a), -0.031 * t + 0.036 * cos(a + 0.319))
            )

        tube(
            wave,
            lambda t: 0.016 * (1.084 - 0.723 * t),
            H,
            raven if i % 3 else hair,
            19,
            6,
        )
        tube(lambda t: wave(t) + 0.009 * Z, 0.0029, H, ash, 15, 4)
    for i in range(3):

        def lock(t):
            return head + V(
                (
                    s * (0.104 + 0.013 * sin(t * 14 + i)),
                    -0.043 + 0.019 * cos(t * 17 + i),
                    0.021 - 0.154 * t,
                )
            )

        tube(lock, lambda t: 0.007 * (1.028 - t), w, raven if i % 2 else hair, 26, 6)
    # Ribbed curled horns taper into the hairline.
    c = head + V((s * 0.129, 0.023, 0.084))

    def horn(t):
        a = -1.6 + t * 4.76
        return c + V(
            (
                0.041 * s * sin(a),
                (0.081 - 0.039 * t) * cos(a),
                (0.118 - 0.053 * t) * sin(a),
            )
        )

    tube(horn, lambda t: 0.041 * (1.008 - t), H, ivory, 37, 9)
    for j in range(24):
        u = j / 26
        arc(
            [horn(u), horn(u + 0.017)],
            0.044 * (1 - u),
            H,
            leaf if j % 4 == 0 else vein,
            3,
            8,
        )
    for j in range(22):
        x = 86 + 3 * j
        z = -214 + (j * 4) + rand(-18, 18)
        if x < section(z)[0] - 7:
            p = facepos(x * s, z, 2)
            arc([p, p + 0.003 * Y - 0.007 * Z], 0.00084, H, hair, 3, 4)
# Loose sweep across the brow. Small curls turn inward around the nape.
for j in range(13):

    def fringe(t):
        p = path(
            [
                pt(103, -83, 214),
                pt(82, -219, 191),
                pt(-8, -217, 159),
                pt(-79, -203, 106),
                pt(-139, -179, 94),
                pt(-169, -141, 63),
            ],
            t,
        )
        return p + V(
            (
                0.018 * cos(8 * t + j * 0.119),
                -0.013 * sin(t * 11 + j * 0.157),
                0.019 + 0.003 * j - 0.014 * sin(11 * t + j * 0.116),
            )
        )

    tube(fringe, lambda t: 0.009 * (1.032 - t), H, raven if j % 3 else hair, 26, 6)
    if j % 2 == 0:
        tube(lambda t: fringe(t) + 0.007 * Z, 0.0013, H, ash, 19, 4)
p = head + 0.111 * Y - 0.017 * Z
oval(p, 0.118 * X, 0.078 * Y, 0.127 * Z, raven, H, 21, 16)
for j in range(17):
    b = p + 0.085 * X * sin(j * 2.703) + 0.057 * Y + 0.099 * Z * cos(j * 2.703)
    tube(
        lambda t: b
        + V((0.031 * cos(t * tau + j), 0.021 * sin(t * pi), 0.041 * sin(t * tau + j))),
        0.014,
        H,
        hair if j % 3 else raven,
        18,
        6,
    )
w = group("Halo")
center = head + 0.13 * Y + 0.053 * Z
ring(center, 0.302 * X, 0.301 * Z, 0.0053, w, leaf, 66, 5)
for j in range(24):
    d = X * sin(j * tau / 24) + Z * cos(j * tau / 24)
    arc(
        [center + 0.279 * d, center + (0.357 if j % 3 else 0.461) * d],
        lambda t: 0.004 * (1.053 - t),
        w,
        leaf,
        4,
        5,
    )
    bead(center + 0.301 * d, 0.01, w, nacre if j % 2 == 0 else brass)
for s in sides:
    arc(
        [
            head + 0.063 * Y + 0.08 * s * X,
            center + 0.186 * s * X,
            center + 0.298 * s * X,
        ],
        0.0042,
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
            (0.528, 0.497, 0.221),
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
        q = skirt(t, 0.09 * s + 0.124 * (v - 0.5) * s)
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
# Double wrap crossed over the high chest and bound with a pearl stud.
for s in sides:

    def band(t, v):
        a = s * (1.314 - 2.213 * t) + 0.528 * (v - 0.5)
        return jerkin(
            0.867 - 0.557 * t, a, 0.037 + 0.011 * s + 0.007 * sin(v * 28 + t * 9)
        )

    grid(41, 17, lambda t, v: (band(t, v), jw(0.867 - 0.557 * t), (v, t)), panel)
    for v in [0.021, 0.064, 0.967]:
        tube(lambda t: band(t, v), 0.004, jw(0.63), leaf if v == 0.021 else ivory, 33)
    p = V((0.247 * s, -0.014, 1.691))
    oval(p, 0.137 * X, 0.154 * Y, 0.131 * Z, nacre, torso, 19, 15)
    for j in range(3):

        def tier(t, v):
            a = -2.419 + 4.838 * v
            r = 0.152 + 0.017 * j
            return (
                p
                + V(
                    (
                        s * r * sin(a),
                        -r * cos(a),
                        0.116 - 0.056 * j - 0.133 * t + 0.036 * sin(a * 4),
                    )
                )
                + t * 0.064 * s * X
            )

        grid(
            10,
            36,
            lambda t, v: (tier(t, v), torso, (v, t)),
            nacre if j % 2 == 0 else ivory,
        )
        tube(lambda v: tier(1, v), 0.006, torso, leaf, 39)
        for k in range(11):
            bead(tier(0.926, (k + 0.51) / 11), 0.006, torso, leaf)
    boss(p + 0.171 * F, torso, 0.046)
    for j in range(3):

        def flap(t, v):
            a = 0.817 * s + s * (v - 0.5) * 0.748
            x = 0.241 + 0.079 * t
            return V(
                (
                    x * sin(a),
                    -0.053 - x * cos(a),
                    1.302 - 0.247 * t - 0.147 * j + 0.067 * (v - 0.5) ** 2 + 0.047 * v,
                )
            )

        grid(
            17, 24, lambda t, v: (flap(t, v), waist, (t, v)), nacre if j != 1 else ivory
        )
        for k in [0.937, 1]:
            tube(lambda t: flap(k, t), 0.004, waist, leaf, 19)
for j in range(5):
    tube(
        lambda t: skirt(0.901 + 0.015 * j + 0.037 * sin(t * tau * 2 + j * 0.916), t)
        + 0.013 * (X * sin(t * tau) + F * cos(t * tau)),
        0.006,
        waist,
        leaf,
        73,
    )
boss(knot, group("Girdle"), 0.047)
for j in range(3):

    def cowl(t, v):
        a = v * tau
        return head + V(
            (
                (0.126 + 0.041 * t) * sin(a),
                -(0.139 + 0.023 * t) * cos(a),
                -0.257 - 0.041 * t - 0.027 * j - 0.051 * cos(a) + 0.017 * sin(3 * a),
            )
        )

    grid(
        9, 43, lambda t, v: (cowl(t, v), torso, (t, v)), cream if j != 1 else parchment
    )
    tube(lambda t: cowl(0.88, t), 0.0032, torso, leaf, 49)

# A single body carries two stages of the same transformation. Feather
# barbs on the left remain whole. On the right, islands of old membrane
# wrap around the ribs and leave irregular openings between them.
membrane = finish("Amber membrane", (0.247, 0.126, 0.084), 0.114, 0.521)
for s in sides:
    shoulder = arms[s][0] + 0.073 * Y
    rootwing = shoulder + V((s * 0.411, 0.142, 0.373))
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
            (s * (0.586 * t + 0.093 * sin(t * pi)), 0.216 * t, -0.499 * t**1.235)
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
                        -1.339 + 0.213 * t + 0.251 * i + 0.052 * cos(j * 2.31),
                    )
                )
                feather(
                    a, b, X, 0.088 - 0.007 * i, w, [parchment, cream, silk, nacre][i]
                )
        for j in range(8):
            a = rim(j / 9)
            feather(a, a - 0.203 * X + 0.066 * Y - 0.251 * Z, Z, 0.047, w, nacre)
    else:

        def rib(t, j):
            p = rim(j * 0.154)
            d = V((-0.19 + 0.043 * j, 0.061 + 0.096 * t, -(0.531 + 0.089 * j)))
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
                    0.477
                    + 0.357 * a**3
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
                s * (0.034 + 0.092 * t) + (0.113 + f) * sin(a),
                -0.012 + 0.097 * t + (0.104 + f) * cos(a),
                0.149 - 0.766 * t + 0.138 * t * cos(a) + 0.027 * sin(7 * a),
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


# A loose grip on two gilded bows, a precise pinch at the selvage.
w = group("Hand.-1")
a = arms[-1][2]
p = a + 0.038 * F - 0.051 * Z
oval(p, 0.047 * X, 0.031 * Y, 0.069 * Z, skin, w, 19, 14)
for i in range(4):
    b = p + (-0.031 + 0.022 * i) * X
    finger(
        [
            b - 0.008 * Z,
            b + 0.022 * F - 0.034 * Z,
            b + 0.026 * F - 0.072 * Z,
            b + 0.007 * F - 0.088 * Z,
            b - 0.014 * F - 0.076 * Z,
        ],
        w,
        0.012 - 0.0003 * i,
    )
finger(
    [
        p + 0.028 * X + 0.031 * Z,
        p + 0.051 * X - 0.021 * Z,
        p + 0.043 * X + 0.021 * F - 0.05 * Z,
        p + 0.014 * X + 0.034 * F - 0.055 * Z,
    ],
    w,
    0.016,
)
w = group("Hand.1")
a = arms[1][2]
p = a + 0.047 * X + 0.018 * F
oval(p, 0.067 * X, 0.04 * Y, 0.03 * Z, skin, w, 17, 11)
finger(
    [
        p + 0.014 * F,
        p + 0.029 * X + 0.048 * F - 0.013 * Z,
        pinch + 0.008 * X + 0.016 * F + 0.013 * Z,
        pinch + 0.004 * F,
    ],
    w,
    0.014,
)
finger(
    [
        p + 0.039 * X,
        p + 0.079 * X - 0.007 * Y,
        pinch + 0.024 * X + 0.017 * Y,
        pinch + 0.007 * Y,
    ],
    w,
    0.012,
)
for j in range(3):
    b = p + 0.028 * X + 0.019 * (j - 1) * Y
    finger(
        [
            b,
            b + 0.033 * X + 0.019 * Z,
            b + 0.072 * X,
            b + 0.079 * X - 0.03 * Z,
            b + 0.058 * X - 0.043 * Z,
        ],
        w,
        0.012 - 0.00075 * j,
    )
    ring(b + 0.033 * X + 0.019 * Z, 0.013 * Y, 0.014 * Z, 0.0027, w, leaf)
bead(pinch, 0.0061, group("Pinch"), cream)
# The shears stay lowered beside the cloth rather than crossing the
# pleats. Their two gilded eyes sit directly below the knuckles.
w = group("Shears")
p = scissors - 0.141 * Z
for s in sides:
    c = scissors + s * 0.067 * X - 0.012 * Z
    ring(c, 0.066 * X, 0.071 * Z, 0.011, w, brass, 32, 7)
    ring(c + 0.007 * F, 0.068 * X, 0.072 * Z, 0.003, w, leaf, 34, 5)
    arc(
        [c - 0.041 * X * s - 0.056 * Z, p, p - 0.023 * X * s - 0.086 * Z],
        0.017,
        w,
        brass,
        14,
        6,
    )

    def blade(t, v):
        a = tau * v
        h = 0.031 * sin(t * pi) ** 0.551
        return p + V(
            (
                s * (0.117 * t + h * cos(a)),
                0.009 * s + 0.009 * sin(a),
                -0.011 - 0.468 * t,
            )
        )

    grid(25, 8, lambda t, v: (blade(t, v), w, (t, v)), brass)
    tube(lambda t: blade(t, 0.866) - 0.007 * Y, 0.003, w, leaf, 19, 4)
    for j in range(13):
        q = blade((j + 3) / 19, 0.781) + 0.006 * F
        bead(q, 0.004, w, ivory)
boss(p + 0.023 * F, w, 0.047)


# Each station has its own animated position. Both ends share transforms
# with their physical anchors. The folds keep the full wrist covered
# even when the pinch rises above the shoulder.
def sheet(t, v):
    edge = drape_edge(pinch, t)
    length = 0.279 + 0.557 * t + 0.089 * sin(4 * pi * t)
    return edge + V(
        (
            v * (0.081 + 0.107 * t) - 0.036 * sin(t * pi * v),
            -0.077 * v
            - 0.042 * sin(t * pi * 16 + 0.91 * v) * (0.223 + v)
            + 0.008 * sin(25 * v + 34 * t),
            -v * length + 0.029 * sin(39 * t) * v**4,
        )
    )


def sw(t):
    k = min(N - 1, int(t * N))
    return mix(f"Fold.{k}", f"Fold.{k+1}", N * t - k)


grid(83, 36, lambda t, v: (sheet(t, v), sw(t), (3 * t, 3 * v)), panel)
for v in [0, 0.017, 0.961, 0.994]:
    tube(lambda t: sheet(t, v), 0.0041, sw, cream if v == 0 else ivory, 69, 5)
for i in [0.019, 0.166, 0.729, 0.903, 0.997]:
    tube(lambda t: sheet(i, t), 0.0029, sw(i), stole if i != 0.997 else leaf, 35, 5)
    for j in range(17):
        a = j / 18 + 0.035
        arc(
            [sheet(i - 0.013, a), sheet(i, a) + 0.003 * F, sheet(min(1, i + 0.014), a)],
            0.0018,
            sw(i),
            brass,
            5,
        )
for j in range(44):
    k = j / 44
    q = sheet(k, 0.996)
    arc(
        [q, q + 0.013 * X - 0.024 * Z, q + 0.018 * X - rand(0.047, 0.107) * Z],
        0.0017,
        sw(k),
        parchment,
        7,
        4,
    )
# The missing handspan opens into a glowing empty doorway.
w = group("Pall")
c = pinch + 2.187 * F - 0.091 * Z
for j in range(3):
    r = 0.41 + 0.034 * j
    for s in sides:
        arc([c + s * r * X - 0.684 * Z, c + s * r * X + 0.151 * Z], 0.008, w, flash)
        tube(
            lambda t: c
            + s * r * X * cos(t * pi * 0.5)
            + (0.15 + r * sin(t * pi * 0.5)) * Z,
            0.008,
            w,
            flash,
            25,
            5,
        )
        for i in range(8):
            p = c + s * r * X + (-0.654 + 0.092 * i) * Z
            arc([p - 0.041 * X, p + 0.041 * X], 0.004, w, leaf, 3)
for s in sides:
    tube(
        lambda t: pinch.lerp(c + 0.414 * X * s - 0.67 * Z, t) + 0.109 * sin(t * pi) * Z,
        0.006,
        w,
        flash,
        25,
        5,
    )
mesh.finish("Allowance for one hand")
counts = dict(Idle=119, Move=52, Attack=95, Hit=26, Victory=123, Yield=87)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 95, b / 95, c / 95, d / 95)

    step = float(name == "Move")
    inhale = cue(1, 19, 28, 47)
    sweep = cue(14, 25, 39, 63)
    vent = cue(31, 47, 47.01, 69)
    recover = cue(51, 61, 74, 95)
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
        to = h + 0.197 * step * cos(phase) * F + 0.109 * swing**2 * Z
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
        + +0.278 * inhale
        - 0.326 * vent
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
            0.36
            + 0.059 * breath
            + 0.269 * inhale
            - 0.372 * vent
            + 0.141 * recover
            + 0.137 * hit
            - 0.278 * trace,
        )
        @ Q(
            X,
            -0.209
            + 0.067 * sin(p)
            + 0.271 * inhale
            + 0.117 * vent
            - 0.177 * trace
            + 0.256 * back
            + 0.567 * bow,
        ),
    )
    key("Halo", Q())
    key("Girdle", Q())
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
                    -0.026
                    - 0.008 * breath
                    - 0.056 * step
                    - 0.107 * inhale
                    - 0.269 * vent
                    - 0.138 * hit
                    - 0.151 * bow,
                    -0.031 * breath
                    - 0.113 * step * cos(p)
                    - 0.376 * inhale
                    - 0.103 * vent
                    - 0.179 * hit
                    - 0.347 * trace
                    - 0.264 * kneel,
                    0.019 * breath
                    + 0.037 * step
                    + 0.336 * inhale
                    + 0.078 * sweep
                    + 0.194 * vent
                    + 0.115 * hit
                    + 0.639 * trace
                    + 0.02 * kneel,
                )
            )
            hand = Q(
                Y,
                0.126
                + 0.061 * breath
                + 0.102 * step
                - 0.13 * inhale
                + 0.177 * vent
                + 0.306 * hit,
            ) @ Q(
                X,
                -0.098
                + 0.054 * breath
                - 0.173 * step * cos(p)
                - 0.623 * inhale
                - 0.119 * vent
                - 0.278 * hit
                - 0.221 * back
                - 0.872 * trace
                - 0.431 * kneel,
            )
        else:
            disp = V(
                (
                    0.026 * breath
                    + 0.056 * step
                    + 0.137 * inhale
                    - 0.725 * vent
                    + 0.043 * hit
                    - 0.039 * kneel,
                    -0.017 * breath
                    + 0.039 * step * cos(p)
                    - 0.116 * inhale
                    - 0.093 * sweep
                    - 0.823 * vent
                    - 0.112 * back
                    - 0.189 * listen
                    - 0.212 * kneel,
                    0.023 * breath
                    + 0.023 * step
                    + 0.367 * inhale
                    - 0.114 * vent
                    + 0.12 * hit
                    + 0.071 * back
                    + 0.324 * listen
                    - 0.174 * kneel,
                )
            )
            hand = Q(Y, 0.061 - 0.28 * inhale + 0.22 * vent - 0.237 * listen) @ Q(
                X,
                0.068 * breath
                + 0.142 * step * cos(p)
                - 0.211 * inhale
                - 0.283 * vent
                - 0.132 * hit
                - 0.164 * back
                - 0.361 * listen
                - 0.289 * kneel,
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
            key("Shears", Q())
        else:
            key("Pinch", Q())
            key("Pall", hand.inverted())
            b = rig.pose.bones["Pall"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(34, 47, 47.01, 62))
            b.keyframe_insert("scale", frame=round(t * counts[name]))
            end = target + hand @ (pinch - h)
            for j in range(N + 1):
                u = j / N
                anchor = drape_edge(
                    end,
                    u,
                    -0.191 * vent + 0.026 * breath - 0.093 * bow,
                    0.718 * step + 0.744 * vent + 0.307 * trace,
                )
                angle = Q(
                    X,
                    u
                    * (
                        0.033 * sin(p + 2 * u)
                        + 0.147 * step * cos(p)
                        - 0.443 * vent
                        + 0.239 * recover
                        - 0.16 * back
                    ),
                ) @ Q(
                    Y,
                    -u
                    * (
                        0.074
                        + 0.038 * breath
                        + 0.073 * step
                        + 0.247 * inhale
                        + 0.38 * bow
                        + 0.186 * hit
                    ),
                )
                key(f"Fold.{j}", angle, anchor - drape_edge(pinch, u))


bake(rig, tuple(counts.values()), pose)
