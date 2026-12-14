"""Tor Vannic • Defector of Dawn. Blender 4.3 -- model.glb."""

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
    "Tor Vannic", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(76117)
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
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
handle = arms[-1][2] - 0.067 * Z + 0.029 * F
joint("Spanner", handle, handle + 0.263 * F - 0.253 * Z, "Hand.-1")
joint("Beam", V((0, -0.341, 1.241)), V((0, -0.744, 1.241)), "Root")
for s in sides:
    a = V((s * 0.198, 0.163, 1.553))
    joint(f"Shutter.{s}", a, a + 0.281 * s * X, "Chest")
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.077 * Z, f"Hand.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "Scorched vestments",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/tor-vannic-defector-of-dawn-v1.png",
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
eye = finish("Unlit eye", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 587, 1 - y / 880)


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


skin = finish("Salt skin", (0.254, 0.138, 0.091))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000519


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 121, -98, 112),
    (-207, 149, -67, 149),
    (-173, 154, -39, 175),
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


# Adapt the Reed Sisters face loft to the engineer’s split chin and deep scowl.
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
    f += 21 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 46 * g(x, z + 38, 25, 52)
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


# Fit a separate complexion atlas to Tor. Fine pores and liver spots wrap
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


tone = np.random.default_rng(8811).normal(0.907, 0.061, (D, W))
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
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.67 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.574, 0.421, 0.347]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Tor • cheeks", width=W, height=D)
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
sun = finish("Borrowed dawn", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Cold heart", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.5 + 26 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0082, 0.00196, eye if s > 0 else sun),
        (0.0037, 0.0028, sable if s > 0 else spark),
    ]:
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
    for i in range(33):
        x = 16 + i * 3.51
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0026 * (1.021 - t),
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
    ear = pt(s * 186, -7, -54)
    oval(ear, 0.016 * X, 0.019 * Y, 0.036 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.014, Z * 0.028 + 0.005 * Y, 0.0057, H, skin)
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
rgba[:, :, :3] = np.array([0.476, 0.327, 0.279]) + grad * np.array(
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
# The beard breaks into iron-grey at the edge of the jaw.
silver = finish("Iron filings", (0.108, 0.093, 0.087), rough=0.892)
for s in sides:
    for i in range(411):
        x = rand(-0.061, 0.98)
        z = rand(-265, -218 + 164 * abs(x) ** 1.81)
        w = section(z)[0]
        q = facepos(s * x * w, z, 1.4)
        arc(
            [
                q,
                q + 0.0016 * s * X + 0.003 * F - 0.005 * Z,
                q + 0.0033 * F + rand(-0.004, 0.005) * s * X - rand(0.006, 0.017) * Z,
            ],
            lambda t: 0.0023 * (1.022 - t),
            H,
            rng.choice([hair, soot, hair, silver, tar]),
            6,
            4,
        )
    for i in range(69):
        x = rand(4, 81)
        z = -126 - 26 * (x / 81) ** 2 + rand(-12, 3)
        tube(
            lambda t: facepos(
                s * (x + 28 * t), z - 21 * t - 6 * t * (x / 81), 3 + 11 * sin(t * pi)
            ),
            lambda t: 0.0021 * (1.126 - t),
            H,
            rng.choice([hair, hair, tar, silver]),
            8,
            5,
        )
    for i in range(32):
        x = rand(73, 95)
        z = -159 + rand(-13, 7)
        tube(
            lambda t: facepos(s * (x + 9 * t), z - 54 * t, 2 + 13 * sin(t * pi)),
            lambda t: 0.0026 * (1.1 - t),
            H,
            rng.choice([tar, hair, soot]),
            8,
            5,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (9 + 99 * t), 86 + 15 * j + 8 * sin(pi * t * 1.32), 0.58
            ),
            lambda t: 0.00064 * sin(pi * t),
            H,
            blush,
            25,
            4,
        )


