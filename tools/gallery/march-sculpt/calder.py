"""Calder Vestry • The Bitter Guard. Blender 4.3 -- model.glb."""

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
    "Calder Vestry", bpy.data.armatures.new("Salt Watch")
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
rng = random.Random(8171)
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
    shoulder = V((s * 0.256, 0, 1.656))
    elbow = V((s * 0.343, -0.031, 1.313))
    wrist = V((-0.351, -0.351, 1.347)) if s < 0 else V((0.373, -0.372, 1.294))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

handle = arms[-1][-1] + 0.076 * F - 0.012 * X
box = arms[1][-1] + V((-0.139, -0.08, 0.019))
joint("Assay", handle, handle + 0.366 * Z, "Hand.-1")
joint("Cellar", box, box + 0.127 * Z, "Hand.1")
badge = V((0.141, -0.291, 1.618))
joint("Token", badge, badge - 0.163 * Z, "Chest")
for i in range(5):
    joint(f"Salt.{i}", box, box + 0.132 * Z, "Root")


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


mesh.front = panel = patina("Indigo broadcloth", (0.014, 0.047, 0.062), 0.836, 0, 0.112)
felt = patina("Weather-black felt", (0.023, 0.024, 0.026), 0.865, 0, 0.061)
hide = patina("Harness", (0.077, 0.042, 0.019), 0.619, 0.03, 0.486)
slate = patina("Blue iron", (0.098, 0.131, 0.139), 0.377, 0.694, 0.343)
gilt = patina("Stained bronze", (0.361, 0.199, 0.067), 0.414, 0.687, 0.404)
cream = patina("Cured wool", (0.378, 0.329, 0.246), 0.889, 0, 0.355)
salt = patina("White salt", (0.631, 0.694, 0.675), 0.281, 0.18, 0.042)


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


skin = finish("Hands", (0.214, 0.137, 0.093))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.039, 0.028, 0.023))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000549


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 97, -98, 112),
    (-207, 129, -67, 149),
    (-173, 131, -39, 175),
    (-121, 141, -28, 195),
    (-79, 166, -21, 213),
    (-41, 171, -4, 218),
    (0, 180, 11, 219),
    (59, 167, 27, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the examiner’s hollow temples, hooked nose and long jaw.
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
    f = -19 * g(x - 113, z + 62, 56, 42) + 23 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 34 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 55 * g(x, z + 38, 27, 52)
        + 47 * g(x, z + 85, 35, 34)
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
        f += 3.3 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 6.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 5.4 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 3.3 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Calder. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.567, 0.431, 0.366]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Calder • weathered cheeks", width=W, height=D)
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


