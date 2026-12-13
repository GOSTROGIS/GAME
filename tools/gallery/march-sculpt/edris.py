"""Edris Fold • Mender of the Hospice Ledger. Blender 4.3 -- model.glb."""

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
    "Edris Fold", bpy.data.armatures.new("Ember Ledger")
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
rng = random.Random(11289)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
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
    wrist = V((-0.243, -0.339, 1.292)) if s < 0 else V((0.416, -0.282, 1.192))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
bag = V((0.228, -0.221, 1.218))
joint("Satchel", bag, bag - 0.21 * Z, "Root")
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.086 * F - 0.017 * Z
joint("Ledger", rail, rail + 0.19 * Z, "Hand.-1")
joint("Pen", bail, bail + 0.18 * Z, "Hand.1")
spine = rail + 0.013 * X + 0.018 * Y
for j in range(11):
    a = spine + 0.004 * j * F
    joint(f"Leaf.{j}", a, a + 0.29 * X, "Ledger")
for s in sides:
    a = head + V((s * 0.109, -0.007, -0.064))
    joint(f"Drop.{s}", a, a - 0.05 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Burnt census",
    Path(__file__).resolve().parents[3] / "site/infirmary/edris_fold.webp",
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
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 430, 1 - y / 724)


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


skin = finish("Salt skin", (0.127, 0.061, 0.035))
blush = finish("Warm ochre", (0.091, 0.038, 0.022))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.183, 0.169, 0.151))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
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
    (-242, 98, -98, 112),
    (-207, 133, -67, 149),
    (-173, 156, -39, 175),
    (-121, 164, -18, 195),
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