# A dark underlayer wraps the occiput and temples. Lay curls in offset
# rows with different twist, radius, length and highlights.
def dome(a, t, r=0):
    bottom = 142 * cos(a) + 23 * cos(2 * a) + 14
    z = bottom + (282 - bottom) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (p - head).normalized() * (0.009 + r)


grid(27, 78, lambda t, v: (dome(tau * v, t), H, (t, v)), hair)
warm = finish("Umber glints", (0.064, 0.057, 0.054), rough=0.88)
hair.roughness = 0.872
# Tousled waves follow a low side part. Break the silhouette with
# lighter single strands from the same follicle, tapering at either end.
for i in range(119):
    a = tau * i / 119
    h = rand(0.64, 0.98)
    phase = rand(-pi, pi)

    def lock(t):
        b = a + 0.731 * (1 - t) + 0.072 * sin(12 * t + phase)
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
                -t * (0.042 + 0.017 * cos(i)) + 0.012 * cos(7 * t + p),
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
        uv(245 + 17 * sin(tau * v), 317 - 129 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(235 + 26 * t, 383 + 14 * v)),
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


iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
# Charred split tabard and deep lapped collar.
for s in sides:

    def flap(t, v):
        h = (
            0.616 * t
            + (0.024 * sin(11 * v) + 0.014 * sin(67 * v) + 0.018 * cos(37 * v)) * t**6
        )
        a = s * (v * 3.121 + 0.063 * t - 0.041)
        return V(
            (
                (0.251 + 0.133 * t + 0.011 * sin(21 * v + t * 10)) * sin(a),
                -0.014 - (0.219 + 0.04 * t + 0.012 * sin(28 * v - 4 * t)) * cos(a),
                1.145 - h + 0.037 * s * t,
            )
        )

    def fw(t):
        return mix("Hem", f"Apron.{s}", ease(t / 0.471))

    grid(
        29, 97, lambda t, v: (flap(t, v), fw(t), uv(229 + 46 * v, 394 + 186 * t)), panel
    )
    for j in (0, 0.061, 0.756, 0.972):
        tube(lambda t: flap(t, j), 0.003, fw, leather, 32, 6)
    for j in range(46):
        v = rand(0.007, 0.981)
        a = flap(1, v)
        arc(
            [a, a + 0.007 * F - 0.014 * Z, a + 0.012 * Y - rand(0.022, 0.067) * Z],
            lambda t: 0.004 * (1.027 - t),
            fw(1),
            leather,
            6,
            4,
        )
    for j in range(8):
        t = (j + 1) / 10
        bead(flap(t, 0.045) + 0.003 * F, 0.006, fw(t), brass)

    def raised(t, v):
        a = s * (0.111 + v * 3.032 + 0.101 * t)
        return V(
            (
                (0.107 + 0.031 * t) * sin(a),
                -(0.113 + 0.026 * t) * cos(a) - 0.014,
                1.607 + 0.122 * t + 0.065 * v + 0.042 * sin(pi * v) * t,
            )
        )

    grid(
        12,
        32,
        lambda t, v: (raised(t, v), torso, uv(309 + 13 * v, 172 - 22 * t)),
        panel,
    )
    tube(lambda v: raised(1, v), 0.005, torso, leather, 34, 6)
