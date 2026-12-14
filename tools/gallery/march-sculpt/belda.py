"""Belda Strake • The Penny Mourners. Blender 4.3 -- model.glb."""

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
    "Belda Strake", bpy.data.armatures.new("Cairnmarket")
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
rng = random.Random(9032)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.934))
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
    shoulder = V((s * 0.262, 0, 1.656))
    elbow = V((s * 0.365, -0.024, 1.317))
    wrist = V((-0.419, -0.337, 1.189)) if s < 0 else V((0.337, -0.374, 1.406))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

rod = arms[-1][2] + 0.079 * F
abacus = arms[1][2] + 0.079 * F
joint("Knell", rod, rod + 0.308 * Z, "Hand.-1")
joint("Abacus", abacus, abacus + 0.231 * Z, "Hand.1")
for j in range(6):
    p = abacus - 0.153 * X + 0.036 * (j - 2.5) * Z
    joint(f"Pearl.{j}", p, p + 0.101 * X, "Abacus")
    p = V(
        (
            (j - 2.5) * 0.066,
            -0.303 + 0.008 * (j - 2.5) ** 2,
            1.608 + 0.013 * (j - 2.5) ** 2,
        )
    )
    joint(f"Key.{j}", p, p - 0.12 * Z, "Chest")
joint("Lace", head, head - 0.244 * Z, "Head")
for j in range(6):
    joint(f"Penny.{j}", rod, rod + 0.187 * Z, "Root")


mesh.sculpt()
import numpy as np


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 256
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.193, 0.119, 0.049])
            if metal
            else (
                np.array([0.319, 0.301, 0.253])
                if rough > 0.7
                else np.array([0.108, 0.081, 0.058])
            )
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


mesh.front = panel = patina("Blackberry damask", (0.076, 0.016, 0.037), 0.836, 0, 0.112)
felt = patina("Mourning velvet", (0.008, 0.009, 0.011), 0.865, 0, 0.061)
hide = patina("Harness", (0.077, 0.042, 0.019), 0.619, 0.03, 0.486)
slate = patina("Black iron", (0.03, 0.029, 0.034), 0.377, 0.694, 0.343)
gilt = patina("Stained bronze", (0.361, 0.199, 0.067), 0.414, 0.687, 0.404)
cream = patina("Ivory lace", (0.347, 0.298, 0.232), 0.889, 0, 0.355)
salt = patina("Porcelain", (0.631, 0.694, 0.675), 0.281, 0.18, 0.042)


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
eye = finish("Umber iris", (0.041, 0.022, 0.011), 0.13, 0.33)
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


skin = finish("Hands", (0.328, 0.188, 0.127))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.151, 0.122, 0.093))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000534


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 72, -119, 74),
    (-242, 123, -83, 112),
    (-207, 151, -54, 149),
    (-173, 166, -42, 175),
    (-121, 176, -25, 195),
    (-79, 183, -9, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the mistress’s soft jaw, full chin and sloping temples.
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
    f = -12 * g(x - 113, z + 62, 56, 42) + -9 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 23 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 23 * g(x, z + 38, 27, 52)
        + 31 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 9 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 2.8 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 6.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 4.2 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.8 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Belda. Fine pores and liver spots wrap
# around the face, with a narrow warm ridge along the bridge and hooded orbit.
import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W - pi
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(4092).normal(0.9, 0.041, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.295 * dapple(80, 2, 61, 39)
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
pix[:, :, :3] = tone[:, :, None] * [0.697, 0.534, 0.454]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Belda • weathered cheeks", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - pi - 0.68 * sin(tau * v - pi)
    w, y, d = section(z)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


grid(118, 132, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.211 * Z, 0.094 * X, 0.101 * Y, 0.174 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-11.5 + 22 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Chestnut " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Tea iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.483) * 86
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.483)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 7.65
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.295 + tint, 0.187 + tint, 0.137 + tint)
                        if r <= 16
                        else (0.625, 0.527, 0.442)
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
    bead(aperture(0.483 - 0.047 * s, 0.682) + F * 0.00047, 0.00139, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (16 if k else -12) * sin(pi * u), -0.27), v
            ) + 0.00135 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.0012 if k else 0.00042,
            H,
            sable if k else blush,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 39 + 21 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00162 * (1.1 - t),
            H,
            rng.choice([sable, hair, sable]),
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
            lambda t: 0.00029 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 25, -97, 6), 0.0049 * X, 0.003 * F, 0.00265 * Z, sable, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)