grid(114, 134, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.217 * Z, 0.083 * X, 0.097 * Y, 0.174 * Z, skin, torso, 26, 17)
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
                        (0.327 + tint, 0.178 + tint, 0.079 + tint)
                        if r <= 16
                        else (0.58, 0.504, 0.411)
                    )
                )
            )
            if s < 0 and r <= 18:
                value = (
                    (0.611 + tint, 0.748 + tint, 0.759 + tint)
                    if r < 16
                    else (0.349, 0.478, 0.44)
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
    bead(aperture(0.483 - 0.047 * s, 0.657) + F * 0.00047, 0.00142, H, pearl)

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
        z = 29 + 16 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 144 * (u - 0.5)
    z = (
        -160
        - 12.3 * abs(2 * u - 1) ** 2
        + -4 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((2 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.467, 0.307, 0.257]) + grad * np.array(
    [-0.035, -0.125, -0.067]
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


# The cataract catches light above an old diagonal scar.
for j in range(2):
    for a, b in [(104, 23), (-26, -114)]:
        tube(
            lambda t: facepos(
                -61 - 0.36 * (104 - a + (a - b) * t) + 0.9 * j, a + (b - a) * t, 2.76
            ),
            lambda t: 0.0014 * sin(pi * t) ** 0.29,
            H,
            blush if j else linen,
            19,
            5,
        )
for s in sides:
    for i in range(7):
        d = 0.013 * i
        pts = [
            head
            + V(
                (
                    s * x + 0.008 * sin(2.31 * i + j),
                    y + d,
                    z + 0.007 * sin(1.737 * i + j),
                )
            )
            for j, (x, y, z) in enumerate(
                [
                    (0.072, -0.064, 0.083),
                    (0.108, -0.069, 0.042),
                    (0.106, -0.043, -0.028),
                    (0.117, -0.038, -0.069),
                    (0.122, 0.013, -0.114),
                    (0.11, 0.01, -0.153),
                    (0.119, 0.037, -0.189),
                ]
            )
        ]
        lock(
            pts,
            rand(0.007, 0.015),
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.34) * 2)),
            i in [1, 4],
            5.13,
        )
    # Twisted handlebar whiskers with loose, salt-white filaments.
    for i in range(23):
        p = facepos(s * rand(4, 22), -126 + rand(-8, 5), 4)
        arc(
            [
                p,
                p + V((0.025 * s, -0.009, -0.005)),
                head + V((0.051 * s, -0.139, -0.096 + rand(-0.009, 0.009))),
                head + V((0.079 * s, -0.112, -0.095 + rand(-0.009, 0.009))),
                head + V((s * 0.084, -0.11, -0.068 + rand(-0.016, 0.007))),
            ],
            lambda t: rand(0.0021, 0.0037) * (1 - 0.91 * t),
            H,
            rng.choice([sable, sleet, hair, ash]),
            13,
            5,
        )
    for i in range(91):
        x = rand(1, 119)
        z = -234 + 0.003 * x * x + rand(-33, 23)
        start = facepos(x * s, z, rand(1, 5))
        length = rand(0.009, 0.016) + 0.038 * exp(-x * x / 1321)
        arc(
            [
                start,
                start + 0.008 * F - 0.012 * Z,
                start + 0.016 * F - 0.004 * X * s - length * Z,
            ],
            lambda t: 0.00167 * (1 - 0.86 * t),
            H,
            rng.choice([ash, cloud, hair, hemp]),
            6,
            4,
        )


# The watchtower is repeated on the peak, shoulder and salt cask.
def tower(c, axis, up, r, w, m):
    outline = [
        (-0.69, -0.94),
        (-0.69, 0.36),
        (-0.94, 0.36),
        (-0.94, 0.92),
        (-0.53, 0.92),
        (-0.53, 0.591),
        (-0.21, 0.591),
        (-0.21, 0.92),
        (0.21, 0.92),
        (0.21, 0.591),
        (0.53, 0.591),
        (0.53, 0.92),
        (0.94, 0.92),
        (0.94, 0.36),
        (0.69, 0.36),
        (0.69, -0.94),
        (-0.69, -0.94),
    ]
    for line in [
        outline,
        [(-0.246, -0.196), (0, 0.137), (0.246, -0.196), (0, -0.53), (-0.246, -0.196)],
    ]:
        for (x, z), (x1, z1) in zip(line, line[1:]):
            arc(
                [c + r * (x * axis + z * up), c + r * (x1 * axis + z1 * up)],
                0.081 * r,
                w,
                m,
                2,
                6,
            )


# A bent, hand-blocked felt peak with a rolled brim and brass tower pin.
def peak(t, v, d=0):
    a = tau * v
    r, z, lean = profile(
        [
            (0.135, 0.063, 0),
            (0.154, 0.116, 0.003),
            (0.135, 0.18, 0.008),
            (0.114, 0.209, 0.024),
            (0.092, 0.267, 0.041),
            (0.061, 0.312, 0.059),
            (0.039, 0.342, 0.082),
            (0.011, 0.351, 0.131),
            (0.001, 0.337, 0.152),
        ],
        t,
    )
    r += d + 0.007 * sin(a * 11 + 6 * t) * sin(pi * t)
    return head + V(
        (
            r * sin(a) + lean,
            0.016 - (r + 0.013 * (1 - t)) * cos(a) - 0.087 * t * t,
            z
            + 0.014 * sin(a + 1.118) * (1 - t)
            + 0.007 * sin(a * 6 + t * 11) * sin(pi * t),
        )
    )


def brim(t, v):
    a = tau * v
    r = 0.131 + 0.162 * t
    return head + V(
        (
            r * sin(a),
            0.016 - (r + 0.035) * cos(a),
            0.069
            + 0.028 * sin(a + 0.73)
            + 0.024 * sin(a * 3 + 1.19) * t
            + 0.014 * t * t,
        )
    )