# Rear ladder of crossed belts supports the separated arcs.
for s in sides:

    def shoulder(t, v):
        return (
            path(
                [
                    V((0.098 * s, -0.229, 1.391)),
                    V((0.169 * s, -0.202, 1.55)),
                    V((0.211 * s, -0.107, 1.661)),
                    V((0.194 * s, 0.019, 1.709)),
                    V((0.186 * s, 0.145, 1.581)),
                    V((0.079 * s, 0.19, 1.463)),
                    V((-0.149 * s, 0.146, 1.268)),
                ],
                t,
            )
            + X * v
        )

    leather_band(shoulder, lambda t: torso, 0.059)
    for t in [0.096, 0.381, 0.687, 0.89]:
        p = shoulder(t, 0)
        buckle(p + (0.011 * F if t < 0.5 else 0.013 * Y), s * 0.241, torso, 0.033)
    p = shoulder(0.249, 0) + 0.022 * F
    n = V((s * 0.367, 0, 0.93))
    arc([p - 0.182 * n, p + 0.164 * n], 0.017, torso, iron, 9, 12)
    arc([p - 0.097 * n, p + 0.106 * n], 0.024, torso, brass, 11, 11)
    for t in [0.143, 0.067, -0.052, -0.098]:
        ring(p + t * n, 0.026 * Y, 0.026 * Y.cross(n), 0.004, torso, edge, 19)
    for j in range(2):

        def sash(t, v):
            a = t * tau
            return V(
                (
                    0.245 * sin(a),
                    -0.018 - 0.206 * cos(a),
                    1.098 + j * 0.068 + 0.056 * s * sin(a) + v,
                )
            )

        if s == 1 - j * 2:
            leather_band(sash, lambda t: waist, 0.061)
            buckle(sash(0.059 * s, 0) + 0.012 * F, -s * 0.17, waist, 0.032)
# His off switch sits under the lapped collar. The lever is open.
p = V((0, -0.196, 1.578))
arc([p - 0.062 * Y, p + 0.034 * Y], 0.015, torso, iron, 5, 9)
ring(p - 0.018 * Y, 0.031 * X, 0.031 * Z, 0.006, torso, brass, 29)
arc([p - 0.018 * Y, p - 0.046 * Y - 0.019 * X + 0.021 * Z], 0.006, torso, edge, 6, 8)
bead(p - 0.046 * Y - 0.019 * X + 0.021 * Z, 0.008, torso, iron)
for j in range(3):
    arc(
        [p - 0.031 * X, p - 0.092 * Z - (0.053 + 0.009 * j) * Y, p + 0.061 * X],
        0.002,
        torso,
        brass,
        23,
        5,
    )