# Adapt the Reed Sisters face loft to the ledger clerk’s square chin, broad nose and hooded eyes.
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
    f -= 17 * g(x - 37, z + 80, 31, 21) + 11 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Edris. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.405, 0.278, 0.209]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt-bright skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Edris • weathered cheeks", width=W, height=D)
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
oval(head - 0.207 * Z, 0.078 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.5 + 26 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.486 + s * 0.012, 0.565)
    for r, d, m in [(0.00965, 0.0017, eye), (0.0047, 0.0028, sable)]:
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
    oval(facepos(s * 31, -102, 3), 0.006 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 156 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.313, 0.192, 0.137]) + grad * np.array(
    [-0.009, -0.062, -0.018]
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
tar = finish("Ink black", (0.016, 0.014, 0.013), 0.33, 0.5)
ash = finish("Iron-grey", (0.082, 0.061, 0.047))
hemp = finish("Waxed cotton", (0.157, 0.111, 0.078))
cloud = finish("Silver curls", (0.366, 0.318, 0.283))
shadow = finish("Coils", (0.029, 0.022, 0.021))
wine = finish("Dried plum", (0.084, 0.023, 0.027))
# The lenses sit slightly below the eye. A broken white glint catches the brass.
for s in sides:
    c = head + V((s * 0.049, -0.134, -0.011))
    xx = X * 0.038 + s * 0.005 * Y
    zz = Z * 0.032
    ring(c, xx, zz, 0.00172, H, brass, 42, 7)
    ring(c, xx * 0.92, zz * 0.92, 0.00054, H, copper, 42, 5)
    tube(
        lambda t: c
        + xx * cos(0.88 + t * 0.58)
        + zz * sin(0.88 + t * 0.58)
        + 0.0017 * F,
        0.00068,
        H,
        pearl,
        10,
        4,
    )
    arc(
        [
            c + s * xx,
            head + V((s * 0.1, -0.129, -0.009)),
            head + V((s * 0.111, -0.042, -0.018)),
            head + V((s * 0.11, 0.014, -0.013)),
            head + V((s * 0.11, 0.021, -0.032)),
        ],
        0.002,
        H,
        brass,
        23,
    )
    bead(c + s * xx, 0.004, H, brass)
    a = head + V((s * 0.109, -0.007, -0.064))
    w = group(f"Drop.{s}")
    arc([a, a - 0.02 * Z], 0.0015, w, brass)
    oval(a - 0.026 * Z, 0.008 * X, 0.008 * Y, 0.016 * Z, amber, w)
    bead(a - 0.012 * Z, 0.004, w, brass)
    bead(a - 0.043 * Z, 0.0025, w, brass)
arc(
    [
        head + V((0.011 * t, -0.139 - 0.004 * (1 - abs(t)), 0.003 - 0.009 * t * t))
        for t in [-1, -0.6, 0, 0.6, 1]
    ],
    0.00168,
    H,
    brass,
)
# A linen cap wrapped around a low gathered knot.
oval(head + V((0, 0.062, 0.037)), 0.121 * X, 0.096 * Y, 0.115 * Z, shadow, H, 38, 21)


def bonnet(t, v):
    a = tau * v
    b = 0.012 + 1.897 * t
    r = 1 + 0.029 * cos(19 * a + b * 3) + 0.011 * sin(27 * a)
    return head + V(
        (
            0.142 * sin(a) * sin(b) * r,
            0.038 - 0.166 * cos(a) * sin(b) * r,
            0.044 + 0.151 * cos(b) + 0.111 * cos(a) * t,
        )
    )


grid(
    30,
    86,
    lambda t, v: (bonnet(t, v), H, uv(69 + 21 * sin(13 * v), 82 + 109 * t)),
    panel,
)
for j in range(5):

    def twist(t):
        a = t * tau
        return bonnet(0.66 + 0.083 * j + 0.038 * cos(a * 2 + j), t) + V(
            (sin(a) * 0.008, -cos(a) * 0.011, 0.005)
        )

    tube(twist, 0.012, H, panel, 96, 11, sampled(79, 123, 20, 56))
    tube(
        lambda t: twist(t) + V((sin(t * tau) * 0.012, -cos(t * tau) * 0.012, 0)),
        0.0016,
        H,
        leather,
        108,
    )
# Wound silver hairs follow the part down to the ears.
for i in range(124):
    a = -1.67 + 3.34 * i / 123
    u = abs(a)
    s = 1 if a > 0 else -1
    start = V(
        (0.124 * sin(a), -0.106 * cos(a) + 0.008, 0.103 - 0.087 * (u / 1.67) ** 1.7)
    )

    def coil(t):
        b = a + s * (0.173 * t + 0.019 * sin(t * 28 + i))
        return (
            head
            + V(
                (
                    (0.114 + 0.005 * t) * sin(b),
                    -0.107 * cos(b) + 0.028 * t,
                    start.z - 0.031 * sin(t * pi) - 0.125 * (u / 1.67) ** 3 * t * t,
                )
            )
            + V(
                (
                    cos(t * 31 + i) * 0.004,
                    sin(t * 31 + i) * 0.004,
                    0.003 * sin(t * 29 + i),
                )
            )
        )

    tube(coil, 0.0029, H, rng.choice([ash, shadow, hair, shadow]), 36, 5)
    tube(
        lambda t: coil(t) + 0.0029 * F,
        0.00089,
        H,
        rng.choice([cloud, whisker, cloud, ash]),
        38,
        4,
    )
for s in sides:
    for i in range(11):
        tube(
            lambda t: head
            + V(
                (
                    s * (0.115 + 0.009 * sin(23 * t + i * 0.25) + i * 0.0009),
                    0.036 - 0.093 * t + 0.007 * cos(28 * t + i * 0.6),
                    0.049 - (0.168 + 0.024 * sin(i)) * t,
                )
            ),
            lambda t: 0.0023 * (1 - t * 0.86),
            H,
            rng.choice([cloud, hair, shadow]),
            45,
            4,
        )
# Loops of steel-grey hair visible between the headwrap and the brow.
for i in range(91):
    a = (i - 45) / 45 * 1.59

    def lock(t):
        b = a + 0.062 * cos(8 * t + i * 1.18) + 0.09 * t * sin(a)
        z = 0.093 - 0.065 * abs(a) ** 1.73 + 0.007 * sin(11 * t + i) + 0.031 * t
        return head + V(
            ((0.114 + 0.009 * t) * sin(b), -(0.122 + 0.007 * t) * cos(b) + 0.013, z)
        )

    tube(lock, 0.0035, H, rng.choice([hair, shadow, ash]), 21, 5)
    tube(
        lambda t: lock(t) + V((0.002 * sin(a), -0.003 * cos(a), -0.0015)),
        0.0011,
        H,
        rng.choice([cloud, hair, whisker, cloud]),
        22,
        4,
    )
for i in range(13):
    tube(
        lambda t: bonnet(0.33 + t * 0.54, 0.41 + i * 0.015 + 0.04 * sin(pi * t))
        + 0.003 * Y,
        0.0021,
        H,
        leather,
        29,
    )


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
        uv(213 + 26 * sin(tau * v), 478 - 124 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)
for j in range(3):
    tube(
        lambda t: jerkin(0.933 + 0.032 * j, t * tau, 0.017),
        0.022,
        torso,
        panel,
        54,
        9,
        sampled(212, 358, 26, 49),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(268 + 21 * t, 404 + 14 * v)),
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


# Two weatherproof tails sewn together across the back.
def tails(t, v):
    a = 0.24 + (tau - 0.48) * v
    r = 0.254 + 0.123 * (1 - t) ** 2 + 0.017 * sin(a * 19 + 3 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.022) * cos(a) - 0.01,
            0.383 + 0.873 * t + 0.034 * sin(4 * a) * (1 - t),
        )
    )