grid(36, 58, lambda t, v: (peak(t, v), H, (v, t)), felt)
grid(18, 81, lambda t, v: (brim(t, v), H, (v, t)), felt, True)
tube(lambda v: brim(1, v), 0.007, H, hide, 97, 8)
stitch(lambda v: brim(0.941, v) + 0.003 * Z, H, hemp, 112, 0.00156)
grid(6, 52, lambda t, v: (peak(0.063 + 0.135 * t, v, 0.007), H, (v, t * 0.36)), hide)
for t in [0.063, 0.198]:
    tube(lambda v: peak(t, v, 0.007), 0.0039, H, gilt, 61)
c = peak(0.159, 0.027, 0.017)
oval(c, X * 0.044, Y * 0.016, Z * 0.051, slate, H, 20, 13)
tower(c + 0.018 * F, X, Z, 0.032, H, gilt)
for j in range(11):
    p = peak(0.135, (j + 0.5) / 11, 0.008)
    bead(p, 0.005, H, gilt)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.212, 0.158, 1.279),
            (0.228, 0.172, 1.411),
            (0.249, 0.193, 1.519),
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


# Asymmetric slate cloak. One side is cut short to free the assay spoon.
def tails(t, v):
    a = 0.25 + (tau - 0.5) * v
    r = 0.255 + 0.153 * (1 - t) ** 1.5 + 0.017 * sin(a * 15 + 2 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.034) * cos(a) + 0.018,
            0.543 + 0.738 * t + (0.071 * sin(a) + 0.046 * sin(5 * a)) * (1 - t),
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
    return V((0.253 * sin(tau * t), -0.238 * cos(tau * t) - 0.019, 1.221 + d))


leather_band(belt, lambda t: waist, 0.084)
buckle(belt(0.039, 0), 0.01, waist, 0.034)

# Guard frock, high cream collar and split fall of lapels.
for j in range(4):

    def collar(t):
        a = t * tau
        return V(
            (
                (0.127 + 0.018 * j) * sin(a),
                -(0.136 + 0.026 * j) * cos(a) - 0.024,
                1.762 - 0.026 * j - 0.053 * cos(a) + 0.029 * sin(a + 2.81 * j),
            )
        )

    tube(collar, 0.031, torso, cream, 61, 9)
for s in sides:

    def facing(t, v):
        return path(
            [
                V((0.159 * s, -0.047, 1.773)),
                V((0.226 * s, -0.184, 1.682)),
                V((0.144 * s, -0.242, 1.563)),
                V((0.04 * s, -0.224, 1.383)),
            ],
            t,
        ) + V(
            (
                s * (v - 0.5) * 0.142 * (1 - t**4),
                -0.037 * sin(pi * v) * sin(pi * t),
                0.04 * (v - 0.5),
            )
        )

    grid(28, 15, lambda t, v: (facing(t, v), torso, (v * 0.37, t)), felt)
    for v in [0, 1]:
        tube(lambda t: facing(t, v), 0.004, torso, gilt, 27)
        stitch(lambda t: facing(t, 0.065 + 0.87 * v) + 0.005 * F, torso, hemp, 31)
    for i in range(5):
        p = V((0.067 * s, -0.249 + 0.008 * i, 1.481 - 0.053 * i))
        oval(p, 0.013 * X, 0.008 * Y, 0.013 * Z, gilt, torso if i < 3 else waist)
    # Laminated scale pauldrons. Long staggered scallops fall over the upper arms.
    for j in range(3):

        def guard(t, v):
            a = pi * (0.028 + 0.941 * v)
            h = 0.133 + 0.018 * j + 0.03 * t
            return arms[s][0] + V(
                (
                    s * (0.013 * j + h * sin(a) * sin(t * 1.113)),
                    h * cos(a),
                    0.101
                    - 0.043 * j
                    + 0.023 * cos(t * pi)
                    - 0.094 * t * t
                    + 0.013 * cos(a * 7) * t * t,
                )
            )

        w = mix("Chest", f"Arm.{s}", 0.214 * j)
        grid(12, 31, lambda t, v: (guard(t, v), w, (v, t)), slate, s < 0)
        tube(lambda v: guard(1, v), 0.006, w, gilt, 47)
        for i in range(9):
            bead(guard(0.91, (i + 0.5) / 9), 0.0063, w, gilt)