# Three rigid separated rails, drilled through and pegged to an axle.
for s in sides:
    w = group(f"Shutter.{s}")
    axle = V((s * 0.198, 0.163, 1.553))
    arc([axle - 0.071 * Y, axle + 0.063 * Y], 0.046, torso, iron, 9, 14)
    ring(axle + 0.059 * Y, 0.047 * X, 0.047 * Z, 0.007, w, brass, 32)

    def radius(a):
        return V((s * sin(a), 0, cos(a)))

    def point(a, r, v=0):
        return (
            V(((0.145 if s > 0 else 0.193) * s, 0.21, 1.489 + 0.057 * s))
            + radius(a) * r
            + v * Y
        )

    a0 = 0.18 if s > 0 else 0.386
    arc([axle, point(a0 + 0.767, 0.344)], 0.024, w, brass, 14, 11)
    for j in range(3):
        a = a0 + j * 0.484

        def plate(t, v):
            return point(a + 0.429 * t, 0.319 + v * 0.059)

        for side in sides:
            grid(
                14,
                4,
                lambda t, v: (
                    plate(t, v) + 0.025 * side * Y,
                    w,
                    uv(185 + 16 * t, 216 + 14 * v),
                ),
                panel,
            )
            for v in [0, 1]:
                tube(lambda t: plate(t, v) + 0.025 * side * Y, 0.0039, w, edge, 18, 6)
            for v in [0.207, 0.81]:
                tube(lambda t: plate(t, v) + 0.025 * side * Y, 0.0025, w, brass, 18, 5)
            for t in [0.13, 0.87]:
                for v in [0.277, 0.723]:
                    p = plate(t, v) + 0.026 * side * Y
                    bead(p, 0.006, w, iron)
                    ring(p, 0.007 * X, 0.007 * Z, 0.0019, w, brass, 14)
        for v in [0, 1]:
            grid(
                14,
                4,
                lambda t, k: (plate(t, v) + 0.05 * (k - 0.5) * Y, w, (t, k)),
                iron,
            )
            grid(
                3,
                4,
                lambda t, k: (plate(v, t) + 0.05 * (k - 0.5) * Y, w, (t, k)),
                brass,
            )
        if j < 2:
            arc([plate(0.831, 0.5), point(a + 0.559, 0.349)], 0.011, w, iron, 7, 8)
            pin = plate(0.944, 0.5)
            arc([pin + 0.039 * Y, pin - 0.039 * Y], 0.012, w, edge, 4, 9)
            ring(pin - 0.038 * Y, 0.014 * X, 0.014 * Z, 0.005, w, brass)
        for t in [0.17, 0.33, 0.47, 0.607, 0.761]:
            p = plate(t, 0.501)
            arc([p - 0.029 * Y, p + 0.029 * Y], 0.005, w, tar, 5, 7)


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

    limit = 1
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 642 + 109 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 804 - 40 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (209, 769))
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
        [0.089, 0.098, 0.094, 0.078, 0.084, 0.077, 0.073, 0.062, 0.039],
        lambda u, v: uv(
            408 + 15 * sin(tau * v),
            264 + 157 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (366, 223))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(407, 261 if i < 0.55 else 402, 14, 17),
        )

    for i in range(13):
        t = 0.531 + 0.033 * i
        tube(
            lambda v: sleeve(t + 0.036 * v, v),
            0.006,
            sw(t),
            leather if i % 3 else iron,
            32,
            7,
        )
        for v in [0.311, 0.369]:
            bead(sleeve(t + 0.036 * v, v), 0.0057, sw(t), brass)
    for t in [0.147, 0.372, 0.96]:
        for j in [0, 1]:
            tube(
                lambda v: sleeve(t + 0.018 * j, v),
                0.008,
                sw(t),
                iron if j == 0 else brass,
                33,
            )
        buckle(sleeve(t, 0.43) + 0.012 * F, 0.187 * s, sw(t), 0.019)
    for i in range(12):
        t = 0.57 + i * 0.031
        tube(
            lambda v: leg(t - 0.031 * v, v),
            0.006,
            lw(t),
            leather if i % 3 else iron,
            32,
        )
    buckle(leg(0.847, 0.5) + 0.019 * F, 0, lw(0.847), 0.042)
    for i in range(4):
        bead(leg(0.689 + 0.039 * i, 0.492), 0.006, lw(0.813), brass)

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h - 0.037 * Z, 0.041 * X, 0.053 * Y, 0.071 * Z, skin, w, 19, 13)
    oval(h, 0.046 * X, 0.049 * Y, 0.047 * Z, skin, w, 17, 13)
    for j in range(4):
        origin = h + 0.026 * s * X + (0.039 - 0.023 * j) * F - (0.044 + j * 0.007) * Z
        if s < 0:
            origin = (
                h + 0.027 * s * X + (0.039 - 0.024 * j) * F - (0.043 + 0.014 * j) * Z
            )
            seq = [
                origin,
                origin - 0.033 * Z - 0.003 * s * X,
                origin - 0.052 * Z - 0.039 * s * X,
                origin - 0.038 * Z - 0.061 * s * X,
                origin - 0.016 * Z - 0.058 * s * X,
            ]
        else:
            seq = [
                origin,
                origin - 0.041 * Z,
                origin - (0.081 - 0.004 * j) * Z - 0.014 * X,
                origin - (0.11 - 0.006 * j) * Z - 0.033 * X,
            ]
        arc(seq, lambda t: 0.013 - 0.004 * t, w, skin, 14, 7)
        for k in seq[1:]:
            oval(k, 0.011 * X, 0.012 * Y, 0.012 * Z, skin, w)
        oval(seq[-1] - 0.005 * s * X, 0.008 * X, 0.006 * Y, 0.008 * Z, blush, w)
        arc(
            [origin, origin + 0.025 * Z - 0.004 * X * s, h + 0.036 * X * s],
            0.002,
            w,
            blush,
            8,
            5,
        )
    w = group(f"Thumb.{s}")
    p = h + 0.049 * F - 0.04 * Z
    seq = [
        h + 0.029 * F - 0.014 * Z,
        p,
        p - 0.026 * s * X - 0.026 * Z,
        p - (0.044 if s > 0 else 0.012) * s * X - 0.047 * Z,
    ]
    arc(seq, lambda t: 0.019 - 0.007 * t, w, skin, 16, 9)
    oval(seq[-1], 0.013 * X, 0.012 * Y, 0.012 * Z, skin, w)

