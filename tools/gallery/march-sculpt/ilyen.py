"""Ilyen Doorborn • Speaker for the Outer Age. Blender 4.3 -- model.glb."""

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
    "Ilyen Doorborn", bpy.data.armatures.new("The rib door")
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
rng = random.Random(7393)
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
    hip = V((s * 0.097, 0, 1.05))
    knee = V((s * 0.112, -0.051, 0.578))
    ankle = V((s * 0.132, 0.009 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.212, 0, 1.652))
    elbow = V((s * 0.279, 0.022, 1.31))
    wrist = V((s * 0.324, -0.111, 0.997))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.158 * s * X, chest + 0.346 * s * X - 0.986 * Z, "Root")
    for j in range(4):
        pivot = wrist + 0.089 * F + (j - 1.5) * 0.022 * Z
        joint(f"Finger.{s}.{j}", pivot, pivot + 0.088 * F, f"Hand.{s}")
hinge = V((0.038, -0.202, 1.514))
joint("Lintel", hinge, hinge + 0.076 * Z, "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Mourning scales",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/charnel-households/ilyen-doorborn-outer-age-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.451
shader.inputs["Specular IOR Level"].default_value = 0.358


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


shader.inputs["Metallic"].default_value = 0.33
skin = finish("Black nacre", (0.016, 0.017, 0.023), 0.61, 0.231)
blush = finish("Cold fire", (0.023, 0.024, 0.036), 0.49, 0.28)
fold = finish("Obsidian", (0.002, 0.001, 0.003), 0.19, 0.337)
hair = finish("Lava glass", (0.005, 0.006, 0.008), 0.38, 0.296)
pearl = finish("Reflection", (0.692, 0.751, 0.864), 0.3, 0.198)
brass = finish("Tarnished pewter", (0.201, 0.167, 0.142), 0.72, 0.36)
tar = finish("Charcoal piping", (0.011, 0.014, 0.019), 0.37, 0.37)
ebony = finish("Night velvet", (0.004, 0.005, 0.008), 0.02, 0.656)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000507


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-272, 43, -125, 67),
    (-253, 84, -102, 99),
    (-216, 124, -59, 147),
    (-167, 148, -33, 178),
    (-119, 157, -17, 194),
    (-71, 176, -2, 208),
    (-31, 179, 2, 214),
    (0, 176, 11, 219),
    (56, 173, 14, 224),
    (117, 175, 24, 218),
    (169, 162, 27, 206),
    (224, 135, 31, 169),
    (265, 81, 36, 113),
    (283, 1, 35, 1),
]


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


# Contours stay continuous through the temples and lower jaw.
def feature(x, z):
    x = abs(x)
    f = -28 * g(x - 104, z + 64, 57, 39) + 8 * g(x - 121, z + 118, 29, 44)
    f += 21 * g(x - 79, z - 4, 47, 27) - 17 * g(x - 71, z - 41, 57, 27)
    f -= (
        17 * g(x, z - 16, 27, 61)
        + 23 * g(x, z + 32, 29, 59)
        + 41 * g(x, z + 77, 34, 28)
    )
    f -= 29 * g(x - 39, z + 87, 21, 21) + 9 * g(x, z + 97, 9, 17)
    f += 6 * g(x - (47 - (z + 88) * 0.45), z + 115, 5, 34)
    f -= 28 * g(x, z + 146, 73, 42) + 7 * g(x - 12, z + 118, 7, 19)
    f += 7 * g(x, z + 192, 49, 13) - 13 * g(x, z + 224, 55, 27)
    f += 3 * g(x - 84, z + 36 + 0.004 * (x - 74) ** 2, 43, 5)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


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


