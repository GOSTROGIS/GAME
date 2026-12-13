"""Tavi Spool • Surveyor of return routes. Blender 4.3 -- model.glb."""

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
    "Tavi Spool", bpy.data.armatures.new("Unwritten Roads")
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
rng = random.Random(45122)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.921))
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
    wrist = V((-0.364, -0.297, 1.329)) if s < 0 else V((0.214, -0.342, 1.317))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
bag = V((-0.204, -0.193, 1.218))
joint("Satchel", bag, bag - 0.21 * Z, "Root")
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.086 * F - 0.017 * Z
joint("Winder", rail, rail + 0.19 * Z, "Hand.-1")
joint("Maps", bail, bail + 0.18 * Z, "Hand.1")
drum = rail + 0.155 * Z
joint("Drum", drum, drum + 0.079 * X, "Winder")
exitPoint = drum + 0.087 * F
for j in range(12):
    a = exitPoint - 0.072 * j * Z
    joint(f"Road.{j}", a, a - 0.072 * Z, "Winder" if not j else f"Road.{j-1}")
braid = head + V((-0.104, -0.059, -0.091))
joint("Plait", braid, braid - 0.198 * Z, "Chest")
for s in sides:
    a = head + V((s * 0.079, -0.031, 0.081))
    joint(f"Locks.{s}", a, a + V((-0.167, 0.036, -0.034)), "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Unwritten Roads",
    Path(__file__).resolve().parents[3] / "site/infirmary/tavi_spool.webp",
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
eye = finish("Harbour ice", (0.103, 0.064, 0.03), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.084, 0.039, 0.017))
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


skin = finish("Salt skin", (0.225, 0.116, 0.071))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.027, 0.012, 0.008))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.167, 0.138, 0.105))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000522


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 54, -132, 74),
    (-242, 108, -98, 112),
    (-207, 138, -67, 149),
    (-173, 150, -39, 175),
    (-121, 165, -18, 195),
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


