"""Orra Rain-in-Ribs • Roofer of the Borrowed Sky. Blender 4.3 -- model.glb."""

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
    "Orra Rain-in-Ribs", bpy.data.armatures.new("Charnel Households")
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
rng = random.Random(5761)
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
    hip = V((s * 0.114, 0, 1.05))
    knee = V((s * 0.139, -0.053, 0.578))
    ankle = V((s * 0.168, 0.019 + s * 0.086, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.242, 0.0, 1.589))
    elbow = V((s * 0.305, 0.023, 1.276))
    wrist = V((s * 0.338, -0.095, 0.996))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    mount = shoulder + V((0.031 * s, 0, 0.075))
    joint(f"Socket.{s}", mount, mount + 0.046 * X * s, "Chest")
    joint(f"Eave.{s}", mount, mount + V((s * 0.195, 0, -0.089)), f"Socket.{s}")
    joint(f"Pin.{s}", mount + 0.114 * F, mount + 0.114 * F + 0.05 * Z, f"Eave.{s}")
    joint(
        f"Lung.{s}", chest + 0.119 * s * X, chest + 0.119 * s * X + 0.294 * Z, "Chest"
    )
    joint(f"Talon.{s}", wrist - 0.063 * Z, wrist - 0.146 * Z, f"Hand.{s}")
tie = head + V((0, 0.126, -0.059))
joint("Nape", tie, tie - 0.226 * Z, "Head")
joint("Laces", V((0, -0.222, 1.118)), V((0, -0.248, 0.68)), "Root")
for s in sides:
    p = V((s * 0.116, -0.279, 1.414))
    joint(f"Shower.{s}", p, p + 0.19 * F, f"Lung.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "Wet lambskin",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/charnel-households/orra-rain-in-ribs-v1.png",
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
eye = finish("Hazel", (0.028, 0.016, 0.008), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.054, 0.033, 0.022))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.184, 0.128, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.159, 0.088, 0.047), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 600, 1 - y / 900)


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


skin = finish("Olive skin", (0.223, 0.132, 0.091))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.104, 0.043, 0.023))
hair = finish("Ash locks", (0.009, 0.007, 0.006))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.121, 0.094, 0.062))
thread = finish("Coat thread", (0.082, 0.063, 0.047), 0.18, 0.5)
sclera = finish("Ivory", (0.117, 0.094, 0.076))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000489


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 99, -98, 112),
    (-207, 134, -67, 149),
    (-173, 149, -39, 175),
    (-121, 158, -18, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 171, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the roofer’s heavy eyelids and prominent cheekbones.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 12 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        19 * g(x, z - 16, 22, 69)
        + 43 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.43 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


tone = np.random.default_rng(4092).normal(0.907, 0.074, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.44 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.086
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(392):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.61, 0.47, 0.386]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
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

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -6 + 9 * u + sin(pi * u) * (-9.9 + 24 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.479 + s * 0.004, 0.503)
    for r, d, m in [(0.0084, 0.0021, eye), (0.005, 0.0032, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00114, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0026 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00123 if k else 0.00071,
            H,
            sable if k else fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 31 + 15 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0017 * (1.1 - t),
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
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 29, -102, 3.5), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 149 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((6 if k else -8) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.589, 0.442, 0.379]) + grad * np.array(
    [-0.087, -0.154, -0.13]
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
            (0.076, 0.076, -0.214),
            (0.071, 0.074, -0.158),
            (0.073, 0.079, -0.109),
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
        lambda t: 0.0042 * sin(pi * t),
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
ash = finish("Thread of grey", (0.049, 0.043, 0.042))
raven = finish("Parting", (0.014, 0.01, 0.009))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.089, 0.063, 0.043))
smoke = finish("Oilskin", (0.018, 0.019, 0.023), 0.11, 0.66)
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
# Ash in the drain, flyaways at the temple and rain caught at the lower lid.
water = finish("Condensation", (0.256, 0.289, 0.307), 0.65, 0.132)
wick = finish("Wet twist", (0.008, 0.009, 0.011), 0.09, 0.226)
for s in sides:
    drop = lambda t: facepos(s * (104 - 14 * t + 3 * sin(5 * t)), -19 - 87 * t, 2.1)
    tube(drop, 0.00034, H, water, 13, 4)
    oval(drop(1), 0.001 * X, 0.0011 * Y, 0.0018 * Z, water, H, 9, 6)
    for i in range(65):
        u = i / 64

        def lock(t):
            p = scalp(
                0.957 * (1 - t**1.424),
                s * (0.064 + 1.157 * u + 0.65 * t + 1.31 * t * u)
                + 0.044 * cos(t * 13 + u * 7),
                0.003 + 0.003 * cos(8 * t + 5 * u),
            )
            return p.lerp(tie, ease((t - 0.637) / 0.363))

        tube(
            lock,
            lambda t: 0.003 + 0.0061 * sin(pi * t),
            H,
            rng.choice([wick, hair, wick, raven]),
            22,
            5,
        )
        tube(
            lambda t: lock(t) + 0.007 * (lock(t) - head).normalized(),
            lambda t: 0.00139 * (0.35 + sin(pi * t)),
            H,
            ash if i % 4 == 1 else wick,
            19,
            3,
        )
    for i in range(31):
        u = i / 30

        def chase(t):
            p = scalp(
                0.904 - 0.79 * t,
                s * (1.128 + 1.99 * u + 0.29 * sin(t * 3) + 0.05 * cos(13 * t + u * 8)),
                0.004,
            )
            return p.lerp(tie, ease((t - 0.59) / 0.41))

        tube(
            chase,
            lambda t: 0.0041 + 0.005 * sin(pi * t),
            H,
            rng.choice([hair, wick, wick, raven]),
            19,
            5,
        )
    for j in range(26):
        b = rand(0, tau)
        u = j / 25
        points = [
            scalp(0.363 + 0.247 * u, s * (0.041 + 0.381 * u)),
            head + V((s * (0.043 + 0.053 * u), -0.103 + 0.079 * u, 0.099)),
            head + V((s * (0.077 + 0.035 * u), -0.082 + 0.093 * u, 0.021)),
            head + V((s * (0.071 + 0.047 * u), -0.086 + 0.124 * u, -0.051)),
            head + V((s * (0.084 + 0.017 * u), -0.054 + 0.113 * u, -0.143)),
            head
            + V((s * (0.061 + 0.077 * u), -0.104 + 0.144 * u, -0.212 + 0.068 * sin(b))),
        ]

        def wet(t):
            return path(points, t) + V(
                (
                    0.004 * cos(b + 11 * t),
                    0.005 * sin(b + 17 * t),
                    0.005 * cos(15 * t + b),
                )
            ) * sin(pi * t)

        tube(
            wet,
            lambda t: (0.00268 if j % 3 else 0.00115) * (1 - 0.93 * t * t),
            lambda t: mix("Head", f"Temple.{s}", ease((t - 0.34) * 2.27)),
            rng.choice([wick, hair, wick, raven]),
            24,
            4,
        )