tone = np.random.default_rng(866).normal(0.936, 0.064, (D, W))
tone += 0.141 * dapple(116, -63, 52, 42) + 0.112 * dapple(0, -67, 21, 43)
tone -= 0.448 * dapple(81, 2, 45, 31) + 0.168 * dapple(0, -195, 52, 11)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.142, 0.146, 0.171]
complexion = finish("Silvered basalt", (0.016, 0.017, 0.023), 0.61, 0.233)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.413
tree = complexion.node_tree
im = bpy.data.images.new("Ilyen • silvered basalt", width=W, height=D)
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
oval(head - 0.207 * Z, 0.079 * X, 0.082 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -5 + 8 * u + f * (-12 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hidden village " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.251
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.207
    eye_image = bpy.data.images.new("Ilyen iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.49) * 82
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.02
                else (
                    (0.076, 0.076, 0.093)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.207 + tint, 0.215 + tint, 0.25 + tint)
                        if r <= 16
                        else (0.247, 0.259, 0.293)
                    )
                )
            )
            pixel[row, col, :3] = (
                np.array(value) * (0.67 + 0.33 * sin(pi * u)) * (1 - 0.44 * v**4)
            )
    eye_image.pixels.foreach_set(pixel.ravel())
    eye_image.pack()
    node = layer.nodes.new("ShaderNodeTexImage")
    node.image = eye_image
    layer.links.new(
        node.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"]
    )
    grid(15, 44, lambda u, v: (aperture(u, v), H, (u, v)), colour)
    bead(aperture(0.49 - 0.047 * s, 0.691) + F * 0.0012, 0.00136, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0013 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00095 if k else 0.00043,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 30 + 24 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00158 * (1.11 - t),
            H,
            rng.choice([hair, hair, fold]),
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
            lambda t: 0.00037 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 34, -96, 4.8), 0.0058 * X, 0.0021 * F, 0.0023 * Z, fold, H)
    ear = pt(s * 178, -22, -61)
    oval(ear, 0.017 * X, 0.019 * Y, 0.032 * Z, skin, H)
    ring(ear + s * 0.012 * X, Y * 0.014 + 0.006 * Z, Z * 0.029, 0.0037, H, skin)
    oval(ear + 0.014 * s * X + 0.004 * F, 0.005 * X, 0.011 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 143 * (u - 0.5)
    z = (
        -146
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -25) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (7.9 + 7.1 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Smoky quartz", (0.016, 0.012, 0.017), 0.45, rough=0.244)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.139, 0.124, 0.145]) + grad * np.array(
    [-0.017, -0.015, 0.011]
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
# Dress leather: dye the train with the portrait's charcoal pigment.
# A warped field of overlapping scales breaks up the long skirts.
leather = panel.copy()
leather.name = "Mother of scales"
sample = next(n for n in leather.node_tree.nodes if n.type == "TEX_IMAGE")
art = sample.image
aw, ah = art.size
pigment = np.array(art.pixels[:]).reshape(ah, aw, 4)[::-1, :, :3]
v, u = np.mgrid[:712, :976]
p = (u + 3 * np.sin(u * 0.033 + v * 0.022)) / 24
q = (v + 2 * np.sin(0.073 * v + 0.046 * u)) / 15
diff = np.ones_like(p) * 10
cell = np.zeros_like(q)
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        h = np.floor(p) + i
        k = np.floor(q) + j
        dx = p - h - 0.37 * np.sin(h * 5 + k * 7)
        dy = q - k - 0.29 * np.sin(k * 13 + h * 3)
        val = dx * dx + dy * dy
        cell = np.where(
            val < diff, 0.089 * np.cos(k * 7 + h * 3) + 0.168 * dy - 0.18 * val, cell
        )
        diff = np.minimum(diff, val)
grain = np.random.default_rng(494).normal(1, 0.056, p.shape) + cell
photo = pigment[
    ((441 + 94 * np.cos(q * 0.37 + p * 0.09)) * ah / 880).astype(int),
    ((217 + 7 * np.sin(p * 0.32 + q * 0.31)) * aw / 587).astype(int),
]
rgba = np.ones((*grain.shape, 4), np.float32)
rgba[:, :, :3] = grain[:, :, None] * [0.117, 0.128, 0.146] + 0.24 * photo
sample.image = bpy.data.images.new("The outer scales", width=976, height=712)
sample.image.pixels.foreach_set(rgba.ravel())
sample.image.pack()


# Interlocked rolls taper towards the nape.
def crown(a, t):
    bottom = 0.537 * cos(a) + 0.143 + 0.041 * sin(5 * a) - 0.023 * cos(9 * a)
    b = bottom + t * (pi / 2 - bottom)
    return head + V(
        (
            0.098 * sin(a) * cos(b),
            0.015 - 0.135 * cos(a) * cos(b),
            0.014 + 0.145 * sin(b),
        )
    )


grid(33, 74, lambda t, v: (crown(v * tau, t), H, (v, t)), hair)
for j in range(21):
    phase = tau * j / 21
    for k in range(3):

        def curl(t):
            a = phase + 0.742 * t
            b = k * tau / 3 + tau * 5 * t
            return crown(a, t) + V(
                (0.006 * cos(b) * cos(a), 0.009 * cos(b) * sin(a), 0.007 * sin(b))
            )

        tube(
            curl,
            lambda t: 0.0122 * (1 - 0.532 * t) * (0.337 + 0.663 * ease(t * 16)),
            H,
            hair if k else tar,
            56,
            6,
        )
for i in range(72):
    a = i * 2.4
    r = sqrt((i + 0.5) / 72)
    c = head + V(
        (
            0.104 * r * cos(a),
            0.11 + 0.065 * sqrt(1 - r * r) - 0.031 * r * sin(a),
            0.051 + 0.098 * r * sin(a),
        )
    )
    oval(c, 0.015 * X, 0.014 * Y, 0.019 * Z, hair, H, 8, 6)
    ring(c, 0.014 * X, 0.009 * Y + 0.016 * Z, 0.007, H, hair if i % 5 else tar, 13, 6)
for i in range(51):
    a = (i / 50 - 0.5) * 2.84

    def tuft(t):
        x = a + 0.156 * t
        return (
            crown(x, 0.11 * t)
            + 0.005 * V((sin(x), -cos(x), 0.34))
            + 0.007 * (t - 1) * Z
        )

    tube(tuft, lambda t: 0.0039 * (0.23 + 0.77 * sin(t * 2.31)), H, hair, 9, 5)


# The upper shell and skirt share a waistline. The opening below
# the door widens into two independent pleated fronts.
def jacket(t, a):
    x, y, z = profile(
        [
            (0.161, 0.146, 1.237),
            (0.157, 0.141, 1.324),
            (0.174, 0.148, 1.4),
            (0.213, 0.174, 1.49),
            (0.211, 0.154, 1.563),
            (0.22, 0.129, 1.653),
            (0.213, 0.111, 1.698),
            (0.091, 0.092, 1.748),
        ],
        t,
    )
    d = (
        0.004 * sin(22 * a + 7 * t)
        + 0.003 * sin(35 * a - 17 * t)
        + 0.002 * sin(84 * t + 9 * a)
    )
    return V(
        (
            (x + d) * sin(a),
            -(y + d) * cos(a)
            - 0.01
            - 0.013
            * exp(-(((t - 0.45) / 0.18) ** 2) - ((abs(sin(a)) - 0.43) / 0.32) ** 2),
            z,
        )
    )


def jt(t):
    return mix("Root", "Chest", ease((t + 0.04) / 0.25))


grid(
    39,
    86,
    lambda t, v: (jacket(t, tau * v), jt(t), (0.97 * v, 0.657 + 0.342 * t)),
    leather,
)
tube(lambda t: jacket(t, 0) + 0.002 * F, 0.0031, jt, tar, 44)
stitch(lambda t: jacket(t, 0) + 0.004 * F, jt, brass, 47, 0.00078)


def collar(t, v):
    a = (0.026 + 0.342 * t * t) + (tau - 0.052 - 0.684 * t * t) * v
    d = 0.103 - 0.012 * sin(t * pi) + 0.008 * t + 0.003 * sin(8 * a + 5 * t)
    return V(
        (
            d * sin(a),
            -0.014 - d * 1.023 * cos(a),
            1.704 + t * (0.128 - 0.047 * cos(a) + 0.014 * sin(a) ** 2),
        )
    )


for delta, m in [(0, panel), (0.005, tar)]:
    grid(
        12,
        62,
        lambda t, v: (
            collar(t, v).lerp(V((0, -0.014, collar(t, v).z)), delta * 10),
            torso,
            uv(254 + 8 * sin(tau * v), 153 - 19 * t),
        ),
        m,
        delta > 0,
    )
for v in [0, 1]:
    tube(lambda t: collar(t, v), 0.003, torso, brass, 16)
for t in [0.12, 0.97]:
    tube(lambda v: collar(t, v), 0.0036, torso, tar, 64)
    stitch(lambda v: collar(t, v), torso, brass, 73)


def skirt(t, v):
    a = pi * v + (1 - abs(v)) * (1 if v >= 0 else -1) * (0.47 * t**0.74)
    d = (0.005 + 0.009 * t) * sin(13 * a - 3 * t) + 0.003 * cos(24 * a + 9 * t)
    x = 0.151 + 0.255 * t**0.88 + 0.009 * sin(2 * pi * t) + d
    y = 0.138 + 0.194 * t**0.86 + 0.024 * sin(pi * t) + d
    return V(
        (
            x * sin(a),
            -y * cos(a) - 0.01 + 0.061 * t,
            1.263 - 1.126 * t + 0.021 * sin(9 * a) * t**3,
        )
    )


def swt(t, v):
    q = ease(t * 1.35)
    f = ease((1 - abs(v)) / 0.62)
    return (("Root", 1 - q), ("Hem", q * (1 - f)), (f"Flap.{1 if v>=0 else -1}", q * f))


for s in sides:

    def train(t, v):
        return skirt(t, s * max(1e-6, v))

    def weights(t, v):
        return swt(t, s * max(1e-6, v))

    grid(
        51,
        68,
        lambda t, v: (
            train(t, v),
            weights(t, v),
            (0.5 + s * 0.498 * v, 0.659 - 0.658 * t),
        ),
        leather,
        s > 0,
    )
    for v in [0, 0.351, 0.773, 1]:
        tube(lambda t: train(t, v), 0.0048, lambda t: weights(t, v), tar, 52)
    tube(lambda t: train(t, 0) + 0.004 * F, 0.0019, lambda t: weights(t, 0), brass, 53)
    stitch(
        lambda t: train(t, 0.007) + 0.003 * F,
        lambda t: weights(t, 0.007),
        brass,
        76,
        0.001,
    )
    tube(lambda v: train(1, v), 0.005, lambda v: weights(1, v), tar, 69)
    tube(lambda v: train(0.994, v), 0.0017, lambda v: weights(0.994, v), brass, 69)
    tube(lambda t: jacket(t, s * (0.832 + 0.293 * t)), 0.0029, jt, tar, 32)
    tube(lambda t: jacket(t, s * (2.51 + 0.26 * sin(t * pi))), 0.0034, jt, tar, 32)
oval(V((0, 0, 1.108)), 0.184 * X, 0.146 * Y, 0.182 * Z, tar, waist, 31, 22)
tube(lambda t: jacket(t, pi), 0.0033, jt, tar, 47)
stitch(lambda t: jacket(t, pi) + 0.003 * Y, jt, brass, 48, 0.00069)
for i in range(5):
    bead(collar(0.24 + 0.13 * i, 0.5), 0.0036, torso, brass)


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
            + 0.0038 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0025 * sin(15 * pi * v + 3 * u)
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
        [0.102, 0.103, 0.101, 0.086, 0.069, 0.077, 0.065, 0.053, 0.046],
        lambda u, v: uv(311 + 10 * sin(tau * v), 531 + 231 * u),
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
                0.073 * sin(a) * q * (1 - 0.4 * max(0, cos(a)) ** 2),
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(311 + 12 * sin(tau * v), 768 - u * 61)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.069 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (311, 743))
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
        [0.071, 0.069, 0.058, 0.051, 0.047, 0.053, 0.046, 0.041, 0.051],
        lambda u, v: uv(
            197 - 34 * u + 11 * sin(tau * v),
            224 + 172 * u,
        ),
    )
    textile(a, 0.072 * X, 0.077 * Y, 0.077 * Z, group(upper), (194, 198))
    for i in [0.068, 0.456, 0.523, 0.867, 0.88, 0.97]:
        tube(
            lambda t: sleeve(i + 0.005 * sin(t * tau), t),
            0.0036,
            sw(i),
            brass if i == 0.88 else tar,
            33,
        )
    tube(lambda t: sleeve(t, 0.25 if s > 0 else 0.75), 0.0027, sw, tar, 54)
    w = group(f"Hand.{s}")
    oval(h, 0.04 * X, 0.039 * Y, 0.042 * Z, skin, w)
    oval(h + 0.046 * F, 0.024 * X, 0.059 * Y, 0.051 * Z, skin, w)
    for j in range(4):
        q = h + 0.089 * F + (j - 1.5) * 0.022 * Z
        digit = group(f"Finger.{s}.{j}")
        l = [0.064, 0.081, 0.094, 0.084][j]
        pts = [
            q - 0.012 * F,
            q + 0.014 * F + 0.002 * s * X,
            q + 0.53 * l * F - 0.005 * s * X,
            q + 0.83 * l * F - 0.012 * s * X,
            q + l * F - 0.021 * s * X + (j - 1.5) * 0.004 * Z,
        ]
        arc(pts, lambda t: 0.012 - 0.004 * t, digit, skin, 19, 8)
        for k in [1, 2, 3]:
            bead(pts[k], 0.012 - 0.0008 * k, digit, skin)
        oval(
            pts[-1] + s * 0.006 * X - 0.005 * F,
            0.005 * X,
            0.011 * F,
            0.006 * Z,
            blush,
            digit,
        )
        bead(pts[-1], 0.008, digit, skin)
        arc(
            [h + s * 0.02 * X, q - 0.027 * F + s * 0.019 * X, q + s * 0.008 * X],
            0.002,
            w,
            blush,
        )
    arc(
        [
            h + 0.018 * F + 0.021 * Z,
            h + 0.033 * F + 0.049 * Z - s * 0.014 * X,
            h + 0.061 * F + 0.059 * Z - s * 0.042 * X,
            h + 0.083 * F + 0.042 * Z - s * 0.049 * X,
        ],
        lambda t: 0.018 - 0.009 * t,
        w,
        skin,
        19,
        9,
    )

