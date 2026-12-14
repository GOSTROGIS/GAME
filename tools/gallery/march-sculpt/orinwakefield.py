"""Orin Wakefield • Last alto. Blender 4.3 -- model.glb."""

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
    "Orin Wakefield", bpy.data.armatures.new("The Lock Brethren")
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
rng = random.Random(215873)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.063, 1.928))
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
    shoulder = V((s * 0.313, 0, 1.643))
    elbow = V((s * 0.433, -0.046, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.47, -0.417, 1.521)) if s < 0 else V((0.071, -0.318, 1.607))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    p = V((s * 0.224, 0.046, 1.621))
    joint(f"Cope.{s}", p, p - 0.891 * Z, "Chest")
    p = V((0.132 + 0.043 * s, -0.298, 1.149))
    joint(f"Gate.{s}", p, p - 0.317 * Z, "Root")
grip = arms[-1][2] - 0.024 * Z + 0.064 * F
joint("Pipe", grip, grip + 0.48 * Z, "Hand.-1")
cloth = arms[1][2] + 0.071 * F - 0.033 * X
joint("Lace", cloth, cloth - 0.267 * Z, "Hand.1")
for j in range(3):
    p = grip + (0.423 + 0.016 * j) * Z
    joint(f"Note.{j}", p, p + 0.144 * Z, "Pipe")

mesh.sculpt()
panel = mesh.front = paint(
    "Lock silk",
    Path(__file__).resolve().parents[3]
    / "site/factions/lock_brethren/orin_wakefield.png",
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


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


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
hair = finish("Black ash", (0.013, 0.009, 0.007))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000606


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-312, 1, -63, 0.1),
    (-270, 101, -89, 118),
    (-242, 142, -93, 112),
    (-207, 173, -59, 149),
    (-173, 184, -41, 175),
    (-121, 189, -19, 195),
    (-79, 198, -5, 213),
    (-41, 189, 2, 218),
    (0, 180, 11, 219),
    (59, 183, 11, 224),
    (114, 179, 16, 221),
    (176, 165, 18, 196),
    (234, 127, 22, 153),
    (271, 71, 24, 82),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the last alto’s low cheeks and pursed lips.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + -13 * g(x - 116, z + 127, 39, 46)
    f += 24 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 31 * g(x, z + 31, 28, 52)
        + 37 * g(x, z + 71, 47, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 17 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 24 * g(x, z + 226, 61, 34) + 6 * g(x - 37, z + 251, 37, 21)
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


# Fit a separate complexion atlas to Orin. Fine pores and liver spots wrap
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
    - 0.313 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
# Light age marks over the dome, nose and temples.
for j in range(196):
    i = rng.randrange(8, W - 8)
    k = rng.randrange(int(0.63 * D), D - 12) if j % 4 else rng.randrange(132, 241)
    r = rand(1.16, 3.29)
    dx = rand(1.128, 1.594) if abs(x[k, i]) < 119 else rand(0.83, 1.17)
    yv, xv = np.mgrid[-5:6, -7:8]
    stain = np.clip(1.53 - ((xv / dx) ** 2 + yv**2) / r**2, 0, 1)
    tone[k - 5 : k + 6, i - 7 : i + 8] *= 1 - stain * rand(0.073, 0.247)

for j in range(139):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.041 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.541, 0.361, 0.259]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Orin • cheeks", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def skull(u, v):
    z = u * 595 - 312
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


grid(121, 129, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Gilt light", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Candle", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.1 + 24.3 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.496 - s * 0.009, 0.432)
    for r, d, m in [
        (0.0093, 0.0025, eye),
        (0.0053, 0.0047, sable),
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
        z = 55 - 36 * (i / 33) ** 1.26 + 8 * sin(i * 0.196) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00194 * (1.021 - t),
            H,
            rng.choice([hair, whisker, hair]),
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
            s * (178 + 33 * r * sin(a) + 13 * r * cos(a)),
            4 - 18 * r + 21 * r * sin(a) + 7 * sin(11 * t),
            -51 + 57 * r * cos(a),
        )

    grid(19, 33, lambda t, v: (pinna(t, v), H, (t, v)), skin)
    tube(lambda v: pinna(0.95, v), 0.0024, H, skin, 43, 6)
    tube(lambda v: pinna(0.6, v * 0.779) + 0.001 * F, 0.0016, H, blush, 23, 5)
    oval(pinna(0.22, 0.572), 0.004 * X, 0.002 * Y, 0.007 * Z, fold, H)