# Winter sample vials occupy a diagonal bandolier.
def band(t, d):
    return (
        path(
            [
                V((-0.263, -0.066, 1.743)),
                V((-0.201, -0.219, 1.677)),
                V((-0.101, -0.294, 1.542)),
                V((0.061, -0.256, 1.389)),
                V((0.196, -0.176, 1.193)),
                V((0.254, 0.019, 1.242)),
                V((0.121, 0.186, 1.372)),
                V((-0.103, 0.223, 1.598)),
                V((-0.253, 0.114, 1.716)),
                V((-0.263, -0.066, 1.743)),
            ],
            t,
        )
        + d * X
    )


def bw(t):
    return mix("Chest", "Root", ease((t - 0.286) * 6) * (1 - ease((t - 0.546) * 6)))


leather_band(band, bw, 0.091)
for t in [0.127, 0.386, 0.679]:
    buckle(band(t, 0), -0.521, bw(t), 0.029)
for i in range(5):
    t = 0.193 + 0.03 * i
    p = band(t, 0) + 0.036 * F
    up = Z * 0.831 - X * 0.556
    ortho = X * 0.831 + Z * 0.556
    w = bw(t)
    arc([p - 0.058 * up, p + 0.059 * up], 0.017, w, slate, 5, 10)
    for z in [-0.051, 0.041, 0.063]:
        ring(p + z * up, 0.018 * ortho, 0.018 * Y, 0.003, w, gilt)
    bead(p + 0.059 * up, 0.015, w, cream if i % 2 else wood)
    ring(p, 0.021 * ortho, 0.021 * Y, 0.005, w, hide)
# Badge on two articulated chains.
for s in sides:
    arc([V((0.167 + 0.032 * s, -0.197, 1.675)), badge], 0.0035, torso, gilt, 6)
w = group("Token")
c = badge - 0.049 * Z
ring(c, 0.046 * X, 0.054 * Z, 0.006, w, gilt)
oval(c, 0.044 * X, 0.014 * Y, 0.052 * Z, slate, w)
tower(c + 0.016 * F, X, Z, 0.031, w, brass)
for j in range(5):
    p = c + X * (j - 2) * 0.012 - 0.053 * Z
    arc([p, p - Z * (0.044 - 0.004 * abs(j - 2))], 0.0047, w, cream, 4)
# Rear rank on the shoulders
for s in sides:
    arc(
        [
            V((0.271 * s, 0.063, 1.709)),
            V((0.153 * s, 0.161, 1.631)),
            V((0, 0.192, 1.564)),
        ],
        0.012,
        torso,
        cream,
        15,
    )
tower(V((0, 0.207, 1.521)), X, Z, 0.076, torso, gilt)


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
        slate,
    )
    for i in [0.617, 0.706, 0.866]:
        tube(lambda t: leg(i + 0.018 * sin(t * tau), t), 0.009, lw(i), hide, 24, 6)
        buckle(leg(i, 0.5), 0.11 * s, lw(i), 0.019)
    w = group(f"Hand.{s}")
    p = handle if s < 0 else box + 0.142 * X
    oval(h, 0.047 * X, 0.051 * Y, 0.061 * Z, hide, w, 16, 12)
    oval(
        p + s * 0.024 * X + 0.024 * Y, 0.042 * X, 0.041 * Y, 0.071 * Z, hide, w, 16, 12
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
            hide,
            14,
            9,
        )
        bead(q + 0.033 * s * X + 0.039 * F, 0.009, w, slate)
    arc(
        [
            h + 0.03 * Z,
            p - 0.024 * s * X + 0.054 * Z,
            p - 0.049 * s * X + 0.018 * F + 0.038 * Z,
            p - 0.027 * s * X + 0.052 * F + 0.027 * Z,
        ],
        lambda t: 0.021 - 0.009 * t,
        w,
        hide,
        13,
        9,
    )
    ring(h, 0.048 * X, 0.064 * Z, 0.006, w, gilt)


