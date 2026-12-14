"""Cail Orren • Executor of the Face Without a Body. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Cail Orren", bpy.data.armatures.new("Executor"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(8910)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.019, 1.917))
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
    ankle = V((s * 0.185, 0.027 + s * 0.088, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.236, 0, 1.621))
    elbow = V((s * 0.327, -0.039, 1.278))
    wrist = V((-0.381, -0.232, 0.995)) if s < 0 else V((0.368, -0.104, 0.982))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    joint(f"Mantle.{s}", shoulder, shoulder + s * 0.16 * X - 0.289 * Z, "Chest")
nape = head + 0.121 * Y - 0.058 * Z
joint("Queue", nape, nape - 0.145 * Z, "Head")
joint("Mirror", head + 0.068 * F, head + 0.121 * F, "Head")
joint("Cravat", V((0, -0.168, 1.687)), V((0, -0.244, 1.391)), "Chest")
bag = V((-0.207, -0.176, 1.149))
joint("Valise", bag, bag - 0.269 * Z, "Root")
joint("Roll", V((0.254, -0.137, 1.164)), V((0.286, -0.181, 0.879)), "Root")
joint("Seal", V((-0.12, -0.279, 0.987)), V((-0.132, -0.28, 0.791)), "Hem")
dial = arms[-1][2] + V((-0.014, -0.071, -0.141))
joint("Divider", dial, dial - 0.113 * Z, "Hand.-1")
joint("Rule", dial, dial + 0.104 * F, "Divider")
for s in sides:
    joint(f"Legate.{s}", dial, dial + s * 0.071 * X - 0.386 * Z, "Divider")

mesh.sculpt()
panel = mesh.front = paint(
    "Court dress",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-cail_orren_executor_face_without_body.webp",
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
    return (x / 642, 1 - y / 1000)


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


skin = finish("Vellum skin", (0.297, 0.183, 0.145))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.104, 0.043, 0.023))
hair = finish("Ash locks", (0.071, 0.064, 0.059))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("Ivory", (0.19, 0.158, 0.133))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000492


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
    (-79, 171, -3, 213),
    (-41, 175, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 181, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the executor’s lean lower face under the mirror.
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
    return -6 * g(x, z + 42, 49, 108) - 8 * g(abs(x) - 88, z + 56, 48, 57)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Cail. Fine pores and liver spots wrap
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
im = bpy.data.images.new("Cail • weathered cheeks", width=W, height=D)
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


grid(57, 65, lambda u, v: (skull(u, v), H, (v, u)), complexion)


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
ash = finish("Thread of grey", (0.238, 0.211, 0.177))
raven = finish("Parting", (0.047, 0.037, 0.032))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.158, 0.119, 0.083))
smoke = finish("Lead foil", (0.018, 0.019, 0.023), 0.11, 0.66)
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
# One continuous silvered face. The reflected clerestory darkens toward
# the jaw. Pits, stains and narrow runs share a single fitted atlas.
w = group("Mirror")
for s in sides:
    ear = pt(181 * s, -7, -72)
    oval(ear, 0.019 * X, 0.021 * Y, 0.036 * Z, skin, H)
    ring(ear + s * 0.012 * X, 0.017 * Y, 0.031 * Z, 0.0047, H, skin)
    oval(ear + s * 0.017 * X, 0.004 * X, 0.014 * Y, 0.019 * Z, blush, H)
iron = finish("Mirror backing", (0.059, 0.047, 0.038), 0.536, 0.414)
silver = finish("Mirror edge", (0.472, 0.421, 0.367), 0.824, 0.218)
goldleaf = finish("Old gilt", (0.387, 0.267, 0.138), 0.648, 0.344)
bone = finish("Tatted linen", (0.457, 0.393, 0.297))
seal = finish("Oxblood wax", (0.158, 0.026, 0.013), 0.121, 0.376)
indigo = finish("Wool", (0.054, 0.059, 0.073))
mirror = finish("Clouded silver", (0.773, 0.781, 0.799))
mirror.use_nodes = True
tree = mirror.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Metallic"].default_value = 0.714
bs.inputs["Roughness"].default_value = 0.281
dy, dx = np.mgrid[-1:1:512j, -1:1:512j]
sky = 0.732 + 0.162 * dy + 0.047 * np.cos(5 * dx + dy * 6)
for j in range(-5, 6):
    q = (
        dx
        - 0.136 * dy
        - 0.151 * dy**2
        + j * 0.519
        + 0.013 * np.cos(39 * dy + j)
        + 0.024 * np.sin(11 * dy + j)
    )
    sky -= np.exp(-((q / 0.039) ** 2)) * np.clip(0.068 - 0.087 * dy, 0, 0.122)
    sky += np.exp(-(((q - 0.044) / 0.013) ** 2)) * 0.055
sky += 0.047 * np.sin(23 * dy + 4 * dx) * np.sin(34 * dx + 2 * dy) + 0.025 * np.sin(
    74 * dx - 13 * dy
)
sky += 0.061 * np.sin(9 * dx + 2 * np.cos(17 * dy)) * np.cos(
    13 * dx + 22 * dy
) + 0.057 * np.sin(7 * dx - 11 * dy)
sky -= 0.199 * (dx**2 + dy**2) ** 2
sky += np.random.default_rng(912).normal(0, 0.054, sky.shape)
pix = np.ones((512, 512, 4), np.float32)
pix[:, :, :3] = sky[:, :, None] * [1, 0.986, 0.966]
im = bpy.data.images.new("Reflected nave", width=512, height=512)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


def mica(t, v, off=0):
    a = tau * v
    D = t * cos(a)
    width = 0.092 + 0.012 * D - 0.019 * D * D
    x = width * t * sin(a)
    z = -0.021 + 0.121 * D + 0.005 * D**8
    d = 0.171 - 0.041 * t * t - 0.063 * (x / 0.093) ** 2 + 0.008 * D + off
    return head + V((x, -d, z))


def dome(u, v):
    a, b = 2 * v - 1, 2 * u - 1
    x, z = a * sqrt(1 - 0.5 * b * b), b * sqrt(1 - 0.5 * a * a)
    return (
        mica(sqrt(x * x + z * z), math.atan2(x, z) / tau),
        w,
        (0.5 + 0.499 * x, 0.5 + 0.499 * z),
    )


import math

grid(61, 61, dome, mirror)
grid(46, 86, lambda t, v: (mica(t, v, -0.011), w, (t, v)), iron)
grid(6, 86, lambda t, v: (mica(1, v, -0.011 * t), w, (t, v)), silver)
for t, r, m in [(1, 0.0048, iron), (0.988, 0.0021, goldleaf), (0.957, 0.0011, silver)]:
    tube(lambda v: mica(t, v, 0.002), r, w, m, 87, 6)
for k in range(59):
    v = k / 59
    bead(mica(0.977, v, 0.004), 0.00145, w, brass)
for s in sides:
    for j in range(9):
        v = s * (0.014 + 0.013 * j)
        p = 1 - 0.206 * (1 - j / 9) ** 1.28
        tube(
            lambda t: mica(p + (0.973 - p) * t, v + s * 0.007 * sin(t * pi), 0.0015),
            lambda t: 0.00048 + 0.00041 * sin(pi * t),
            w,
            goldleaf,
            12,
            4,
        )
        bead(mica(p, v, 0.0023), 0.00123, w, iron)
    p = mica(0.941, s * 0.234, 0.001)
    arc(
        [p, p + s * 0.011 * X, head + V((0.103 * s, -0.021, -0.017))],
        0.0043,
        w,
        iron,
        14,
    )
    bead(p, 0.005, w, brass)

# Steel-grey queue gathered by the court ribbon. The quiff is rolled
# towards his left ear, with stray narrow strands at the opposite temple.
for s in sides:
    for j in range(44):
        u = (j + 0.5) / 44
        b = rand(0, tau)

        def sweep(t):
            p = scalp(
                0.083 + 0.80 * u + 0.066 * sin(pi * t) - 0.823 * u * t * t,
                s * (0.252 + 2.573 * t),
                0.01 + 0.008 * sin(t * pi),
            )
            p += V(
                (
                    0.003 * cos(24 * t + b),
                    0.006 * sin(18 * t + b),
                    0.009 * sin(16 * t + u * 4) + 0.008 * cos(24 * t + b),
                )
            )
            return p.lerp(nape, ease((t - 0.678) / 0.322))

        tube(
            sweep,
            lambda t: 0.0051 + 0.006 * sin(pi * t),
            H,
            rng.choice([raven, hair, hair, ash]),
            25,
            5,
        )
        tube(
            lambda t: sweep(t) + 0.009 * (sweep(t) - head).normalized(),
            0.0017,
            H,
            ash if j % 3 else whisker,
            24,
            3,
        )
    for i in range(17):
        u = i / 16
        root = scalp(0.159 + u * 0.273, 0.366 * s)

        def wave(t):
            p = path(
                [
                    root,
                    head + V((s * 0.071, -0.112, 0.088)),
                    head + V((s * 0.106, -0.073, 0.045)),
                    head + V((s * 0.091, -0.027, -0.021)),
                    head + V((s * 0.111, 0.011, -0.057)),
                    head + V((s * 0.104, 0.055, -0.133 + 0.049 * u)),
                ],
                t,
            )
            return p + V(
                (
                    0.011 * sin(15 * t + u * 5),
                    0.01 * cos(t * 17 + 4 * u),
                    0.008 * cos(19 * t),
                )
            ) * sin(pi * t)

        tube(
            wave,
            lambda t: (0.0038 if i % 2 else 0.00186) * (1 - t * t),
            lambda t: mix("Head", f"Temple.{s}", ease((t - 0.45) / 0.55)),
            rng.choice([ash, raven, hair, hair]),
            23,
            5,
        )
for j in range(39):
    u = j / 38
    drift = 0.006 * sin(j * 1.286)

    def crest(t):
        p = path(
            [
                head + V((0.059, -0.073, 0.091)),
                head
                + V((0.037, -0.122 + 0.165 * u, 0.117 + 0.047 * sin(pi * u) + drift)),
                head
                + V((-0.026, -0.109 + 0.191 * u, 0.134 + 0.038 * sin(pi * u) - drift)),
                head + V((-0.091, -0.081 + 0.22 * u, 0.089)),
                head + V((-0.096, 0.021 + 0.097 * u, 0.039)),
                nape,
            ],
            t,
        )
        return p + V(
            (
                0.006 * cos(17 * t + u * 7),
                0.004 * cos(9 * t + u * 4),
                0.007 * sin(19 * t + 5 * u),
            )
        ) * sin(pi * t)

    tube(
        crest,
        lambda t: 0.0037 + 0.006 * sin(pi * t),
        H,
        rng.choice([raven, hair, hair, hair, ash]),
        24,
        5,
    )
    tube(
        lambda t: crest(t) + 0.008 * (crest(t) - head).normalized(),
        0.00152,
        H,
        ash if j % 5 == 1 else hair,
        23,
        3,
    )
for j in range(27):
    u = j / 26

    def back(t):
        p = path(
            [
                head + V((0, 0.036, 0.144)),
                head + V(((u - 0.5) * 0.148, 0.092, 0.121)),
                head + V(((u - 0.5) * 0.174, 0.139, 0.049)),
                head + V(((u - 0.5) * 0.105, 0.136, -0.051)),
                nape,
            ],
            t,
        )
        return p + 0.011 * sin(t * 14 + u * 5) * Y

    tube(
        back,
        lambda t: 0.006 + 0.008 * sin(pi * t),
        H,
        rng.choice([ash, raven, hair, hair]),
        20,
        5,
    )
for i in range(29):
    a = tau * i / 29

    def tail(t):
        r = 0.027 + 0.02 * sin(4 * t)
        return nape + V(
            (
                r * sin(a + 9 * t) - 0.021 * t,
                0.061 * t + r * cos(a + 9 * t),
                -0.167 * t + 0.014 * cos(a + 6 * t),
            )
        )

    tube(
        tail,
        lambda t: 0.011 * (1 - 0.861 * t**2),
        group("Queue"),
        rng.choice([hair, hair, raven, ash]),
        18,
        5,
    )
for i in range(4):
    ring(nape + 0.007 * Y - 0.007 * i * Z, 0.043 * X, 0.039 * Y, 0.006, H, tar)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.262, 0.203, 0.892),
            (0.234, 0.176, 1.087),
            (0.186, 0.15, 1.279),
            (0.221, 0.155, 1.411),
            (0.244, 0.169, 1.471),
            (0.264, 0.147, 1.594),
            (0.197, 0.117, 1.673),
            (0.079, 0.083, 1.729),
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
        uv(316 + 18 * sin(tau * v), 326 - 113 * u),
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
            uv(311 + 24 * sin(t * tau), 312 + 18 * v),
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


# The border uses a repeating knot drafted in the same proportions as
# the brass divider. Its silver stitches follow the panel under motion.
braid = finish("Knotted silver tape", (0.354, 0.286, 0.206))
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
    np.array([0.263, 0.242, 0.218]) + threading[:, :, None] * [0.511, 0.458, 0.379]
) * grain[:, :, None]
im = bpy.data.images.new("Divider repeat", width=192, height=256)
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


# Asymmetric tailcoat and overlapping underskirt in separate folds.
def coat(t, v, inner=0):
    if inner:
        a = 0.049 + (tau - 0.098) * v
        w, d, z = profile(
            [
                (0.412, 0.384, 0.391),
                (0.355, 0.331, 0.723),
                (0.327, 0.254, 0.943),
                (0.239, 0.193, 1.172),
            ],
            t,
        )
        cut = 0.198 * max(0, cos(a)) + 0.101 * sin(a * 2)
    else:
        a = 0.493 + (tau - 0.851) * v
        w, d, z = profile(
            [
                (0.489, 0.438, 0.34),
                (0.428, 0.375, 0.577),
                (0.356, 0.327, 0.872),
                (0.263, 0.208, 1.116),
                (0.232, 0.188, 1.344),
                (0.302, 0.187, 1.56),
                (0.131, 0.115, 1.704),
            ],
            t,
        )
        cut = 0.045 * sin(3 * a) + 0.061 * sin(a) + 0.079 * cos(a)
    f = (
        0.022 * sin(16 * a - 3 * t)
        + 0.009 * cos(27 * a + 7 * t)
        + 0.006 * sin(41 * a - 3 * t)
    ) * (1 - 0.61 * t)
    return V(
        (
            (w + f) * sin(a),
            -(d + f) * cos(a)
            - 0.022
            + 0.079 * (1 - t)
            - 0.066 * exp(-(((t - 0.22) / 0.18) ** 2)) * max(0.0, cos(a)),
            z + cut * (1 - t) ** 4,
        )
    )


def cw(t, v, inner=0):
    if inner:
        return mix("Hem", "Root", ease((t - 0.526) * 2.29))
    a = ease((t - 0.463) * 2.76)
    b = ease((0.558 - t) * 2.73) * ease(16 * abs(v - 0.5))
    return (("Chest", a), ("Root", 1 - b - a), ("Tail.1" if v < 0.5 else "Tail.-1", b))


for inner in [0, 1]:
    grid(
        47,
        121,
        lambda t, v: (
            coat(t, v, inner),
            cw(t, v, inner),
            uv(
                (277 if inner else 450) + 21 * sin(v * tau * 6),
                (683 if inner else 657) - t * (131 if inner else 172),
            ),
        ),
        panel,
    )
    for side in [0, 1]:
        k = 1 - side * 2

        def face(t, v):
            return coat(t, side + k * 0.033 * v, inner) + V((k * 0.003, -0.007, 0))

        tape(
            face,
            lambda t, v: cw(t, side + k * 0.033 * v, inner),
            12 if not inner else 7,
        )
    for t in [0.01, 0.032]:
        tube(
            lambda v: coat(t, v, inner),
            0.004,
            lambda v: cw(t, v, inner),
            thread,
            119,
            4,
        )
    for j in range(46):
        v = (j + 0.5) / 46
        p = coat(0.002, v, inner)
        arc(
            [p, p + 0.007 * sin(j) * X - 0.009 * Z, p + rand(0.014, 0.028) * (-Z)],
            lambda t: 0.0024 * (1 - t),
            cw(0.002, v, inner),
            thread,
            4,
            3,
        )
for j in [-1, 0, 1]:

    def fall(t, v):
        return V(
            (
                0.077 * j + 0.076 * (v - 0.5),
                -0.218 - 0.163 * t - 0.006 * cos(7 * v + j),
                1.156 - (0.239 if j else 0.618) * t + 0.012 * cos(6 * v),
            )
        )

    tape(fall, lambda t, v: group("Hem"), 6 if j == 0 else 3)
for j in range(2):

    def belt(t, d):
        a = t * tau
        return V(
            (
                (0.262 - 0.009 * j) * sin(a),
                -(0.243 - 0.009 * j) * cos(a) - 0.024,
                1.138 + 0.063 * j + d - 0.055 * (1 - j) * sin(a),
            )
        )

    leather_band(belt, lambda t: waist, 0.053)
    buckle(belt(0.023 - 0.059 * j, 0) + 0.012 * F, 0.16 - 0.179 * j, waist, 0.025)
    for k in range(7):
        bead(belt(-0.108 + k * 0.038, 0) + 0.006 * F, 0.0044, waist, brass)
for s in sides:
    tape(
        lambda t, v: coat(0.664 + 0.251 * t, 0.5 + s * (0.246 * t + 0.038 * (v - 0.5)))
        + 0.009 * Y,
        lambda t, v: torso,
        6,
    )
    pin(V((0.207 * s, -0.206, 1.564)), torso, 0.038)
for i in range(8):
    p = V((0, -0.066 + 0.327 * (1 - i / 7) * 0.95, 1.198 + 0.049 * i))
    bead(coat(0.563 + 0.05 * i, 0.5) + 0.011 * Y, 0.008, torso, brass)


# The cravat stands away from the lapel. Individual folded ends drape
# from a single pierced brooch and ride their own animated collar bone.
def ruff(t, v):
    a = tau * v
    r = 0.104 + 0.016 * t + 0.006 * sin(13 * t + 3 * a)
    return head + V((r * sin(a), -r * cos(a), -0.23 + 0.114 * t - 0.021 * cos(a)))


grid(
    32,
    56,
    lambda t, v: (ruff(t, v), torso, uv(349 + 13 * sin(tau * v), 154 - 16 * t)),
    panel,
)
for t in [0.057, 0.173, 0.839, 0.974]:
    tube(lambda v: ruff(t, v), 0.0047, torso, thread, 49, 5)
for j in range(3):

    def tie(t, v):
        return V(
            (
                (0.026 + 0.227 * t) * (v - 0.5) + 0.023 * j * t,
                -0.168 - 0.09 * t - 0.014 * cos(29 * v + t) - 0.026 * j,
                1.701 - (0.291 - 0.044 * j) * t + 0.013 * cos(23 * v),
            )
        )

    w = group("Cravat")
    grid(27, 52, lambda t, v: (tie(t, v), w, uv(349 + v * 24, 171 + 39 * t)), panel)
    tube(lambda v: tie(0.94, v), 0.0027, w, bone, 51)
    for k in range(21):
        p = tie(1, k / 21)
        ring(p, 0.006 * X, 0.009 * Z, 0.0015, w, bone, 9, 4)
pin(V((0.013, -0.252, 1.671)), group("Cravat"), 0.042)
for i in range(2):
    # Small enamel buttons appear as the front folds move.
    for j in [-1, 1]:
        bead(V((j * 0.057, -0.199, 1.253 + i * 0.047)), 0.009, torso, brass)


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
        lambda u, v: uv(264 + 11 * sin(tau * v), 731 + 115 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(231 + 13 * sin(tau * v), 966 - 63 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (233, 878))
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
        [0.106, 0.108, 0.094, 0.087, 0.073, 0.066, 0.062, 0.065, 0.042],
        lambda u, v: uv(
            201 + 15 * sin(tau * v),
            235 + 99 * u,
        ),
    )
    textile(
        a - 0.016 * Z - 0.013 * X * s,
        0.087 * X,
        0.098 * Y,
        0.081 * Z,
        group(upper),
        (213, 244),
    )
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(187, 268 if i < 0.55 else 352, 14, 17),
        )
    oval(h, 0.045 * X, 0.046 * Y, 0.047 * Z, skin, group(lower), 18, 11)

    for j in range(6):
        u = 0.612 + 0.048 * j
        bead(sleeve(u, 0.5) + 0.003 * F, 0.008, sw(u), brass)

    def cuff(t, v):
        p = sleeve(0.863 + 0.136 * t, v)
        d = (h - k).normalized()
        return (
            p
            + 0.028 * t * d
            + (0.008 + 0.021 * t + 0.006 * sin(43 * v))
            * V((sin(tau * v), cos(tau * v), 0))
        )

    grid(
        17,
        67,
        lambda t, v: (
            cuff(t, v),
            group(lower),
            uv(155 + 8 * sin(16 * v), 433 + 19 * t),
        ),
        panel,
    )
    tube(lambda v: cuff(0.924, v), 0.003, group(lower), bone, 71, 4)
    for j in range(17):
        p = cuff(1, j / 17)
        ring(p, 0.006 * X, 0.012 * Z, 0.0017, group(lower), bone, 8, 4)
    # Double storm sleeve bearing the braids of office.
    w = group(f"Mantle.{s}")
    for k0 in range(2):

        def cowl(t, v):
            b = tau * v
            r = 0.084 + 0.041 * t + 0.013 * cos(11 * b - 2 * t) + 0.017 * k0
            return V(
                (
                    s * (0.167 + 0.148 * t) + r * sin(b),
                    -(r + 0.023) * cos(b) - 0.029,
                    1.689
                    - 0.283 * t
                    + 0.055 * k0
                    + 0.027 * t * sin(5 * b)
                    + 0.017 * cos(b)
                    - 0.024 * s * sin(b),
                )
            )

        grid(
            26,
            65,
            lambda t, v: (cowl(t, v), w, uv(221 + 16 * cos(21 * v), 186 + 52 * t)),
            panel,
        )
        grid(
            7,
            82,
            lambda t, v: (
                cowl(0.862 + 0.138 * t, v)
                + 0.003 * V((sin(tau * v), -cos(tau * v), 0)),
                w,
                (t, 11 * v),
            ),
            braid,
        )
        tube(lambda v: cowl(1, v), 0.0049, w, thread, 76, 5)

    def band(t, v):
        return V(
            (
                s * (0.201 + 0.032 * t) + 0.061 * (v - 0.5),
                -0.174 - 0.085 * t,
                1.634 - 0.289 * t,
            )
        )

    tape(band, lambda t, v: w, 5)
    for i in range(2):
        tube(
            lambda t: V(
                (
                    s * (0.153 + 0.228 * t),
                    -0.164 + 0.024 * t,
                    1.594 + 0.029 * t - 0.136 * sin(t * pi) - i * 0.017,
                )
            ),
            0.0039,
            w,
            brass,
            26,
            5,
        )

    # Standing collar, fitted flat across the shoulder.
    def lapel(t, v):
        return V(
            (
                s * (0.096 + 0.182 * t + 0.086 * v * t),
                -0.177 * cos(pi * v) - 0.069 * t,
                1.794 - 0.157 * t - 0.059 * t * sin(v * pi),
            )
        )

    grid(
        21,
        33,
        lambda t, v: (lapel(t, v), torso, uv(249 + 18 * cos(pi * v), 157 + 38 * t)),
        panel,
    )
    for v in [0, 1]:
        tube(lambda t: lapel(t, v), 0.0051, torso, thread, 21)
        stitch(lambda t: lapel(t, v) + 0.004 * F, torso, bone, 24)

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


# Four bent fingers wrap the suspended instrument. The spare hand is
# loose at rest, its fingertips pointing toward the tube of deeds.
for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    palm = h + 0.018 * F - 0.058 * Z
    oval(palm, 0.038 * X, 0.031 * Y, 0.069 * Z, skin, w, 21, 17)
    for j in range(4):
        a = palm + (j - 1.5) * 0.019 * X - 0.023 * Z
        if s < 0:
            q = a + 0.041 * F - 0.024 * Z
            r = q + 0.041 * F - 0.013 * Z
            p = r + 0.019 * Z - 0.014 * F
        else:
            q = a + 0.007 * F - 0.039 * Z
            r = q + 0.016 * F - 0.023 * Z
            p = r + 0.011 * F - 0.017 * Z
        finger([a, q, r, p], w, 0.011)
        arc(
            [h + 0.009 * (j - 1.5) * X + 0.032 * F, a + 0.024 * F, q + 0.011 * F],
            0.0023,
            w,
            skin,
            8,
            4,
        )
    finger(
        [
            palm,
            palm - 0.029 * s * X + 0.019 * F,
            palm - 0.047 * s * X + 0.037 * F - 0.021 * Z,
            palm - 0.044 * s * X + 0.054 * F - 0.043 * Z,
        ],
        w,
        0.015,
    )
    ring(palm + 0.01 * X - 0.029 * Z, 0.012 * X, 0.017 * Y, 0.0038, w, goldleaf, 19, 5)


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


# A valise, pleated seals of office and a rolled measuring sheet.
w = group("Valise")
p = bag + V((-0.021, -0.099, -0.126))
beam(p - 0.089 * Z, p + 0.107 * Z, 0.082, 0.042, w, leather)
beam(p + 0.023 * Z + 0.048 * F, p + 0.102 * Z + 0.048 * F, 0.091, 0.013, w, leather)
for i in sides:
    a = p + 0.058 * i * X + 0.044 * F
    beam(a - 0.087 * Z, a + 0.113 * Z, 0.009, 0.009, w, hemp)
    buckle(a + 0.023 * Z + 0.019 * F, 0, w, 0.013)
    beam(a + 0.106 * Z, bag + 0.01 * Z + i * 0.032 * X, 0.012, 0.014, w, leather)
    ring(a + 0.123 * Z, 0.011 * X, 0.012 * Z, 0.003, w, brass)
    stitch(lambda t: a + (0.106 - 0.198 * t) * Z + 0.013 * F, w, thread, 21, 0.001)
pin(p + 0.069 * F, w, 0.036)
w = group("Roll")
p = V((0.261, -0.184, 1.023))
tube(lambda t: p + V((0.061 * t, 0, 0.119 - 0.303 * t)), 0.046, w, bone, 18, 23)
for t in [0, 0.28, 0.41, 0.99]:
    a = p + V((0.061 * t, 0, 0.119 - 0.303 * t))
    ring(a, 0.047 * X, 0.046 * Y, 0.007, w, leather if 0 < t < 0.9 else thread)
    if t == 0 or t == 0.99:
        for j in range(5):
            ring(
                a,
                0.008 * (j + 1) * X,
                0.009 * (j + 1) * Y,
                0.0046,
                w,
                parchment if j % 2 else bone,
            )
w = group("Seal")
p = V((-0.132, -0.314, 0.987))
for s in sides:
    beam(p - 0.022 * s * X, p - 0.181 * Z + 0.054 * s * X, 0.024, 0.004, w, bone)
    stitch(
        lambda t: p + (-0.022 + 0.076 * t) * s * X - 0.178 * t * Z + 0.004 * F,
        w,
        thread,
        19,
    )
oval(p + 0.016 * F, 0.039 * X, 0.014 * Y, 0.036 * Z, seal, w, 23, 14)
ring(p + 0.025 * F, 0.031 * X, 0.032 * Z, 0.006, w, seal)
for j in range(5):
    arc(
        [
            p + 0.031 * F,
            p + 0.031 * F + 0.023 * (X * cos(j * tau / 5) + Z * sin(j * tau / 5)),
        ],
        0.003,
        w,
        seal,
        5,
    )
# Double-sided pivot. The luminous graduations extend along each arm of
# the divider so both remain readable in profile and through the draw.
w = group("Divider")
beam(dial + 0.024 * Z, dial + 0.083 * Z, 0.016, 0.017, w, brass)
ring(dial + 0.058 * Z, 0.036 * X, 0.026 * Z, 0.008, w, iron)
ring(dial, 0.067 * X, 0.067 * Z, 0.011, w, goldleaf, 49, 8)
oval(dial, 0.066 * X, 0.014 * Y, 0.066 * Z, iron, w, 38, 11)
for side in sides:
    c = dial + side * 0.018 * F
    ring(c, 0.065 * X, 0.065 * Z, 0.004, w, brass, 36)
    ring(c, 0.056 * X, 0.056 * Z, 0.003, w, goldleaf, 36)
    for i in range(12):
        a = i * tau / 12
        p = c + 0.042 * (X * sin(a) + Z * cos(a))
        oval(p, 0.011 * X, 0.004 * Y, 0.011 * Z, bone, w, 9, 6)
        ring(p, 0.012 * X, 0.012 * Z, 0.0019, w, brass, 12, 4)
    oval(c, 0.028 * X, 0.008 * Y, 0.028 * Z, goldleaf, w)
    oval(c + 0.007 * F * side, 0.024 * X, 0.006 * Y, 0.024 * Z, smoke, w)
    bead(c + 0.014 * F * side, 0.005, w, silver)
for s in sides:
    w = group(f"Legate.{s}")
    start = dial + 0.023 * X * s - 0.036 * Z
    tip = dial + 0.124 * X * s - 0.421 * Z
    mid = start.lerp(tip, 0.621)
    beam(start, mid, 0.016, 0.012, w, brass)
    for i in sides:
        for j in sides:
            arc(
                [
                    start + 0.014 * X * i + 0.012 * Y * j,
                    mid + 0.014 * X * i + 0.012 * Y * j,
                    tip,
                ],
                0.0024,
                w,
                goldleaf,
                11,
                4,
            )
        p = mid + 0.013 * F * i
        ring(p, 0.021 * X, 0.021 * Z, 0.004, w, goldleaf, 24, 5)
        bead(p, 0.011, w, silver)
        for j in range(8):
            ring(
                start.lerp(mid, (j + 0.38) / 8) + 0.014 * F * i,
                0.0078 * X,
                0.009 * Z,
                0.002,
                w,
                iron,
                11,
                4,
            )
    tube(
        lambda t: mid.lerp(tip, t),
        lambda t: 0.013 * (1 - 0.926 * t),
        w,
        goldleaf,
        16,
        8,
    )
flash = finish("The limit of a deed", (0.716, 0.592, 0.325), glow=0.91)
w = group("Rule")
# A drafting arc is written in the air between the opened dividers.
for i in range(3):
    r = 1.62 - 0.078 * i
    tube(
        lambda t: dial
        + V((r * sin((t - 0.5) * 0.948), -r * cos((t - 0.5) * 0.948), -0.112)),
        0.0051,
        w,
        flash,
        42,
        5,
    )
for j in range(33):
    a = (j / 32 - 0.5) * 0.948
    point = dial + V((0, 0, -0.112))
    d = X * sin(a) + F * cos(a)
    arc(
        [point + 1.46 * d, point + (1.678 if j % 4 else 1.756) * d],
        0.0038,
        w,
        flash,
        3,
        5,
    )
mesh.finish("The executor and the last measure")
counts = dict(Idle=121, Move=50, Attack=91, Hit=26, Victory=116, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 91, b / 91, c / 91, d / 91)

    step = float(name == "Move")
    inhale = cue(1, 19, 32, 48)
    open_roof = cue(9, 26, 39, 56)
    vent = cue(28, 43, 43.01, 61)
    recover = cue(47, 56, 65, 91)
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
            - 0.081 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.194 * step * cos(phase) * F + 0.107 * swing**2 * Z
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
        + -0.314 * inhale
        + 0.36 * vent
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
        "Queue",
        Q(X, 0.051 * breath + 0.219 * step - 0.095 * vent + 0.278 * hit + 0.216 * bow)
        @ Q(Y, 0.177 * sin(2 * p) + 0.19 * recover - 0.194 * listen),
    )
    key(
        "Cravat",
        Q(X, -0.077 + 0.031 * breath - 0.244 * vent - 0.267 * bow - 0.087 * step)
        @ Q(Y, 0.096 * step * sin(p) + 0.12 * recover),
    )
    key("Mirror", Q())
    key(
        "Seal",
        Q(X, -0.103 - 0.17 * step - 0.088 * vent - 0.114 * bow)
        @ Q(Y, 0.069 * sin(2 * p) + 0.173 * step * cos(p) - 0.241 * vent),
    )
    for s, (a, k, h) in arms.items():
        key(
            "Valise" if s < 0 else "Roll",
            Q(
                Y,
                -s
                * (
                    0.064
                    + 0.028 * breath
                    + 0.194 * step * abs(sin(p))
                    + 0.241 * kneel
                    + 0.102 * inhale
                    + 0.067 * vent
                ),
            )
            @ Q(X, -0.172 * step * s * cos(p) - 0.242 * kneel - 0.137 * back),
        )
        key(
            f"Temple.{s}",
            Q(
                X,
                0.029 * breath
                + 0.068 * step
                - 0.126 * inhale
                - 0.218 * vent
                + 0.148 * hit
                - 0.134 * trace,
            )
            @ Q(Y, 0.034 * breath - 0.133 * bow),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.054
                    + 0.021 * sin(p + s)
                    + 0.132 * step
                    + 0.221 * kneel
                    + 0.078 * hit
                    + 0.121 * vent
                    + 0.105 * inhale
                ),
            )
            @ Q(X, 0.017 + 0.043 * cos(2 * p + s) - 0.084 * step - 0.03 * vent),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            disp = V(
                (
                    -0.018
                    - 0.007 * breath
                    - 0.046 * step
                    - 0.262 * inhale
                    + 0.296 * vent
                    + 0.037 * hit
                    - 0.121 * bow,
                    -0.017 * breath
                    - 0.109 * step * cos(p)
                    - 0.157 * open_roof
                    - 0.52 * vent
                    - 0.231 * hit
                    - 0.498 * trace
                    - 0.247 * kneel,
                    0.012 * breath
                    + 0.031 * step
                    + 0.564 * inhale
                    + 0.134 * open_roof
                    + 0.446 * vent
                    + 0.138 * hit
                    + 0.171 * back
                    + 0.642 * trace
                    + 0.158 * kneel,
                )
            )
            hand = Q(Z, 0.211 * inhale + 0.133 * vent) @ Q(
                X,
                -0.017
                - 0.021 * breath
                - 0.194 * step * cos(p)
                - 0.816 * inhale
                - 1.421 * vent
                - 0.297 * hit
                - 0.421 * back
                - 2.698 * trace
                - 0.629 * kneel,
            )
        else:
            disp = V(
                (
                    0.024
                    + 0.009 * breath
                    + 0.121 * step
                    - 0.213 * inhale
                    + 0.213 * vent
                    + 0.092 * hit
                    + 0.056 * kneel,
                    -0.028 * breath
                    + 0.133 * step * cos(p)
                    - 0.472 * inhale
                    + 0.14 * vent
                    - 0.122 * back
                    - 0.37 * listen
                    - 0.382 * kneel,
                    0.024 * breath
                    + 0.049 * step
                    + 0.339 * inhale
                    + 0.184 * vent
                    + 0.136 * hit
                    + 0.121 * back
                    + 0.407 * listen
                    + 0.034 * kneel,
                )
            )
            hand = Q(Y, -0.129 - 0.922 * inhale + 0.388 * vent - 0.698 * listen) @ Q(
                X,
                -0.012 * breath
                + 0.168 * step * cos(p)
                - 0.649 * inhale
                - 0.244 * vent
                - 0.495 * hit
                - 0.759 * back
                - 0.633 * listen
                - 0.822 * kneel,
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.827 * X + 0.54 * Y - 0.678 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Mantle.{s}", turn.inverted() @ top.slerp(turn, 0.36))
        key(f"Hand.{s}", hand, target - h)
        if s < 0:
            key("Divider", Q())
            key("Rule", hand.inverted())
            b = rig.pose.bones["Rule"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(34, 43, 43.01, 55))
            b.keyframe_insert("scale", frame=round(t * counts[name]))
        key(
            f"Legate.{s}",
            Q(
                Y,
                -s
                * (
                    0.026 * sin(2 * p)
                    + 0.583 * open_roof
                    + 0.166 * vent
                    + 0.331 * trace
                    - 0.179 * bow
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