def mouth(u, v, k):
    x = 186 * (u - 0.5)
    z = (
        -160
        + 18.1 * abs(2 * u - 1) ** 2
        + -17 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((14 if k else -17) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.101, 0.032, 0.019), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.542, 0.312, 0.289]) + grad * np.array(
    [-0.114, -0.191, -0.154]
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
tar = finish("Coal", (0.015, 0.013, 0.014), 0.13, 0.64)
ash = finish("Smoked wool", (0.064, 0.056, 0.049))
hemp = finish("Waxed cotton", (0.139, 0.105, 0.078))
cloud = finish("Silver wave", (0.334, 0.279, 0.245))
shadow = finish("Natural umber", (0.024, 0.018, 0.017))
sleet = finish("Silvered roots", (0.127, 0.103, 0.092))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (1.021 + 1.398 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.117 * sin(a) * sin(u),
            0.017 - 0.14 * cos(a) * sin(u),
            0.152 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(292 + 15 * sin(tau * v), 46 + 31 * t)),
    panel,
    True,
)


def lock(pts, r, w, light=False, roll=0):
    def at(t):
        return path(pts, t)

    def strand(t, a):
        radial = X * sin(a + t * roll) + F * cos(a + t * roll)
        return at(t) + radial * r * (0.73 + 0.27 * sin(pi * t)) * (1 - t**5)

    arc(
        pts,
        lambda t: r * (0.67 + 0.33 * sin(pi * t)) * (1 - t**5),
        w,
        rng.choice([cloud, sleet] if light else [shadow, hair]),
        38,
        8,
    )
    for k in range(6):
        ang = tau * k / 6
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            29,
            4,
        )


# A crooked smile showing a replacement gold molar, partly shadowed by the upper lip.
tooth = finish("Tea-stained enamel", (0.357, 0.259, 0.191), 0, 0.56)
molar = finish("Gold tooth", (0.883, 0.512, 0.093), 0.61, 0.286)
for i in range(8):
    u = 0.153 + 0.093 * i
    a = mouth(u, 0, 1)
    b = mouth(u, 0, 0)
    p = a.lerp(b, 0.296) + F * 0.0008
    oval(
        p,
        X * 0.00449,
        Y * 0.0022,
        Z * max(0.001, (a - b).length * 0.293),
        molar if i == 1 else tooth,
        H,
        12,
        8,
    )
bead(facepos(88, -123, 1.2), 0.0019, H, shadow)
for s in sides:
    for i in range(8):
        pts = [
            head
            + V(
                (
                    s * (x + 0.009 * sin(i + j)),
                    y + 0.009 * i,
                    z + 0.009 * cos(i * 1.671 + j),
                )
            )
            for j, (x, y, z) in enumerate(
                [
                    (0, -0.106, 0.093),
                    (0.047, -0.118, 0.105),
                    (0.072, -0.105, 0.086),
                    (0.089, -0.094, 0.064),
                    (0.105, -0.066, 0.028),
                    (0.108, -0.053, -0.023),
                    (0.122, -0.039, -0.041),
                    (0.133, -0.056, -0.081),
                    (0.109, -0.081, -0.086),
                    (0.098, -0.069, -0.069),
                ]
            )
        ]
        lock(
            pts,
            0.012,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.56) * 2)),
            i % 2 == 0,
            7,
        )
    c = head + V((s * 0.113, -0.039, -0.086))
    ring(c, 0.018 * X, 0.021 * Z, 0.0026, H, gilt)
    bead(c - 0.032 * Z, 0.012, H, cream)


# Layered high black mourning bonnet and scalloped veil.
def veil(t, v, d=0):
    a = (0.002 + 0.804 * ease(t * 3.86)) * (1 - 2 * v) + tau * v
    r, z = profile(
        [
            (0.002, 0.226),
            (0.133, 0.187),
            (0.164, 0.124),
            (0.176, 0.033),
            (0.185, -0.117),
            (0.207, -0.193),
            (0.307, -0.229),
            (0.406, -0.272),
            (0.442, -0.365),
            (0.47, -0.521),
        ],
        t,
    )
    r += d + 0.022 * t * sin(17 * a + t * 3) + 0.008 * sin(29 * a) * sin(pi * t)
    return head + V(
        (
            r * sin(a),
            0.024 - (r + 0.029 - 0.087 * t**2) * cos(a),
            z
            + 0.049 * sin(a) * t
            - 0.104 * (1 - cos(a)) * t**4
            + 0.011 * sin(11 * a + t * 7) * t,
        )
    )