for j in range(46):
    a = tau * j / 46
    h = rand(0.194, 0.342)

    def slick(t):
        r = 0.016 + 0.049 * sin(3.07 * t)
        return tie + V(
            (
                r * cos(a + 2 * t) + 0.011 * sin(t * 12),
                0.014 + 0.125 * t + r * sin(a + 2 * t),
                -h * t,
            )
        )

    tube(
        slick,
        lambda t: 0.009 * (1 - 0.916 * t**3),
        group("Nape"),
        rng.choice([wick, wick, hair, raven]),
        18,
        5,
    )
for j in range(4):
    ring(tie + 0.015 * Y - 0.007 * j * Z, 0.029 * X, 0.026 * Y, 0.004, H, leather)
# Wet comb lines run directly over the part, behind both ears and down to
# the sling. Damp curls shorten unevenly around the forehead.
for s in sides:
    for i in range(27):
        u = i / 26

        def fringe(t):
            p = scalp(
                0.041 + 0.482 * t,
                s * (0.032 + 0.844 * u + 1.306 * t) + 0.052 * cos(8 * t + u * 6),
                0.004,
            )
            return p + V(
                (
                    s * 0.004 * sin(t * 9 + u),
                    -0.009 * cos(t * 3),
                    0.004 * cos(t * 8 + u),
                )
            ) * sin(pi * t)

        tube(
            fringe,
            lambda t: 0.0027 + 0.0057 * sin(t * pi),
            H,
            rng.choice([wick, hair, raven]),
            17,
            5,
        )
    for i in range(24):
        u = i / 23

        def curl(t):
            p = path(
                [
                    scalp(0.546, s * (0.164 + u)),
                    scalp(0.407, s * (0.441 + u), 0.009),
                    scalp(0.164, s * (0.921 + 0.891 * u), 0.008),
                    head + V((s * (0.091 - 0.029 * u), 0.015 + 0.096 * u, -0.041)),
                    head + V((s * 0.069, 0.097, -0.088)),
                    tie,
                ],
                t,
            )
            return p + V(
                (
                    0.005 * sin(17 * t + u * 8),
                    0.004 * cos(12 * t),
                    0.005 * cos(t * 9 + u * 8),
                )
            ) * sin(pi * t)

        tube(
            curl,
            lambda t: 0.0028 + 0.0041 * sin(pi * t),
            H,
            rng.choice([wick, raven, hair]),
            22,
            5,
        )
        tube(
            lambda t: curl(t) + 0.006 * (curl(t) - head).normalized(),
            0.0017,
            H,
            wick if i % 5 else ash,
            19,
            3,
        )
    for i in range(18):
        u = i / 17

        def nape(t):
            a = s * (1.55 + u * 1.477 + 0.378 * t)
            p = scalp(0.62 * (1 - t), a, 0.008)
            p -= 0.058 * ease((t - 0.34) * 1.58) * Z
            return p.lerp(tie - 0.036 * Z, ease((t - 0.69) / 0.31))

        tube(
            nape,
            lambda t: 0.0036 + 0.0051 * sin(pi * t),
            H,
            rng.choice([hair, wick, raven]),
            18,
            5,
        )
    for i in range(19):
        u = i / 18

        def widow(t):
            p = scalp(0.06 + 0.924 * t, s * 0.241 * u + 0.217 * s * t)
            return p + 0.003 * (p - head).normalized() + 0.006 * s * sin(t * 6 + u) * X

        tube(
            widow,
            lambda t: 0.0018 + 0.0045 * sin(t * pi),
            H,
            rng.choice([raven, hair, wick]),
            22,
            5,
        )