# Long balance spoon. A cut agate set in its heel catches the brine.
w = group("Assay")
arc(
    [handle - 0.184 * Z, handle + 0.308 * Z],
    lambda t: 0.016 + 0.007 * cos(12 * t),
    w,
    gilt,
    29,
    12,
)
for z in [-0.171, -0.074, 0.085, 0.119, 0.241, 0.297]:
    ring(handle + z * Z, 0.021 * X, 0.021 * Y, 0.005, w, brass, 17)
bead(handle - 0.194 * Z, 0.031, w, slate)
ring(handle - 0.198 * Z, 0.033 * X, 0.033 * Y, 0.004, w, gilt)
bowl = handle + 0.326 * Z


def spoon(t, v):
    a = tau * v
    return bowl + V(
        (0.077 * t * sin(a), 0.088 * t * cos(a), 0.048 * t * t - 0.011 * cos(a) * t)
    )


grid(11, 29, lambda t, v: (spoon(t, v), w, (v, t)), gilt, True)
tube(lambda v: spoon(1, v), 0.005, w, brass, 37)


def crystal(c, r, w, m):
    u = Q(Z, rand(0, pi)) @ Q(Y, rand(-0.6, 0.6))
    a = u @ X * r
    b = u @ Y * r
    d = u @ Z * r * rand(0.75, 1.741)
    grid(
        3,
        4,
        lambda t, v: (
            c
            + ((sin(tau * v) * a + cos(tau * v) * b) * (0.07 + sin(t * pi) * 0.93))
            + (2 * t - 1) * d,
            w,
            (v, t),
        ),
        m,
        True,
    )


for i in range(32):
    a = i * 2.4
    p = (
        bowl
        + 0.041 * (sin(a) * X + cos(a) * Y) * rand(0.08, 1)
        + Z * rand(0.049, 0.061)
    )
    crystal(p, rand(0.011, 0.019), w, salt)
# The wooden tasting measure, bound in blued iron, has one matching tower seal.
w = group("Cellar")
c = box
for s in sides:
    arc(
        [c + X * 0.099 + Z * 0.072 * s, c + X * 0.142 + Z * 0.076 * s, c + 0.142 * X],
        0.014,
        w,
        gilt,
        11,
        8,
    )


def tub(t, v):
    a = v * tau
    r = 0.091 + 0.022 * t
    return c + V((r * sin(a), -r * cos(a), 0.209 * t - 0.111))


grid(10, 42, lambda t, v: (tub(t, v), w, (v, t)), hide)
for j in range(17):
    tube(lambda t: tub(t, j / 17), 0.0026, w, ash, 5, 4)
for t in [0, 0.066, 0.841, 0.956, 1]:
    tube(lambda v: tub(t, v), 0.007, w, gilt if t in [0, 1] else slate, 38, 8)
oval(c - 0.109 * Z, 0.091 * X, 0.091 * Y, 0.005 * Z, wood, w)
oval(c + 0.091 * Z, 0.104 * X, 0.104 * Y, 0.028 * Z, salt, w, 23, 12)
tower(c + 0.116 * F, X, Z, 0.053, w, brass)
for j in range(101):
    a = j * 2.39
    r = 0.093 * sqrt(j / 101)
    crystal(
        c + r * (sin(a) * X + cos(a) * Y) + (0.142 - 0.046 * (r / 0.093)) * Z,
        rand(0.008, 0.021),
        w,
        salt,
    )
# The sample catches a stolen memory. A cluster flies from the spoon on each beat.
flash = finish("Salt memory", (0.517, 0.917, 0.897), 0.03, 0.4, 1.34)
for j in range(5):
    w = group(f"Salt.{j}")
    for k in range(12):
        p = box + V((rand(-0.062, 0.062), rand(-0.09, 0.09), rand(-0.071, 0.071)))
        crystal(p, rand(0.012, 0.051), w, salt if k % 3 else flash)
    for i in range(3):
        p = box + X * rand(-0.071, 0.071) + Z * rand(-0.049, 0.049)
        arc(
            [p, p + 0.17 * Y, p + 0.29 * Y + 0.07 * Z],
            lambda t: 0.006 * (1 - t),
            w,
            flash,
            8,
            5,
        )
mesh.finish("Calder Vestry • The Bitter Guard")