def vw(t):
    return mix("Lace", "Chest", ease((t - 0.304) * 2.611))


grid(41, 84, lambda t, v: (veil(t, v), vw(t), (v * 2, t)), felt, True)
for v in [0, 1, 0.031, 0.969]:
    tube(lambda t: veil(t, v, 0.004), 0.003, vw, gilt if v in [0, 1] else panel, 69)
    stitch(lambda t: veil(t, v + 0.008 * (1 - 2 * v), 0.004), vw, hemp, 79, 0.0011)
for i in range(67):
    v = i / 67
    arc(
        [veil(1, v), veil(1, v + 0.007) - 0.026 * Z, veil(1, (i + 1) / 67)],
        0.0027,
        torso,
        ash,
        7,
    )
    bead(veil(1, v) - 0.002 * Z, 0.004, torso, gilt)


def cornet(t):
    a = t * tau
    return head + V(
        (
            0.16 * sin(a),
            0.022 - 0.167 * cos(a),
            0.1 + 0.036 * cos(a) + 0.007 * sin(9 * a),
        )
    )


tube(cornet, 0.028, H, panel, 71, 12)
for j in range(19):
    t = j / 19
    p = cornet(t) + 0.026 * (X * sin(t * tau) + F * cos(t * tau))
    bead(p, 0.012, H, gilt if j % 4 == 0 else cream)
    arc([p, p + 0.044 * Z, p + 0.055 * Z - 0.019 * F], 0.003, H, gilt, 5)


# Fan of six funeral pins. Each head echoes the mark on the penny.
def penny(c, r, u, v, w, m):
    n = u.cross(v).normalized()
    oval(c, r * u, r * v, r * 0.123 * n, m, w, 19, 9)
    ring(c + 0.092 * r * n, r * 0.847 * u, r * 0.847 * v, r * 0.042, w, brass, 23, 4)
    ring(c + 0.121 * r * n, r * 0.386 * u, r * 0.519 * v, r * 0.049, w, copper, 4, 5)


for i in range(6):
    a = (i - 2.5) * 0.352
    p = head + 0.119 * Y + 0.121 * Z
    q = p + 0.211 * (sin(a) * X + cos(a) * Z)
    arc([p, q], 0.0039, H, gilt, 8)
    penny(q, 0.027, X, Z, H, gilt)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.316, 0.239, 0.904),
            (0.296, 0.237, 1.087),
            (0.249, 0.21, 1.279),
            (0.247, 0.223, 1.411),
            (0.281, 0.237, 1.519),
            (0.263, 0.16, 1.608),
            (0.196, 0.121, 1.683),
            (0.124, 0.117, 1.726),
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
        (v * 1.74, u),
    ),
    panel,
)
for j in range(7):
    t = 0.153 + j * 0.11
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)
for j in range(3):
    tube(
        lambda t: jerkin(0.933 + 0.032 * j, t * tau, 0.017),
        0.022,
        torso,
        panel,
        54,
        9,
        sampled(182, 346, 21, 26),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), (t * 3, v * 0.23)),
        hide,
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


# Asymmetric slate cloak. One side is cut short to free the mourning staff.
def tails(t, v):
    a = 0.153 + (tau - 0.306) * v
    r = 0.302 + 0.207 * (1 - t) ** 1.5 + 0.017 * sin(a * 15 + 2 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.034) * cos(a) + 0.018,
            0.326 + 0.955 * t + (0.071 * sin(a) + 0.046 * sin(5 * a)) * (1 - t),
        )
    )


def tw(t, v):
    return mix(
        "Root",
        "Tail." + str(-1 if v > 0.5 else 1),
        ease((1 - t) * 2) * ease(abs(v - 0.5) * 11),
    )