# Sweep the damp crown over the part into the nape. The comb lines cross
# the pole of the scalp rather than ending at a shared point.
for i in range(46):
    u = (i + 0.5) / 23 - 1

    def crown(t):
        p = path(
            [
                head + V((0.055 * u, -0.088, 0.107)),
                head + V((0.045 * u, -0.017, 0.157 - 0.013 * u * u)),
                head + V((0.055 * u, 0.052, 0.157 - 0.017 * u * u)),
                head + V((0.077 * u, 0.112 - 0.029 * u * u, 0.092)),
                head + V((0.063 * u, 0.153 - 0.019 * u * u, 0.025)),
                tie,
            ],
            t,
        )
        return p + V(
            (
                0.004 * sin(14 * t + 6 * u),
                0.003 * cos(11 * t + u),
                0.003 * sin(t * 18 + 4 * u),
            )
        ) * sin(pi * t)

    tube(
        crown,
        lambda t: 0.0023 + 0.0053 * sin(t * pi),
        H,
        [raven, wick, hair, wick][i % 4],
        22,
        5,
    )
    tube(
        lambda t: crown(t) + 0.006 * (crown(t) - head).normalized(),
        0.0015,
        H,
        ash if i % 7 == 1 else wick,
        21,
        3,
    )
for j in range(19):
    u = j / 18
    roots = [
        head + V((-0.003, -0.031, 0.145)),
        head + V((-0.016 - 0.037 * u, -0.095, 0.115)),
        head + V((-0.046 - 0.021 * u, -0.113, 0.083)),
        head + V((-0.079 - 0.023 * u, -0.076, 0.032)),
        head + V((-0.069 - 0.019 * u, -0.099, -0.025)),
        head + V((-0.047 - 0.032 * u, -0.107 + 0.014 * u, -0.079 + 0.017 * cos(j))),
    ]
    tube(
        lambda t: path(roots, t)
        + V(
            (
                0.002 * sin(19 * t + u * 4),
                0.002 * cos(11 * t + j),
                0.004 * cos(11 * t + 4 * u),
            )
        )
        * sin(t * pi),
        lambda t: (0.0027 if j % 3 else 0.0012) * (1 - t**2),
        H,
        [wick, raven, hair, wick][j % 4],
        26,
        5,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.253, 0.213, 0.883),
            (0.235, 0.186, 1.087),
            (0.189, 0.148, 1.279),
            (0.212, 0.164, 1.411),
            (0.237, 0.183, 1.471),
            (0.244, 0.155, 1.554),
            (0.192, 0.108, 1.615),
            (0.071, 0.084, 1.651),
        ],
        u,
    )
    fold = 0.009 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(281 + 13 * sin(tau * v), 525 - 57 * u),
    ),
    panel,
)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (
            fn(t, (v - 0.5) * width),
            w(t),
            uv(287 + 19 * sin(t * tau), 351 + 17 * v),
        ),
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


# Outer oilskin, raw outer edge folded over the separate split skirt.
def hang(t, v, outer):
    a = (1.073 + (tau - 2.146) * v) if outer else (0.235 + (tau - 0.47) * v)
    if outer:
        w, d, z = profile(
            [
                (0.478, 0.424, 0.332),
                (0.432, 0.369, 0.594),
                (0.345, 0.306, 0.966),
                (0.254, 0.219, 1.255),
                (0.283, 0.222, 1.459),
                (0.315, 0.186, 1.575),
                (0.114, 0.121, 1.672),
            ],
            t,
        )
        hem = (
            0.054 * sin(34 * a + 1.22)
            + 0.068 * cos(16 * a)
            + 0.051 * cos(73 * a)
            + 0.023 * sin(89 * a)
        )
    else:
        w, d, z = profile(
            [
                (0.387, 0.331, 0.466),
                (0.37, 0.297, 0.667),
                (0.321, 0.293, 0.875),
                (0.259, 0.229, 1.039),
                (0.231, 0.203, 1.17),
            ],
            t,
        )
        hem = 0.039 * cos(3 * a) - 0.051 * sin(a)
    gathers = (
        0.018 * sin(17 * a + 1.61 * t)
        + 0.007 * cos(27 * a - 6 * t)
        + 0.008 * sin(34 * a + 4 * t)
    ) * (1 - t * 0.64)
    return V(
        (
            (w + gathers) * sin(a),
            -(d + gathers) * cos(a)
            + (0.137 if outer else -0.026) * (1 - t)
            - 0.011 * t,
            z + hem * (1 - t) ** 7,
        )
    )