counts = dict(Idle=118, Move=46, Attack=96, Hit=27, Victory=108, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    brace = cue(1, 14, 21, 41)
    lift = cue(11, 28, 30, 49)
    show = cue(31, 45, 51, 74)
    settle = cue(48, 66, 73, 91)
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
            -0.012 * breath + 0.053 * brace - 0.177 * show + 0.071 * hit,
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
        to = h + step * 0.179 * cos(phase) * F + 0.091 * swing**2 * Z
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
        + -0.308 * brace
        + 0.483 * show
        + 0.171 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.183 * show
        - 0.334 * hit
        + 0.19 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.053
            - 0.146 * breath
            - 0.233 * brace
            + 0.242 * show
            + 0.278 * lift
            - 0.531 * search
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
                    0.017 * breath
                    + 0.176 * brace
                    - 0.217 * lift
                    + 0.41 * show
                    - 0.132 * settle
                    - 0.109 * hit
                    + 0.243 * salute
                    - 0.071 * bow,
                    0.13 * step * cos(p)
                    - 0.125 * brace
                    + 0.038 * lift
                    - 0.371 * show
                    - 0.093 * settle
                    - 0.061 * salute
                    + 0.084 * hit
                    - 0.169 * bow,
                    0.041 * breath
                    + 0.038 * step
                    + 0.071 * brace
                    + 0.35 * lift
                    + 0.142 * show
                    - 0.057 * settle
                    + 0.228 * salute
                    + 0.079 * hit
                    - 0.133 * bow,
                )
            )
            rotation = (
                Q(Z, -0.065 * breath + 0.231 * brace + 0.147 * lift - 0.094 * show)
                @ Q(
                    X,
                    -0.066 * breath
                    - 0.547 * brace
                    - 0.368 * lift
                    + 1.073 * show
                    + 0.397 * settle
                    - 0.713 * salute
                    + 0.321 * bow,
                )
                @ Q(
                    Y,
                    0.031 * breath
                    + 0.657 * brace
                    - 0.188 * lift
                    + 0.228 * show
                    - 0.351 * hit
                    + 0.277 * salute,
                )
            )
        else:
            move = V(
                (
                    -0.012 * breath
                    - 0.146 * brace
                    + 0.153 * lift
                    + 0.139 * show
                    - 0.122 * search
                    + 0.187 * hit
                    + 0.057 * kneel,
                    -0.094 * step * cos(p)
                    - 0.116 * brace
                    - 0.079 * lift
                    + 0.151 * show
                    - 0.211 * settle
                    - 0.093 * search
                    - 0.236 * bow,
                    0.054 * step
                    + 0.117 * brace
                    + 0.171 * lift
                    - 0.073 * show
                    + 0.092 * settle
                    + 0.226 * search
                    + 0.196 * hit
                    - 0.087 * kneel,
                )
            )
            rotation = Q(
                Y, -0.044 * breath + 0.131 * brace - 0.091 * salute + 0.207 * hit
            ) @ Q(
                X, -0.051 - 0.079 * brace + 0.178 * show - 0.11 * salute + 0.101 * bow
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
            origin = target + offset + rotation @ (bowl + 0.052 * Z - h)
    key("Assay")
    key("Cellar")
    key(
        "Token",
        Q(X, 0.038 * sin(p) + 0.186 * step * cos(p) - 0.218 * show + 0.096 * bow)
        @ Q(Y, 0.069 * breath + 0.281 * brace - 0.221 * show),
    )
    for j in range(5):
        start = 35 + j
        travel = cue(start, 53 + j, 72 + j, 91 + j)
        spark = cue(start, 48 + j, 58 + j, 71 + j)
        goal = V(
            (0.124 * (j - 2), -2.345 + 0.045 * abs(j - 2), 1.164 + 0.176 * sin(j * 2.1))
        )
        q = origin.lerp(goal, travel) + Z * 0.492 * sin(travel * pi)
        key(
            f"Salt.{j}",
            Q(Y, p * (j + 2)) @ Q(X, 0.247 * sin(p + 2 * j)),
            q - box - offset,
        )
        b = rig.pose.bones[f"Salt.{j}"]
        b.scale = (0.0001 + spark,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