grid(
    34,
    92,
    lambda t, v: (tails(t, v), tw(t, v), (v * 2.38, t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: tails(t, v), 0.009, lambda t: tw(t, v), ash, 36)
    stitch(lambda t: tails(t, v) + 0.008 * F, lambda t: tw(t, v), hemp, 39)
for i in [0, 0.021, 0.043]:
    tube(
        lambda t: tails(i, t),
        0.006 if not i else 0.003,
        lambda v: tw(i, v),
        tar if i == 0 else ash,
        111,
    )


def belt(t, d):
    return V((0.329 * sin(tau * t), -0.285 * cos(tau * t) - 0.019, 1.221 + d))


leather_band(belt, lambda t: waist, 0.084)
buckle(belt(0.039, 0), 0.01, waist, 0.034)

crimson = finish("Red wax", (0.139, 0.018, 0.013))


# A double skirt sits beneath the velvet panels. Tucks and inverted scallops
# keep the mourning lace clear of the ankles.
def skirt(t, v):
    a = tau * v
    r = (
        0.242
        + 0.179 * t**1.42
        + 0.016 * sin(26 * a + 2 * t) * t
        + 0.007 * cos(53 * a + 6 * t)
    )
    return V(
        (
            r * sin(a),
            -(r - 0.042) * cos(a) + 0.012,
            1.234 - 0.976 * t + 0.034 * sin(a * 8) * t**4,
        )
    )


def swatch(t, v):
    return tw(1 - t, v)


grid(26, 103, lambda t, v: (skirt(t, v), swatch(t, v), (v * 2, t)), felt)
for t in [0.944, 0.97, 0.996]:
    tube(
        lambda v: skirt(t, v),
        0.006,
        lambda v: swatch(t, v),
        gilt if t == 0.944 else ash,
        129,
    )
for s in sides:
    for i in range(10):
        v = 0.061 + 0.042 * i
        if s < 0:
            v = 1 - v
        a = tails(0.029, v)
        c = tails(0.034, v + 0.042 * s)
        w = group(f"Tail.{s}")
        arc([a, (a + c) / 2 - 0.059 * Z, c], 0.0036, w, copper, 9, 5)
        bead((a + c) / 2 - 0.059 * Z, 0.008, w, gilt)
# Folded velvet shoulders and lace collar.
for j in range(2):

    def mantle(t, v):
        a = tau * v
        r = (
            0.153
            + (0.312 - 0.039 * j) * t**0.748
            + 0.048 * sin(t * pi) * sin(a) ** 2
            + 0.013 * t * sin(24 * a + 3 * t)
        )
        z = (
            1.729
            - 0.324 * t
            + 0.137 * sin(pi * t) * sin(a) ** 2
            + j * 0.015
            + 0.036 * sin(15 * a) * t**4
        )
        return V((r * sin(a), -(0.116 + 0.469 * r) * cos(a) - 0.009, z))

    grid(
        19,
        107,
        lambda t, v: (mantle(t, v), torso, (v * 2, t)),
        felt if j else panel,
        True,
    )
    tube(lambda v: mantle(0.989, v), 0.007, torso, gilt if j else crimson, 156, 6)
    stitch(lambda v: mantle(0.932, v) + 0.002 * Z, torso, hemp, 133, 0.0017)
for i in range(38):
    a = tau * i / 38
    c = V((0.154 * sin(a), -0.186 * cos(a) - 0.03, 1.759 - 0.024 * cos(a)))
    p = X * cos(a) + Y * sin(a)
    q = X * sin(a) + F * cos(a)
    oval(c, 0.014 * p, 0.072 * q, 0.054 * Z, cream, torso, 12, 8)
    ring(c, 0.015 * p, 0.069 * q + 0.021 * Z, 0.003, torso, hemp, 12, 4)


# Six dark iron key pendants. Each key bit has its own tooth pattern.
def chain(v):
    x = 0.222 * (2 * v - 1)
    return V((x, -0.33 + 0.126 * (2 * v - 1) ** 2, 1.62 + 0.15 * (2 * v - 1) ** 2))


tube(chain, 0.013, torso, gilt, 44, 9)
for j in range(31):
    c = chain(j / 30)
    bead(c, 0.016, torso, cream if j % 4 == 0 else copper)
for j in range(6):
    p = V(
        (
            (j - 2.5) * 0.066,
            -0.303 + 0.008 * (j - 2.5) ** 2,
            1.608 + 0.013 * (j - 2.5) ** 2,
        )
    )
    c = chain(0.5 + p.x / 0.444)
    arc([c, p + 0.049 * F, p], 0.0053, torso, gilt, 7)
    w = group(f"Key.{j}")
    p += 0.053 * F
    ring(p, 0.024 * X, 0.026 * Z, 0.007, w, slate)
    for i in range(3):
        a = i * tau / 3
        ring(
            p + 0.013 * (sin(a) * X + cos(a) * Z),
            0.009 * X,
            0.01 * Z,
            0.003,
            w,
            slate,
            11,
            4,
        )
    q = p - (0.168 - 0.014 * abs(j - 2.5)) * Z
    arc([p - 0.022 * Z, q], 0.008, w, slate, 5, 9)
    for k in range(2):
        ring(p - (0.032 + k * 0.031) * Z, 0.01 * X, 0.01 * Y, 0.003, w, gilt, 13)
    for k in range(j % 3 + 2):
        q1 = q + Z * (0.011 * k + 0.007)
        arc([q1, q1 + (0.018 + 0.008 * cos(k * 4 + j)) * X], 0.0057, w, slate, 3, 5)
# Mourning purse and the chains of pennies that paid for the empty stool.
c = V((0.172, -0.269, 1.118))
oval(c, 0.089 * X, 0.07 * Y, 0.122 * Z, hide, waist, 22, 16)
ring(c + 0.061 * Z, 0.086 * X, 0.072 * Y, 0.007, waist, gilt)
penny(c + 0.071 * F, 0.047, X, Z, waist, brass)
for j in range(3):

    def payment(t):
        a = (t - 0.5) * pi * 1.29
        return V(
            (
                0.367 * sin(a),
                -(0.303 + 0.096 * sin(t * pi)) * cos(a) - 0.026,
                1.234 - (0.173 + 0.093 * j) * sin(pi * t),
            )
        )

    tube(payment, 0.004, waist, gilt, 51)
    for i in range(17):
        t = (i + 0.5) / 17
        penny(payment(t) - 0.016 * Z, 0.019, X, Z, waist, copper if i % 2 else brass)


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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), (u, v)), panel)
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
        lambda u, v: uv(46 + 14 * sin(tau * v), 482 + 35 * u),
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
        lambda u, v: (boot(u, v), shoe, (u, v)),
        hide,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (40, 465))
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
        [0.098, 0.104, 0.106, 0.095, 0.101, 0.081, 0.071, 0.056, 0.044],
        lambda u, v: uv(
            41 + 17 * sin(tau * v),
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

    for i in [0.578, 0.619, 0.707, 0.82, 0.91]:
        tube(
            lambda t: sleeve(i, t),
            0.0054,
            sw(i),
            gilt if i < 0.641 or i > 0.892 else hide,
            32,
            7,
        )
    grid(
        11,
        25,
        lambda t, v: (
            sleeve(0.613 + 0.311 * t, v)
            + 0.006
            * (
                sleeve(0.613 + 0.311 * t, v) - path([a, k, h], 0.613 + 0.311 * t)
            ).normalized(),
            sw(0.613 + 0.311 * t),
            (v, t),
        ),
        felt,
    )
    for i in [0.617, 0.706, 0.866]:
        tube(lambda t: leg(i + 0.018 * sin(t * tau), t), 0.009, lw(i), hide, 24, 6)
        buckle(leg(i, 0.5), 0.11 * s, lw(i), 0.019)
    w = group(f"Hand.{s}")
    p = rod if s < 0 else abacus
    oval(h, 0.047 * X, 0.051 * Y, 0.061 * Z, skin, w, 16, 12)
    oval(
        p + s * 0.024 * X + 0.024 * Y, 0.042 * X, 0.041 * Y, 0.071 * Z, skin, w, 16, 12
    )
    for i in range(4):
        q = p + 0.027 * (i - 1.5) * Z
        arc(
            [
                q + 0.031 * Y + 0.024 * s * X,
                q + 0.047 * s * X,
                q + 0.032 * s * X + 0.033 * F,
                q - 0.009 * s * X + 0.045 * F - 0.007 * Z,
                q - 0.031 * s * X + 0.031 * F - 0.009 * Z,
            ],
            lambda t: 0.016 - 0.005 * t,
            w,
            skin,
            14,
            9,
        )
        bead(q + 0.033 * s * X + 0.039 * F, 0.009, w, gilt)
    arc(
        [
            h + 0.03 * Z,
            p - 0.024 * s * X + 0.054 * Z,
            p - 0.049 * s * X + 0.018 * F + 0.038 * Z,
            p - 0.027 * s * X + 0.052 * F + 0.027 * Z,
        ],
        lambda t: 0.021 - 0.009 * t,
        w,
        skin,
        13,
        9,
    )
    ring(h, 0.048 * X, 0.064 * Z, 0.006, w, gilt)


# Funeral staff with one vacant socket and six stiff spokes.
w = group("Knell")
arc([rod - 0.591 * Z, rod + 0.429 * Z], 0.023, w, slate, 9, 13)
for i in range(8):
    ring(rod + Z * (0.039 * i - 0.179), 0.025 * X, 0.025 * Y, 0.003, w, gilt, 17)
c = rod + 0.574 * Z
for r in [0.137, 0.161]:
    ring(c, r * X, r * Z, 0.011, w, gilt, 48, 9)
for i in range(6):
    a = tau * i / 6
    q = X * sin(a) + Z * cos(a)
    arc([c + 0.077 * q, c + 0.16 * q], 0.007, w, gilt, 5, 6)
    bead(c + 0.163 * q, 0.017, w, cream)
penny(c, 0.079, X, Z, w, gilt)
for i in [-0.592, -0.553, 0.177, 0.373, 0.404]:
    ring(rod + Z * i, 0.027 * X, 0.027 * Y, 0.007, w, brass)
bead(rod - 0.597 * Z, 0.029, w, gilt)
# The tally frame has one sliding funeral bead for each of Belda's six seats.
w = group("Abacus")
for s in [0, 1]:
    arc(
        [abacus - 0.311 * s * X - 0.126 * Z, abacus - 0.311 * s * X + 0.126 * Z],
        0.018,
        w,
        wood,
        5,
        10,
    )
    for j in [-1, 1]:
        p = abacus - 0.311 * s * X + 0.131 * j * Z
        bead(p, 0.022, w, gilt)
        ring(p, 0.021 * X, 0.022 * Y, 0.004, w, brass)
    q = abacus + 0.131 * Z * (s * 2 - 1)
    arc([q, q - 0.311 * X], 0.016, w, hide, 8, 11)
for j in range(6):
    p = abacus - 0.153 * X + 0.036 * (j - 2.5) * Z
    arc([p - 0.156 * X, p + 0.156 * X], 0.0036, w, gilt, 4, 6)
    for s in [-1, 1]:
        for i in range(3):
            q = p + X * s * (0.131 - 0.017 * i)
            oval(q, 0.007 * X, 0.016 * Y, 0.016 * Z, ash if s < 0 else cream, w, 11, 7)
    oval(p, 0.013 * X, 0.018 * Y, 0.018 * Z, gilt, group(f"Pearl.{j}"), 13, 7)
light = finish("Last allowance", (0.994, 0.401, 0.112), 0.39, 0.33, 1.18)
for j in range(6):
    w = group(f"Penny.{j}")
    penny(rod, 0.113, X, Z, w, gilt)
    ring(rod, 0.119 * X, 0.119 * Z, 0.008, w, light, 31, 6)
    for i in range(5):
        a = tau * i / 5
        q = rod + 0.109 * (sin(a) * X + cos(a) * Z)
        arc(
            [q, q + 0.17 * Y, q + 0.29 * Y + 0.03 * Z],
            lambda t: 0.005 * (1 - t),
            w,
            light,
            9,
            4,
        )
mesh.finish("Belda Strake • The Penny Mourners")


counts = dict(Idle=116, Move=48, Attack=92, Hit=28, Victory=112, Yield=90)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    brace = cue(2, 17, 19, 36)
    lift = cue(7, 21, 25, 43)
    show = cue(26, 39, 47, 69)
    settle = cue(46, 59, 68, 88)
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
            - 0.124 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.173 * cos(phase) * F + 0.091 * swing**2 * Z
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
        + -0.397 * brace
        + 0.342 * show
        + 0.247 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.119 * show
        - 0.334 * hit
        + 0.176 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.142
            - 0.173 * breath
            + 0.377 * brace
            - 0.338 * show
            - 0.316 * lift
            + 0.33 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.038
            + 0.038 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.036 * sin(p + s)
                    + 0.113 * step
                    + 0.087 * kneel
                    + 0.044 * hit
                ),
            )
            @ Q(X, -0.037 + 0.046 * cos(p + s) - 0.152 * step - 0.176 * show),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.057 * sin(2 * p + s) - 0.211 * hit + 0.184 * show + 0.089 * step)
            @ Q(Y, 0.067 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.019 * breath
                    - 0.084 * brace
                    + 0.147 * lift
                    + 0.307 * show
                    - 0.041 * settle
                    + 0.049 * hit
                    - 0.094 * salute
                    - 0.029 * bow,
                    0.111 * step * cos(p)
                    - 0.181 * brace
                    - 0.027 * lift
                    - 0.369 * show
                    + 0.079 * settle
                    - 0.266 * salute
                    + 0.079 * hit
                    - 0.177 * bow,
                    0.036 * breath
                    + 0.063 * step
                    + 0.173 * brace
                    + 0.412 * lift
                    + 0.21 * show
                    + 0.171 * settle
                    + 0.326 * salute
                    + 0.152 * hit
                    - 0.029 * bow,
                )
            )
            rotation = (
                Q(Z, -0.121 * breath + 0.376 * brace + 0.146 * lift - 0.053 * show)
                @ Q(
                    X,
                    -0.092 * breath
                    - 0.198 * brace
                    - 0.194 * lift
                    + 1.031 * show
                    + 0.329 * settle
                    + 0.553 * salute
                    + 0.209 * bow,
                )
                @ Q(
                    Y,
                    0.088 * breath
                    + 0.223 * brace
                    - 0.361 * lift
                    + 0.424 * show
                    - 0.239 * hit
                    + 0.12 * salute,
                )
            )
        else:
            move = V(
                (
                    -0.026 * breath
                    + 0.018 * brace
                    - 0.239 * lift
                    + 0.196 * show
                    + 0.112 * search
                    + 0.199 * hit
                    - 0.115 * kneel,
                    -0.09 * step * cos(p)
                    - 0.033 * brace
                    - 0.174 * lift
                    + 0.019 * show
                    - 0.172 * settle
                    - 0.153 * search
                    - 0.099 * bow,
                    0.044 * step
                    - 0.089 * brace
                    + 0.089 * lift
                    + 0.126 * show
                    + 0.027 * settle
                    + 0.306 * search
                    + 0.204 * hit
                    - 0.103 * kneel,
                )
            )
            rotation = Q(
                Y,
                -0.053 * breath
                - 0.274 * brace
                - 0.336 * lift
                + 0.083 * show
                - 0.232 * salute
                + 0.147 * hit,
            ) @ Q(
                X, -0.013 - 0.483 * brace + 0.116 * show + 0.137 * salute + 0.374 * bow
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
        if s < 0:
            origin = target + offset + rotation @ (rod + 0.574 * Z - h)
    key("Knell")
    key("Abacus")
    key("Lace", Q(X, 0.049 * breath + 0.067 * step - 0.076 * show + 0.064 * hit))
    for j in range(6):
        slide = cue(4 + j * 3, 10 + j * 3, 52 + j * 3, 62 + j * 3)
        tally = beat(
            "Victory",
            0.081 + j * 0.062,
            0.184 + j * 0.062,
            0.604 + 0.04 * j,
            0.78 + 0.041 * j,
        )
        key(
            f"Pearl.{j}",
            Q(),
            (
                0.01 * breath
                - 0.054
                + 0.127 * slide
                + 0.058 * hit
                + 0.124 * tally
                + 0.034 * step * sin(p * 2 + j)
            )
            * X,
        )
        key(
            f"Key.{j}",
            Q(
                X,
                -0.09
                + 0.026 * sin(p + j)
                + 0.087 * step * sin(p)
                + 0.073 * brace
                - 0.204 * show
                + 0.095 * hit,
            )
            @ Q(
                Y, 0.046 * sin(p * 2 + j) + 0.092 * lift - 0.168 * settle + 0.091 * bow
            ),
        )
        travel = cue(27 + j, 46 + j, 65 + j, 83 + j)
        bloom = cue(23 + j, 39 + j, 53 + j, 68 + j)
        a = tau * j / 6
        goal = V((0.267 * sin(a), -2.202, 1.19 + 0.267 * cos(a)))
        q = origin.lerp(goal, travel) + V(
            (sin(a) * 0.18, 0, 0.149 + 0.13 * cos(a))
        ) * sin(travel * pi)
        key(
            f"Penny.{j}",
            Q(Z, sin(p * 3 + j) * 0.493) @ Q(Y, p * (j + 1)),
            q - rod - offset,
        )
        b = rig.pose.bones[f"Penny.{j}"]
        b.scale = (0.0001 + bloom,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