def drape(t, v, outer):
    half = 1 if v < 0.5 else -1
    top = ease((t - 0.375) * 2.87) if outer else 0
    tail = ease((0.57 - t) * 2.68) * ease(abs(v - 0.5) * 26)
    if not outer:
        return mix("Hem", "Root", ease((t - 0.414) * 2))
    return (("Chest", top), ("Root", 1 - tail - top), (f"Tail.{half}", tail))


for outer in [0, 1]:
    grid(
        44,
        152,
        lambda t, v: (
            hang(t, v, outer),
            drape(t, v, outer),
            uv(
                (203 if outer else 251) + 13 * sin(tau * v * 7),
                (639 - 113 * t) if outer else (649 - 169 * t),
            ),
        ),
        panel,
    )
    for i in [0, 1]:
        k = 1 - i * 2
        tube(
            lambda t: hang(t, i, outer),
            0.006,
            lambda t: drape(t, i, outer),
            tar if outer else leather,
            39,
        )
        tube(
            lambda t: hang(t, i + 0.013 * k, outer),
            0.003,
            lambda t: drape(t, i + 0.013 * k, outer),
            thread,
            39,
        )
        stitch(
            lambda t: hang(t, i + 0.009 * k, outer) + 0.003 * F,
            lambda t: drape(t, i + 0.009 * k, outer),
            hemp,
            57,
            0.0013,
        )
    if outer:
        for j in range(93):
            v = (j + rand(0.14, 0.86)) / 93
            p = hang(0, v, 1)
            arc(
                [
                    p,
                    p + V((0.012 * sin(j), 0.009 * cos(j), -0.016)),
                    p + V((0.024 * sin(j), 0.022 * cos(j), rand(-0.049, -0.022))),
                ],
                lambda t: 0.0047 * (1 - t),
                drape(0, v, 1),
                smoke,
                4,
                4,
            )
        for i in [1, 2]:
            tube(lambda v: hang(0.763 + i * 0.014, v, 1), 0.005, torso, leather, 98)
    else:
        for t in [0.012, 0.046]:
            tube(lambda v: hang(t, v, 0), 0.0036, group("Hem"), thread, 97)


# Drenched hood folded below the forecast chamber.
def cowl(t, v):
    a = tau * v
    r = 0.107 + 0.078 * t + 0.014 * cos(14 * t + 2 * a) + 0.006 * sin(31 * t + a)
    return head + V(
        (
            r * sin(a),
            -(r + 0.014) * cos(a) + 0.026 * t,
            -0.176 - 0.077 * t - 0.044 * cos(a) + 0.025 * sin(2 * a + 1.5 * t),
        )
    )


grid(
    38,
    68,
    lambda t, v: (cowl(t, v), torso, uv(201 + 15 * cos(14 * v), 394 - 83 * t)),
    panel,
)
for t in [0.04, 0.238, 0.68, 0.976]:
    tube(lambda v: cowl(t, v), 0.0052, torso, tar, 54)
stitch(lambda v: cowl(0.071, v) + 0.003 * F, torso, thread, 52)
# Three belts dip on opposite hips and join the double knot.
for j in range(3):

    def belt(t, d):
        a = tau * t
        return V(
            (
                (0.249 - 0.007 * j) * sin(a),
                -(0.234 - 0.007 * j) * cos(a) - 0.016,
                1.113 + 0.046 * j + d + 0.027 * sin(a + pi * j),
            )
        )

    leather_band(belt, lambda t: waist, 0.044)
    for s in sides:
        buckle(belt(0.069 * s, 0) + 0.008 * F, -s * 0.28, waist, 0.022)
        for i in range(5):
            bead(belt((0.101 + 0.019 * i) * s, 0) + 0.004 * F, 0.0035, waist, brass)
    if j == 2:
        p = belt(0, 0) + 0.007 * F
        ring(p, 0.041 * X, 0.023 * Z, 0.005, waist, brass)
        bead(p, 0.014, waist, smoke)
for s in sides:
    for j in range(3):
        ring(
            V((s * 0.007, -0.256, 1.116)),
            0.034 * X + 0.021 * s * Z,
            0.018 * Z + 0.011 * Y,
            0.007,
            waist,
            hemp,
        )
    for i in range(2):
        tube(
            lambda t: V(
                (
                    s * (0.018 + 0.027 * t + 0.008 * sin(19 * t + i * pi)),
                    -0.253 - 0.094 * t + 0.008 * cos(19 * t + i * pi),
                    1.115 - (0.388 - 0.077 * s) * t,
                )
            ),
            0.0069,
            group("Laces"),
            thread if i else leather,
            27,
            5,
        )
