"""Kessa Pale • Clerk of the Absent Queue. Blender 4.3 -- model.glb."""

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
    "Kessa Pale", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(3026)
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
    ankle = V((s * 0.151, 0.015 + s * 0.072, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.215, 0, 1.593))
    elbow = V((s * 0.342, -0.147, 1.264))
    wrist = V((-0.136, -0.508, 1.039)) if s < 0 else V((0.493, -0.346, 1.338))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
bag = V((-0.245, -0.094, 1.194))
joint("Pen case", bag, bag - 0.189 * Z, "Root")
left = arms[-1][2]
point = left + V((0.197, -0.054, 0.013))
joint("Index", point, point + 0.036 * X, "Hand.-1")
right = arms[1][2]
edge = right + V((-0.024, -0.089, 0.077))
# Each pressed sheet segment has a measured tangent. The upper lip is
# rigid for the first few centimetres under the fingers; the hem swings free.
N = 16
width = 0.301
length = 0.759


def ribbon(bend=0, side=0, wave=0):
    c = edge.copy()
    guides = []
    for i in range(N + 1):
        u = i / N
        free = ease((u - 0.09) / 0.43)
        rot = Q(Y, 0.138 + 0.167 * sin(pi * u) + side * free) @ Q(
            X, -0.069 - 0.298 * sin(pi * u) + free * (bend + wave * sin(u * 8))
        )
        if i:
            c -= ((guides[-1][1] @ Z) + (rot @ Z)) * (length / (2 * N))
        guides.append((c.copy(), rot))
    return guides


guide = ribbon()
for j, (c, q) in enumerate(guide):
    joint(f"Page.{j}", c, c + 0.051 * X, "Hand.1")
for j in range(4):
    c, q = guide[2 + 4 * j]
    a = c - q @ X * (width * 0.5) + q @ F * 0.006
    joint(f"Exclusion.{j}", a, a + 0.041 * X, f"Page.{2+j*4}")