# Adapt the Reed Sisters face loft to the surveyor’s long jaw and straight nose.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 16 * g(x - 132, z + 129, 39, 46)
    f += 18 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        29 * g(x, z - 16, 22, 69)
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
        f += 0.69 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.2 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.25 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Tavi. Fine pores and liver spots wrap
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
    - 0.32 * dapple(80, 2, 61, 39)
)
tone -= 0.084 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.026
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(170):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.589, 0.423, 0.318]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt-bright skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Tavi • weathered cheeks", width=W, height=D)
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
oval(head - 0.201 * Z, 0.073 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -6 + 8 * u + f * (-11.8 + 27.7 * v + 5 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Honey iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.491) * 82
            dz = (v - 0.535) * 29 * sin(pi * u) ** 0.74 + 8 * (u - 0.491)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.7
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16.8 < r < 18.8
                    else (
                        (0.292 + tint, 0.194 + tint, 0.111 + tint)
                        if r <= 16.8
                        else (0.497, 0.445, 0.371)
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
    bead(aperture(0.491 - 0.047 * s, 0.731) + F * 0.00047, 0.00112, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.00156 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00153 if k else 0.00056,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 32 + 14 * sin(i * pi / 23) + s * 2 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00189 * (1.2 - t),
            H,
            rng.choice([wood, hair, whisker]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.00084 * sin(pi * t),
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
    oval(facepos(s * 26, -103, 3), 0.005 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    bead(ear + s * 0.011 * X + 0.009 * F - 0.028 * Z, 0.004, H, copper)


def mouth(u, v, k):
    x = 152 * (u - 0.5)
    z = (
        -168
        - 1.9 * abs(2 * u - 1) ** 2
        + 2.7 * sin(3 * pi * u) ** 2
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -23) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.466, 0.317, 0.249]) + grad * np.array(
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
tar = finish("Storm black", (0.022, 0.018, 0.015), 0.24, 0.46)
hemp = finish("Raw linen", (0.289, 0.191, 0.108))
sienna = finish("Russet thread", (0.136, 0.036, 0.018))
tarnish = finish("Weathered pewter", (0.245, 0.191, 0.138), 0.64, 0.49)
curls = [hair, wood, hair, whisker, sable]
# Sun freckles and the paper cut slanting from her left cheek.
for i in range(65):
    a = rand(41, 143) * rng.choice(sides)
    z = rand(-97, -37)
    bead(
        facepos(a, z, 0.2), rand(0.00031, 0.00096), H, rng.choice([wood, blush, blush])
    )
tube(
    lambda t: facepos(-146 + 49 * t, -72 - 37 * t, 1.7),
    lambda t: 0.0015 * sin(pi * t),
    H,
    fold,
    21,
    5,
)
for j in range(3):
    tube(
        lambda t: facepos(-134 + j * 11 + 6 * t, -89 - 7 * j + 10 * t, 2),
        0.00057,
        H,
        blush,
        6,
        4,
    )


# Layered crown with a high off-centre part. Wind blows the free ends west.
def hairline(v, t):
    a = tau * v
    b = t * (1.815 - 0.839 * cos(a))
    return head + V(
        (
            0.113 * sin(b) * sin(a),
            0.015 - 0.129 * sin(b) * cos(a),
            0.015 + 0.151 * cos(b),
        )
    )


grid(38, 84, lambda t, v: (hairline(v, t), H, (t, v)), hair)
for i in range(146):
    v = i / 146
    s = 1 if i < 73 else -1
    w = rand(0.003, 0.006)

    def strand(t):
        a = v + 0.042 * sin(pi * t + 0.3) + 0.015 * sin(t * 6 + i * 0.54)
        return hairline(a, t * 0.952 + 0.146) + V(
            (
                0.03 * (1 - t) - 0.023 * t * t,
                0.007 * sin(t * 14 + i),
                0.008 * sin(7 * t + i) + 0.018,
            )
        )

    tube(strand, lambda t: w * (1 - 0.61 * t), H, rng.choice(curls), 24, 5)
    tube(
        lambda t: strand(t) + Z * w * 0.84,
        0.00116,
        H,
        rng.choice([whisker, wood, hair]),
        24,
        4,
    )
for s in sides:
    for j in range(47):
        h = rand(-0.016, 0.096)
        a = V((s * 0.097, rand(-0.058, 0.095), h))
        trail = rand(0.038, 0.194) if s < 0 else rand(0.01, 0.054)
        fall = rand(0.053, 0.229)

        def flight(t):
            return (
                head
                + a
                + V(
                    (
                        s
                        * (
                            0.033 * sin(t * pi * 0.73)
                            + 0.012 * sin(9 * t + j)
                            + trail * t * t
                        ),
                        0.069 * t + 0.012 * cos(15 * t + j),
                        -0.014 + 0.013 * cos(14 * t + j) - fall * t + 0.052 * t * t,
                    )
                )
            )

        def breeze(t):
            return mix("Head", f"Locks.{s}", ease((t - 0.17) * 1.7))

        tube(
            flight, lambda t: 0.0055 * (1 - 0.97 * t), breeze, rng.choice(curls), 24, 5
        )
        tube(
            lambda t: flight(t) + 0.005 * (s * X + F) * (1 - t),
            lambda t: 0.0014 * (1 - 0.86 * t),
            breeze,
            rng.choice([whisker, hair, wood]),
            26,
            4,
        )
# A narrow lock crosses her brow.
for i in range(13):
    arc(
        [
            head + V((0.044 - 0.006 * i, -0.059, 0.151)),
            head + V((-0.043 - 0.002 * i, -0.113, 0.112)),
            head + V((-0.091 - 0.002 * i, -0.09, 0.051)),
            head + V((-0.117, -0.059, -0.031 - i * 0.002)),
        ],
        lambda t: 0.0037 * (1 - 0.893 * t),
        H,
        rng.choice(curls),
        24,
        5,
    )
tube(
    lambda t: head
    + V((0.022 - 0.091 * t, -0.114 - 0.018 * sin(pi * t), 0.119 - 0.097 * t)),
    lambda t: 0.0028 * (1 - 0.94 * t),
    H,
    hair,
    28,
)


def braidPath(t):
    return path(
        [
            braid,
            V((-0.118, -0.116, 1.757)),
            V((-0.176, -0.19, 1.673)),
            V((-0.152, -0.229, 1.56)),
            V((-0.194, -0.235, 1.401)),
        ],
        t,
    )


def weave(t):
    return mix("Chest", "Plait", ease(t))


for i in range(3):

    def hank(t):
        a = t * 21 + i * tau / 3
        return braidPath(t) + (0.024 - 0.015 * t) * V(
            (cos(a), sin(a * 2) * 0.53, -0.48 * sin(a))
        )

    tube(hank, lambda t: 0.019 - 0.014 * t, weave, hair, 76, 7)
    for j in range(4):
        tube(
            lambda t: hank(t) + (0.016 - 0.012 * t) * V((sin(5 * t + j), -1, 0.15)),
            0.0016,
            weave,
            rng.choice([wood, whisker]),
            64,
            4,
        )
for t in [0.41, 0.76, 0.81]:
    ring(
        braidPath(t),
        (0.044 - 0.022 * t) * X,
        (0.044 - 0.022 * t) * Y,
        0.004,
        weave(t),
        brass,
    )
for i in range(25):
    x = i * 0.002
    arc(
        [
            head + V((-0.007, 0.029, 0.166)),
            head + V((0.071, -0.082, 0.131)),
            head + V((0.089 + 0.016 * sin(i), -0.077 + x, 0.078)),
            head + V((0.113 + 0.007 * sin(i), -0.057 + x, 0.007)),
            head + V((0.132 + 0.019 * cos(i * 6), -0.037 + x, -0.113 + 0.061 * cos(i))),
        ],
        lambda t: (0.0022 + 0.002 * sin(pi * t)) * (1 - 0.886 * t),
        H,
        rng.choice(curls),
        31,
        5,
    )
# Fine secondary strands soften the edge where the part turns.
for i in range(31):
    u = i / 30
    arc(
        [
            head + V((0.01, 0.004, 0.171)),
            head + V((0.022 + u * 0.053, -0.065, 0.139)),
            head + V((0.065 + u * 0.019, -0.115 + 0.042 * u, 0.096 + 0.017 * u)),
            head + V((0.104, -0.072 + 0.018 * u, 0.073 - 0.049 * u)),
            head + V((0.101, -0.061, -0.006 * u)),
        ],
        lambda t: 0.0028 * (1 - 0.961 * t),
        H,
        rng.choice(curls),
        25,
        4,
    )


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
        uv(137 + 26 * sin(tau * v), 596 - 125 * u),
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
        sampled(167, 383, 23, 32),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(143 + 21 * t, 509 + 23 * v)),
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


# The travelling cloak pulls to one side, with torn corners and a trail
# embroidered along the inner edge of the outer storm flap.
def tails(t, v):
    a = 0.64 + (tau - 1.28) * v
    r = 0.236 + 0.124 * (1 - t) + 0.019 * sin(a * 15 + 4 * t)
    return V(
        (
            r * sin(a) - 0.09 * (1 - t) ** 2,
            -(r - 0.016) * cos(a) + 0.073 * (1 - t),
            1.231
            - (0.65 - 0.13 * sin(a) - 0.139 * cos(a) + 0.036 * sin(a * 8)) * (1 - t),
        )
    )


def tw(t, v):
    return mix(
        "Root",
        "Tail." + str(-1 if v > 0.5 else 1),
        ease((1 - t) * 2) * ease(abs(v - 0.5) * 10),
    )


grid(
    28,
    98,
    lambda t, v: (tails(t, v), tw(t, v), uv(51 + 32 * sin(v * 32), 615 - 164 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: tails(t, v), 0.008, lambda t: tw(t, v), leather, 49)
tube(lambda v: tails(0, v), 0.005, lambda v: tw(0, v), tar, 115)
stitch(lambda v: tails(0.022, v) + 0.003 * Y, lambda v: tw(0.022, v), hemp, 143)


def mantle(t, v, layer=0):
    a = 0.29 + (tau - 0.58) * v
    r = 0.134 + (0.269 - layer * 0.027) * t**0.67 + 0.014 * cos(17 * a + t)
    d = 0.213 + 0.105 * layer + 0.066 * sin(a - 0.65) + 0.061 * (1 - cos(a))
    return V(
        (
            r * sin(a),
            -(0.132 + 0.127 * t) * cos(a) - 0.011,
            1.773
            - d * t**1.61
            + 0.016 * cos(9 * a)
            + 0.005 * sin(42 * a)
            - 0.011 * layer,
        )
    )


for l in [1, 0]:
    grid(
        30,
        127,
        lambda t, v: (
            mantle(t, v, l),
            torso,
            uv(76 + 32 * sin(v * 23), (362 if l == 0 else 482) + 76 * t),
        ),
        panel,
    )
    tube(lambda v: mantle(1, v, l), 0.004, torso, leather, 133)
    for j in range(83):
        v = (j + 0.5) / 83
        c = mantle(1, v, l)
        tube(
            lambda t: c
            + V((0.003 * cos(t * 6), 0.009 * sin(j) * t, -0.033 * t * abs(sin(j * 9)))),
            0.0015,
            torso,
            rng.choice([hemp, wood]),
            6,
            4,
        )
stitch(lambda v: mantle(0.96, v) + 0.004 * Z, torso, hemp, 134)
for j in range(5):
    tube(
        lambda t: V(
            (
                0.126 * sin(t * tau),
                -0.163 * cos(t * tau) - 0.021,
                1.713 + 0.018 * j - 0.092 * cos(t * tau) + 0.013 * cos(3 * t * tau + j),
            )
        ),
        0.024,
        torso,
        panel,
        48,
        10,
        sampled(246, 431, 17, 9),
    )


def belt(t, d):
    return V((0.254 * sin(tau * t), -0.239 * cos(tau * t) - 0.022, 1.215 + d))


leather_band(belt, lambda t: waist, 0.085)
buckle(belt(0.014, 0), -0.062, waist, 0.041)
disk = V((-0.017, -0.258, 1.54))


def strap(t, d):
    return path(
        [
            bag + V((0.047, -0.063, 0)),
            V((-0.076, -0.247, 1.412)),
            disk,
            V((0.156, -0.187, 1.684)),
            V((0.192, 0.005, 1.773)),
            V((0.164, 0.241, 1.626)),
            V((-0.144, 0.191, 1.246)),
        ],
        t,
    ) + d * (X - 0.46 * Z)


leather_band(strap, lambda t: mix("Root", "Chest", ease(min(t, 1 - t) * 7)), 0.071)
ring(disk, 0.061 * X, 0.061 * Z, 0.009, torso, tarnish)
for i in range(12):
    a = i * tau / 12
    bead(disk + 0.061 * (X * sin(a) + Z * cos(a)) + 0.008 * F, 0.004, torso, brass)
buckle(strap(0.145, 0) + 0.006 * F, 0.46, torso, 0.029)
w = group("Satchel")
textile(bag - 0.107 * Z, 0.098 * X, 0.071 * Y, 0.129 * Z, w, (172, 489))
textile(bag - 0.065 * Z + 0.048 * F, 0.093 * X, 0.029 * Y, 0.07 * Z, w, (138, 552))
for j in range(4):
    arc(
        [
            bag + V(((j - 1.5) * 0.027, -0.076, -0.052)),
            bag + V(((j - 1.5) * 0.027, -0.076, -0.21)),
        ],
        0.005,
        w,
        leather,
    )
bead(bag - 0.088 * Z + 0.087 * F, 0.013, w, tarnish)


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
        lambda u, v: uv(62 + 19 * sin(tau * v), 457 + 138 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(133 + 26 * sin(tau * v), 688 - u * 51)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (123, 672))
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
            48 + 24 * sin(tau * v),
            467 + 177 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (75, 573))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(84, 610 if i < 0.55 else 662, 14, 17),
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

chart = finish("Washable mulberry paper", (0.511, 0.318, 0.161), rough=0.74)
bright = finish("Waxed route", (0.731, 0.349, 0.082), 0.26, 0.44, 0.62)


# Roll each cloth map from the hollow core out to the stitched edges.
def scroll(c, along, side, up, r, length, w, m):
    def spiral(t, v):
        angle = v * 14
        return (
            c
            + length * t * along
            + r * (0.39 + 0.61 * v) * (cos(angle) * side + sin(angle) * up)
        )

    grid(9, 49, lambda t, v: (spiral(t, v), w, uv(315 + 44 * v, 565 - 99 * t)), m)
    for t in (0, 1):
        tube(lambda v: spiral(t, v), 0.0019, w, hemp, 55, 4)
    for t in (0.227, 0.77):
        for n in range(2):
            ring(
                c + (length * t + 0.006 * n) * along,
                side * r,
                up * r,
                0.0032,
                w,
                leather,
            )
    tube(lambda t: spiral(t, 1), 0.002, w, hemp, 11)


# Across the back a pair of blanket rolls are bound with leather straps.
for i in [0, 1]:
    c = V((-0.333, 0.276, 1.547 + 0.155 * i))
    scroll(c, X, Y, Z, 0.081, 0.666, torso, panel)
    for s in sides:
        ring(c + (0.333 + s * 0.182) * X, Y * 0.082, Z * 0.084, 0.012, torso, leather)
        buckle(c + (0.333 + s * 0.182) * X + 0.087 * Y, 0, torso, 0.022)
# Three street plans tucked in a copper sleeve.
w = group("Maps")
arc([bail - 0.151 * Z, bail + 0.117 * Z], 0.033, w, wood, 8, 16)
for i in range(3):
    d = (Z + (i - 1) * 0.245 * X).normalized()
    across = (X - (i - 1) * 0.245 * Z).normalized()
    c = bail + 0.046 * Z + (i - 1) * 0.029 * X
    scroll(c, d, across, Y, 0.035, [0.254, 0.337, 0.29][i], w, panel)
ring(bail + 0.086 * Z, X * 0.074, Y * 0.048, 0.007, w, tarnish)
for t in [-0.139, -0.094, 0.059]:
    ring(bail + t * Z, 0.034 * X, 0.034 * Y, 0.005, w, brass)
for j in range(3):
    a = V((0.011 * (j - 1), -0.028, -0.145))
    arc(
        [bail + a, bail + a - 0.026 * Z + 0.01 * X, bail + a - 0.049 * Z],
        0.0025,
        w,
        hemp,
    )
# Brass bobbin. The axle is retained in a fork, while the flanges spin.
w = group("Winder")
arc([rail - 0.156 * Z, rail + 0.127 * Z], 0.022, w, wood, 9, 12)
for t in [-0.15, -0.132, -0.077, 0.064]:
    ring(rail + t * Z, 0.024 * X, 0.024 * Y, 0.004, w, brass)
for s in sides:
    arc(
        [rail + 0.033 * Z, rail + 0.056 * Z + 0.087 * X * s, drum + 0.096 * X * s],
        0.011,
        w,
        brass,
        16,
    )
    bead(drum + 0.096 * X * s, 0.018, w, tarnish)
w = group("Drum")
arc([drum - 0.099 * X, drum + 0.099 * X], 0.012, w, brass)
grid(
    9,
    46,
    lambda t, v: (
        drum + 0.137 * (t - 0.5) * X + 0.065 * (Z * cos(v * tau) + F * sin(v * tau)),
        w,
        (t, v),
    ),
    chart,
)
for s in sides:
    c = drum + s * 0.077 * X
    for r in [0.056, 0.079]:
        ring(c, r * Y, r * Z, 0.006, w, tarnish, 36)
    for j in range(8):
        a = j * tau / 8
        pt = c + 0.076 * (cos(a) * Y + sin(a) * Z)
        arc([c, pt], 0.0047, w, wood, 4)
        bead(pt + s * 0.004 * X, 0.005, w, brass)


# The stitched return route. A narrow doubled hem keeps its colour in side view.
def route(t, v):
    return exitPoint + V(
        (
            (v - 0.5) * 0.12,
            -0.005 * cos(13 * t + v * 3) - 0.009 * sin(t * 22),
            -0.864 * t,
        )
    )


def ww(t):
    x = min(11, max(0, t * 12 - 0.5))
    i = int(x)
    return (
        mix(f"Road.{i}", f"Road.{min(11,i+1)}", x - i) if i < 11 else group("Road.11")
    )


for s in sides:
    grid(
        68,
        8,
        lambda t, v: (
            route(t, v) + 0.001 * s * Y,
            ww(t),
            uv(382 - 57 * v, 515 + 132 * t),
        ),
        panel,
        reverse=s < 0,
    )
    tube(
        lambda t: route(t, 0.5 + 0.23 * sin(t * 14) + 0.11 * sin(t * 35))
        + 0.004 * Y * s,
        0.0031,
        ww,
        bright,
        112,
    )
    for j in range(7):
        t = 0.08 + 0.14 * j
        c = route(t, 0.5 + 0.23 * sin(t * 14) + 0.11 * sin(t * 35)) + 0.004 * Y * s
        ring(c, X * 0.012, Z * 0.012, 0.0022, ww(t), copper, 15, 4)
for v in (0, 1):
    tube(lambda t: route(t, v), 0.004, ww, leather, 83)
for j in range(7):
    c = route(1, j / 6)
    arc([c, c - 0.028 * Z + 0.01 * sin(j * 3) * X], 0.0026, ww(1), hemp, 4)
mesh.finish("The unpicked street")
counts = dict(Idle=96, Move=40, Attack=82, Hit=28, Victory=92, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    step = float(name == "Move")
    brace = cue(2, 17, 21, 40)
    lift = cue(7, 22, 26, 41)
    show = cue(27, 41, 43, 66)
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
        + -0.377 * brace
        + 0.451 * show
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
            -0.074
            - 0.092 * breath
            - 0.233 * brace
            + 0.242 * show
            + -0.209 * lift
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
                    -0.037 * breath - 0.213 * brace + 0.173 * show - 0.102 * hit,
                    -0.086 * step * cos(p) + 0.079 * brace - 0.464 * show - 0.142 * bow,
                    0.018 * breath
                    + 0.112 * step
                    + 0.341 * lift
                    + 0.103 * show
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
                    + 0.094 * lift
                    + 0.178 * show
                    - 0.079 * search
                    + 0.088 * hit
                    + 0.041 * kneel,
                    -0.058 * step * cos(p)
                    - 0.011 * breath
                    - 0.076 * lift
                    + 0.123 * show
                    - 0.159 * settle
                    - 0.22 * salute
                    - 0.223 * bow,
                    0.017 * breath
                    + 0.049 * step
                    + 0.084 * brace
                    - 0.068 * lift
                    + 0.024 * show
                    + 0.086 * settle
                    + 0.121 * hit
                    + 0.274 * salute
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
        "Maps",
        Q(X, 0.073 * breath - 0.173 * show - 0.171 * kneel)
        @ Q(Y, 0.109 - 0.246 * salute + 0.154 * hit),
    )
    key(
        "Winder",
        Q(Z, 0.133 * lift + 0.061 * breath + 0.275 * show)
        @ Q(Y, 0.102 * hit + 0.161 * bow),
    )
    key(
        "Drum",
        Q(
            X,
            0.384 * breath
            + 1.56 * step * sin(p)
            + 1.66 * brace
            - 7.1 * show
            + 0.731 * settle
            - 3.61 * search
            + 0.872 * hit
            - 0.451 * bow,
        ),
    )
    key(
        "Plait",
        Q(
            X,
            -0.089
            + 0.054 * cos(p * 2)
            - 0.226 * step
            - 0.201 * lift
            - 0.254 * hit
            - 0.127 * bow,
        )
        @ Q(Y, 0.093 * breath + 0.336 * show),
    )
    for s in sides:
        key(
            f"Locks.{s}",
            Q(
                Y,
                0.161 * cos(p + s)
                + 0.204 * step * sin(p)
                + 0.451 * brace
                - 0.276 * show
                + 0.334 * hit
                - 0.273 * bow,
            )
            @ Q(Z, s * 0.165 * sin(p * 2)),
        )
    for j in range(12):
        ripple = cue(17 + j * 1.28, 29 + j, 39 + j * 0.51, 63 + j)
        snap = cue(23 + j, 28 + j, 32 + j, 41 + j)
        pitch = (
            -0.114 - 0.94 * lift - 1.495 * show - 0.642 * salute - 0.318 * hit
            if not j
            else 0.182 * snap - 0.095 * lift + 0.066 * ripple - 0.084 * show
        )
        wave = (
            0.078 * sin(p * 2 - 0.74 * j)
            + 0.147 * step * cos(p - 0.62 * j)
            + 0.21 * hit * sin(j * 0.74)
        )
        key(
            f"Road.{j}",
            Q(X, pitch + wave * (1 - 0.85 * show))
            @ Q(Y, 0.092 * sin(p - 0.6 * j) + 0.207 * lift * cos(0.55 * j))
            @ Q(Z, 0.055 * sin(p - 0.41 * j) - 0.012 * show),
        )


bake(rig, tuple(counts.values()), pose)