# A crossed oilskin yoke and riveted weather tab behind the neck.
for s in sides:
    tube(
        lambda t: hang(0.46 + 0.377 * t, 0.5 + 0.195 * t * s, 1) + 0.011 * Y,
        0.014,
        lambda t: drape(0.46 + 0.377 * t, 0.5 + 0.195 * t * s, 1),
        leather,
        36,
        7,
    )
    stitch(
        lambda t: hang(0.46 + 0.377 * t, 0.5 + 0.195 * t * s, 1) + 0.023 * Y,
        lambda t: drape(0.46 + 0.377 * t, 0.5 + 0.195 * t * s, 1),
        thread,
        31,
    )
for j in range(13):
    t = 0.479 + j * 0.023
    bead(hang(t, 0.5, 1) + 0.013 * Y, 0.008, drape(t, 0.5, 1), brass)
for j in range(6):
    a = 0.156 + j * 0.126
    tube(
        lambda t: hang(0.03 + 0.68 * t, a, 1) + 0.004 * Y,
        0.0027,
        lambda t: drape(0.03 + 0.68 * t, a, 1),
        tar,
        46,
        4,
    )
    stitch(
        lambda t: hang(0.03 + 0.68 * t, a + 0.002, 1) + 0.005 * Y,
        lambda t: drape(0.03 + 0.68 * t, a + 0.002, 1),
        thread,
        71,
        0.0012,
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
        [0.104, 0.098, 0.092, 0.088, 0.075, 0.083, 0.066, 0.056, 0.055],
        lambda u, v: uv(293 + 12 * sin(tau * v), 594 + 149 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.008, lw(i), leather, 32)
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
        lambda u, v: (boot(u, v), shoe, uv(232 + 13 * sin(tau * v), 823 - 58 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (235, 767))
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
        [0.097, 0.098, 0.089, 0.082, 0.073, 0.066, 0.062, 0.065, 0.042],
        lambda u, v: uv(
            207 + 19 * sin(tau * v),
            246 + 143 * u,
        ),
    )
    textile(
        a - 0.016 * Z - 0.013 * X * s,
        0.087 * X,
        0.098 * Y,
        0.081 * Z,
        group(upper),
        (218, 237),
    )
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(211, 271 if i < 0.55 else 349, 14, 17),
        )
    oval(h, 0.045 * X, 0.046 * Y, 0.047 * Z, skin, group(lower), 18, 11)
    # Oilskin vent with rough wrappings and laced ankle bindings.
    for i in range(5):
        u = 0.806 + i * 0.034
        tube(
            lambda v: sleeve(u + 0.013 * cos(6 * v + i), v), 0.0089, sw(u), leather, 26
        )
        tube(
            lambda v: sleeve(u + 0.013 * cos(6 * v + i), v),
            0.0092,
            sw(u),
            panel,
            26,
            6,
            sampled(176, 421, 16, 21),
        )
    for i in range(5):
        u = 0.743 + 0.043 * i
        for side in sides:
            p = leg(u, 0.5 + 0.068 * side) + 0.005 * F
            bead(p, 0.0043, lw(u), brass)
            arc(
                [
                    p,
                    leg(u + 0.022, 0.5) + 0.012 * F,
                    leg(u + 0.043, 0.5 - 0.068 * side) + 0.004 * F,
                ],
                0.0041,
                lw(u),
                leather,
                8,
                4,
            )
    for i in range(3):
        p = h + Z * (0.025 - i * 0.016)
        ring(p, 0.044 * X, 0.045 * Y, 0.009, group(lower), leather, 21, 5)
    ring(h - 0.009 * Z, 0.049 * X, 0.049 * Y, 0.0037, group(lower), brass, 25, 6)

nail = finish("Nail", (0.271, 0.155, 0.116))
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


# Palms rest against the coat. The fingers close around the vent pulls.
for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    palm = h + 0.048 * (-Z) + 0.008 * F
    oval(palm, 0.038 * X, 0.031 * Y, 0.061 * Z, skin, w, 22, 15)
    for j in range(4):
        x = s * (j - 1.5) * 0.019
        length = [0.085, 0.096, 0.091, 0.073][j]
        a = palm + x * X - 0.023 * Z
        q = a + V((x * 0.291, -0.012, -length * 0.46))
        b = a + V((x * 0.317, -0.028, -length * 0.801))
        tip = a + V((x * 0.294 - 0.007 * s, -0.045, -length))
        finger([a, q, b, tip], group(f"Talon.{s}"), 0.0114 - j * 0.00063)
        arc(
            [h + x * 0.63 * X + 0.028 * F, a + 0.023 * F, q + 0.011 * F],
            0.0025,
            w,
            skin,
            7,
            4,
        )
    finger(
        [
            palm + 0.007 * Z,
            palm - 0.031 * s * X + 0.017 * F,
            palm - 0.047 * s * X + 0.028 * F - 0.025 * Z,
            palm - 0.051 * s * X + 0.041 * F - 0.048 * Z,
        ],
        w,
        0.014,
    )
    # Storm cord held by a finger ring.
    ring(palm + 0.013 * X * s - 0.037 * Z, 0.0137 * X, 0.014 * Y, 0.0029, w, brass)
    ring(
        palm + 0.019 * X * s + 0.033 * F - 0.035 * Z,
        0.016 * X,
        0.028 * Z,
        0.0031,
        w,
        copper,
    )

