"""Bessie Surl • Commodore of the Seventh Tide. Blender 4.3 -- model.glb."""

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
    "Bessie Surl", bpy.data.armatures.new("The Drowned Pilots")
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
rng = random.Random(6823)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.943))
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
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.323, -0.041, 1.285))
    wrist = V((-0.416, -0.252, 1.004)) if s < 0 else V((0.504, -0.342, 1.456))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Oilskin.{s}", chest + 0.21 * s * X, chest + 0.26 * s * X - 0.84 * Z, "Root")
joint(
    "Braid",
    head + V((0.102, 0.012, -0.061)),
    head + V((0.161, -0.119, -0.261)),
    "Chest",
)
joint("Drift", head + 0.079 * Y, head + 0.13 * Y - 0.152 * Z, "Head")
bell = arms[1][2] + V((0.017, -0.118, -0.048))
reel = arms[-1][2] + V((0, -0.106, -0.177))
joint("Bell", bell, bell - 0.182 * Z, "Hand.1")
joint("Clapper", bell - 0.078 * Z, bell - 0.211 * Z, "Bell")
joint("Winch", reel, reel + 0.121 * X, "Hand.-1")
joint("Compass", V((-0.119, -0.222, 1.231)), V((-0.119, -0.222, 1.041)), "Root")
joint("Glass", V((0.161, -0.197, 1.202)), V((0.202, -0.212, 0.951)), "Root")
# Pin both ends and spread the slack over twelve intermediate line guides.
eyelet = V((0.017, -0.237, 1.119))
fairlead = reel + V((0.081, -0.099, -0.029))


def bight(t):
    return fairlead.lerp(eyelet, t) + sin(pi * t) * V((-0.031, -0.152, -0.341))