def mouth(u, v, k):
    x = 97 * (u - 0.5)
    z = (
        -168
        - 5 * abs(2 * u - 1) ** 2
        + ((12 if k else -15) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((32 if k else -29) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (13.1 + 6.2 * sin(pi * v) - 13.8 * v**3))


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
rgba[:, :, :3] = np.array([0.456, 0.307, 0.238]) + grad * np.array(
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
    sable,
)
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
scarlet = finish("Alto scarlet", (0.42, 0.015, 0.011), 0.119, 0.367)
ivory = finish("Pulpit lace", (0.61, 0.476, 0.327), rough=0.791)
river = finish("Verdigris", (0.041, 0.108, 0.129), 0.512, 0.441)
gilt = finish("Bell brass", (0.387, 0.213, 0.042), 0.74, 0.296)
midnight = finish("Cantor’s satin", (0.012, 0.014, 0.04), 0.114, 0.51)
echo = finish("Sluice echo", (0.089, 0.403, 0.339), 0.542, 0.137, 0.527)
shader = echo.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = (0.026, 0.161, 0.147, 1)
shader.inputs["Metallic"].default_value = 0.391
shader.inputs["Roughness"].default_value = 0.231


# Wet combed hair follows the temples onto the nape. Short locks are
# lifted only a few millimetres above an unbroken cap.
def scalp(t, v, r=0):
    a = tau * v
    z = 137 + 31 * cos(2 * a) - 268 * ease((0.921 - cos(a)) / 0.916)
    z = z * (1 - t) + 281 * t
    x, y, d = section(z)
    return pt((x + 13 + r) * sin(a), y - (d + 13 + r) * cos(a), z + 9 * t)


grid(21, 67, lambda t, v: (scalp(t, v), H, (v, t)), hair)
oval(head + 0.166 * Z + 0.021 * Y, 0.039 * X, 0.041 * Y, 0.012 * Z, hair, H, 17, 7)
for s in sides:
    for i in range(59):
        a = (0.014 + i / 59) * 0.5

        def lock(t):
            return scalp(t, a * s + 0.061 * s * t, 4 + 7 * sin(i * 4 + t * 7))

        tube(lock, lambda t: 0.0036 * (1 - t**1.4), H, hair if i % 6 else tar, 18, 5)
        if a > 0.21:
            p = scalp(0.051, a * s)
            arc(
                [p, p + 0.035 * Y - 0.039 * Z, p + 0.021 * Y - 0.113 * Z],
                lambda t: 0.009 * (1 - t * t),
                H,
                hair,
                9,
                5,
            )
    for i in range(4):
        tube(
            lambda t: facepos(s * (12 + 74 * t), 91 + i * 13 + 6 * cos(4 * t), 0.47),
            lambda t: 0.00079 * sin(pi * t),
            H,
            skin,
            14,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (46 + 36 * t + 4 * j), -97 - t * (69 + 5 * j) + 7 * sin(5 * t), 0.54
            ),
            lambda t: 0.00077 * sin(pi * t),
            H,
            skin,
            15,
            4,
        )
# Jowl folds nest down over the blue neckband.
oval(head - 0.147 * Z + 0.023 * Y, 0.117 * X, 0.103 * F, 0.082 * Z, skin, H, 27, 16)
for j in range(2):
    tube(
        lambda t: head
        + V(
            (
                0.102 * cos(t * pi),
                0.013 - 0.101 * sin(t * pi),
                -0.149 - 0.017 * j - 0.021 * sin(t * pi),
            )
        ),
        lambda t: 0.0061 * sin(t * pi),
        H,
        skin,
        31,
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
            (x * 1.255 + fold) * sin(a),
            -(y * 1.321 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(397 + 34 * sin(tau * v), 566 - 56 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(433 + 55 * t, 1215 + 15 * v)),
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


def dress(t, v, extra=0):
    a = tau * v
    r = (
        0.323
        + 0.178 * t
        + 0.021 * cos(14 * a + t * 2)
        + 0.016 * sin(29 * a + t * 4)
        + extra
    )
    return V(
        (
            r * sin(a),
            -(r - 0.017) * cos(a) + 0.033 * t,
            1.176
            - 0.954 * t
            - 0.019 * t * sin(3 * a)
            - 0.011 * t * cos(23 * a)
            + 0.017 * t * sin(a * 17),
        )
    )


def apron(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.533) * ease(abs(sin(tau * v)) * 3.5),
    )


grid(
    39,
    104,
    lambda t, v: (dress(t, v), apron(t, v), uv(386 + 49 * sin(tau * v), 767 + 368 * t)),
    panel,
)
for i in range(4):

    def wave(v):
        return 0.801 + 0.106 * (i // 2) + 0.017 * (i % 2) + 0.014 * sin(24 * tau * v)

    tube(
        lambda v: dress(wave(v), v, 0.004),
        0.0051,
        lambda v: apron(wave(v), v),
        gilt,
        177,
        5,
    )


# Citrine yoke over the white procession cope.
def tippet(t, v):
    a = tau * v
    k = 0.144 + 0.419 * t + 0.013 * cos(28 * a + t * 7)
    return V(
        (
            k * sin(a),
            -0.016 - 0.76 * k * cos(a),
            1.794
            - 0.336 * t
            + 0.274 * t * abs(sin(a)) ** 3
            - 0.061 * t**8
            + 0.013 * sin(8 * a + t),
        )
    )


grid(
    29,
    96,
    lambda t, v: (tippet(t, v), torso, uv(376 + 47 * sin(v * tau), 318 + 57 * t)),
    panel,
)
for i in range(2):
    tube(
        lambda v: tippet(0.87 + 0.063 * i + 0.027 * sin(23 * tau * v), v),
        0.0056,
        torso,
        brass,
        167,
    )
    tube(
        lambda v: tippet(0.026 + 0.079 * i, v),
        0.016,
        torso,
        gilt if i else midnight,
        61,
    )
for s in sides:
    w = group(f"Cope.{s}")

    def cape(t, v):
        a = pi * v
        k = 0.434 + 0.172 * t + 0.027 * cos(26 * a + t * 4)
        return V(
            (
                s * k * cos(a * 0.5 - 0.223 * (1 - v)),
                0.039 + 0.552 * sin(a * 0.5) + 0.169 * t + 0.026 * cos(18 * a + t),
                1.661 - 0.072 * v - (1.277 + 0.04 * sin(11 * a)) * t,
            )
        )

    grid(
        39,
        64,
        lambda t, v: (cape(t, v), w, uv(703 + 38 * sin(v * pi), 709 + 461 * t)),
        panel,
    )
    for j in range(4):
        tube(
            lambda v: cape(0.889 + 0.023 * j + 0.016 * sin(7 * tau * v), v),
            0.0058,
            w,
            gilt,
            121,
            5,
        )
    p = V((0.132 + 0.043 * s, -0.317, 1.149))
    w = group(f"Gate.{s}")
    m = river if s < 0 else gilt
    ring(p - 0.053 * Z, 0.021 * X, 0.053 * Z, 0.005, w, brass)
    p -= 0.131 * Z
    for j in range(3):
        ring(
            p + 0.023 * (cos(tau * j / 3) * Z + sin(tau * j / 3) * X),
            0.018 * X,
            0.019 * Z,
            0.0061,
            w,
            m,
            17,
        )
    arc([p - 0.019 * Z, p - 0.179 * Z], 0.01, w, m)
    for t in [0.071, 0.109, 0.158, 0.171]:
        ring(p - t * Z, 0.012 * X, 0.012 * Y, 0.0031, w, brass, 13)
    for t in [0.124, 0.153]:
        arc([p - t * Z, p - t * Z + s * 0.039 * X], 0.008, w, m)
for i in range(3):
    tube(
        lambda v: jerkin(
            0.242 + 0.021 * cos(v * 108 + tau * i / 3),
            v * tau,
            0.037 + 0.011 * sin(v * 108 + tau * i / 3),
        ),
        0.012,
        waist,
        gilt,
        163,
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 1031 + 243 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(288 + 19 * sin(tau * v), 1417 - 32 * u)),
        scarlet,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (296, 1379))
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
        [0.101, 0.112, 0.133, 0.14, 0.129, 0.123, 0.139, 0.091, 0.044],
        lambda u, v: uv(423 + 31 * sin(tau * v), 521 + u * 231),
    )
    textile(a, 0.111 * X, 0.126 * Y, 0.083 * Z, group(upper), (357, 543))
    for j in range(4):
        t = 0.636 + 0.027 * j
        tube(
            lambda v: sleeve(t + 0.017 * sin(8 * tau * v), v),
            0.006,
            sw(t),
            gilt if j % 2 else midnight,
            71,
            5,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.068 * X, 0.071 * F, 0.069 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.043 - 0.031 * j) * Z
            u = [
                p - 0.061 * X - 0.041 * F,
                p - 0.061 * X + 0.031 * F,
                p - 0.026 * X + 0.059 * F,
                p + 0.029 * X + 0.061 * F,
                p + 0.048 * X + 0.049 * F,
            ]
        else:
            p = cloth + (0.037 - 0.026 * j) * Z
            u = [
                p + 0.059 * X - 0.036 * F,
                p + 0.063 * X + 0.014 * F,
                p + 0.019 * X + 0.047 * F,
                p - 0.026 * X + 0.049 * F,
                p - 0.049 * X + 0.017 * F,
            ]
        arc(u, lambda t: 0.0171 - 0.0041 * t, w, skin, 14, 7)
        for b in u[1:4]:
            bead(b, 0.016, w, skin)
        oval(u[-1] + 0.011 * F, 0.01 * X, 0.005 * F, 0.008 * Z, blush, w, 8, 4)
    arc(
        [
            h,
            h - 0.061 * s * X + 0.047 * Z,
            h - 0.046 * s * X + 0.068 * Z + 0.044 * F,
            h - 0.023 * s * X + 0.059 * Z + 0.081 * F,
        ],
        0.017,
        group(f"Thumb.{s}"),
        skin,
    )
w = group("Lace")
oval(cloth, 0.054 * X, 0.054 * Y, 0.063 * Z, ivory, w)


def lace(t, v):
    return cloth + V(
        (
            (0.137 + 0.121 * t) * (v - 0.5) - 0.053 * t,
            0.031 * cos(v * 21 + t * 3) - 0.121 * t,
            -t * (0.231 + 0.071 * cos(v * pi * 3)),
        )
    )


grid(23, 46, lambda t, v: (lace(t, v), w, uv(481 + 47 * v, 318 + 99 * t)), panel)
for j in range(27):
    p = lace(1, j / 26)
    ring(p, 0.007 * X, 0.009 * Z, 0.0019, w, ivory, 8, 3)
w = group("Pipe")


def pipe(t, v):
    a = tau * v
    r = mesh.smooth(
        [0.031, 0.049, 0.052, 0.054, 0.049, 0.049, 0.051, 0.051, 0.046, 0.074, 0.129],
        t * 10,
    )
    return grip + (0.473 - 1.664 * (1 - t)) * Z + r * (cos(a) * F + sin(a) * X)


grid(
    61,
    41,
    lambda t, v: (pipe(t, v), w, uv(222 + 17 * sin(v * tau), 833 - 242 * t)),
    panel,
)
for t in [0.013, 0.318, 0.334, 0.788, 0.874, 0.897, 0.991]:
    tube(lambda v: pipe(t, v), 0.0067, w, gilt, 34, 6)
for i in range(13):
    tube(
        lambda t: pipe(0.881 + 0.112 * t, (i + 0.264 * sin(t * pi)) / 13),
        0.0034,
        w,
        gilt,
        11,
        5,
    )
oval(grip + 0.411 * Z, 0.087 * X, 0.087 * Y, 0.011 * Z, tar, w, 31, 7)
oval(pipe(0.166, 0), 0.029 * X, 0.007 * Y, 0.064 * Z, sable, w)
for i in range(4):
    a = 0.391 + 0.089 * i
    p = pipe(a, 0.103) + 0.019 * F
    ring(p, 0.021 * X, 0.021 * Z, 0.003, w, edge)
    oval(p, 0.019 * X, 0.006 * F, 0.019 * Z, gilt, w)
    arc([p, p + 0.037 * X, p + 0.037 * X + 0.144 * Z], 0.0047, w, edge)
    bead(p + 0.037 * X + 0.144 * Z, 0.009, w, gilt)
for j in range(3):
    p = grip + (0.423 + 0.016 * j) * Z
    r = 0.074 + 0.014 * j
    ring(p, r * X, r * F, 0.0043, group(f"Note.{j}"), echo, 39, 6)

mesh.finish("A note caught in the sluice")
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
        0.019
        + 0.053 * breath
        + 0.117 * step * cos(p)
        - 0.146 * inhale
        + 0.211 * vent
        - 0.173 * hit
        + 0.181 * trace,
    ) @ Q(
        X,
        0.036
        + 0.029 * cos(p)
        + 0.047 * step
        - 0.126 * inhale
        + 0.168 * vent
        - 0.161 * hit
        + 0.116 * back
        + 0.169 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            -0.064
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.124
            + 0.031 * cos(p)
            + 0.147 * inhale
            - 0.161 * vent
            - 0.213 * trace
            + 0.23 * bow,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.231 * step * max(0, cos(p) * s)
                - 0.171 * vent
                - 0.079 * hit
                - 0.089 * trace
                - 0.164 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.013 * breath
                + 0.016 * step * cos(p)
                - 0.033 * inhale
                + 0.171 * vent * (s > 0)
                + 0.031 * hit
                - 0.054 * trace
                + 0.036 * bow,
            ),
        )
        key(
            f"Cope.{s}",
            Q(
                X,
                0.021
                + 0.024 * breath
                + 0.091 * step * cos(p + 0.443 * s)
                + 0.119 * inhale
                - 0.121 * vent
                + 0.11 * hit
                + 0.071 * trace
                - 0.188 * bow,
            ),
        )
        key(
            f"Gate.{s}",
            Q(
                X,
                -0.19
                + 0.081 * sin(p + 0.319 * s)
                - 0.312 * step * max(0, cos(p) * s)
                + 0.082 * inhale
                - 0.351 * vent
                + 0.101 * hit
                - 0.217 * trace
                - 0.294 * bow,
            ),
        )
    key(
        "Lace",
        Q(
            X,
            -0.14
            + 0.047 * breath
            - 0.174 * step * cos(p)
            - 0.177 * inhale
            + 0.361 * vent
            + 0.331 * hit
            - 0.271 * trace
            - 0.341 * bow,
        ),
    )
    key(
        "Pipe",
        Q(
            Y,
            0.017 * breath
            + 0.026 * step
            - 0.063 * inhale
            + 0.033 * vent
            + 0.038 * hit
            + 0.081 * trace,
        ),
    )
    for j in range(3):
        flight = cue(35 + 2 * j, 49, 49.01, 64 + 2 * j)
        key(
            f"Note.{j}",
            Q(
                Z,
                0.037 * breath
                + 0.121 * step
                + 0.116 * inhale
                + 0.791 * vent
                + 0.163 * hit
                - 0.161 * trace,
            ),
            flight * (0.477 + 0.203 * j) * Z,
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.064
                    - 0.033 * breath
                    + 0.056 * step * cos(p)
                    - 0.247 * inhale
                    + 0.027 * vent
                    + 0.061 * hit
                    + 0.137 * trace,
                )
                @ Q(
                    Y,
                    -0.043
                    + 0.031 * breath
                    + 0.064 * step
                    - 0.183 * inhale
                    + 0.023 * vent
                    + 0.084 * hit
                    + 0.023 * trace
                    + 0.348 * bow,
                )
                @ Q(
                    X,
                    0.024
                    + 0.039 * cos(p)
                    + 0.113 * step * cos(p)
                    - 0.193 * inhale
                    + 1.521 * vent
                    + 0.231 * recover
                    - 0.236 * hit
                    + 0.161 * listen
                    - 0.111 * trace
                    + 0.39 * kneel,
                )
            )
            target = h + V(
                (
                    -0.017 * breath
                    - 0.037 * step
                    - 0.121 * inhale
                    + 0.263 * vent
                    - 0.034 * hit
                    - 0.029 * trace
                    - 0.129 * kneel,
                    -0.021 * breath
                    - 0.079 * step * cos(p)
                    + 0.18 * inhale
                    - 0.416 * vent
                    - 0.061 * hit
                    - 0.12 * trace
                    - 0.037 * bow,
                    0.021
                    + 0.018 * cos(p)
                    - 0.02 * step
                    + 0.194 * inhale
                    - 0.121 * vent
                    + 0.087 * hit
                    + 0.287 * trace
                    + 0.013 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                -0.086
                + 0.061 * breath
                - 0.104 * step * cos(p)
                - 0.165 * inhale
                + 0.251 * vent
                - 0.104 * hit
                - 0.187 * listen,
            ) @ Q(
                X,
                0.033
                + 0.029 * breath
                - 0.112 * step * cos(p)
                - 0.153 * inhale
                + 0.196 * vent
                + 0.201 * hit
                + 0.103 * trace
                - 0.089 * kneel,
            )
            target = h + V(
                (
                    0.018 * breath
                    + 0.057 * step
                    - 0.057 * inhale
                    + 0.377 * vent
                    + 0.064 * hit
                    + 0.014 * trace
                    + 0.073 * bow,
                    -0.031 * breath
                    - 0.049 * step * cos(p)
                    + 0.031 * inhale
                    - 0.014 * vent
                    - 0.033 * hit
                    + 0.046 * trace
                    - 0.041 * bow,
                    0.022
                    + 0.053 * cos(p)
                    - 0.061 * step
                    + 0.123 * inhale
                    - 0.263 * vent
                    - 0.201 * hit
                    + 0.181 * trace
                    - 0.176 * kneel,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.421 * s * X + 0.637 * Y - 0.781 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
