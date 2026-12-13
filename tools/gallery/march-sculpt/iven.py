"""Iven Slack • Rigger of the hospice bell. Blender 4.3 -- model.glb."""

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
    "Iven Slack", bpy.data.armatures.new("Bell Wardens")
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
rng = random.Random(37901)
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
    shoulder = V((s * 0.253, 0, 1.643))
    elbow = V((s * 0.386, -0.028, 1.296))
    wrist = V((-0.214, -0.287, 1.459)) if s < 0 else V((0.473, -0.283, 1.294))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
coil = arms[-1][2] + 0.072 * F
thumb = arms[1][2] + V((-0.029, -0.076, 0.059))
joint("Loop", thumb, thumb + 0.067 * Z, "Hand.1")
joint(
    "Earring",
    head + V((-0.113, -0.007, -0.023)),
    head + V((-0.131, -0.007, -0.077)),
    "Head",
)
for j in range(4):
    a = arms[1][2] + V((-0.024 + j * 0.021, -0.059, 0.002))
    joint(f"Signal.{j}", a, a - 0.083 * Y, "Hand.1")
# One closed line over the left shoulder. Both ends of the coil pass
# through the fist and the returning run lies down the back.
n = 24
drape = [
    coil,
    V((-0.222, -0.281, 1.612)),
    V((-0.231, -0.102, 1.731)),
    V((-0.236, 0.094, 1.728)),
    V((-0.238, 0.218, 1.568)),
    V((-0.261, 0.227, 1.292)),
    V((-0.323, 0.215, 1.082)),
    V((-0.346, 0.027, 0.911)),
    V((-0.321, -0.228, 0.928)),
    V((-0.284, -0.318, 1.104)),
    V((-0.235, -0.36, 1.301)),
    coil,
]


def sample(points, u):
    return path(points, u % 1)


line = [sample(drape, i / n) for i in range(n)]
for j, a in enumerate(line):
    joint(f"Rope.{j:02}", a, a + 0.029 * X, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Hemp and leather",
    Path(__file__).resolve().parents[3] / "site/infirmary/iven_slack.webp",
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
eye = finish("Brown eyes", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.069, 0.033, 0.018))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.357, 0.187, 0.071), 0.74, 0.333)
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


skin = finish("Salt skin", (0.311, 0.156, 0.093))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.018, 0.012, 0.008))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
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
    (-270, 46, -132, 74),
    (-242, 107, -98, 112),
    (-207, 143, -67, 149),
    (-173, 150, -39, 175),
    (-121, 170, -18, 195),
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