for i in range(14):
    p = bight(i / 13)
    joint("Lead.%02d" % i, p, p + 0.061 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "The Agnes in squall",
    Path(__file__).resolve().parents[3]
    / "site/factions/drowned_pilots/bessie_surl.png",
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
eye = finish("Harbour ice", (0.054, 0.108, 0.119), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 660, 1 - y / 990)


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


skin = finish("Salt skin", (0.231, 0.141, 0.102))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.183, 0.169, 0.151))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000548


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 87, -98, 112),
    (-207, 119, -67, 149),
    (-173, 137, -39, 175),
    (-121, 155, -18, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the captain’s narrow jaw and high cheekbones.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 25 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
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
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 5.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Bessie. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4092).normal(0.87, 0.065, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.507 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.083
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.546, 0.424, 0.347]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt-bright skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Bessie • weathered cheeks", width=W, height=D)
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
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-13 + 32 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.486 + s * 0.012, 0.565)
    for r, d, m in [(0.0083, 0.0017, eye), (0.0047, 0.0028, sable)]:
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
        z = 27 + 27 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 145 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((6 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.459, 0.341, 0.285]) + grad * np.array(
    [-0.042, -0.107, -0.073]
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
# Salt tears, a faint scar drawn down over the windward cheek and the two
# long muscles from mastoid to collarbone. The captain looks above the horizon.
salt = finish("Pale salt", (0.346, 0.284, 0.21))
tar = finish("Wet boot black", (0.018, 0.014, 0.013), 0.18, 0.35)
hemp = finish("Sail twine", (0.361, 0.244, 0.131))
verdigris = finish("Bell patina", (0.049, 0.117, 0.097), 0.46, 0.43)
wet = finish("Spume", (0.222, 0.343, 0.353), 0.26, 0.18)
for s in sides:
    arc(
        [
            head + V((s * 0.068, 0.002, -0.047)),
            head + V((s * 0.055, -0.059, -0.154)),
            V((s * 0.021, -0.102, 1.685)),
        ],
        lambda u: 0.011 - 0.009 * u,
        torso,
        skin,
        14,
        8,
    )
    for j in range(3):
        a = 38 + j * 13
        tube(
            lambda t: facepos(s * (a + 28 * t), -122 - 42 * t - j * 11, 0.85),
            lambda t: 0.00024 + 0.00032 * sin(pi * t),
            H,
            blush,
            9,
            4,
        )
    for j in range(7):
        x = rand(89, 116)
        z = rand(-111, -39)
        bead(facepos(x * s, z, 0.9), rand(0.00042, 0.0011), H, salt)
tube(
    lambda t: facepos(-112 + 5 * sin(8 * t), -22 - 86 * t, 1.4), 0.00085, H, salt, 19, 4
)


def cap(v, t):
    a = tau * v
    b = t * (1.91 - 0.983 * cos(a) + 0.048 * sin(5 * a))
    return head + V(
        (0.116 * sin(b) * sin(a), 0.034 - 0.167 * sin(b) * cos(a), 0.169 * cos(b))
    )


grid(32, 59, lambda t, v: (cap(v, t), H, (t, v)), hair)
for s in sides:
    # A high part with escaping strands and low loops over the ears.
    for i in range(57):
        u = i / 56
        rootlock = V(
            (-0.026 + s * 0.012, -0.093 + 0.201 * u, 0.108 + 0.04 * sin(pi * u))
        )
        temple = V((s * (0.086 + 0.023 * u), -0.115 + 0.203 * u, 0.098 - 0.054 * u))
        behind = V((s * (0.123 + 0.027 * u), -0.013 + 0.139 * u, -0.027))
        fall = V((s * 0.095 - 0.038 * u, 0.07 + 0.102 * u, -0.139))

        def lock(t):
            return (
                head
                + path([rootlock, temple, behind, fall], t)
                + V(
                    (
                        0.012 * cos(11 * t + u * 8),
                        0.009 * sin(15 * t + u * 9),
                        0.009 * sin(12 * t + u * 7),
                    )
                )
            )

        r = rand(0.004, 0.012) if i % 3 == 0 else rand(0.0007, 0.0028)
        tube(
            lock,
            lambda t: r * (0.11 + 0.81 * sin(pi * t) ** 0.64 + 0.13 * t),
            H,
            rng.choice([hair, hair, whisker, salt, wood]),
            21,
            5,
        )
    for i in range(26):
        u = i / 26
        a = head + V((s * 0.061, -0.071 + 0.16 * u, 0.124))
        b = head + V((s * (0.128 + 0.026 * u), -0.049 + 0.105 * u, 0.076 - 0.071 * u))
        c = head + V((s * 0.134 - 0.062 * u, 0.096 + 0.109 * u, -0.062))
        d = head + V((s * 0.060 - 0.28 * u, 0.234, -0.131 - u * 0.079))

        def wake(t):
            return path([a, b, c, d], t) + V(
                (
                    0.013 * sin(17 * t + 42 * u),
                    0.012 * cos(19 * t + 47 * u),
                    0.019 * sin(17 * t + 57 * u),
                )
            ) * sin(pi * t)

        tube(
            wake,
            lambda t: 0.0023 * (1.07 - t),
            lambda t: mix("Head", "Drift", ease(2 * t - 0.7)),
            rng.choice([hair, salt, whisker]),
            41,
            4,
        )


# One thick braid bound three times with sail twine.
def plait(t):
    return path(
        [
            head + V((0.104, 0.017, -0.047)),
            V((0.132, -0.114, 1.773)),
            V((0.175, -0.211, 1.644)),
            V((0.192, -0.216, 1.443)),
            V((0.149, -0.206, 1.233)),
        ],
        t,
    )


strand = group("Braid")
for j in range(3):

    def curls(t):
        a = 10 * pi * t + j * tau / 3
        return plait(t) + (0.02 * X * sin(a) + 0.014 * Y * sin(2 * a)) * (
            1 - 0.57 * t * t
        )

    tube(
        curls,
        lambda t: 0.024 * (1 - 0.674 * t * t),
        strand,
        [hair, whisker, hair][j],
        99,
        9,
    )
    for k in range(6):
        tube(
            lambda t: curls(t)
            + (0.022 - 0.014 * t * t)
            * (F * cos(k * 0.54 - 1.33) + X * sin(k * 0.54 - 1.33)),
            0.00126,
            strand,
            rng.choice([wood, hair, salt]),
            93,
            4,
        )
for t in [0.411, 0.774, 0.926]:
    for j in range(4):
        r = 0.043 - 0.023 * t * t
        ring(
            plait(t + 0.009 * j),
            X * r,
            Y * (r - 0.007),
            0.0036,
            strand,
            hemp if j else brass,
        )
# Fine rippled edge and flyaway hairs grow into the hairline on both sides.
for s in sides:
    for j in range(42):
        u = j / 41

        def wavelet(t):
            # Sweep directly over the cranial dome from the centre part.
            theta = 0.915 - 1.07 * u + 0.36 * t
            longitude = s * (0.04 + 1.53 * t)
            r = 0.004 + 0.006 * sin(pi * t) + 0.002 * cos(7 * u + 8 * t)
            return head + V(
                (
                    (0.118 + r) * sin(longitude),
                    0.034
                    - (0.17 + r) * sin(theta) * cos(longitude)
                    - 0.033 * sin(pi * t),
                    (0.17 + r) * cos(theta) * cos(longitude)
                    + 0.013 * sin(pi * t)
                    + 0.004 * sin(t * 13 + u * 16),
                )
            )

        r = rand(0.001, 0.0046)
        tube(
            wavelet,
            lambda t: r * (0.31 + 0.82 * sin(pi * t)),
            H,
            rng.choice([salt, whisker, wood, hair, hair]),
            23,
            5,
        )
    for i in range(16):
        u = i / 16
        tube(
            lambda t: cap(s * (0.019 + 0.091 * u + 0.092 * t), 0.972 - 0.75 * t)
            + V((0.001 * s, -0.005, 0.004)),
            lambda t: 0.0037 * (1 - 0.86 * t),
            H,
            rng.choice([salt, hair, whisker]),
            17,
            4,
        )
# Hair fans from the crown to the nape. Model the underlying silver coils
# and the individual flyaways separately so the crown reads in rear view.
for i in range(89):
    v = 0.122 + 0.756 * i / 88

    def sweep(t):
        angle = v + 0.021 * sin(t * 5 + v * 10) + 0.012 * cos(t * 9 + v * 7)
        p = cap(angle, t * 0.908 + 0.072)
        radial = (p - head - 0.034 * Y).normalized()
        return (
            p
            + radial * (0.0047 + 0.0029 * sin(t * 18 + v * 43))
            + 0.012 * X * sin(t * 11 + v * 12) * sin(t * pi)
        )

    r = 0.0067 + 0.0032 * cos(i * 1.7)
    tube(
        sweep,
        lambda t: r * (0.26 + 0.89 * sin(t * pi) ** 0.45),
        H,
        rng.choice([hair, hair, whisker, salt, wood]),
        28,
        6,
    )
    tube(
        lambda t: sweep(t) + 0.007 * Y,
        0.00154,
        H,
        rng.choice([salt, hair, whisker, linen]),
        27,
        4,
    )


# Close-fitted doublet, gathered at the hips with a split tail.
def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.199, 0.167, 1.279),
            (0.228, 0.172, 1.411),
            (0.258, 0.188, 1.519),
            (0.249, 0.145, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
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
        uv(312 + 24 * sin(tau * v), 457 - 204 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.21 + j * 0.081
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)
for j in range(3):
    tube(
        lambda t: jerkin(0.933 + 0.032 * j, t * tau, 0.017),
        0.022,
        torso,
        panel,
        54,
        9,
        sampled(280, 158, 19, 35),
    )


# Broad continuous oilskin. Weight each half by its distance to the spine
# so crosswinds lift the open corners but never separate the rear seam.
def slicker(t, v, fold=0):
    a = (v - 0.5) * (tau - 1.47) + pi
    x, y, z = profile(
        [
            (0.643, 0.548, 0.361),
            (0.527, 0.451, 0.757),
            (0.353, 0.297, 1.116),
            (0.323, 0.256, 1.459),
            (0.332, 0.202, 1.648),
            (0.126, 0.119, 1.734),
        ],
        t,
    )
    rim = (
        0.035 * sin(13 * a + 1.8 * t)
        + 0.018 * sin(27 * a - 3 * t)
        + 0.013 * cos(39 * a)
    )
    depth = fold + rim * (1.1 - 0.69 * t)
    swing = (1 - t) ** 2
    return V(
        (
            (x + depth) * sin(a) - 0.102 * swing,
            -(y + depth) * cos(a) + 0.127 * swing - 0.035 * t,
            z
            + 0.123 * (1 - t) ** 3 * max(0, -cos(a))
            + swing * (0.069 * sin(4 * a) + 0.037 * cos(a * 7) + 0.111 * cos(a))
            + 0.007 * sin(60 * a) * (1 - t) ** 9,
        )
    )


def ow(t, v):
    s = 1 if v < 0.5 else -1
    amt = ease((t - 0.45) * 2.47)
    drive = (1 - amt) * ease(9 * abs(v - 0.5))
    return (("Chest", amt), ("Root", 1 - amt - drive), (f"Oilskin.{s}", drive))


def wax(t, v):
    return (
        uv(97 + 33 * sin(15 * v + 1.8 * t), 809 - 298 * t)
        if t < 0.65
        else uv(176 + 28 * sin(v * 17), 274 - 94 * (t - 0.65) / 0.35)
    )


grid(46, 142, lambda t, v: (slicker(t, v), ow(t, v), wax(t, v)), panel)
for t in [0.006, 0.031, 0.619]:
    tube(
        lambda v: slicker(t, v, 0.003),
        0.005 if t < 0.01 else 0.0025,
        lambda v: ow(t, v),
        wood if t != 0.031 else floss,
        182,
        5,
    )
for v in [0, 1]:
    for j in range(2):
        u = abs(v - j * 0.008)
        tube(
            lambda t: slicker(t, u, 0.003),
            0.005,
            lambda t: ow(t, u),
            wood if not j else floss,
            58,
            6,
        )
    for i in range(6):
        t = 0.408 + 0.065 * i
        oval(
            slicker(t, abs(v - 0.008), 0.011),
            0.011 * X,
            0.007 * Y,
            0.012 * Z,
            copper,
            ow(t, v),
            10,
            6,
        )


# A storm cape falls over the sleeve caps, with salt stitching along the turned edge.
def cape(t, v):
    a = (v - 0.5) * (tau - 0.781) + pi
    r = 0.115 + 0.302 * t**0.77 + 0.011 * sin(a * 19 - 3 * t) + 0.015 * cos(a * 8)
    return V(
        (
            r * sin(a),
            -(0.113 + 0.14 * t + 0.015 * cos(a * 8)) * cos(a) - 0.023,
            1.742 - 0.228 * t**1.57 + 0.037 * cos(7 * a) * t + 0.033 * sin(a * 3),
        )
    )


grid(
    24,
    120,
    lambda t, v: (cape(t, v), torso, uv(183 + 29 * sin(v * 14), 169 + t * 66)),
    panel,
)
tube(lambda v: cape(1, v), 0.005, torso, leather, 125, 6)
stitch(lambda v: cape(0.98, v) + 0.004 * Z, torso, thread, 124, 0.0016)


# Crossing straps, square brass buckles and reinforced holes.
def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(291 + 27 * t, 296 + 15 * v)),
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