# The hinge opens outwards. Every nick in the jamb belongs to one
# generation of the households in Mother Nacre.
frame = hinge - 0.038 * X


def slab(c, x, y, z, m, w):
    for i, j, k in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda u, v: (c + i * (2 * v - 1) + j * (2 * u - 1) + s * k, w, (u, v)),
                m,
                s < 0,
            )


w = group("Lintel")
light = finish("Door weather", (0.336, 0.578, 0.627), 0.124, 0.307, 2.1)
slab(frame - 0.024 * F, 0.04 * X, 0.021 * Y, 0.048 * Z, ebony, torso)
slab(frame - 0.002 * F, 0.028 * X, 0.0007 * Y, 0.042 * Z, light, torso)
for s in sides:
    slab(frame + 0.036 * s * X, 0.004 * X, 0.004 * Y, 0.05 * Z, brass, torso)
    slab(frame + 0.05 * s * Z, 0.04 * X, 0.004 * Y, 0.0025 * Z, brass, torso)
    for i in range(10):
        z = -0.038 + 0.008 * i
        p = frame + 0.005 * F + s * 0.036 * X + z * Z
        arc(
            [p - s * 0.004 * X, p + s * rand(0.001, 0.004) * X + 0.002 * Z],
            0.00067,
            torso,
            fold,
            2,
            4,
        )