w = group("Spanner")
u = (F * 0.803 - Z * 0.596).normalized()
normal = Q(u, -1.033) @ X
r = u.cross(normal)
arc([handle - 0.131 * u, handle + 0.281 * u], 0.017, w, iron, 9, 10)
for s in sides:
    arc(
        [
            handle + 0.016 * s * normal + 0.066 * u,
            handle + 0.016 * s * normal + 0.241 * u,
        ],
        0.003,
        w,
        edge,
        7,
        6,
    )
ring(handle - 0.142 * u, 0.019 * r, 0.024 * u, 0.009, w, iron, 23)
p = handle + 0.274 * u
for s in sides:
    seq = [
        p - 0.017 * u,
        p + 0.042 * r * s + 0.012 * u,
        p + 0.057 * s * r + 0.055 * u,
        p + 0.041 * s * r + 0.127 * u,
        p + 0.029 * s * r + 0.107 * u,
        p + 0.029 * s * r + 0.058 * u,
        p + 0.026 * u,
    ]
    for j in sides:
        grid(
            6,
            7,
            lambda t, v: (
                path(seq, t).lerp(p + 0.022 * u + 0.035 * s * r, v)
                + 0.017 * j * normal,
                w,
                (t, v),
            ),
            iron,
        )
        arc([q + 0.017 * j * normal for q in seq], 0.003, w, edge, 23, 5)
    for a, b in zip(seq, seq[1:]):
        grid(
            2,
            2,
            lambda t, v: (a.lerp(b, t) + 0.034 * (v - 0.5) * normal, w, (t, v)),
            iron,
        )
    for i in range(5):
        arc(
            [
                p - 0.011 * u + 0.013 * i * r - 0.026 * r - 0.019 * normal,
                p + 0.017 * u + 0.013 * i * r - 0.026 * r - 0.019 * normal,
            ],
            0.003,
            w,
            edge,
            6,
            5,
        )
w = group("Beam")
a = V((0, -0.341, 1.241))
for i in range(3):
    arc(
        [
            a,
            a + F * 0.727 + 0.067 * X * (i - 1),
            a + F * 1.87 + 0.079 * X * (i - 1) - 0.161 * Z,
            a + F * 2.126 - 0.243 * Z,
        ],
        lambda t: 0.017 * (1.19 - t),
        w,
        spark if i == 1 else sun,
        21,
        6,
    )
for i in range(6):
    p = a + F * (1.937 + 0.021 * i) - 0.16 * Z
    r = 0.174 - i * 0.024
    tube(
        lambda t: p + r * (X * cos(4 * t + i) + Z * sin(4 * t + i)),
        0.006,
        w,
        sun,
        23,
        5,
    )