for s in sides:

    def strap(t, d):
        return jerkin(
            0.264 + 0.576 * t + d * 0.52,
            s * (-0.89 + 1.87 * t) - s * d * 3,
            0.021 + 0.012 * s,
        )

    leather_band(strap, lambda t: jw(0.264 + 0.576 * t), 0.044)
    buckle(strap(0.77, 0) + 0.009 * F, 0.77 * s, torso, 0.029)
    for j in range(9):
        t = j * 0.072 + 0.05
        bead(strap(t, 0) + 0.003 * F, 0.0044, jw(0.264 + 0.576 * t), brass)


def belt(t, d):
    a = tau * t
    return V((0.269 * sin(a), -0.224 * cos(a) - 0.021, 1.238 + d - 0.016 * sin(a)))


leather_band(belt, lambda t: waist, 0.084)
buckle(belt(0.019, 0) + 0.012 * F, 0.042, waist, 0.047)
for j in range(7):
    t = 0.966 - 0.016 * j
    ring(belt(t, 0) + 0.003 * F, 0.005 * X, 0.006 * Z, 0.0018, waist, copper, 9, 4)
# Turned storm collar in two pieces, lined in brown wool.
for s in sides:

    def lapel(t, v):
        a = V((s * 0.079, -0.133, 1.56))
        b = V((s * 0.149, -0.047, 1.784))
        c = V((s * 0.236, -0.126, 1.694))
        return a.lerp(b, t).lerp(c, v * t) + V(
            (0, -0.051 * sin(t * pi) - 0.031 * sin(v * pi), 0.011 * cos(9 * t + 4 * v))
        )

    grid(
        22, 19, lambda t, v: (lapel(t, v), torso, uv(226 + 23 * v, 204 - 54 * t)), panel
    )
    tube(lambda v: lapel(1, v), 0.004, torso, hemp, 25)
    tube(lambda t: lapel(t, 1), 0.005, torso, wood, 24)
    stitch(lambda t: lapel(t, 0.91) + 0.003 * F, torso, hemp, 19, 0.0013)
    oval(
        lapel(0.873, 0.69) + 0.005 * F,
        0.008 * X,
        0.005 * Y,
        0.008 * Z,
        brass,
        torso,
        10,
        8,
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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(376 + 14 * sin(tau * v), 524 + 368 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(386 + 15 * sin(tau * v), 956 - u * 58)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (384, 876))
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
        [0.091, 0.119, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            177 + 21 * sin(tau * v),
            245 + 123 * u if u < 0.62 else 335 + 64 * (u - 0.62),
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (187, 212))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(173, 236 if i < 0.55 else 351, 14, 17),
        )
    for j in range(12):
        arc(
            [
                sleeve(0.861, j / 12),
                sleeve(0.93, j / 12),
                sleeve(0.96, j / 12) + 0.017 * Z * sin(j * 3),
            ],
            lambda t: 0.008 * (1.04 - t),
            sw(0.91),
            hemp,
            8,
            4,
        )
    # Fingers curl round the suspension ring and the drum's upper rail.
    w = group(f"Hand.{s}")
    center = h + F * 0.068
    textile(center, 0.064 * X, 0.081 * Y, 0.042 * Z, w, (147, 452))
    for j in range(4):
        u = j - 1.5
        knuckle = center + V((u * 0.026, -0.044, 0.023 - 0.003 * u))
        finger = [
            center + V((u * 0.025, -0.014, 0.026)),
            knuckle,
            knuckle + V((u * 0.002, -0.017, -0.041)),
            knuckle + V((u * 0.002, 0.005, -0.079)),
            knuckle + V((0, 0.026, -0.067)),
        ]
        arc(
            finger,
            lambda t: 0.0141 - 0.0033 * t + 0.00082 * cos(t * 12),
            w,
            panel,
            16,
            9,
            sampled(139, 432, 16, 29),
        )
        oval(knuckle, 0.014 * X, 0.017 * Y, 0.015 * Z, skin, w, 9, 6)
        oval(finger[-1], 0.011 * X, 0.012 * Y, 0.011 * Z, skin, w, 9, 7)
        arc(
            [
                h + 0.03 * Z + 0.011 * u * X,
                center + 0.042 * Z + 0.016 * u * X,
                knuckle + 0.014 * Z,
            ],
            0.002,
            w,
            skin,
            8,
            5,
        )
    thumb = [
        center + V((-0.04 * s, 0.037, 0.016)),
        center + V((-0.062 * s, -0.011, -0.014)),
        center + V((-0.051 * s, -0.053, -0.041)),
        center + V((-0.023 * s, -0.052, -0.044)),
    ]
    arc(thumb, lambda t: 0.019 - 0.006 * t, w, panel, 14, 9, sampled(138, 422, 10, 18))
    oval(thumb[-1] + 0.008 * F, 0.009 * X, 0.005 * F, 0.007 * Z, linen, w, 12, 5)