# The lung has a backing, branching veins, a skin of moving rain, an
# independent smoked-glass cover and nine metal ribs embossed over it.
iron = finish("Peened roof iron", (0.092, 0.079, 0.066), 0.633, 0.44)
alloy = finish("Vent silver", (0.243, 0.205, 0.171), 0.819, 0.277)
glass = finish("Smoked forecast glass", (0.177, 0.245, 0.319), 0.33, 0.204)
glass.use_nodes = True
base = glass.node_tree.nodes["Principled BSDF"].inputs
base["Base Color"].default_value = (0.097, 0.136, 0.174, 1)
base["Roughness"].default_value = 0.218
base["Metallic"].default_value = 0.491
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.409
glass.surface_render_method = "DITHERED"
cloud = finish("Storm behind glass", (0.061, 0.093, 0.122), 0.35, 0.38)
thunder = finish("Silver rain", (0.412, 0.578, 0.69), 0.46, 0.176, glow=0.68)
for s in sides:
    w = group(f"Lung.{s}")

    def valve(t, v, off=0):
        a = tau * v
        u = sin(pi * t) ** 0.57
        r = (0.073 + 0.018 * sin(4.1 * t)) * u
        y = -0.177 - 0.018 * sin(pi * t) + 0.013 * cos(5 * t)
        x = 0.123 + 0.016 * cos(3 * t) - 0.011 * t
        return V(
            (
                x * s + (r + off) * sin(a),
                y - (0.077 * u + off) * cos(a) + 0.031 * s * sin(a) * u,
                1.233 + 0.352 * t + 0.036 * s * sin(a) * u,
            )
        )

    grid(
        33,
        42,
        lambda t, v: (
            valve(t, v, -0.008),
            w,
            uv(279 + 14 * sin(tau * v), 286 - 70 * t),
        ),
        panel,
    )
    grid(36, 49, lambda t, v: (valve(t, v, 0.006), w, (t, v)), glass)
    for side in sides:
        tube(lambda t: valve(t, side * 0.227, 0.008), 0.0064, w, iron, 31)
        tube(lambda t: valve(t, side * 0.224, 0.013), 0.0024, w, alloy, 31)
        for j in range(4):
            tube(
                lambda t: valve(
                    0.91 - 0.59 * t - j * 0.074,
                    side * (0.038 + 0.116 * t + 0.017 * sin(12 * t + j)),
                ),
                lambda t: 0.0035 * (1 - 0.68 * t),
                w,
                water,
                22,
                4,
            )
    for j in range(8):
        t = (j + 0.91) / 9.32

        def rib(v):
            return valve(
                t + 0.038 * sin(pi * v) - 0.134 * s * (v - 0.5),
                (0.453 * v - 0.2265),
                0.011,
            )

        tube(
            rib,
            lambda v: 0.0072 - 0.0035 * sin(v * pi),
            w,
            alloy if j % 3 else iron,
            24,
            7,
        )
        for v in [0.038, 0.962]:
            bead(rib(v) + 0.005 * F, 0.0052, w, copper)
            bead(rib(v) + 0.008 * F, 0.0026, w, alloy)
    for i in range(33):
        v = rand(-0.199, 0.199)
        t = rand(0.09, 0.93)
        p = valve(t, v, 0.001)
        r = rand(0.00086, 0.00365)
        oval(p, r * X, r * Y, 1.66 * r * Z, thunder if i % 5 == 0 else water, w, 7, 5)
    # Stopcock, mouth and hose pass under her hood.
    p = valve(0.931, 0.034 * s, 0.013)
    ring(p, 0.018 * X, 0.018 * Z, 0.004, w, iron)
    for i in range(2):
        q = p + 0.006 * i * F
        ring(q, 0.012 * X, 0.013 * Z, 0.0027, w, alloy)
    arc(
        [
            p,
            p + 0.032 * s * X + 0.047 * Z,
            V((s * 0.233, -0.125, 1.592)),
            V((s * 0.267, -0.081, 1.66)),
        ],
        0.011,
        w,
        leather,
        20,
    )
    for j in range(9):
        t = 0.061 + j * 0.097
        p = valve(t, -s * 0.216, 0.002)
        oval(p, 0.006 * X, 0.007 * Y, 0.013 * Z, brass, w, 11, 6)
    port = V((s * 0.116, -0.279, 1.414))
    ring(port, 0.026 * X, 0.026 * Z, 0.0056, w, iron)
    ring(port + 0.006 * F, 0.018 * X, 0.018 * Z, 0.0034, w, brass)
    oval(port, 0.016 * X, 0.007 * Y, 0.016 * Z, tar, w, 16, 8)
    for j in range(6):
        a = j * tau / 6
        bead(port + 0.009 * F + 0.023 * (cos(a) * X + sin(a) * Z), 0.003, w, alloy)
    # Fine silver jets arc briefly from the valve, becoming separate droplets.
    rain = group(f"Shower.{s}")
    for i in range(12):
        slope = rand(-0.16, 0.357)
        span = rand(1.267, 1.763)

        def jet(t):
            return port + V(
                (
                    s * (0.041 * t + 0.464 * t * t * i / 11),
                    -span * t,
                    slope * t - 0.414 * t * t,
                )
            )

        tube(
            lambda t: jet(0.41 * t),
            lambda t: 0.0046 * (1 - 0.81 * t),
            rain,
            water if i % 3 else thunder,
            9,
            4,
        )
        for j in range(6):
            a = 0.41 + 0.093 * j + rand(0, 0.052)
            arc(
                [jet(a), jet(a + 0.047)],
                lambda t: 0.0064 * sin(pi * t),
                rain,
                thunder if j % 2 else water,
                4,
                4,
            )
    oval(
        port + 1.783 * F - 0.42 * Z,
        0.006 * X,
        0.017 * Y,
        0.006 * Z,
        thunder,
        rain,
        8,
        5,
    )


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y).normalized()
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