# Adapt the Reed Sisters face loft to the rigger’s young jaw, narrowed eyes and strong chin.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 6 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.18 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 0.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.04 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.22 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 7 * g(x - 37, z + 80, 31, 21) + 5 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Iven. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4092).normal(0.907, 0.061, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.394 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(156):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.645, 0.461, 0.372]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Rigger’s cheek", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Iven • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.5 + 26 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [(0.0088, 0.00196, eye), (0.0047, 0.0028, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00152, H, pearl)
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
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0027 * (1.1 - t),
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
    for i in [0]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 31, -102, 3), 0.005 * X, 0.002 * F, 0.0022 * Z, umber, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.019 * X, 0.002 * X, 0.01 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 156 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((5 if k else -6) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.532, 0.342, 0.261]) + grad * np.array(
    [-0.051, -0.093, -0.059]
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
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
# Thin cut beside the left eye; sunburn on cheeks, scant down over the jaw.
tube(
    lambda t: facepos(-133 + 41 * t, -34 - 29 * t + 2 * sin(9 * t), 1.7),
    lambda t: 0.0012 * sin(t * pi),
    H,
    scar,
    25,
)
for i in range(227):
    z = rand(-248, -137)
    x = rand(-0.921, 0.921) * section(z)[0]
    if z > -194 and abs(x) < 78:
        continue
    p = facepos(x, z, 1.1)
    arc([p, p + V((-0.0008 * x / 100, -0.001, -0.0016))], 0.00036, H, wood, 2, 3)
for s in sides:
    ear = pt(193 * s, -5, -69)
    arc(
        [
            ear + 0.022 * X * s + 0.013 * Z,
            ear + 0.021 * X * s - 0.004 * Y,
            ear + 0.022 * X * s - 0.014 * Z,
        ],
        0.0031,
        H,
        skin,
    )
    arc(
        [
            head + V((0.073 * s, 0.017, -0.073)),
            head + V((0.066 * s, -0.048, -0.163)),
            V((0.028 * s, -0.115, 1.718)),
        ],
        lambda t: 0.013 * (1 - 0.79 * t),
        torso,
        skin,
    )
w = group("Earring")
a = head + V((-0.113, -0.007, -0.023))
ring(a - 0.021 * X - 0.021 * Z, 0.023 * X + 0.006 * Y, 0.024 * Z, 0.0027, w, patina, 42)
bead(a, 0.0054, w, patina)
arc([a, a + 0.016 * X - 0.005 * Y], 0.0028, H, patina)


# A dark underlayer wraps the occiput and temples. Lay curls in offset
# rows with different twist, radius, length and highlights.
def dome(a, t, r=0):
    bottom = 110 * cos(a) + 19 * cos(2 * a) + 21
    z = bottom + (282 - bottom) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (p - head).normalized() * (0.009 + r)


grid(27, 78, lambda t, v: (dome(tau * v, t), H, (t, v)), hair)
warm = finish("Umber glints", (0.044, 0.029, 0.019), rough=0.88)
hair.roughness = 0.872
# Tousled waves follow a low side part. Break the silhouette with
# lighter single strands from the same follicle, tapering at either end.
for i in range(119):
    a = tau * i / 119
    h = rand(0.64, 0.98)
    phase = rand(-pi, pi)

    def lock(t):
        b = a + 0.391 * (1 - t) + 0.072 * sin(12 * t + phase)
        height = h * (1 - ease(t))
        p = dome(b, height, 0.004 + 0.006 * sin(13 * t + phase))
        return p + V(
            (
                0.006 * sin(11 * t + phase),
                0.004 * cos(14 * t + phase),
                -0.018 * t**4 + 0.004 * sin(13 * t + 0.3 * i),
            )
        )

    tube(
        lock,
        lambda t: 0.0066 * (0.34 + 0.84 * sin(pi * t) ** 0.61 - 0.24 * t),
        H,
        rng.choice([hair, soot, hair, warm]),
        21,
        5,
    )
    for k in (0, 1):
        tube(
            lambda t: lock(t)
            + 0.0055 * (lock(t) - head).normalized()
            + V((0.003 * k, 0.002 * sin(9 * t + i), 0.0013 * sin(7 * t + i))),
            lambda t: 0.0013 * (1 - 0.79 * t),
            H,
            whisker if i % 11 == 0 and k == 1 else warm,
            19,
            3,
        )
for i in range(29):
    a = (i - 14) * 0.097
    start = dome(a, 0.22)
    p = rand(0, tau)

    def wisps(t):
        r = 0.019 + 0.002 * sin(i)
        return start + V(
            (
                r * sin(6 * t + p),
                -0.013 * sin(t * pi) - 0.009,
                -t * (0.061 + 0.012 * cos(i)) + 0.012 * cos(7 * t + p),
            )
        )

    tube(
        wisps,
        lambda t: 0.0024 * (1 - 0.943 * t),
        H,
        rng.choice([hair, soot, warm]),
        23,
        5,
    )
for i in range(41):
    a = i * 2.399
    p = dome(a, 0.743)
    d = dome(a + 0.59, 0.917)
    arc(
        [p, p.lerp(d, 0.35) + 0.014 * Z, d, head + V((-0.019, 0.016, 0.154))],
        lambda t: 0.0054 * sin(pi * t),
        H,
        rng.choice([soot, warm, hair]),
        13,
        5,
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
        uv(304 + 16 * sin(tau * v), 675 - 81 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(353 + 13 * t, 471 + 19 * v)),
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


# Split rigger’s apron. Cross the suspenders behind the shoulder blades.
def belt(t, d):
    return V(
        (
            0.238 * sin(t * tau),
            -0.216 * cos(t * tau) - 0.025,
            1.201 + d + 0.018 * sin(t * tau),
        )
    )


leather_band(belt, lambda t: waist, 0.076)
buckle(belt(0.01, 0) + 0.012 * F, 0.037, waist, 0.038)
for s in sides:

    def shoulder(t, d):
        p = path(
            [
                V((0.198 * s, -0.162, 1.204)),
                V((0.17 * s, -0.196, 1.469)),
                V((0.196 * s, -0.124, 1.669)),
                V((0.222 * s, 0.028, 1.743)),
                V((0.186 * s, 0.142, 1.629)),
                V((0.018 * s, 0.208 + 0.009 * s, 1.419)),
                V((-0.154 * s, 0.164, 1.213)),
            ],
            t,
        )
        return p + d * X

    leather_band(
        shoulder, lambda t: mix("Root", "Chest", ease(min(t, 1 - t) * 6)), 0.065
    )
    buckle(shoulder(0.231, 0) + 0.008 * F, 0.04 * s, torso, 0.034)

    def flap(t, v):
        a = (0.056 * (1 - t) + 1.244 * v) * s
        w = 0.307 - 0.062 * t
        return V(
            (
                w * sin(a),
                -(0.25 + 0.062 * (1 - t) + 0.009 * sin(9 * a)) * cos(a) - 0.017,
                0.655 + 0.551 * t + 0.097 * (1 - t) * v,
            )
        )

    def apron(t):
        return mix(f"Apron.{s}", "Root", ease((t - 0.677) * 3.1))

    grid(
        29,
        26,
        lambda t, v: (flap(t, v), apron(t), uv(267 + 47 * v, 681 - 95 * t)),
        panel,
    )
    for v in [0, 1]:
        tube(lambda t: flap(t, v), 0.005, apron, leather, 31)
    stitch(lambda v: flap(0.036, v) + 0.004 * F, apron(0.036), pale, 26)
    tube(lambda v: flap(0, v), 0.004, apron(0), tar, 32)
    for i in range(3):
        bead(flap(0.899, 0.214 + i * 0.207) + 0.007 * F, 0.008, apron(0.89), brass)
    textile(
        V((s * 0.238, -0.011, 1.684)),
        0.101 * X,
        0.147 * Y,
        0.067 * Z,
        torso,
        (358, 631),
        29,
        15,
    )
    # Work shirt, raised split collar and gilt points.
    arc(
        [
            V((0.046 * s, -0.229, 1.474)),
            V((0.102 * s, -0.169, 1.616)),
            V((0.119 * s, -0.073, 1.739)),
            V((0.096 * s, 0.087, 1.749)),
            V((0, 0.107, 1.735)),
        ],
        0.023,
        torso,
        panel,
        26,
        10,
        sampled(297, 418, 16, 27),
    )

    def bib(t, v):
        return V(
            (
                s * 0.183 * t * (1 + 0.18 * v),
                -0.248 + 0.066 * t * t + 0.016 * v,
                1.249 + 0.212 * v + 0.017 * sin(4 * t),
            )
        )

    grid(
        19,
        12,
        lambda t, v: (bib(t, v), torso, uv(271 + 66 * t, 646 - 56 * v)),
        panel,
        s > 0,
    )
    tube(lambda t: bib(t, 1), 0.0049, torso, leather, 26)
    stitch(lambda t: bib(t, 0.932) + 0.004 * F, torso, hemp, 28)
    bead(bib(0.899, 0.91) + 0.006 * F, 0.007, torso, brass)


# Open neck and padded leather seams.
def bib_neck(t, v):
    a = 0.473 + v * (tau - 0.946)
    return V(
        (
            (0.116 + 0.026 * t) * sin(a),
            -(0.119 + 0.018 * t) * cos(a) - 0.026,
            1.631 + 0.117 * t - 0.096 * cos(a) * (1 - t),
        )
    )


grid(
    18,
    66,
    lambda t, v: (bib_neck(t, v), torso, uv(307 + 12 * cos(21 * v), 422 + 16 * t)),
    panel,
)
for v in (0, 1):
    tube(lambda t: bib_neck(t, v), 0.004, torso, leather, 18)
tube(lambda v: bib_neck(1, v), 0.004, torso, leather, 64)
stitch(lambda v: bib_neck(0.94, v) + 0.004 * Z, torso, hemp, 67)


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

    limit = 0.711 if upper.startswith("Arm") else 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
    if limit < 1:
        grid(
            16,
            29,
            lambda u, v: (
                point(limit + u * (1 - limit), v),
                weights(limit + u * (1 - limit)),
                (u, v),
            ),
            skin,
        )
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
        lambda u, v: uv(279 + 12 * sin(tau * v), 626 + 51 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(371 + 14 * sin(tau * v), 666 - u * 58)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (368, 638))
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
        [0.091, 0.108, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
        lambda u, v: uv(
            27 + 15 * sin(tau * v),
            454 + 86 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (26, 487))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(12, 473 if i < 0.55 else 519, 14, 17),
        )
    # Rolled sleeve over bare forearms.
    w = group(f"Hand.{s}")
    axis = (h - k).normalized()
    tube(
        lambda v: sleeve(0.697, v),
        0.014,
        sw(0.697),
        panel,
        34,
        8,
        sampled(23, 456, 17, 42),
    )
    tube(lambda v: sleeve(0.723, v), 0.009, sw(0.723), hemp, 34)
    oval(h, 0.047 * X, 0.046 * Y, 0.049 * Z, skin, w, 17, 13)
    for i in (0.742, 0.783):
        tube(lambda t: leg(i, t), 0.006, lw(i), leather, 32)
    for i in range(6):
        p = leg(0.782 + 0.026 * i, 0.5) + 0.007 * F
        for j in sides:
            bead(p + 0.038 * X * j, 0.005, lw(0.856), brass)
            arc(
                [
                    p + 0.041 * X * j,
                    p + 0.013 * F - 0.012 * Z,
                    p - 0.024 * Z - 0.041 * X * j,
                ],
                0.003,
                lw(0.856),
                tar,
                6,
            )
w = group("Hand.-1")
c = coil
oval(c + 0.034 * Y - 0.018 * X, 0.061 * X, 0.057 * Y, 0.061 * Z, skin, w)
for j in range(4):
    p = c + (j - 1.5) * 0.026 * Z
    finger = [
        p + V((-0.053, 0.021, 0.002)),
        p + V((-0.051, -0.035, 0.005)),
        p + V((-0.012, -0.057, -0.001)),
        p + V((0.032, -0.047, -0.003)),
        p + V((0.042, -0.012, -0.004)),
    ]
    arc(finger, lambda t: 0.015 - 0.004 * t, w, skin, 15, 9)
    oval(finger[3] + 0.009 * F, 0.008 * X, 0.002 * F, 0.007 * Z, blush, w)
    arc([finger[1] + 0.012 * F + i * 0.009 * Z for i in sides], 0.00081, w, blush, 3)
arc(
    [
        c + 0.048 * Y,
        c + 0.055 * X + 0.029 * Y + 0.022 * Z,
        c + 0.058 * X - 0.028 * Y + 0.045 * Z,
        c + 0.021 * X - 0.046 * Y + 0.059 * Z,
    ],
    0.016,
    w,
    skin,
    18,
)
# Copper loop rests on the free thumb. Four separate finger joints
# open in order as he releases the tower watch.
w = group("Hand.1")
p = arms[1][2]
oval(p + 0.049 * F, 0.054 * X, 0.061 * F, 0.026 * Z, skin, w, 21, 13)
arc(
    [
        p + 0.023 * F,
        p + V((-0.046, -0.054, 0.026)),
        thumb,
        thumb + V((0.011, -0.018, 0.008)),
    ],
    0.015,
    w,
    skin,
)
for j in range(4):
    a = p + V((-0.024 + j * 0.021, -0.059, 0.002))
    b = a + V((0.006 * j, -0.039, 0.006))
    c = b + V((0.005, -0.027, 0.019))
    d = c + V((-0.002, -0.017, 0.018 - 0.003 * j))
    w = group(f"Signal.{j}")
    arc([a, b, c, d], lambda t: 0.012 - 0.003 * t, w, skin, 15, 9)
    bead(d, 0.0092, w, skin)
    oval(d + 0.008 * F, 0.005 * X, 0.002 * Y, 0.005 * Z, blush, w)

w = group("Loop")
c = thumb + V((0.041, -0.014, 0.049))
ring(c, 0.058 * X, 0.065 * Z, 0.006, w, patina, 41, 9)
ring(c, 0.051 * X, 0.058 * Z, 0.0017, w, brass, 41)
for j in range(7):
    a = 0.166 * (j - 3)
    bead(c + 0.058 * sin(a) * X + 0.065 * cos(a) * Z, 0.0069, w, brass)


# Three laid lines. The fine ochre strand spirals round each hemp core,
# spacing out over the shoulder and compressing where he holds it.
def rw(t):
    q = t * n
    return mix(f"Rope.{int(q)%n:02}", f"Rope.{(int(q)+1)%n:02}", q - int(q))


for i in (-1, 0, 1):

    def run(t):
        centre = sample(drape, t)
        spread = 0.024 + 0.029 * sin(pi * t) ** 2
        return centre + i * spread * X + 0.012 * cos(i * 3 + t * 11) * Y

    tube(run, 0.017, rw, hemp, 144, 9)

    def plait(t, angle):
        a = (run(t + 0.0001) - run(t - 0.0001)).normalized()
        v = a.cross(X).normalized()
        u = v.cross(a)
        b = angle + tau * (t * 28 + i * 0.201)
        return run(t) + 0.014 * (cos(b) * u + sin(b) * v)

    for j in range(3):
        tube(
            lambda t: plait(t, j * tau / 3),
            0.0052,
            rw,
            pale if j != 1 else hemp,
            196,
            4,
        )
    for v in [0.823, 0.838, 0.853]:
        ring(run(v), X * 0.018, Y * 0.018, 0.004, rw(v), leather, 13)
mesh.finish("The second beat")
counts = dict(Idle=116, Move=46, Attack=76, Hit=21, Victory=98, Yield=79)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    step = float(name == "Move")
    brace = cue(1, 12, 14, 29)
    lift = cue(11, 23, 25, 36)
    show = cue(25, 36, 36.01, 58)
    settle = cue(36, 45, 49, 76)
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
        + 0.204 * brace
        - 0.291 * show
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
            0.154
            - 0.088 * breath
            + 0.261 * brace
            + 0.193 * show
            - 0.417 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.061
            + 0.054 * sin(p * 2)
            + 0.213 * brace
            - 0.187 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    key(
        "Earring",
        Q(X, 0.11 * breath + 0.348 * step + 0.279 * hit - 0.18 * show)
        @ Q(Y, 0.141 * sin(2 * p) + 0.259 * brace),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Apron.{s}",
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
                    -0.012 * breath - 0.034 * brace - 0.04 * show - 0.034 * hit,
                    -0.028 * step * cos(p) - 0.045 * brace - 0.088 * show - 0.099 * bow,
                    0.007 * breath
                    + 0.012 * step
                    + 0.059 * lift
                    - 0.109 * show
                    + 0.057 * hit
                    - 0.079 * kneel
                    + 0.044 * salute,
                )
            )
            rotation = Q(
                Y, 0.032 * breath - 0.081 * brace - 0.113 * hit - 0.128 * kneel
            ) @ Q(X, 0.062 * step - 0.18 * show + 0.167 * bow)
        else:
            move = V(
                (
                    0.022 * breath
                    + 0.113 * lift
                    - 0.25 * show
                    - 0.187 * brace
                    - 0.17 * search
                    + 0.091 * hit
                    - 0.051 * kneel,
                    -0.07 * step * cos(p)
                    - 0.014 * breath
                    - 0.092 * lift
                    - 0.321 * show
                    - 0.097 * settle
                    - 0.119 * salute
                    - 0.131 * bow,
                    0.024 * breath
                    + 0.07 * step
                    + 0.164 * brace
                    + 0.273 * lift
                    + 0.061 * show
                    - 0.063 * settle
                    + 0.167 * hit
                    + 0.529 * salute
                    - 0.192 * kneel,
                )
            )
            rotation = Q(
                X,
                0.093 * breath
                - 0.123 * brace
                - 0.187 * lift
                + 0.31 * show
                - 0.294 * hit
                + 0.3 * bow,
            ) @ Q(Y, -0.11 * breath + 0.273 * search - 0.133 * show)
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            grasp = target + rotation @ (coil - h)
            hilift = grasp - coil
            # Spline through moving hand and shoulder. Delay the bottom
            # of the loop by a beat to let its weight settle.
            poses = [grasp]
            for i, rest in enumerate(drape[1:-1]):
                if i <= 3:
                    pos = chest + turn @ (rest - chest)
                elif i <= 7:
                    pos = rest + V(
                        (
                            -0.044 * step * sin(p) - 0.05 * hit,
                            -0.047 * step * cos(p)
                            + 0.17 * show
                            - 0.063 * settle
                            - 0.054 * hit,
                            0.057 * lift - 0.055 * settle,
                        )
                    )
                else:
                    pos = rest + hilift * (0.38 + 0.236 * (i - 8)) - 0.037 * F * settle
                poses.append(pos)
            poses.append(grasp)
            for j, c in enumerate(line):
                u = j / n

                def tangent(seq):
                    return (
                        sample(seq, u + 0.013) - sample(seq, u - 0.013)
                    ).normalized()

                key(
                    f"Rope.{j:02}",
                    tangent(drape).rotation_difference(tangent(poses)),
                    sample(poses, u) - c,
                )
    key(
        "Loop",
        Q(Z, 0.084 * breath + 0.249 * brace - 0.17 * show + 0.332 * search)
        @ Q(X, 0.142 * sin(2 * p) + 0.217 * lift - 0.187 * settle),
    )
    for i in range(4):
        opening = cue(19 + i, 29 + i, 43 + i, 52 + i) + salute
        curl = (
            0.83
            + 0.064 * sin(p + i * 0.34)
            + 0.149 * brace
            + 0.198 * hit
            - 0.91 * opening
        )
        key(f"Signal.{i}", Q(X, -curl) @ Q(Z, (i - 1.5) * (0.063 + 0.126 * opening)))


bake(rig, tuple(counts.values()), pose)