def tw(t, v):
    return mix(
        "Root",
        "Tail." + str(-1 if v > 0.5 else 1),
        ease((1 - t) * 2) * ease(abs(v - 0.5) * 10),
    )


grid(
    30,
    94,
    lambda t, v: (tails(t, v), tw(t, v), uv(57 + 20 * sin(v * 43), 389 - 44 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: tails(t, v), 0.006, lambda t: tw(t, v), leather, 33)
tube(lambda t: tails(0, t), 0.005, lambda v: tw(0, v), tar, 99)


# Short rain cape and gathered scarf.
def mantle(t, v):
    a = 0.44 + (tau - 0.88) * v
    r = 0.125 + 0.249 * sin(t * 1.55) ** 0.75 + 0.014 * sin(17 * a + t)
    return V(
        (
            r * sin(a),
            -(0.125 + 0.143 * t) * cos(a) - 0.014,
            1.764 - 0.236 * t**1.8 + 0.014 * cos(7 * a),
        )
    )


grid(
    24,
    92,
    lambda t, v: (mantle(t, v), torso, uv(62 + 36 * sin(14 * v), 343 + 93 * t)),
    panel,
)
tube(lambda v: mantle(1, v), 0.005, torso, leather, 104)
stitch(lambda v: mantle(0.965, v) + 0.005 * Z, torso, hemp, 112)
for j in range(4):
    tube(
        lambda t: V(
            (
                0.103 * sin(t * tau),
                -0.113 * cos(t * tau) - 0.026,
                1.681 + 0.022 * j - 0.034 * cos(t * tau) + 0.012 * sin(3 * t * tau + j),
            )
        ),
        0.022,
        torso,
        panel,
        52,
        9,
        sampled(218, 356, 24, 23),
    )
for s in sides:
    arc(
        [
            V((0.038 * s, -0.229, 1.522)),
            V((0.126 * s, -0.17, 1.709)),
            V((0.139 * s, -0.054, 1.789)),
            V((0.092 * s, 0.099, 1.764)),
            V((0, 0.115, 1.769)),
        ],
        0.025,
        torso,
        panel,
        29,
        11,
        sampled(87, 361, 27, 29),
    )


def belt(t, d):
    return V((0.26 * sin(tau * t), -0.244 * cos(tau * t) - 0.019, 1.232 + d))


leather_band(belt, lambda t: waist, 0.072)
buckle(belt(0.984, 0), 0.01, waist, 0.036)


def strap(t, d):
    return path(
        [
            bag + V((-0.024, -0.037, 0)),
            V((0.01, -0.261, 1.458)),
            V((-0.161, -0.206, 1.692)),
            V((-0.173, 0.021, 1.765)),
            V((-0.143, 0.221, 1.627)),
            V((0.161, 0.185, 1.239)),
        ],
        t,
    ) + d * (X + 0.47 * Z)


leather_band(strap, lambda t: mix("Root", "Chest", ease(min(t, 1 - t) * 7)), 0.063)
buckle(strap(0.26, 0) + 0.006 * F, -0.55, torso, 0.032)
w = group("Satchel")
textile(bag - 0.107 * Z, 0.103 * X, 0.063 * Y, 0.156 * Z, w, (241, 493))
textile(bag - 0.067 * Z + 0.049 * F, 0.096 * X, 0.022 * Y, 0.078 * Z, w, (236, 488))
for i in range(7):
    bead(bag + V(((i - 3) * 0.019, -0.067, -0.088)), 0.005, w, brass)
arc([bag + 0.088 * F + 0.031 * Z, bag + 0.088 * F - 0.227 * Z], 0.009, w, brass)
# Stitched repairs. Eleven cross marks, one for each attempt to be counted.
for j in range(11):
    v = 0.5 + (j - 5) * 0.018
    for sign in sides:
        tube(
            lambda t: mantle(0.78 + 0.156 * t, v + sign * (t - 0.5) * 0.011)
            + Y * 0.005,
            0.0025,
            torso,
            floss,
            9,
        )
for j in range(69):
    v = (j + 0.5) / 69
    c = mantle(1, v)
    tube(
        lambda t: c
        + V(
            (sin(t * 7 + j) * 0.005, 0.004 * sin(j), -(0.023 + 0.017 * sin(j * 2)) * t)
        ),
        0.0017,
        torso,
        leather,
        7,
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
        lambda u, v: uv(205 + 14 * sin(tau * v), 482 + 35 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(204 + 15 * sin(tau * v), 521 - u * 53)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (213, 480))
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
        [0.098, 0.104, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (52, 519))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(62, 531 if i < 0.55 else 596, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)
    w = group(f"Hand.{s}")
    c = rail if s < 0 else bail
    lateral = Z
    back = X * s
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.036 * back,
            q + 0.038 * F + 0.017 * back,
            q + 0.032 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
        arc(pts, lambda t: 0.0145 - 0.004 * t, w, skin, 15, 9)
        oval(pts[2] + 0.009 * F, 0.007 * lateral, 0.003 * F, 0.008 * back, blush, w)
        arc(
            [
                pts[2] - 0.009 * lateral + 0.012 * F,
                pts[2] + 0.009 * lateral + 0.012 * F,
            ],
            0.0009,
            w,
            blush,
        )
    arc(
        [
            c - 0.061 * F + 0.031 * lateral,
            c - 0.039 * F + 0.057 * lateral,
            c + 0.014 * F + 0.053 * lateral + 0.022 * back,
        ],
        0.016,
        w,
        skin,
    )

# Backboard with raised ribs and a signature of eleven separately bound leaves.
w = group("Ledger")
parchment = finish("Unbleached linen", (0.541, 0.359, 0.175), rough=0.81)
coal = finish("Burn mark", (0.027, 0.014, 0.008))
fire = finish("An ember between the leaves", (0.862, 0.172, 0.029), 0.14, 0.4, 0.75)


def board(t, v):
    return spine + 0.046 * Y + 0.302 * X * t + (0.45 * v - 0.225) * Z


for sign in sides:
    grid(
        16,
        17,
        lambda t, v: (
            board(t, v) + 0.012 * sign * Y,
            w,
            uv(172 + 154 * t, 532 - 93 * v),
        ),
        panel,
    )
    for j in (0, 1):
        tube(lambda t: board(j, t), 0.013, w, wood, 18)
        tube(lambda t: board(t, j), 0.013, w, wood, 18)
for i in range(11):
    W = group(f"Leaf.{i}")

    def page(t, v):
        burn = exp(-(((v - 0.816) / 0.186) ** 2))
        x = 0.286 * t - 0.023 * t**4 * burn * (
            1 + sin(v * 50 + i) * 0.28 + cos(v * 79) * 0.32
        )
        return spine + V(
            (
                x,
                -0.004 * i
                - 0.007 * sin(t * pi + i * 0.29) * sin(t * pi)
                + 0.004 * t * cos(v * 5 + i * 0.14),
                0.42 * v - 0.21 + 0.002 * cos(12 * t + i),
            )
        )

    grid(12, 35, lambda t, v: (page(t, v), W, (t, v)), parchment)
    tube(lambda t: page(1, t), 0.0019, W, coal, 41)
    for z in (0, 1):
        tube(lambda t: page(t, z), 0.0015, W, leather, 12)
    for row in range(7):
        tube(
            lambda t: page(
                0.07 + t * (0.59 + 0.13 * cos(i + row)),
                0.24 + 0.053 * row + 0.003 * sin(t * 30 + i),
            )
            + 0.001 * F,
            0.0012,
            W,
            coal,
            21,
            4,
        )
    c = page(0.65, 0.148) + 0.002 * F
    ring(c, 0.024 * X, 0.024 * Z, 0.0026, W, wine)
    for k in range(1 + i % 4):
        arc(
            [c + 0.006 * (k - i % 4 / 2) * X + 0.012 * j * Z for j in sides],
            0.0013,
            W,
            coal,
        )
    for j in range(5):
        bead(page(0.99, 0.71 + 0.049 * j) + 0.002 * F, 0.0023, W, fire)
# Scorched leather front opens with the last sheet.
W = group("Leaf.10")
grid(
    16,
    24,
    lambda t, v: (page(t, v) + 0.009 * F, W, uv(166 + 164 * t, 525 - 88 * v)),
    panel,
)
for k in (0, 1):
    tube(lambda t: page(t, k) + 0.009 * F, 0.006, W, leather, 26)
    tube(lambda t: page(k, t) + 0.009 * F, 0.006, W, leather, 34)
    tube(lambda t: page(t, 0.03 + 0.94 * k) + 0.012 * F, 0.0017, W, brass, 24)
    tube(lambda t: page(0.04 + 0.92 * k, t) + 0.012 * F, 0.0017, W, brass, 37)
for z in [-0.193, -0.131, 0.128, 0.185]:
    ring(spine + 0.013 * X + 0.001 * Y + z * Z, 0.039 * X, 0.062 * Y, 0.005, w, copper)
for r in (0.052, 0.062):
    ring(page(0.49, 0.50) + 0.017 * F, r * X, r * Z, 0.002, W, brass, 42)
for k in range(11):
    a = tau * k / 11
    bead(
        page(0.49, 0.50) + 0.018 * F + 0.056 * (sin(a) * X + cos(a) * Z),
        0.004,
        W,
        amber,
    )
# Goose quill and folded split nib
w = group("Pen")
d = (X * 0.49 + Z).normalized()
e = (X - 0.49 * Z).normalized()
arc([bail - 0.139 * Z, bail + 0.12 * Z, bail + 0.15 * Z + 0.28 * d], 0.007, w, wood, 29)
arc(
    [bail - 0.137 * Z, bail - 0.199 * Z], lambda t: 0.012 * (1 - 0.98 * t), w, brass, 10
)
for i in range(41):
    t = i / 40
    c = bail + 0.137 * Z + 0.269 * t * d
    for s in sides:
        arc(
            [
                c,
                c + 0.037 * d + s * e * (0.012 + 0.032 * sin(pi * t) ** 0.66),
                c + 0.072 * d + s * e * (0.009 + 0.049 * sin(pi * t) ** 0.7),
            ],
            lambda u: 0.0044 - 0.0038 * u,
            w,
            rng.choice([hemp, whisker, parchment]),
            7,
            4,
        )
for j in range(4):
    ring(bail + Z * (0.107 - j * 0.013), 0.009 * X, 0.009 * Y, 0.003, w, brass)
mesh.finish("Eleven entries for Edris Fold")
counts = dict(Idle=114, Move=44, Attack=80, Hit=24, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    step = float(name == "Move")
    brace = cue(1, 15, 22, 41)
    lift = cue(13, 32, 33, 47)
    show = cue(29, 40, 40.01, 67)
    settle = cue(43, 61, 65, 80)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.179 * kneel,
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
    turn = Q(
        Z,
        0.088 * breath
        + 0.126 * step * sin(p)
        + 0.317 * brace
        - 0.392 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.203 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.191
            - 0.178 * breath
            - 0.233 * brace
            + 0.242 * show
            + 0.278 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.061
            + 0.054 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    key(
        "Satchel",
        Q(X, -0.08 - 0.19 * step - 0.288 * show - 0.143 * hit - 0.23 * kneel)
        @ Q(Y, 0.081 * breath),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.037
                    + 0.034 * sin(p + s)
                    + 0.123 * step
                    + 0.16 * kneel
                    + 0.061 * hit
                ),
            )
            @ Q(X, -0.043 + 0.048 * cos(p + s) - 0.131 * step - 0.126 * show),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.031 * breath - 0.073 * brace - 0.062 * show - 0.102 * hit,
                    -0.086 * step * cos(p) - 0.151 * brace - 0.296 * show - 0.142 * bow,
                    0.018 * breath
                    + 0.112 * step
                    + 0.123 * lift
                    + 0.083 * show
                    + 0.131 * hit
                    + 0.125 * kneel
                    + 0.043 * salute,
                )
            )
            rotation = Q(
                Y, 0.031 * breath - 0.143 * brace - 0.118 * hit - 0.102 * kneel
            ) @ Q(
                X,
                0.041 * cos(p)
                + 0.177 * step
                - 0.146 * show
                + 0.149 * salute
                + 0.32 * bow,
            )
        else:
            move = V(
                (
                    0.018 * breath
                    + 0.103 * lift
                    - 0.12 * show
                    - 0.079 * search
                    + 0.088 * hit
                    + 0.041 * kneel,
                    -0.058 * step * cos(p)
                    - 0.011 * breath
                    - 0.093 * lift
                    - 0.47 * show
                    - 0.159 * settle
                    - 0.22 * salute
                    - 0.223 * bow,
                    0.017 * breath
                    + 0.049 * step
                    + 0.197 * brace
                    + 0.341 * lift
                    + 0.511 * show
                    + 0.217 * settle
                    + 0.121 * hit
                    + 0.41 * salute
                    - 0.134 * kneel,
                )
            )
            rotation = Q(Y, 0.068 * breath - 0.094 * salute + 0.169 * hit) @ Q(
                X, 0.044 * step - 0.127 * lift + 0.065 * show + 0.174 * bow
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key(
        "Ledger",
        Q(X, -0.113 - 0.23 * lift - 0.116 * salute)
        @ Q(Z, 0.16 - 0.41 * show + 0.127 * hit),
    )
    key(
        "Pen",
        Q(X, 0.34 * lift + 0.57 * show - 0.23 * step + 0.17 * breath)
        @ Q(Y, -0.59 * search - 0.21 * salute),
    )
    for s in sides:
        key(
            f"Drop.{s}",
            Q(X, 0.127 * sin(3 * p + s) + 0.25 * show + 0.54 * hit + 0.28 * bow)
            @ Q(Y, s * 0.089 * sin(2 * p)),
        )
    for j in range(11):
        spread = cue(12 + j, 38 + j * 0.2, 41 + j, 61 + j)
        key(
            f"Leaf.{j}",
            Q(
                Z,
                -(0.037 + 0.013 * sin(p + j * 0.61)) * (j / 10)
                - (0.101 + 0.221 * j) * spread
                - (0.062 + 0.156 * j) * search
                - 0.047 * j * hit
                - 0.014 * j * step * (1 + sin(p + j * 0.17)),
            ),
        )


bake(rig, tuple(counts.values()), pose)