for i in range(5):
    arc(
        [
            frame + 0.025 * k * X + 0.001 * F + (-0.029 + 0.014 * i + 0.005 * k * k) * Z
            for k in [-1, 0, 1]
        ],
        0.0018,
        torso,
        tar,
        11,
    )
slab(frame + 0.005 * F, 0.032 * X, 0.0015 * Y, 0.047 * Z, fold, w)
for z in [-0.028, 0.028]:
    arc(
        [hinge + z * Z - 0.009 * Z, hinge + z * Z + 0.009 * Z],
        0.005,
        torso,
        brass,
        4,
        8,
    )
mesh.finish("Minutes of the village")
counts = dict(Idle=114, Move=40, Attack=78, Hit=24, Victory=106, Yield=74)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    step = float(name == "Move")
    seal = cue(1, 16, 19, 32)
    flare = cue(10, 22, 44, 64)
    strike = cue(20, 34, 35, 55)
    recoil = cue(36, 46, 47, 68)
    hit = beat("Hit", 0, 0.19, 0.26, 0.791)
    gasp = beat("Hit", 0.235, 0.55, 0.61, 0.924)
    vote = beat("Victory", 0.023, 0.373, 0.638, 0.926)
    hail = beat("Victory", 0.248, 0.473, 0.606, 0.836)
    nod = beat("Victory", 0.62, 0.74, 0.81, 0.964)
    kneel = beat("Yield", 0.084, 0.819)
    bow = beat("Yield", 0.181, 0.941)
    breath = sin(p)
    glance = beat("Idle", 0.201, 0.418, 0.492, 0.78)
    offset = V(
        (
            0.008 * breath
            + 0.029 * step * sin(p)
            + 0.049 * seal
            - 0.051 * strike
            - 0.062 * hit,
            -0.004 * breath
            + 0.094 * seal
            - 0.154 * strike
            + 0.063 * hit
            - 0.029 * gasp
            - 0.041 * bow,
            -0.019
            - 0.006 * breath
            - 0.027 * step
            - 0.017 * step * cos(2 * p)
            - 0.062 * seal
            - 0.06 * strike
            - 0.041 * hit
            - 0.032 * gasp
            - 0.187 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.146 * cos(phase) * F + 0.082 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.023
                    + 0.018 * sin(2 * p + s)
                    + step * (0.11 + 0.072 * cos(phase))
                    + 0.112 * seal
                    + 0.133 * strike
                    + 0.293 * kneel
                ),
            )
            @ Q(
                X,
                0.017
                + 0.017 * cos(p + s)
                + 0.041 * step
                + 0.11 * strike
                - 0.033 * seal,
            ),
            0.144 * kneel * Z,
        )
    key(
        "Hem",
        Q(X, 0.024 + 0.026 * step + 0.091 * strike + 0.15 * kneel),
        0.133 * kneel * Z,
    )
    turn = Q(
        Z,
        0.019 * breath
        + 0.107 * step * sin(p)
        + 0.391 * seal
        - 0.454 * strike
        + 0.228 * hit
        - 0.157 * gasp
        - 0.117 * glance,
    ) @ Q(
        X,
        0.014 * breath
        + 0.064 * step
        - 0.082 * seal
        + 0.209 * strike
        - 0.213 * hit
        + 0.133 * gasp
        + 0.381 * kneel
        - 0.081 * vote,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.018
            + 0.072 * breath
            - 0.293 * seal
            + 0.348 * strike
            + 0.207 * glance
            + 0.143 * hit
            - 0.162 * nod,
        )
        @ Q(
            X,
            -0.046
            + 0.022 * cos(p * 2)
            + 0.106 * seal
            - 0.136 * strike
            + 0.133 * recoil
            + 0.156 * gasp
            - 0.12 * vote
            + 0.274 * nod
            + 0.392 * bow,
        )
        @ Q(Y, 0.021 * sin(p) + 0.062 * glance + 0.103 * seal - 0.129 * gasp),
    )
    key(
        "Lintel",
        Q(
            Z,
            0.018 * (1 - cos(p))
            + 1.704 * flare
            + 1.831 * vote
            + 0.163 * hit
            + 0.133 * glance,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.012 * breath
                    + 0.169 * seal
                    - 0.24 * flare
                    - 0.077 * hit
                    - 0.11 * vote,
                    -0.147 * step * cos(p)
                    - 0.334 * seal
                    + 0.146 * strike
                    - 0.221 * bow
                    - 0.19 * vote,
                    0.017 * breath
                    + 0.042 * step
                    + 0.436 * seal
                    + 0.227 * strike
                    + 0.213 * hit
                    - 0.013 * kneel
                    + 0.35 * vote
                    + 0.186 * hail,
                )
            )
            rotation = (
                Q(Z, 0.608 * seal - 0.43 * strike - 0.464 * vote)
                @ Q(
                    X,
                    1.327
                    + 0.088 * breath
                    - 1.446 * seal
                    - 0.517 * strike
                    - 1.525 * vote
                    - 0.53 * bow
                    - 0.221 * step,
                )
                @ Q(Y, -1.277 * vote)
            )
        else:
            move = V(
                (
                    0.012 * breath
                    + 0.073 * seal
                    - 0.371 * strike
                    + 0.214 * recoil
                    + 0.127 * hit
                    - 0.12 * vote,
                    0.147 * step * cos(p)
                    - 0.279 * seal
                    - 0.753 * strike
                    - 0.222 * recoil
                    - 0.185 * vote
                    - 0.139 * bow,
                    0.011 * breath
                    + 0.045 * step
                    + 0.321 * seal
                    + 0.544 * strike
                    + 0.173 * recoil
                    + 0.146 * hit
                    + 0.358 * vote
                    + 0.138 * hail
                    + 0.017 * bow,
                )
            )
            rotation = (
                Q(Z, -0.311 * strike + 0.593 * seal + 0.288 * vote)
                @ Q(
                    X,
                    1.36
                    + 0.061 * breath
                    - 1.642 * seal
                    - 1.41 * strike
                    - 0.588 * recoil
                    - 1.646 * vote
                    - 0.316 * bow
                    - 0.232 * step,
                )
                @ Q(Y, 1.247 * vote - 0.794 * strike)
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.59 + Y * 0.397 - Z * 0.693
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        for i in range(4):
            close = beat("Attack", 0.034 + i * 0.012, 0.193 + i * 0.018, 0.257, 0.406)
            curl = (
                0.115
                + 0.043 * (3 - i)
                + 0.051 * sin(p + i)
                + 0.885 * close
                + 0.22 * step
                + 0.52 * hit
                + 0.274 * bow
                - 0.176 * strike
                - 0.16 * vote
            )
            key(
                f"Finger.{s}.{i}",
                Q(Z, -s * curl)
                @ Q(X, (1.5 - i) * (0.023 + 0.103 * vote + 0.081 * strike)),
            )


bake(rig, tuple(counts.values()), pose)