mesh.sculpt()
panel = mesh.front = paint(
    "Census cloth",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/kessa-pale-absence-clerk-v1.png",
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
eye = finish("Hazel", (0.082, 0.077, 0.059), 0.13, 0.33)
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


skin = finish("Vellum skin", (0.343, 0.216, 0.174))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.104, 0.043, 0.023))
hair = finish("Ash locks", (0.027, 0.019, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("Ivory", (0.19, 0.158, 0.133))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000505


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 93, -98, 112),
    (-207, 126, -67, 149),
    (-173, 142, -39, 175),
    (-121, 151, -18, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the clerk’s narrow jaw and high cheekbones.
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
        17 * g(x, z - 16, 22, 69)
        + 38 * g(x, z + 38, 27, 52)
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


# Fit a separate complexion atlas to Kessa. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.705, 0.567, 0.492]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Kessa • weathered cheeks", width=W, height=D)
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
            -6 + 9 * u + sin(pi * u) * (-11 + 27 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.461 + s * 0.009, 0.503)
    for r, d, m in [(0.0085, 0.0019, eye), (0.005, 0.0032, sable)]:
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
            lambda u: aperture(u, k) + 0.0008 * F, 0.00145 if k else 0.0006, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 32 + 19 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    oval(facepos(s * 28, -104, 2.9), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 152 * (u - 0.5)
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
    [-0.107, -0.182, -0.148]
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
ash = finish("Thread of grey", (0.109, 0.095, 0.081))
raven = finish("Parting", (0.014, 0.01, 0.009))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.158, 0.119, 0.083))
smoke = finish("Census ink", (0.018, 0.019, 0.023), 0.11, 0.66)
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
bun = head + V((-0.022, 0.126, -0.031))
oval(bun, 0.083 * X, 0.079 * Y, 0.092 * Z, raven, H, 32, 24)
# The roll twists back around a pair of crossed bone pins.
for i in range(39):
    a = tau * i / 39

    def coil(t):
        b = a + 2.09 * t
        r = 0.084 - 0.039 * t + 0.005 * sin(3 * a + 9 * t)
        return bun + V((r * cos(b), -0.029 + 0.108 * t, r * sin(b)))

    tube(coil, lambda t: 0.014 * (1 - 0.08 * t), H, hair, 19, 6)
    tube(
        lambda t: coil(t) + 0.013 * V((cos(a + 2 * t), 0.24, sin(a + 2 * t))),
        0.0014,
        H,
        ash if i % 8 == 0 else wood,
        18,
        3,
    )
for s in sides:
    arc(
        [bun + V((-0.091 * s, 0.054, -0.061)), bun + V((0.086 * s, 0.053, 0.046))],
        0.0031,
        H,
        brass,
    )
    bead(bun + V((0.086 * s, 0.053, 0.046)), 0.007, H, parchment)
    for i in range(60):
        u = i / 59
        angle = 0.026 + u * 1.96

        def lock(t):
            a = s * (angle + (pi - angle) * ease(t))
            rise = 0.956 * (1 - u * 0.8)
            h = 0.007 + t * 0.17 + rise * 0.64 * sin(pi * t)
            return scalp(h, a, 0.002 + 0.004 * sin(i * 1.22 + t * 13)).lerp(
                bun + V((0.02 * s, 0.018, 0.043 * sin(i))), ease((t - 0.72) / 0.28)
            )

        tube(
            lock,
            lambda t: (0.0056 if i % 3 == 0 else 0.0024) * (0.1 + sin(pi * t) ** 0.53),
            H,
            rng.choice([hair, hair, wood, raven]),
            24,
            5,
        )
        tube(
            lambda t: lock(t) + 0.004 * (lock(t) - head).normalized(),
            lambda t: 0.00082 * (1 - 0.7 * t),
            H,
            ash if i % 6 == 0 else wood,
            21,
            3,
        )
    # A few damp strands break loose in the direction of the turn.
    for j in range(19):
        u = j / 18
        a = head + V((s * (0.009 + 0.031 * u), -0.084, 0.117 - 0.011 * u))
        b = head + V((s * (0.059 + 0.017 * u), -0.112, 0.076))
        c = head + V((s * (0.088 + 0.013 * u), -0.072, 0.016 + 0.027 * u))
        d = head + V((s * (0.102 + 0.006 * u), -0.042, -0.049 - 0.048 * u))
        e = head + V((s * (0.078 + 0.026 * u), -0.063, -0.144 - 0.025 * u))

        def loose(t):
            return path([a, b, c, d, e], t) + V(
                (
                    0.004 * sin(11 * t + j),
                    0.007 * cos(17 * t + j),
                    0.003 * sin(9 * t + u),
                )
            ) * sin(pi * t)

        tube(
            loose,
            lambda t: (0.0043 if j % 4 == 0 else 0.0015) * (1 - 0.91 * t),
            lambda t: mix("Head", f"Temple.{s}", ease(2 * t - 1)),
            rng.choice([raven, hair, hair, ash]),
            32,
            5,
        )
    # Dark centre part and overlaid narrow strands, flowing from crown to pin.
    for j in range(43):
        u = j / 42

        def sweep(t):
            angle = 0.047 + 2.93 * ease(t * 0.953)
            h = 0.053 + 0.867 * u + (0.693 - 0.679 * u) * sin(pi * t)
            p = scalp(h, angle * s, 0.007 + 0.004 * sin(9 * t + u * 13))
            return p.lerp(bun, ease((t - 0.53) / 0.47))

        tube(
            sweep,
            lambda t: (0.0021 if j % 4 else 0.0049) * (0.41 + sin(pi * t) ** 0.41),
            H,
            rng.choice([hair, hair, raven, wood]),
            25,
            5,
        )
        tube(
            lambda t: sweep(t) + 0.0038 * (sweep(t) - head).normalized(),
            0.00072,
            H,
            ash if j % 6 == 0 else wood,
            25,
            3,
        )
    ear = pt(s * 193, -5, -69)
    arc(
        [
            ear + s * 0.021 * X + 0.011 * Z,
            ear + s * 0.024 * X + 0.005 * Y,
            ear + s * 0.022 * X - 0.014 * Z,
        ],
        0.003,
        H,
        skin,
        8,
        6,
    )
# Crown strands lie over the gathered section. Subdivide either side
# of the centre part to carry the hair cleanly into the knot.
for i in range(45):
    u = (i - 22) / 22

    def gathered(t):
        p = scalp(
            0.984 - 0.578 * t,
            pi + u * (0.61 + 0.12 * sin(t * pi)),
            0.005 + 0.003 * sin(i * 0.79 + t * 7),
        )
        return p.lerp(bun + 0.036 * u * X, ease((t - 0.68) / 0.32))

    tube(
        gathered,
        lambda t: 0.0054 * (1 - 0.46 * t),
        H,
        rng.choice([raven, hair, hair, wood]),
        19,
        5,
    )
    tube(
        lambda t: gathered(t) + 0.005 * (gathered(t) - head).normalized(),
        0.00079,
        H,
        ash if i % 7 == 0 else wood,
        19,
        3,
    )
for i in range(27):
    a = tau * i / 27

    def twist(t):
        r = 0.061 * (1 - t)
        return bun + V(
            (
                r * sin(a + 2.236 * t),
                0.076 + 0.024 * sin(t * pi * 0.772),
                r * cos(a + 2.236 * t),
            )
        )

    tube(
        twist,
        lambda t: 0.009 * (1 - 0.72 * t),
        H,
        rng.choice([wood, raven, hair]),
        14,
        6,
    )
    tube(
        lambda t: twist(t) + Y * (0.008 - 0.005 * t),
        0.00085,
        H,
        ash if i % 4 == 2 else wood,
        14,
        3,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.171, 0.951),
            (0.226, 0.157, 1.087),
            (0.166, 0.126, 1.279),
            (0.199, 0.141, 1.411),
            (0.221, 0.158, 1.471),
            (0.226, 0.123, 1.554),
            (0.169, 0.092, 1.615),
            (0.071, 0.084, 1.651),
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
        uv(339 + 14 * sin(tau * v), 346 - 81 * u),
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


# Tailored vest, notched lapels and a separate open, calf-length coat.
for i in range(7):
    t = 0.143 + 0.079 * i
    p = jerkin(t, 0.036, 0.008)
    oval(p, 0.0094 * X, 0.005 * F, 0.0094 * Z, brass, jw(t))
    bead(p + 0.005 * F, 0.003, jw(t), tar)
for s in sides:
    for j in range(2):
        tube(
            lambda t: jerkin(0.161 + 0.573 * t, s * (0.041 + j * 0.476), 0.005),
            0.0021,
            lambda t: jw(0.161 + 0.573 * t),
            leather,
            44,
        )


def outer(t, v, r=0):
    a = 0.644 + v * (tau - 1.288)
    w, d, z = profile(
        [
            (0.363, 0.325, 0.411),
            (0.306, 0.264, 0.713),
            (0.273, 0.211, 1.015),
            (0.214, 0.173, 1.271),
            (0.251, 0.199, 1.489),
            (0.238, 0.164, 1.591),
            (0.118, 0.128, 1.664),
        ],
        t,
    )
    pleat = (0.009 * sin(a * 17 - 3 * t) + 0.008 * cos(a * 7 + 1.4 * t)) * (
        1.38 - 0.95 * t
    ) + r
    return V(
        (
            (w + pleat) * sin(a),
            -(d + pleat) * cos(a) + 0.056 * (1 - t) - 0.046 * t,
            z + 0.039 * cos(a * 3) * (1 - t) ** 3,
        )
    )


def blend(t, v):
    s = 1 if v < 0.5 else -1
    c = ease((t - 0.445) * 3.3)
    d = (1 - c) * ease(11 * abs(v - 0.5)) * ease((0.543 - t) * 3.8)
    return (("Chest", c), ("Root", 1 - c - d), (f"Tail.{s}", d))


grid(
    66,
    136,
    lambda t, v: (
        outer(t, v),
        blend(t, v),
        (
            uv(209 + 13 * sin(v * 21 + 4 * t), 746 - 154 * t)
            if t < 0.531
            else uv(216 + 11 * sin(v * 19 + 4 * t), 312 - 137 * (t - 0.531))
        ),
    ),
    panel,
)
for i in [0, 0.018, 0.521]:
    tube(lambda v: outer(i, v, 0.003), 0.0031, lambda v: blend(i, v), leather, 122, 6)
for s in sides:
    v = 0 if s > 0 else 1
    tube(lambda t: outer(t, v, 0.002), 0.005, lambda t: blend(t, v), tar, 74, 6)
    stitch(lambda t: outer(t, v + s * 0.006, 0.006), lambda t: blend(t, v), hemp, 102)

    def lapel(t, u):
        p = path(
            [
                V((0, -0.213, 1.427)),
                V((0.109 * s, -0.182, 1.558)),
                V((0.117 * s, -0.112, 1.652)),
                V((0.092 * s, -0.049, 1.699)),
            ],
            t,
        )
        q = path(
            [
                V((0.032 * s, -0.216, 1.397)),
                V((0.177 * s, -0.172, 1.569)),
                V((0.134 * s, -0.144, 1.604)),
                V((0.216 * s, -0.103, 1.611)),
                V((0.134 * s, 0.006, 1.684)),
            ],
            t,
        )
        return p.lerp(q, u) + 0.019 * F * sin(pi * u)

    grid(
        35, 18, lambda t, u: (lapel(t, u), torso, uv(279 + 19 * u, 248 - 44 * t)), panel
    )
    tube(lambda t: lapel(t, 1), 0.0032, torso, leather, 43)
    stitch(lambda t: lapel(t, 0.9) + 0.003 * F, torso, hemp, 26)

    def blouse(t, u):
        return V(
            (
                s * (0.102 * t + 0.039 * u),
                -0.215 + 0.041 * t + 0.019 * t * t,
                1.425 + 0.189 * t + 0.032 * u,
            )
        )

    grid(
        23, 7, lambda t, u: (blouse(t, u), torso, uv(319 + 8 * u, 236 - 26 * t)), panel
    )
    for i in range(4):
        bead(blouse(0.15 + i * 0.156, 0.325) + 0.003 * F, 0.006, torso, brass)
    # Shoulder epaulette with central rivet.
    textile(
        V((0.19 * s, -0.007, 1.638)), 0.051 * X, 0.127 * Y, 0.021 * Z, torso, (240, 221)
    )
    bead(V((0.194 * s, -0.099, 1.65)), 0.011, torso, brass)


# The scarf closes into a continuous ring and is folded under the jaw.
def scarf(t, v):
    a = tau * v
    r = 0.108 + 0.009 * sin(19 * t + 3 * a) + 0.009 * cos(7 * a - 4 * t)
    return head + V(
        (
            r * sin(a),
            -(r + 0.009) * cos(a),
            -0.248 + 0.096 * t - 0.045 * cos(a) + 0.011 * sin(2 * a + t * 4),
        )
    )


grid(
    31,
    72,
    lambda t, v: (scarf(t, v), torso, uv(315 + 21 * sin(15 * v), 208 - 41 * t)),
    panel,
)
for t in (0.035, 0.365, 0.705, 0.995):
    tube(lambda v: scarf(t, v), 0.0057, torso, panel, 64, 6, sampled(306, 182, 24, 14))


def belt(t, d):
    a = t * tau
    return V((0.216 * sin(a), -0.189 * cos(a) - 0.017, 1.221 + d - 0.017 * sin(a)))


leather_band(belt, lambda t: waist, 0.067)
buckle(belt(0.014, 0) + 0.006 * F, 0.037, waist, 0.034)


def strap(t, d):
    return (
        path(
            [
                bag,
                V((-0.211, -0.175, 1.416)),
                V((-0.183, -0.125, 1.586)),
                V((-0.167, -0.012, 1.673)),
                V((-0.192, 0.113, 1.563)),
                V((-0.211, 0.092, 1.231)),
                bag,
            ],
            t,
        )
        + d * X
    )


leather_band(strap, lambda t: mix("Root", "Chest", ease(min(t, 0.97 - t) * 5)), 0.046)
buckle(strap(0.247, 0) + 0.006 * F, 0.06, torso, 0.023)
w = group("Pen case")
textile(bag - 0.135 * Z, 0.067 * X, 0.081 * Y, 0.144 * Z, w, (217, 521))
textile(
    bag - 0.106 * Z - 0.049 * X + 0.027 * F,
    0.039 * X,
    0.078 * Y,
    0.083 * Z,
    w,
    (226, 526),
)
buckle(bag - 0.036 * X + 0.086 * F - 0.148 * Z, 0.037, w, 0.019)
for j in range(4):
    c = bag + V((-0.019 - 0.015 * (j % 2), -0.048 + 0.026 * j, 0.061 - 0.016 * j))
    axis = (Z - 0.149 * X + 0.117 * j * Y).normalized()
    arc([c - 0.159 * axis, c], 0.009, w, wood)
    arc([c, c + 0.034 * axis], lambda t: 0.009 * (1 - 0.871 * t), w, brass)
    for u in [-0.032, -0.01]:
        ring(c + u * axis, 0.01 * X, 0.01 * Y, 0.0025, w, brass, 11)
# A row of four empty brass windows at the back of the belt.
for i in range(4):
    p = belt(0.439 + i * 0.04, 0) - 0.005 * F
    ring(p, 0.016 * X, 0.019 * Z, 0.0026, waist, brass, 22)
# A reinforced back vent, triangular shoulder yoke and old ink seam.
for s in sides:

    def line(u):
        return outer(0.672 + 0.206 * u, 0.5 + s * (0.012 + 0.201 * u), 0.003)

    tube(line, 0.004, torso, leather, 36)
    stitch(lambda u: line(u) + 0.004 * Z, torso, hemp, 29)
    tube(
        lambda t: outer(0.506 * t, 0.5 + s * (0.017 - 0.012 * t), 0.003),
        0.0028,
        waist,
        leather,
        38,
    )
for j in range(3):
    bead(outer(0.663 + j * 0.042, 0.5, 0.008), 0.008, torso, brass)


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
        lambda u, v: (boot(u, v), shoe, uv(249 + 12 * sin(tau * v), 968 - u * 62)),
        panel,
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
        [0.082, 0.088, 0.081, 0.07, 0.073, 0.066, 0.062, 0.065, 0.042],
        lambda u, v: uv(
            219 + 16 * sin(tau * v),
            245 + 114 * u,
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
    # Tall cuffs with cloth torn by dried oak-gall ink.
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
        panel,
    )
    for i in [0.738, 0.766, 0.927, 0.953]:
        tube(
            lambda t: sleeve(i, t)
            + 0.01 * (sleeve(i, t) - path([a, k, h], i)).normalized(),
            0.0045,
            sw(i),
            leather,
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
nail = finish("Nail", (0.424, 0.271, 0.204))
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


w = group("Hand.1")
oval(right + 0.05 * F - 0.009 * X, 0.039 * X, 0.066 * Y, 0.058 * Z, skin, w, 26, 14)
# The open thumb nestles behind the page and four fingers curl round its edge.
for i in range(4):
    a = edge + V((-0.007 - 0.003 * i, 0, -0.042 - 0.026 * i))
    finger(
        [
            a + V((0.039, 0.054, -0.01)),
            a + V((0.048, 0.004, 0.004)),
            a + V((0.026, -0.024, 0.002)),
            a + V((-0.019, -0.015, 0.007)),
        ],
        w,
    )
finger(
    [
        right + 0.027 * F,
        right + 0.042 * F - 0.026 * X,
        edge + V((-0.033, 0.027, -0.073)),
        edge + V((-0.061, 0.018, -0.059)),
    ],
    w,
    0.014,
)
w = group("Hand.-1")
oval(left + V((0.051, -0.012, 0)), 0.071 * X, 0.044 * Y, 0.05 * Z, skin, w, 23, 16)
for i in range(3):
    p = left + V((0.083, -0.025, -0.006 - i * 0.022))
    finger(
        [
            p - 0.026 * X,
            p + 0.023 * X,
            p + V((0.046, 0.014, -0.011)),
            p + V((0.031, 0.041, -0.025)),
        ],
        w,
    )
finger(
    [
        left + 0.047 * Z,
        left + V((0.063, -0.018, 0.052)),
        left + V((0.092, -0.028, 0.043)),
        left + V((0.123, -0.032, 0.036)),
    ],
    w,
    0.014,
)
finger(
    [
        left + V((0.077, -0.021, 0.013)),
        left + V((0.119, -0.034, 0.024)),
        left + V((0.154, -0.047, 0.019)),
        point,
    ],
    group("Index"),
    0.0115,
)
for i in range(76):
    a = rand(0, tau)
    r = rand(0.08, 0.992)
    p = left + V(
        (
            0.051 + 0.071 * cos(a) * r,
            -0.012 - 0.044 * sqrt(1 - r * r),
            0.05 * sin(a) * r,
        )
    )
    d = rand(0.001, 0.006)
    oval(p, d * X, d * 0.56 * Y, d * 0.71 * Z, stain, w, 6, 3)
for i in range(7):
    p = point + V((-0.006 - i * 0.005, -0.008 + 0.001 * i, 0.006 * sin(i)))
    bead(p, rand(0.002, 0.004), group("Index"), stain)

# Four unlettered panels, each surrounded by a ragged tide mark.
# Paint the fibre in UV so it follows the bend rather than swimming over it.
page_mat = finish("Ledger linen", (0.481, 0.411, 0.392), rough=0.91)
page_mat.use_nodes = True
pw, ph = 384, 1024
arr = np.ones((ph, pw, 4), np.float32)
u = np.linspace(-1, 1, pw)[None, :]
v = np.linspace(0, 4, ph)[:, None]
grain = np.random.default_rng(121).normal(0, 0.034, (ph, pw))
noise = np.zeros((ph, pw))
for a in range(1, 14):
    noise += (
        0.047
        / a
        * sin(rand(0, 3))
        * np.sin(21 * a * u + 28 * a * v)
        * np.cos(26 * a * v - 18 * a * u)
    )
edge_dist = (abs(u) ** 6 + abs(v % 1 * 2 - 1) ** 6) ** (1 / 6) + noise
bright = np.clip((0.807 - edge_dist) * 88, 0, 1)
tone = 0.281 + 0.533 * bright + 0.057 * np.cos(3 * u) + grain + noise * 0.4
tone += 0.28 * np.clip(54 * (abs(u) - 0.945), 0, 1)
arr[:, :, :3] = tone[:, :, None] * [1.01, 0.925, 0.821]
img = bpy.data.images.new("Empty municipal fields", width=pw, height=ph)
img.pixels.foreach_set(arr.ravel())
img.pack()
tree = page_mat.node_tree
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = img
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def at(guides, t, v, d=0):
    i = min(int(t * N), N - 1)
    b = t * N - i
    local = V((width * (v - 1), -d, 0))
    a, q = guides[i]
    c, r = guides[i + 1]
    return (a + q @ local).lerp(c + r @ local, b)


def pwgt(t):
    j = min(int(t * N), N - 1)
    return mix(f"Page.{j}", f"Page.{j+1}", t * N - j)


grid(
    96,
    24,
    lambda t, v: (
        at(guide, t, v, 0.0018 * sin(pi * v) * sin(16 * t)),
        pwgt(t),
        (v, 1 - t),
    ),
    page_mat,
    True,
)
for s in (0, 1):
    tube(lambda t: at(guide, t, s), 0.0024, pwgt, parchment, 96, 5)
    c, q = guide[s * N]
    w = group(f"Page.{s*N}")
    x = q @ X
    arc(
        [c - width * x, c],
        0.019,
        w,
        page_mat,
        27,
        19,
        lambda t, v: (t, 0.004 + 0.017 * v),
    )
    for j in (0, 1):
        p = c - j * width * x
        axis = x * (1 - 2 * j)
        arc([p, p + 0.058 * axis], 0.009, w, wood, 4, 12)
        for r in (0.003, 0.011, 0.037):
            ring(p + r * axis, 0.012 * (q @ Z), 0.012 * (q @ F), 0.003, w, brass, 16)
        oval(p + 0.057 * axis, 0.006 * X, 0.008 * Y, 0.008 * Z, brass, w)
# The black ink closes over each missing entry from a pinpoint.
for i in range(4):
    c, q = guide[2 + i * 4]
    c = c + q @ V((-width * 0.5, -0.012, 0))
    w = group(f"Exclusion.{i}")

    def blossom(t, v):
        a = v * tau
        r = 0.957 + 0.044 * sin(27 * a + i) + 0.049 * sin(17 * a)
        return c + q @ V(
            (0.072 * t * r * sin(a), -0.002 * (1 - t * t), 0.029 * t * r * cos(a))
        )

    grid(5, 89, lambda t, v: (blossom(t, v), w, (t, v)), smoke, True)
    for j in range(9):
        a = blossom(1, j / 9)
        bead(a + (a - c) * rand(0.083, 0.326), rand(0.0014, 0.0041), w, smoke)
mesh.finish("A Census of Absences")
counts = dict(Idle=112, Move=46, Attack=78, Hit=23, Victory=98, Yield=80)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    step = float(name == "Move")
    audit = cue(1, 18, 19, 37)
    draw = cue(12, 26, 29, 39)
    reject = cue(27, 38, 38.1, 58)
    dry = cue(43, 53, 58, 78)
    hit = beat("Hit", 0, 0.229, 0.288, 0.812)
    back = beat("Hit", 0.294, 0.614, 0.67, 1)
    count = beat("Victory", 0.027, 0.313, 0.696, 0.948)
    sign = beat("Victory", 0.284, 0.531, 0.618, 0.91)
    kneel = beat("Yield", 0.048, 0.922)
    bow = beat("Yield", 0.29, 0.964)
    breath = sin(p)
    offset = V(
        (
            0.009 * breath
            + 0.043 * step * cos(p)
            - 0.061 * audit
            + 0.052 * reject
            - 0.069 * hit,
            -0.009 * breath + 0.064 * draw - 0.142 * reject + 0.069 * hit,
            -0.016
            - 0.009 * breath
            - 0.038 * step
            - 0.018 * step * cos(p * 2)
            - 0.045 * audit
            - 0.043 * reject
            - 0.063 * hit
            - 0.156 * kneel,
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
        0.055 * breath
        + 0.138 * step * sin(p)
        + 0.29 * draw
        - 0.193 * reject
        - 0.187 * hit
        + 0.153 * sign,
    ) @ Q(
        X,
        0.018 * breath
        + 0.083 * step
        + 0.064 * audit
        - 0.096 * draw
        + 0.253 * reject
        - 0.243 * hit
        + 0.164 * back
        + 0.32 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.159
            - 0.107 * breath
            + 0.299 * audit
            - 0.317 * draw
            + 0.193 * reject
            - 0.291 * sign
            + 0.124 * hit,
        )
        @ Q(
            X,
            -0.034
            + 0.062 * sin(p * 2)
            + 0.263 * audit
            - 0.238 * reject
            + 0.159 * dry
            + 0.214 * back
            - 0.096 * count
            + 0.322 * bow,
        ),
    )
    key(
        "Pen case",
        Q(Y, 0.071 * breath + 0.092 * step * cos(p) + 0.154 * hit)
        @ Q(X, -0.068 - 0.139 * step - 0.181 * reject - 0.21 * kneel),
    )
    for s in sides:
        key(
            f"Temple.{s}",
            Q(
                X,
                0.041 * sin(p * 2 + s)
                + 0.163 * step
                - 0.22 * reject
                - 0.163 * hit
                + 0.179 * bow,
            )
            @ Q(Y, -s * (0.047 * breath + 0.134 * dry + 0.197 * hit)),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.036
                    + 0.028 * sin(p + s)
                    + 0.127 * step
                    + 0.107 * kneel
                    + 0.07 * hit
                ),
            )
            @ Q(X, -0.038 + 0.065 * cos(p + s) - 0.164 * step - 0.102 * reject),
        )
    # The inked wrist moves with the third field while she counts. On refusal
    # the finger leaves the roll and names the opponent beyond it.
    deform = ribbon(
        -0.067 * breath
        + 0.113 * step * cos(p)
        + 0.136 * draw
        - 0.28 * reject
        + 0.145 * dry
        - 0.156 * hit
        - 0.127 * count
        - 0.338 * kneel,
        0.047 * sin(2 * p)
        + 0.114 * audit
        - 0.099 * draw
        - 0.237 * reject
        + 0.197 * hit
        - 0.139 * sign,
        0.035 * breath + 0.117 * reject + 0.099 * dry,
    )
    for i, ((a, q), (b, r)) in enumerate(zip(guide, deform)):
        key(f"Page.{i}", r @ q.inverted(), b - a)
    key("Index", Q())
    for j in range(4):
        rate = (
            0.0002
            + 0.017 * (1 + sin(p * 2 + j))
            + 0.979 * cue(14 + 4 * j, 26 + 4 * j, 42 + j, 56 + 3 * j)
            + 0.741
            * beat(
                "Victory",
                0.11 + j * 0.069,
                0.239 + j * 0.08,
                0.529 + j * 0.051,
                0.703 + j * 0.061,
            )
            + 0.63 * hit
            + 0.537 * bow
        )
        b = rig.pose.bones[f"Exclusion.{j}"]
        b.scale = V((rate, rate, rate))
        b.keyframe_insert("scale", frame=round(t * counts[name]))

    def reach(s, goal, r):
        a, k, h = arms[s]
        start = chest + turn @ (a - chest)
        delta = goal - start
        target = goal - delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.74 + Y * 0.35 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", r, target - h)
        return target

    grip = (
        Q(
            Z,
            0.028 * breath
            + 0.092 * step * sin(p)
            - 0.173 * audit
            - 0.12 * draw
            + 0.087 * hit
            + 0.184 * sign,
        )
        @ Q(
            Y,
            0.052 * sin(p * 2)
            - 0.083 * draw
            + 0.147 * reject
            + 0.149 * hit
            - 0.16 * bow,
        )
        @ Q(
            X,
            0.029 * breath
            + 0.082 * step
            + 0.083 * draw
            - 0.217 * reject
            - 0.177 * hit
            - 0.218 * kneel,
        )
    )
    goal = right + V(
        (
            0.018 * breath
            + 0.042 * step
            + 0.023 * draw
            - 0.081 * reject
            + 0.083 * dry
            - 0.063 * hit
            + 0.034 * count
            + 0.079 * bow,
            -0.009 * breath
            + 0.026 * draw
            - 0.169 * reject
            - 0.081 * hit
            - 0.036 * count
            - 0.168 * kneel,
            0.011 * breath
            + 0.057 * step
            + 0.094 * audit
            + 0.144 * draw
            + 0.065 * reject
            - 0.035 * dry
            + 0.081 * hit
            + 0.267 * count
            - 0.221 * kneel,
        )
    )
    held = reach(1, goal, grip)
    q = Q(
        Z,
        0.069 * breath
        - 0.109 * audit
        - 0.483 * draw
        - 1.227 * reject
        + 0.192 * hit
        - 0.27 * sign
        - 0.11 * kneel,
    ) @ Q(
        Y,
        0.087 * breath
        - 0.184 * audit
        - 0.314 * draw
        - 0.123 * reject
        + 0.331 * back
        + 0.229 * kneel,
    )
    row = (
        0.607
        + 0.024 * breath
        - 0.038 * step
        - 0.292 * audit
        + 0.127 * draw
        - 0.396 * count
        + 0.303 * sign
        - 0.019 * kneel
    )
    sample = at(deform, row, 0.23 + 0.072 * breath + 0.32 * audit + 0.271 * sign, 0.033)
    tracked = held + grip @ (sample - right) - q @ (point - left)
    thrust = V((-0.207, -0.659, 1.422)) - 0.083 * Z * dry
    goal = tracked.lerp(thrust, reject) + V(
        (
            -0.172 * draw - 0.072 * dry - 0.157 * hit - 0.097 * kneel,
            -0.157 * draw - 0.127 * hit - 0.107 * count - 0.043 * kneel,
            0.033 * draw - 0.13 * hit - 0.131 * bow,
        )
    )
    reach(-1, goal, q)


bake(rig, tuple(counts.values()), pose)
