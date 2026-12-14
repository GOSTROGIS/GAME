"""Leto Fain • Custodian of the Six Quiet Records. Blender 4.3 -- model.glb."""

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
    "Leto Fain", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(27981)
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
    elbow = V((s * 0.358, -0.061, 1.296))
    wrist = V((s * 0.449, -0.162 + 0.036 * s, 1.023 + 0.019 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
cases = {
    "Bag": V((-0.257, -0.157, 1.129)),
    "Censer": V((-0.081, -0.257, 1.067)),
    "Binding": V((0.216, -0.215, 1.171)),
    "Vial": V((-0.107, -0.245, 1.186)),
}
for n, a in cases.items():
    joint(n, a, a - 0.233 * Z, "Root")
for s in sides:
    h = arms[s][2]
    joint(f"Thumb.{s}", h + 0.037 * F, h - 0.092 * Z, f"Hand.{s}")
    joint(f"Palm.{s}", h - 0.066 * Z, h - 0.154 * Z, f"Hand.{s}")
    joint(f"Locks.{s}", head + 0.097 * s * X, head + 0.133 * s * X - 0.121 * Z, "Head")
    joint(
        f"Hood.{s}", V((s * 0.154, 0.073, 1.691)), V((s * 0.223, 0.221, 1.487)), "Chest"
    )
joint("Cloth", V((0, -0.201, 1.13)), V((0, -0.248, 0.433)), "Root")
for i in range(6):
    p = V((0, -0.36 - 0.338 * i, 1.123))
    joint(f"Seal.{i}", p, p + 0.127 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Hospice twill",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-leto_fain_custodian_unclaimed_symptoms.webp",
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
eye = finish("Storm grey", (0.034, 0.048, 0.041), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 559, 1 - y / 880)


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


skin = finish("Salt skin", (0.281, 0.144, 0.104))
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
mm = 0.000531


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 109, -98, 112),
    (-207, 135, -67, 149),
    (-173, 139, -39, 175),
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


# Adapt the Reed Sisters face loft to the attendant’s compressed lips, creased eyelids and lean temples.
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
        + 51 * g(x, z + 38, 28, 52)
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
        f += 2.1 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 4.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.21 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 7 * g(x - 37, z + 80, 31, 21) + 5 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Leto. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4447).normal(0.907, 0.061, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.394 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.057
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
tone *= 1 - 0.496 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.617, 0.447, 0.375]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Ash and dusk", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Leto • cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-10.2 + 24 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.466 + s * 0.021, 0.531)
    for r, d, m in [(0.0087, 0.00171, eye), (0.0037, 0.0028, sable)]:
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

    # One folded pinna per side, carved from rim to concha.
    def pinna(t, v):
        a = tau * v
        r = t * (1 + 0.091 * cos(3 * a))
        return pt(
            s * (183 + 37 * r * sin(a) + 13 * r * cos(a)),
            4 - 18 * r + 21 * r * sin(a) + 7 * sin(11 * t),
            -51 + 66 * r * cos(a),
        )

    grid(19, 33, lambda t, v: (pinna(t, v), H, (t, v)), skin)
    tube(lambda v: pinna(0.95, v), 0.0024, H, skin, 43, 6)
    tube(lambda v: pinna(0.6, v * 0.779) + 0.001 * F, 0.0016, H, blush, 23, 5)
    oval(pinna(0.22, 0.572), 0.004 * X, 0.002 * Y, 0.007 * Z, fold, H)


def mouth(u, v, k):
    x = 156 * (u - 0.5)
    z = (
        -168
        - 14 * abs(2 * u - 1) ** 2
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
rgba[:, :, :3] = np.array([0.514, 0.366, 0.309]) + grad * np.array(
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
iron = finish("Sterling", (0.187, 0.147, 0.119), 0.817, 0.331)
red = finish("Dried stain", (0.143, 0.033, 0.021), 0.1, 0.618)
wine = finish("Wine wool", (0.073, 0.019, 0.014), rough=0.93)
salt = finish("Marl", (0.137, 0.126, 0.114), rough=0.829)
brown = finish("Beech", (0.043, 0.032, 0.027), rough=0.879)
for s in sides:
    for j in range(279):
        u = rand(-0.031, 0.966)
        z = rand(-269, -211 + 132 * abs(u) ** 1.77)
        x = u * section(z)[0]
        p = facepos(s * x, z, 1.44)
        q = p + V((rand(-0.004, 0.005) * s, -0.002, rand(-0.011, -0.004)))
        arc(
            [p, p.lerp(q, 0.5) + 0.001 * F, q],
            lambda t: 0.00163 * (1.014 - t),
            H,
            rng.choice([brown, salt, soot, brown]),
            5,
            4,
        )
    for j in range(73):
        x = rand(1, 81)
        z = -134 - 18 * (x / 81) ** 1.43 + rand(-7, 7)
        tube(
            lambda t: facepos(
                s * (x + 26 * t), z - 13 * t - 8 * t * (x / 81), 3 + 12 * sin(t * pi)
            ),
            lambda t: 0.00186 * (1.021 - t),
            H,
            rng.choice([brown, hair, soot, salt]),
            9,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (41 + 76 * t), -21 - 9 * j - 17 * sin(pi * t), 1.86),
            lambda t: 0.00051 * sin(t * pi),
            H,
            fold,
            19,
            5,
        )


def dome(a, t, r=0):
    low = 161 * cos(a) + 14 * cos(a * 2) - 17
    z = low + (282 - low) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (0.009 + r) * (p - head).normalized()


grid(29, 67, lambda t, v: (dome(v * tau, t), H, (v, t)), brown)
for i in range(153):
    a = i * tau / 153
    k = rand(0.697, 0.959)
    phase = rand(0, tau)
    length = rand(0.063, 0.126) * (1 - 0.842 * max(0, cos(a)))

    def lock(t):
        h = k * (1 - t)
        u = a + 0.519 * (1 - t) + 0.112 * cos(t * 11 + i)
        return (
            dome(u, h, 0.021 * sin(t * pi))
            + 0.009 * cos(17 * t + phase) * X
            + 0.008 * sin(19 * t + i) * Y
            - length * t**4 * Z
        )

    tube(
        lock,
        lambda t: 0.0083 * (1.076 - 0.81 * t),
        H,
        rng.choice([hair, brown, brown]),
        23,
        6,
    )
    tube(
        lambda t: lock(t) + 0.006 * (lock(t) - head).normalized(),
        lambda t: 0.0011 * (1.03 - t),
        H,
        salt if i % 4 == 0 else brown,
        21,
        4,
    )
for s in sides:
    for i in range(21):
        p = rand(0.61, 1.66) * s
        q = rand(0, 6.283)
        h = rand(0.087, 0.144)

        def strand(t):
            return (
                path(
                    [
                        dome(p, 0.64),
                        dome(0.766 * s, 0.11, 0.023),
                        head + 0.118 * s * X + 0.061 * F + 0.018 * Z,
                        head + 0.123 * s * X + 0.026 * Y - h * Z,
                    ],
                    t,
                )
                + 0.011 * cos(q + t * 17) * X
                + 0.012 * sin(q + t * 14) * Y
            )

        tube(
            strand,
            lambda t: 0.0038 * (1.049 - t),
            lambda t: mix("Head", f"Locks.{s}", ease((t - 0.226) / 0.594)),
            rng.choice([brown, hair, salt]),
            23,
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
        uv(241 + 17 * sin(tau * v), 264 - 73 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(278 + 12 * t, 319 + 13 * v)),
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


# A split coat under a longer uneven linen apron.
def sprig(p, u, v, w):
    arc([p, p + u], 0.0016, w, linen, 9)
    for j in range(5):
        q = p + u * (0.14 + 0.14 * j)
        for k in sides:
            d = q + k * v * (1 - 0.146 * j) + 0.139 * u
            arc([q, d], 0.0014, w, linen, 6)
            bead(d, 0.0035, w, linen)


def fray(fn, w, length):
    for i in range(56):
        p = fn(i / 55)
        arc(
            [p, p + rand(0.003, 0.012) * Y - rand(0.006, length) * Z],
            lambda t: 0.0028 * (1.013 - t),
            w,
            brown,
            6,
            4,
        )


for s in sides:
    for i in [0, 1]:

        def coat(t, v):
            a = s * (0.386 + v * (pi - 0.381) + 0.064 * t)
            h = 0.009 * cos(36 * v + 6 * t) + 0.006 * sin(31 * v + 9 * t)
            x = 0.251 + 0.134 * t + h + 0.017 * i
            z = (
                1.133
                - (0.538 - 0.147 * i) * t
                + 0.019 * t * sin(13 * v)
                + 0.008 * cos(41 * v) * t**5
                - 0.093 * t * v
                + 0.057 * t * s
            )
            return V(
                (x * sin(a), -0.026 - (0.219 + 0.094 * t + h + 0.013 * i) * cos(a), z)
            )

        def cw(t):
            return mix("Root", f"Apron.{s}", ease(t / 0.31))

        grid(
            24,
            43,
            lambda t, v: (
                coat(t, v),
                cw(t),
                uv(171 + 19 * v, 517 + 49 * t + 14 * sin(11 * v)),
            ),
            panel,
        )
        fray(lambda v: coat(1, v), cw(1), 0.038)
        tube(lambda t: coat(t, 0), 0.0034, cw, leather, 22)
        stitch(lambda t: coat(t, 0.012), cw, thread, 21)

    def hood(t, v):
        a = s * (0.371 + 2.796 * v)
        return V(
            (
                (0.139 + 0.246 * t) * sin(a),
                -0.023 - (0.162 + 0.117 * t) * cos(a),
                1.747 + 0.057 * v - 0.251 * t - 0.066 * t * sin(9 * v) - 0.113 * t * v,
            )
        )

    def hw(t):
        return mix("Chest", f"Hood.{s}", ease(t / 0.812))

    grid(
        28, 41, lambda t, v: (hood(t, v), hw(t), uv(169 + 19 * v, 187 + 42 * t)), panel
    )
    fray(lambda t: hood(1, t), hw(1), 0.029)
    for t in [0.367, 0.414, 0.966]:
        tube(lambda v: hood(t, v), 0.004, hw(t), leather, 36)
        stitch(lambda v: hood(t - 0.03, v), hw(t), thread, 41)
    sprig(
        hood(0.907, 0.182) + 0.011 * F, 0.086 * Z - 0.044 * s * X, 0.026 * X, hw(0.867)
    )
    p = hood(0.314, 0.143) + 0.013 * F
    ring(p, 0.029 * X, 0.029 * Z, 0.005, hw(0.314), brass)
    oval(p, 0.022 * X, 0.009 * Y, 0.022 * Z, copper, hw(0.314))
    for j in range(6):
        q = tau * j / 6
        arc(
            [p + 0.011 * F, p + 0.01 * F + 0.017 * (cos(q) * X + sin(q) * Z)],
            0.0027,
            hw(0.314),
            linen,
        )
for j in range(4):
    tube(
        lambda t: V(
            (
                0.126 * sin(tau * t),
                -0.031 - 0.144 * cos(tau * t),
                1.69 + j * 0.028 - 0.037 * cos(tau * t) + 0.013 * sin(13 * t + j),
            )
        ),
        0.027,
        torso,
        wine,
        43,
        9,
    )
    ring(V((0, -0.016, 1.702 + 0.023 * j)), 0.147 * X, 0.152 * Y, 0.004, torso, leather)


def bib(t, v):
    return V(
        (
            0.173 * (2 * v - 1),
            -0.267 - 0.018 * sin(26 * v) - 0.032 * t + 0.036 * cos(4 * t + v * 6),
            1.113 - 0.837 * t + 0.222 * t * v + 0.021 * t * sin(21 * v),
        )
    )


def bw(t):
    return mix("Root", "Cloth", ease(t / 0.167))


grid(43, 52, lambda t, v: (bib(t, v), bw(t), uv(248 + 59 * v, 497 + 112 * t)), panel)
for v in [0, 1]:
    tube(lambda t: bib(t, v), 0.0036, bw, linen, 34)
    stitch(lambda t: bib(t, 0.014 + v * 0.972), bw, thread, 41)
for i in range(69):
    p = bib(1, i / 68)
    arc(
        [p, p + 0.008 * Y - rand(0.009, 0.046) * Z],
        lambda t: 0.0027 * (1.01 - t),
        bw(1),
        linen,
    )
tube(
    lambda v: bib(0.429 + 0.092 * cos(tau * v), 0.493 + 0.167 * sin(tau * v))
    + 0.006 * F,
    0.0057,
    bw(0.429),
    red,
    42,
)
tube(lambda v: bib(0.279 + 0.301 * v, 0.493) + 0.006 * F, 0.0058, bw(0.429), red, 27)
grid(
    19,
    27,
    lambda t, v: (
        jerkin(0.304 + t * 0.439, (v - 0.5) * 1.371, 0.014),
        jw(0.304 + 0.439 * t),
        uv(274 + 28 * v, 306 - 48 * t),
    ),
    panel,
)


def cross(t, v):
    return jerkin(0.283 + 0.492 * t, 1.216 - 2.173 * t + v * 4.6, 0.034)


leather_band(cross, lambda t: jw(0.283 + 0.492 * t), 0.053)
buckle(cross(0.74, 0) + 0.023 * F, 0.724, torso, 0.029)
for s in sides:

    def belt(t, v):
        return jerkin(0.237 + 0.058 * s * sin(tau * t) + v * 1.31, t * tau, 0.049)

    leather_band(belt, lambda t: waist, 0.052)
    buckle(belt(0.047 * s, 0) + 0.019 * F, s * 0.188, waist, 0.027)

# Four cases hang independently. The hinged binding clears the left hip and stays open.
w = group("Binding")
c = cases["Binding"] + 0.101 * X + 0.061 * F - 0.173 * Z
arc(
    [cases["Binding"] + 0.024 * Z, c - 0.046 * X + 0.143 * Z, c + 0.106 * Z],
    0.011,
    w,
    iron,
    15,
)
a = 0.084 * X + 0.038 * Y
b = 0.111 * Z
ring(c, a, b, 0.012, w, brass, 43, 8)
ring(c + 0.017 * F, a, b, 0.004, w, iron, 43)
for j in range(4):
    t = tau * j / 4
    p = c + a * cos(t) + b * sin(t)
    oval(p, 0.021 * X, 0.018 * Y, 0.017 * Z, brass, w)
    bead(p + 0.019 * F, 0.007, w, iron)
for i in range(13):
    t = tau * i / 13
    bead(c + a * cos(t) + b * sin(t) + 0.014 * F, 0.005, w, iron)
w = group("Bag")
p = cases["Bag"] - 0.167 * Z + 0.086 * F
textile(p, 0.128 * X, 0.072 * Y, 0.154 * Z, w, (183, 417), 23, 16)
for s in sides:
    arc(
        [
            p + 0.073 * s * X + 0.169 * Z,
            p + 0.081 * F + 0.072 * s * X,
            p + 0.065 * s * X - 0.131 * Z,
        ],
        0.017,
        w,
        leather,
        19,
        8,
    )
    buckle(p + 0.071 * s * X + 0.081 * F, 0.078 * s, w, 0.021)
    arc(
        [
            p + 0.089 * s * X + 0.117 * Z,
            p + 0.119 * s * X + 0.043 * F,
            p + 0.083 * s * X - 0.094 * Z,
        ],
        0.005,
        w,
        copper,
        15,
    )
ring(p + 0.069 * F + 0.073 * Z, 0.031 * X, 0.031 * Z, 0.0039, w, linen)
arc([p + 0.069 * F + 0.024 * Z, p + 0.068 * F + 0.119 * Z], 0.003, w, linen)
w = group("Censer")
p = cases["Censer"] - 0.218 * Z + 0.087 * F
for i in range(9):
    q = cases["Censer"].lerp(p + 0.098 * Z, i / 8)
    ring(q, 0.012 * (X if i % 2 else Y), 0.015 * Z, 0.003, w, iron, 14)
oval(p, 0.048 * X, 0.049 * Y, 0.106 * Z, brass, w, 23, 15)
for j in range(5):
    ring(p + 0.031 * (j - 2) * Z, 0.047 * X, 0.047 * Y, 0.004, w, iron, 23)
for j in range(11):
    for k in range(4):
        a = (j + 0.483 * k) * tau / 11
        q = p + (sin(a) * X + cos(a) * Y) * 0.046 + 0.031 * (k - 1.5) * Z
        bead(q, 0.006, w, tar)
w = group("Vial")
for i in range(2):
    p = cases["Vial"] + i * 0.044 * X - 0.085 * Z + 0.049 * F
    arc([p - 0.049 * Z, p + 0.039 * Z], 0.018, w, wine, 11, 11)
    arc([p + 0.033 * Z, p + 0.089 * Z], 0.011, w, iron, 9)
    for z in [-0.044, 0.031, 0.077]:
        ring(p + z * Z, 0.018 * X, 0.018 * Y, 0.005, w, brass)
for j in range(4):
    p = V((0.098 + j * 0.029, -0.236, 1.389))
    h = p + (0.121 + 0.041 * sin(j * 1.732)) * Z
    arc([p, h], 0.006, torso, iron)
    ring(h, 0.013 * X, 0.022 * Z, 0.003, torso, brass)
    arc([p, p + 0.068 * Z], 0.014, torso, leather)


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
        lambda u, v: uv(194 + 12 * sin(tau * v), 648 + 93 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(177 + 15 * sin(tau * v), 852 - 77 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (168, 775))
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
            148 + 14 * sin(tau * v),
            255 + 133 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (181, 192))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(149, 283 if i < 0.55 else 348, 14, 17),
        )

    for i in range(11):
        t = 0.577 + 0.038 * i
        tube(
            lambda v: sleeve(t + 0.019 * v, v),
            0.012,
            sw(t),
            panel,
            29,
            7,
            sampled(133, 364, 12, 9),
        )
        tube(lambda v: sleeve(t + 0.012 + 0.019 * v, v), 0.0031, sw(t), thread, 29)
    for i in range(4):
        t = 0.672 + 0.069 * i
        tube(lambda v: leg(t + 0.046 * v, v), 0.006, lw(t), leather, 29)
        buckle(leg(t, 0.28), s * 0.129, lw(t), 0.023)

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.047 * X, 0.046 * Y, 0.049 * Z, skin, w, 16, 10)
    oval(h - 0.039 * Z, 0.041 * X, 0.053 * Y, 0.074 * Z, skin, w, 19, 14)
    f = group(f"Palm.{s}")
    for j in range(4):
        p = h + 0.023 * s * X + F * (0.037 - 0.023 * j) - 0.068 * Z
        q = p + 0.004 * s * X - 0.039 * Z
        a = q - 0.019 * s * X - (0.039 - 0.003 * j) * Z
        d = a - 0.028 * s * X - 0.017 * Z
        arc([p, q, a, d], lambda t: 0.0129 - 0.004 * t, f, skin, 19, 8)
        for c in [p, q, a, d]:
            oval(c, 0.011 * X, 0.011 * Y, 0.012 * Z, skin, f)
        oval(d - 0.008 * Z, 0.008 * X, 0.007 * Y, 0.004 * Z, blush, f)
        arc(
            [
                p + 0.01 * s * X,
                h + 0.039 * s * X + (p.y - h.y) * Y * 0.66 - 0.022 * Z,
                h + 0.041 * s * X,
            ],
            0.0021,
            w,
            blush,
            11,
            5,
        )
        for k in range(2):
            arc(
                [
                    q + 0.006 * s * X + 0.009 * Y,
                    q + 0.011 * s * X - 0.004 * k * Z,
                    q + 0.006 * s * X - 0.009 * Y,
                ],
                0.00084,
                f,
                fold,
                9,
                4,
            )
    f = group(f"Thumb.{s}")
    p = h + 0.041 * F - 0.029 * Z
    q = p - 0.024 * s * X + 0.017 * F - 0.033 * Z
    d = q - 0.012 * s * X - 0.023 * Z
    arc([p, q, d], lambda t: 0.018 - 0.007 * t, f, skin, 15, 8)
    oval(d, 0.012 * X, 0.011 * Y, 0.013 * Z, skin, f)
    oval(d + 0.009 * F, 0.009 * X, 0.005 * Y, 0.009 * Z, blush, f)

glow = finish("Lacquer light", (0.994, 0.374, 0.13), glow=1.37)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.871,
    0.317,
    0.108,
    1,
)
for j in range(6):
    w = group(f"Seal.{j}")
    p = V((0, -0.36 - 0.338 * j, 1.123))
    r = 0.084 + 0.019 * j
    ring(p, r * X, r * Z, 0.005, w, glow, 37)
    arc([p - r * 1.41 * Z, p + r * 1.41 * Z], 0.005, w, glow, 6, 5)
    for s in sides:
        arc([p + r * 1.167 * s * X, p + 0.688 * r * s * X], 0.006, w, glow, 5)
        bead(p + r * s * X, 0.014, w, glow)