mesh.finish("The first failed restoration")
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
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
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
        0.051
        + 0.039 * breath
        + 0.109 * step * cos(p)
        - 0.301 * inhale
        + 0.141 * vent
        - 0.214 * hit
        - 0.248 * trace,
    ) @ Q(
        X,
        0.051
        + 0.03 * cos(p)
        + 0.055 * step
        - 0.114 * inhale
        + 0.326 * vent
        - 0.214 * hit
        + 0.195 * back
        - 0.133 * trace
        + 0.393 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.134
            + 0.189 * breath
            - 0.368 * inhale
            - 0.219 * vent
            + 0.173 * hit
            - 0.393 * trace,
        )
        @ Q(
            X,
            -0.069
            + 0.053 * cos(p)
            - 0.217 * inhale
            + 0.119 * vent
            - 0.227 * trace
            + 0.278 * bow,
        ),
    )
    key(
        "Spanner",
        Q(
            X,
            0.048 * breath
            + 0.091 * step
            - 0.211 * inhale
            + 0.063 * vent
            + 0.061 * hit
            + 0.084 * trace
            - 0.116 * kneel,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.031 * breath
                - 0.314 * step * max(0, cos(p) * s)
                - 0.231 * vent
                - 0.043 * hit
                - 0.107 * trace
                - 0.234 * kneel,
            )
            @ Q(Y, -s * (0.031 + 0.039 * step + 0.061 * inhale + 0.077 * hit)),
        )
    key("Beam", Q(), -offset.z * Z)
    b = rig.pose.bones["Beam"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(37, 49, 49.01, 64))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        ready = cue(5 + 3 * s, 21 + 5 * s, 31 + 2 * s, 49)
        key(
            f"Shutter.{s}",
            Q(
                Y,
                s
                * (
                    -0.027
                    + 0.061 * breath
                    + 0.033 * step * cos(p)
                    + 0.412 * ready
                    - 0.678 * vent
                    + 0.113 * recover
                    + 0.261 * hit
                    + 0.311 * trace
                    - 0.331 * kneel
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y, 0.124 + 0.093 * breath + 0.263 * ready - 0.176 * vent + 0.281 * trace
            ) @ Q(
                X,
                0.059
                + 0.069 * breath
                - 0.113 * step * sin(p)
                - 1.861 * ready
                - 0.173 * vent
                - 0.373 * hit
                - 0.176 * kneel
                - 1.231 * trace,
            )
            disp = V(
                (
                    -0.047 * breath
                    - 0.069 * step
                    + 0.084 * ready
                    + 0.201 * vent
                    - 0.166 * hit
                    + 0.241 * trace,
                    -0.034 * breath
                    - 0.211 * step * cos(p)
                    - 0.281 * ready
                    - 0.621 * vent
                    + 0.073 * hit
                    - 0.246 * kneel
                    - 0.216 * trace,
                    0.041 * breath
                    + 0.071 * step
                    + 0.682 * ready
                    + 0.304 * vent
                    + 0.191 * hit
                    - 0.073 * back
                    + 0.603 * trace
                    - 0.056 * kneel,
                )
            )
        else:
            hand = Q(
                Y, -0.091 - 0.061 * breath - 0.231 * ready - 0.191 * vent + 0.071 * hit
            ) @ Q(
                X,
                0.087 * breath
                - 0.199 * step * sin(p)
                - 0.512 * ready
                - 1.051 * vent
                - 0.392 * trace
                - 0.267 * hit
                - 0.109 * kneel,
            )
            disp = V(
                (
                    0.041 * breath
                    + 0.03 * step
                    - 0.078 * ready
                    + 0.153 * vent
                    - 0.19 * hit
                    - 0.311 * trace,
                    -0.031 * breath
                    + 0.181 * step * cos(p)
                    - 0.131 * ready
                    - 0.482 * vent
                    - 0.117 * hit
                    - 0.203 * trace
                    - 0.337 * kneel,
                    0.024 * breath
                    + 0.044 * step
                    + 0.261 * ready
                    + 0.484 * vent
                    + 0.291 * hit
                    + 0.581 * trace
                    - 0.021 * kneel,
                )
            )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.57 * Y - 0.558 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.194 * sin(p)
                + 0.242 * step * cos(p)
                - 0.416 * ready
                + 0.189 * vent
                + 0.297 * hit
                - 0.302 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