# The lead line pays out from a captive wooden drum. The rail and bearing
# belong to her hand, while the rope and cheeks turn about the spindle.
axle = X * 0.886 + Y * 0.464
normal = axle.cross(Z)
w = group("Hand.-1")
drum = group("Winch")
arc([reel - 0.141 * axle, reel + 0.147 * axle], 0.023, w, brass, 3, 22)
arc([reel - 0.094 * axle, reel + 0.094 * axle], 0.068, drum, wood, 2, 29)
for s in sides:
    p = reel + s * 0.086 * axle
    arc([p, p + s * 0.028 * axle], 0.128, drum, panel, 4, 38, sampled(164, 488, 16, 43))
    ring(p, normal * 0.124, Z * 0.124, 0.008, drum, brass, 39)
    ring(p + s * 0.025 * axle, normal * 0.115, Z * 0.115, 0.008, drum, copper, 39)
    for i in range(7):
        a = i * tau / 7
        d = Z * cos(a) + normal * sin(a)
        arc(
            [p + s * 0.016 * axle, p + s * 0.016 * axle + d * 0.119],
            0.007,
            drum,
            wood,
            3,
            6,
        )
        bead(p + s * 0.028 * axle + d * 0.092, 0.005, drum, brass)
    arc(
        [
            p + s * 0.035 * axle,
            p + s * 0.04 * axle + 0.131 * Z,
            arms[-1][2] + F * 0.103 - 0.024 * Z + s * 0.047 * X,
        ],
        0.011,
        w,
        copper,
        9,
    )
    bead(p + s * 0.054 * axle, 0.027, w, brass)