mesh.finish("Custodian of the Six Quiet Records")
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
            + 0.063 * hit,
            -0.008 * breath
            + 0.137 * inhale
            - 0.143 * vent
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
        0.061
        + 0.047 * breath
        + 0.151 * step * cos(p)
        + 0.248 * inhale
        - 0.239 * vent
        + 0.181 * hit
        - 0.338 * trace,
    ) @ Q(
        X,
        0.071
        + 0.026 * cos(p)
        + 0.073 * step
        - 0.073 * inhale
        + 0.232 * vent
        - 0.186 * hit
        + 0.164 * back
        - 0.096 * trace
        + 0.411 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.183
            + 0.157 * breath
            - 0.299 * inhale
            + 0.133 * vent
            + 0.241 * hit
            - 0.273 * trace,
        )
        @ Q(
            X,
            -0.106
            + 0.047 * cos(p)
            + 0.329 * inhale
            - 0.231 * vent
            - 0.153 * trace
            + 0.246 * bow,
        ),
    )
    key(
        "Cloth",
        Q(
            X,
            -0.121
            - 0.027 * breath
            - 0.37 * step * abs(cos(p))
            - 0.218 * inhale
            - 0.239 * vent
            - 0.154 * hit
            - 0.178 * trace
            - 0.259 * kneel,
        )
        @ Q(Y, 0.081 * breath + 0.153 * step * cos(p) + 0.171 * inhale - 0.171 * vent),
    )
    for i, n in enumerate(cases):
        key(
            n,
            Q(
                X,
                -0.157
                + 0.056 * sin(p + i * 0.46)
                - 0.381 * step * max(0, cos(p + i * 1.22))
                - 0.214 * inhale
                - 0.163 * vent
                - 0.114 * hit
                - 0.138 * trace
                - 0.187 * kneel,
            )
            @ Q(
                Y,
                0.097 * sin(p + 0.77 * i)
                + (0.267 * inhale - 0.189 * vent if n == "Binding" else 0.064 * sweep),
            ),
        )
    for j in range(6):
        key(
            f"Seal.{j}",
            Q(Y, 0.633 * inhale - 0.381 * vent + 0.493 * recover),
            -offset.z * Z,
        )
        b = rig.pose.bones[f"Seal.{j}"]
        b.scale = V((1, 1, 1)) * (
            0.0001 + cue(19 + j * 4, 29 + j * 4, 49.01, 61 + j * 3)
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        ready = cue(6 + 3 * s, 19 + 4 * s, 33 + 3 * s, 49)
        key(
            f"Locks.{s}",
            Q(
                X,
                0.063 * sin(p + s * 0.7)
                + 0.143 * step
                - 0.084 * ready
                + 0.191 * vent
                + 0.103 * hit
                + 0.157 * trace
                - 0.124 * kneel,
            )
            @ Q(Y, -s * 0.053 * sin(p + s)),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.027
                + 0.03 * breath
                - 0.313 * step * max(0, cos(p) * s)
                - 0.143 * vent
                - 0.087 * hit
                - 0.061 * trace
                - 0.153 * kneel,
            )
            @ Q(
                Y,
                -s
                * (0.061 + 0.031 * step + 0.048 * inhale + 0.051 * vent + 0.041 * hit),
            ),
        )
        key(
            f"Hood.{s}",
            Q(
                Y,
                -s
                * (
                    0.059 * breath
                    + 0.189 * step * sin(p + s)
                    + 0.151 * ready
                    + 0.213 * vent
                    + 0.119 * hit
                    + 0.157 * trace
                ),
            ),
        )
        key(
            f"Palm.{s}",
            Q(
                Y,
                s
                * (
                    0.119 * sin(p + s)
                    + 0.113 * step
                    + 0.316 * ready
                    - 0.447 * vent
                    + 0.24 * hit
                    - 0.151 * trace
                    + 0.219 * kneel
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        hand = Q(
            Y,
            -s * (0.157 + 0.097 * breath + 0.247 * ready - 0.238 * vent + 0.51 * trace),
        ) @ Q(
            X,
            -0.143
            + 0.074 * breath
            - 0.113 * step * sin(p)
            - (0.967 - 0.816 * s) * ready
            - (1.097 + 0.16 * s) * vent
            - 0.341 * hit
            - 0.124 * kneel
            - 1.263 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.021 * breath
                    + 0.041 * step
                    - 0.219 * ready
                    - 0.196 * vent
                    + 0.093 * hit
                    - 0.321 * trace
                ),
                -0.036 * breath
                + 0.164 * step * cos(p) * s
                - 0.169 * ready
                - 0.446 * vent
                + 0.041 * hit
                - 0.276 * kneel
                - 0.172 * trace,
                0.029 * breath
                + 0.061 * step
                + (0.409 - 0.339 * s) * ready
                + (0.269 + 0.163 * s) * vent
                + 0.164 * hit
                - 0.041 * back
                + (0.416 - 0.119 * s) * trace
                - 0.051 * kneel,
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
                - 0.284 * ready
                + 0.189 * vent
                + 0.297 * hit
                - 0.302 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