def axle(p, r, w):
    for i, m in enumerate([iron, tar, brass, iron]):
        ring(
            p + 0.0046 * i * F,
            r * (1 - i * 0.192) * X,
            r * (1 - i * 0.192) * Z,
            0.0046,
            w,
            m,
            18,
            6,
        )
    bead(p + 0.018 * F, r * 0.289, w, alloy)


# Each eave has a fixed shoulder clevis, a fold-out gutter, an articulated
# drop pin and a pressure lever. The slats layer over the sleeve at rest.
for s in sides:
    mount = arms[s][0] + V((0.031 * s, 0, 0.075))
    fixed = group(f"Socket.{s}")
    arm = group(f"Eave.{s}")
    pin = group(f"Pin.{s}")
    for i in sides:
        p = mount + Y * 0.087 * i
        q = mount + Y * 0.087 * i - 0.057 * Z - 0.078 * s * X
        beam(p, q, 0.032, 0.026, fixed, iron)
        beam(q, q - 0.117 * Z + s * 0.065 * X, 0.019, 0.023, fixed, leather)
        axle(q + 0.024 * F, 0.017, fixed)
    for i in range(3):
        p = mount + 0.025 * Z - 0.038 * i * Z - 0.019 * s * X + 0.004 * i * Y
        q = p + 0.183 * s * X - 0.089 * Z
        beam(p, q, 0.018, 0.091, arm, iron)
        for j in sides:
            beam(
                p + 0.01 * j * Z + 0.092 * F,
                q + 0.01 * j * Z + 0.092 * F,
                0.0037,
                0.005,
                arm,
                brass,
            )
            beam(
                q + 0.083 * j * Y, q - 0.078 * Z + 0.081 * j * Y, 0.011, 0.009, arm, tar
            )
        for j in range(4):
            a = p.lerp(q, 0.087 + 0.267 * j) + 0.095 * F
            bead(a, 0.0059, arm, alloy)
    pivot = mount + 0.114 * F
    q = pivot - 0.237 * Z + 0.115 * s * X
    for j in sides:
        b = pivot + j * 0.018 * s * X
        beam(b, q + j * 0.018 * s * X, 0.012, 0.009, pin, iron)
        beam(b + 0.01 * F, q + j * 0.018 * s * X + 0.01 * F, 0.003, 0.003, pin, brass)
    beam(q, q - 0.057 * Z, 0.025, 0.017, pin, iron)
    axle(pivot, 0.037, arm)
    axle(q + 0.017 * F, 0.027, pin)
    for v in [0, 0.42, 0.89]:
        a = pivot.lerp(q, v)
        beam(a - 0.03 * X, a + 0.03 * X, 0.006, 0.013, pin, leather)
    # Brass split pin tied to the rain lever, always rigid in its hole.
    ring(q - 0.066 * Z, 0.019 * X, 0.023 * Z, 0.004, pin, brass)
    bead(q - 0.089 * Z, 0.0057, pin, water)