arc(
    [
        arms[-1][2] + 0.103 * F - 0.024 * Z - 0.053 * X,
        arms[-1][2] + 0.103 * F - 0.024 * Z + 0.053 * X,
    ],
    0.014,
    w,
    wood,
)
for j in range(3):

    def turns(u):
        a = u * tau * 12
        return (
            reel
            + axle * (0.074 - 0.148 * u)
            + (0.077 + j * 0.009) * (cos(a) * normal + sin(a) * Z)
        )

    tube(turns, 0.0065, drum, [wood, straw, hemp][j], 281, 6)
for k in range(3):

    def rope(t):
        return bight(t) + 0.0032 * (
            X * sin(61 * t + k * tau / 3) + F * cos(61 * t + k * tau / 3)
        )

    def rw(t):
        j = min(12, int(13 * t))
        return mix("Lead.%02d" % j, "Lead.%02d" % (j + 1), 13 * t - j)

    tube(rope, 0.0039, rw, [straw, linen, hemp][k], 105, 5)
ring(eyelet, 0.029 * X, 0.032 * Z, 0.005, waist, brass)
# Seven tide notches, their salt worn green. Recess the clapper in a hollow shell.
handle = group("Hand.1")
bellw = group("Bell")
ring(bell + 0.004 * Z, 0.029 * X, 0.037 * Z, 0.007, handle, brass)
arc([bell, bell - Z * 0.054], 0.014, bellw, copper)