mesh.finish("Roofer beneath a borrowed sky")
counts = dict(Idle=104, Move=46, Attack=96, Hit=23, Victory=110, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    inhale = cue(1, 24, 31, 51)
    open_roof = cue(14, 33, 41, 58)
    vent = cue(32, 47, 47.01, 69)
    recover = cue(49, 63, 69, 96)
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
            - 0.036 * vent
            - 0.054 * back
            - 0.146 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.107 * swing**2 * Z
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
        + 0.283 * inhale
        - 0.163 * vent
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
        + 0.422 * kneel,
    )
    key("Chest", turn)
    key(
        "Laces",
        Q(X, -0.022 - 0.18 * step - 0.101 * vent - 0.252 * kneel)
        @ Q(Y, 0.041 * sin(2 * p) + 0.184 * step * cos(p) - 0.231 * vent),
    )
    key(
        "Head",
        Q(
            Z,
            -0.067
            + 0.087 * breath
            - 0.312 * inhale
            + 0.203 * vent
            + 0.17 * recover
            - 0.413 * trace
            + 0.267 * listen
            + 0.171 * hit,
        )
        @ Q(
            X,
            -0.039
            + 0.029 * sin(p * 2)
            - 0.117 * inhale
            - 0.104 * vent
            + 0.184 * recover
            + 0.213 * back
            - 0.159 * trace
            + 0.392 * bow,
        ),
    )
    key(
        "Nape",
        Q(X, 0.044 * breath + 0.178 * step - 0.136 * vent + 0.293 * hit + 0.237 * bow)
        @ Q(Y, 0.112 * sin(2 * p) + 0.231 * recover - 0.216 * listen),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Temple.{s}",
            Q(
                X,
                0.037 * breath
                + 0.063 * step
                - 0.142 * inhale
                - 0.187 * vent
                + 0.169 * hit
                - 0.138 * trace,
            )
            @ Q(Y, 0.043 * breath - 0.151 * bow),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.025
                    + 0.019 * sin(p + s)
                    + 0.141 * step
                    + 0.205 * kneel
                    + 0.071 * hit
                    + 0.169 * vent
                    + 0.111 * inhale
                ),
            )
            @ Q(X, 0.022 + 0.049 * cos(2 * p + s) - 0.077 * step - 0.057 * vent),
        )
        key(
            f"Socket.{s}", Q(Y, -s * (0.037 * breath + 0.108 * open_roof + 0.122 * hit))
        )
        key(
            f"Eave.{s}",
            Q(Z, -s * (0.048 * breath + 0.356 * open_roof + 0.574 * vent))
            @ Q(
                Y,
                -s
                * (
                    0.041 * breath
                    + 0.061 * step * sin(p + s)
                    + 0.968 * open_roof
                    + 0.328 * vent
                    + 0.149 * hit
                    + 0.344 * trace
                    - 0.219 * bow
                ),
            ),
        )
        key(
            f"Pin.{s}",
            Q(
                Y,
                -s
                * (
                    0.037 * sin(2 * p)
                    + 0.131 * inhale
                    - 0.509 * open_roof
                    + 0.256 * trace
                ),
            )
            @ Q(
                X,
                -0.061 * breath
                - 0.287 * step * cos(p) * s
                - 0.346 * inhale
                - 1.127 * vent
                + 0.216 * hit
                - 0.312 * bow,
            ),
        )
        key(
            f"Lung.{s}",
            Q(Y, s * (0.027 * breath + 0.082 * inhale - 0.054 * vent)),
            (0.009 * breath + 0.028 * inhale - 0.011 * vent + 0.013 * listen) * F,
        )
        rain = f"Shower.{s}"
        key(rain, turn.inverted())
        b = rig.pose.bones[rain]
        b.scale = V((1, 1, 1)) * (0.0001 + cue(39, 47, 47.01, 57))
        b.keyframe_insert("scale", frame=round(t * counts[name]))
        start = chest + turn @ (a - chest)
        lift = (1 if s < 0 else 0.47) * trace
        reach = V(
            (
                s
                * (
                    0.016
                    + 0.017 * breath
                    + 0.027 * step
                    + 0.191 * open_roof
                    - 0.176 * vent
                    + 0.096 * hit
                    + 0.041 * lift
                    + 0.075 * bow
                ),
                -0.026 * breath
                + 0.165 * step * s * cos(p)
                - 0.107 * inhale
                - 0.313 * open_roof
                - 0.491 * vent
                - 0.109 * hit
                - 0.176 * back
                - 0.467 * lift
                - 0.321 * kneel,
                0.014 * breath
                + 0.045 * step
                + 0.196 * inhale
                + 0.289 * open_roof
                + 0.167 * vent
                + 0.134 * hit
                + 0.217 * back
                + 0.783 * lift
                - 0.087 * listen
                + 0.047 * kneel,
            )
        )
        target = h + reach
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(a, k, h, start, target, s * 0.573 * X + Y - 0.72 * Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        hand = Q(
            Y, s * (0.027 * breath - 0.473 * open_roof + 0.113 * vent + 0.49 * lift)
        ) @ Q(
            X,
            -0.039 * breath
            - 0.147 * step * s * cos(p)
            - 0.617 * inhale
            - 0.786 * open_roof
            - 1.035 * vent
            - 0.495 * hit
            - 0.762 * back
            - 2.513 * lift
            - 0.691 * kneel,
        )
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Talon.{s}",
            Q(
                X,
                -0.021 * breath
                - 0.221 * inhale
                + 0.329 * vent
                - 0.183 * hit
                + 0.204 * lift
                - 0.213 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