def bellshape(t, a, r=0):
    w, z = profile(
        [
            (0.003, 0.021),
            (0.036, 0.047),
            (0.059, 0.061),
            (0.064, 0.106),
            (0.076, 0.151),
            (0.102, 0.18),
            (0.103, 0.191),
        ],
        t,
    )
    return bell + V(((w + r) * sin(a), -(w + r) * cos(a), -z))


grid(
    24,
    49,
    lambda t, v: (
        bellshape(t, tau * v),
        bellw,
        uv(537 + 16 * sin(tau * v), 316 + 51 * t),
    ),
    panel,
)
grid(14, 38, lambda t, v: (bellshape(t, tau * v, -0.004), bellw, (t, v)), wood, True)
for j in [0.314, 0.373, 0.789, 0.926, 1]:
    tube(lambda t: bellshape(j, t * tau), 0.0038, bellw, brass, 44)
for i in range(7):
    a = i * tau / 7
    tube(
        lambda t: bellshape(
            0.611 + 0.138 * cos(t * tau), a + 0.131 * sin(t * tau), 0.002
        ),
        0.0021,
        bellw,
        verdigris,
        18,
        5,
    )
    bead(bellshape(0.623, a, 0.003), 0.005, bellw, brass)
    p = bellshape(0.996, a)
    oval(p - 0.009 * Z, 0.003 * X, 0.003 * Y, 0.009 * Z, wet, bellw, 8, 5)
clap = group("Clapper")
arc([bell - 0.066 * Z, bell - 0.189 * Z], 0.007, clap, wood)
oval(bell - 0.201 * Z, 0.02 * X, 0.02 * Y, 0.028 * Z, brass, clap, 17, 9)
# A suspended compass, the ship's glass, and seven numbered fares.
c = V((-0.119, -0.222, 1.231))
w = group("Compass")
for j in range(7):
    q = c + V((-0.003 * j, -0.029, -0.022 * j))
    ring(
        q,
        X * 0.012 if j % 2 else 0.008 * X + 0.008 * Y,
        0.017 * Z,
        0.003,
        w,
        brass,
        13,
        5,
    )
c += V((-0.021, -0.029, -0.182))
ring(c, 0.048 * X, 0.048 * Z, 0.004, w, brass, 38)
ring(c, 0.039 * X, 0.039 * Z, 0.002, w, straw, 32)
for j in range(8):
    a = j * tau / 8
    arc([c, c + 0.046 * (X * sin(a) + Z * cos(a))], 0.0017, w, brass, 3, 4)
bead(c, 0.009, w, brass)
w = group("Glass")
c = V((0.161, -0.197, 1.202))
d = V((0.237, -0.142, -0.961)).normalized()
e = d.cross(X).normalized()
for i in range(3):
    p = c + d * (0.076 * i)
    r = 0.018 + 0.006 * i
    tube(lambda t: p + 0.085 * d * t, r, w, panel, 6, 18, sampled(387, 414, 8, 48))
    for t in [0.003, 0.011, 0.074]:
        ring(p + t * d, r * e, r * d.cross(e), 0.0037, w, brass, 19)


mesh.finish("A fare in the dark")
counts = dict(Idle=118, Move=48, Attack=82, Hit=25, Victory=102, Yield=84)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    step = float(name == "Move")

    # Two short hauls, then listen for an answering breath before the peal.
    haul = cue(1, 11, 12, 21) + 0.7 * cue(18, 25, 27, 37)
    draw = cue(8, 29, 33, 42)
    call = cue(32, 42, 42.1, 62)
    wash = cue(43, 54, 59, 82)
    stagger = beat("Hit", 0, 0.22, 0.274, 0.68)
    recoil = beat("Hit", 0.23, 0.591, 0.622, 1)
    salute = beat("Victory", 0.058, 0.301, 0.531, 0.897)
    listen = beat("Victory", 0.34, 0.661, 0.751, 0.99)
    kneel = beat("Yield", 0.024, 0.87)
    surrender = beat("Yield", 0.31, 0.973)
    breath = sin(p)
    offset = V(
        (
            0.014 * breath
            + 0.052 * step * cos(p)
            - 0.031 * draw
            + 0.051 * call
            - 0.078 * stagger
            - 0.098 * kneel,
            -0.013 * breath
            + 0.064 * draw
            - 0.082 * call
            + 0.076 * stagger
            + 0.022 * listen,
            -0.017
            - 0.011 * breath
            - 0.027 * haul
            + 0.014 * draw
            - 0.039 * call
            - 0.047 * step
            - 0.023 * step * cos(2 * p)
            - 0.038 * stagger
            - 0.052 * recoil
            - 0.159 * kneel,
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
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))

    chest_turn = (
        Q(
            Z,
            0.049 * breath
            + 0.171 * step * sin(p)
            + 0.25 * draw
            - 0.223 * call
            + 0.116 * wash
            - 0.31 * stagger
            + 0.13 * recoil
            + 0.309 * salute,
        )
        @ Q(
            X,
            0.019 * breath
            + 0.082 * step
            + 0.094 * haul
            - 0.182 * draw
            + 0.192 * call
            - 0.215 * stagger
            + 0.097 * recoil
            - 0.108 * salute
            + 0.142 * listen
            + 0.422 * kneel,
        )
        @ Q(F, -0.084 * haul + 0.121 * stagger + 0.115 * surrender)
    )
    key("Chest", chest_turn)
    key(
        "Head",
        Q(
            Z,
            0.109
            - 0.132 * breath
            - 0.282 * haul
            + 0.257 * call
            + 0.184 * stagger
            - 0.307 * salute
            + 0.209 * listen,
        )
        @ Q(
            X,
            -0.122
            + 0.069 * sin(2 * p)
            + 0.194 * haul
            - 0.128 * draw
            + 0.19 * call
            + 0.041 * wash
            - 0.108 * stagger
            + 0.221 * recoil
            - 0.14 * salute
            + 0.311 * listen
            + 0.439 * surrender,
        ),
    )
    key(
        "Drift",
        Q(
            X,
            0.09 * breath
            + 0.209 * step
            + 0.498 * call
            - 0.214 * stagger
            + 0.192 * salute,
        )
        @ Q(Y, 0.171 * breath + 0.129 * wash),
    )
    key(
        "Braid",
        Q(
            Y,
            0.034 * breath
            + 0.09 * stagger
            - 0.067 * draw
            + 0.13 * wash
            + 0.042 * step * sin(p),
        )
        @ Q(X, -0.12 * step - 0.146 * call - 0.098 * stagger - 0.062 * kneel),
    )
    key(
        "Compass",
        Q(
            Y,
            0.17 * breath
            + 0.34 * step * sin(p)
            + 0.291 * call
            - 0.142 * draw
            + 0.314 * stagger,
        )
        @ Q(X, -0.142 - 0.24 * step - 0.18 * call - 0.321 * kneel),
    )
    key(
        "Glass",
        Q(
            Y,
            0.053 * breath
            + 0.214 * step * cos(p)
            + 0.212 * haul
            - 0.222 * call
            - 0.122 * stagger,
        )
        @ Q(X, -0.149 - 0.113 * step - 0.219 * kneel),
    )
    for s, (a, k, h) in arms.items():
        start = chest + chest_turn @ (a - chest)
        key(
            f"Oilskin.{s}",
            Q(
                Y,
                -s
                * (
                    0.014
                    + 0.023 * sin(p + s)
                    + 0.043 * step
                    + 0.082 * wash
                    + 0.057 * stagger
                    + 0.171 * kneel
                ),
            )
            @ Q(
                X,
                0.024 * cos(2 * p + s)
                + 0.157 * step
                + 0.202 * call
                + 0.066 * salute
                + 0.133 * kneel,
            ),
        )
        if s < 0:
            move = V(
                (
                    -0.017 * breath
                    - 0.128 * haul
                    - 0.062 * draw
                    + 0.106 * call
                    - 0.113 * stagger
                    - 0.073 * salute,
                    -0.04
                    - 0.057 * step * cos(p)
                    - 0.144 * haul
                    - 0.112 * draw
                    - 0.087 * call
                    + 0.03 * stagger
                    - 0.147 * salute
                    - 0.122 * kneel,
                    0.051
                    + 0.017 * breath
                    + 0.223 * haul
                    + 0.111 * draw
                    + 0.068 * wash
                    + 0.089 * step
                    + 0.083 * stagger
                    + 0.229 * salute
                    - 0.056 * kneel,
                )
            )
            rotation = Q(
                X,
                0.094 * breath
                - 0.307 * haul
                - 0.114 * step
                - 0.163 * call
                + 0.185 * stagger,
            ) @ Q(Y, 0.066 * salute - 0.127 * kneel)
        else:
            move = V(
                (
                    0.03 * breath
                    - 0.124 * draw
                    - 0.338 * call
                    + 0.036 * wash
                    - 0.09 * stagger
                    - 0.16 * salute
                    - 0.101 * kneel,
                    -0.016 * breath
                    + 0.038 * step * cos(p)
                    - 0.043 * draw
                    - 0.372 * call
                    - 0.074 * stagger
                    - 0.113 * salute
                    - 0.106 * listen
                    - 0.064 * kneel,
                    0.026 * breath
                    - 0.054 * step
                    + 0.268 * draw
                    - 0.024 * call
                    - 0.147 * wash
                    + 0.102 * stagger
                    - 0.131 * recoil
                    + 0.36 * salute
                    + 0.167 * listen
                    - 0.324 * kneel,
                )
            )
            rotation = Q(
                X, 0.07 * breath + 0.233 * draw - 0.37 * call + 0.185 * stagger
            ) @ Q(Y, 0.071 * step + 0.109 * call - 0.083 * salute)
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", chest_turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            contact = target + rotation @ (fairlead - h)
            for i in range(14):
                u = i / 13
                slack = (
                    0.341
                    - 0.142 * haul
                    - 0.091 * draw
                    + 0.11 * wash
                    + 0.039 * sin(p - u * 3)
                    + 0.084 * step * cos(p)
                    + 0.047 * salute
                )
                point = contact.lerp(eyelet, u) + sin(pi * u) * V(
                    (-0.031 + 0.062 * step * sin(p), -0.152 - 0.083 * call, -slack)
                )
                key("Lead.%02d" % i, Q(), point - bight(u))
    key(
        "Winch",
        Q(
            axle,
            0.149 * breath
            + 2.7 * haul
            + 1.79 * draw
            - 0.724 * call
            + 0.218 * step
            + 0.261 * salute
            - 0.42 * stagger,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            0.098 * sin(p * 2)
            + 0.408 * draw
            - 0.849 * call
            + 0.276 * wash
            - 0.138 * step
            + 0.213 * stagger
            - 0.242 * salute
            + 0.15 * listen,
        )
        @ Q(Y, 0.08 * breath - 0.184 * wash),
    )
    key(
        "Clapper",
        Q(
            X,
            0.135 * sin(p * 2 - 0.41)
            + 0.232 * step * cos(p)
            + 0.182 * draw
            - 0.493 * cue(36, 42, 42.01, 47)
            + 0.304 * cue(44, 48, 49, 56)
            - 0.23 * cue(51, 57, 58, 67)
            + 0.303 * stagger
            - 0.281 * listen,
        ),
    )


bake(rig, tuple(counts.values()), pose)
