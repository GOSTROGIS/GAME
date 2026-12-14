"""Vekh Tallowmouth • Appetite Assessor. Blender 4.3 -- model.glb."""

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
    "Vekh Tallowmouth", bpy.data.armatures.new("Graven March")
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
rng = random.Random(8521)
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
    shoulder = V((s * 0.242, 0, 1.656))
    elbow = V((s * 0.353, -0.038, 1.343))
    wrist = V((-0.519, -0.123, 1.122)) if s < 0 else V((0.529, -0.135, 1.134))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

seal = head + 0.131 * F - 0.084 * Z
joint("Mouth", seal, seal + 0.051 * F, "Head")
for s in sides:
    joint(
        f"Fingers.{s}",
        arms[s][2] + 0.063 * s * X - 0.092 * Z,
        arms[s][2] + 0.114 * s * X - 0.161 * Z,
        f"Hand.{s}",
    )
    pivot = V((s * 0.112, -0.195, 1.622))
    joint(f"Jaws.{s}", pivot, pivot - 0.124 * Z, "Chest")
    joint(f"Beads.{s}", pivot - 0.171 * Z, pivot - 0.267 * Z, "Chest")
    pivot = V((s * 0.207, -0.171, 1.231))
    joint(f"Seal.{s}", pivot, pivot - 0.498 * Z, "Root")
joint("Ledger", V((0.179, -0.233, 1.18)), V((0.182, -0.264, 0.991)), "Root")
joint("Bell", V((-0.079, -0.235, 1.168)), V((-0.089, -0.264, 1.017)), "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Wet nacre",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-vekh_tallowmouth_appetite_assessor.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.49
shader.inputs["Specular IOR Level"].default_value = 0.352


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
    return (x / 666, 1 - y / 1000)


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


skin = finish("Hands", (0.198, 0.146, 0.131))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.061, 0.053, 0.047))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000461


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 47, -132, 74),
    (-242, 86, -86, 112),
    (-207, 128, -57, 149),
    (-173, 139, -39, 175),
    (-121, 148, -16, 195),
    (-79, 180, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the clerk’s hollow cheeks, rectangular jaw and broken nose.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 31 * g(x - 132, z + 129, 39, 46)
    f += 37 * g(x - 86, z - 3, 51, 31) - 32 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 36 * g(x, z + 38, 27, 52)
        + 31 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 4 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 2.724 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 2.39 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.83 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    f -= 5 * g(x + 9, z + 89, 23, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Vekh. Fine pores and liver spots wrap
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
    - 0.424 * dapple(80, 2, 61, 39)
)
tone -= 0.221 * dapple(86, 0, 63, 37) + 0.143 * dapple(122, -148, 31, 58)
for i in range(4):
    tone -= 0.126 * dapple(21, 77 + i * 22 + 0.0015 * x * x, 91, 3.71)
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
pix[:, :, :3] = tone[:, :, None] * [0.558, 0.458, 0.409]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 347 + 0.192 * x + 0.018 * z
py = 49 - 0.179 * z + 0.012 * x
samp = plate[
    np.clip(sh - 1 - py.astype(int), 0, sh - 1), np.clip(px.astype(int), 0, sw - 1)
]
gate = (
    np.clip((np.cos(a) - 0.33) / 0.38, 0, 1)
    * np.clip((z + 270) / 58, 0, 1)
    * np.clip((177 - z) / 52, 0, 1)
)
gate *= np.clip(
    1
    - 1.52 * dapple(85, 18, 76, 48)
    - 1.62 * dapple(0, -169, 96, 21)
    - 1.55 * dapple(17, -97, 47, 15),
    0,
    1,
)
gate *= np.clip((samp[:, :, 0] - 0.038) * 14, 0, 1)
albedo = np.clip(1.055 * samp ** (1 / 2.2) - 0.055, 0.02, 0.97)
pix[:, :, :3] += gate[:, :, None] * 0.676 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.18
tree = complexion.node_tree
im = bpy.data.images.new("Vekh • weathered cheeks", width=W, height=D)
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


grid(126, 141, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.174 * Z, 0.058 * X, 0.061 * Y, 0.163 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-10 + 20 * v + 4 * v * (1 - u)),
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
                        (0.227 + tint, 0.087 + tint, 0.048 + tint)
                        if r <= 16
                        else (0.646, 0.532, 0.397)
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
    bead(aperture(0.483 - 0.047 * s, 0.731) + F * 0.00047, 0.00128, H, pearl)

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
        z = 27 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00115 * (1.1 - t),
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
    oval(facepos(s * 27, -99, 2), 0.0042 * X, 0.0014 * F, 0.0019 * Z, fold, H)


def mouth(u, v, k):
    x = 165 * (u - 0.5)
    z = (
        -160
        - 1.7 * abs(2 * u - 1) ** 2
        + 10 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((5 if k else -5) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((15 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.366, 0.198, 0.169]) + grad * np.array(
    [-0.044, -0.071, -0.054]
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
ash = finish("Smoked wool", (0.058, 0.049, 0.047))
hemp = finish("Waxed cotton", (0.072, 0.05, 0.034))
cloud = finish("Silver wave", (0.177, 0.145, 0.113))
shadow = finish("Natural umber", (0.043, 0.037, 0.035))
sleet = finish("Silvered roots", (0.126, 0.111, 0.093))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (0.532 + 2.142 * ease((1.08 - cos(a)) / 1.317))
    return head + V(
        (
            0.103 * sin(a) * sin(u),
            0.019 - 0.124 * cos(a) * sin(u),
            0.139 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(289 + 7 * sin(tau * v), 48 + 12 * t)),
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
        25,
        6,
    )
    for k in range(3):
        ang = tau * k / 3
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            19,
            3,
        )


# Receding silver temples, loose strands behind each of the ears.
for s in sides:
    q = head + V((s * 0.091, -0.014, -0.024))
    oval(q, 0.022 * X, 0.024 * Y, 0.038 * Z, skin, H, 15, 10)
    oval(q + 0.014 * s * X, 0.012 * X, 0.017 * Y, 0.027 * Z, blush, H, 13, 8)
    arc(
        [
            q - 0.027 * Z,
            q + 0.019 * s * X + 0.017 * Y + 0.023 * Z,
            q + 0.016 * s * X + 0.036 * Z,
            q + 0.021 * s * X - 0.021 * Y + 0.014 * Z,
            q + 0.016 * s * X - 0.017 * Y - 0.01 * Z,
        ],
        0.004,
        H,
        skin,
        19,
        6,
    )
    for i in range(20):
        f = i / 19
        pts = []
        for j in range(16):
            t = j / 15
            a = 0.893 + 2.013 * f + 0.748 * t + 0.116 * sin(16 * t + i)
            b = 0.593 - 0.411 * f + 2.159 * t
            pts.append(
                head
                + V(
                    (
                        s * (0.119 + 0.011 * sin(23 * t + i)) * sin(a) * sin(b)
                        - 0.011 * (1 - t)
                        + 0.009 * sin(13 * t + i),
                        0.018
                        - (0.131 + 0.009 * sin(i * 6)) * cos(a) * sin(b)
                        + 0.066 * t,
                        0.139 * cos(b) - 0.029 * t + 0.007 * sin(i * 3 + 6 * t),
                    )
                )
            )
        lock(
            pts,
            0.0066,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.603) * 2.517)),
            i % 4 == 2,
            14.21,
        )
    for i in range(9):
        pts = [
            head
            + V(
                (s * x + 0.0036 * sin(i * 0.94), y + 0.0031 * i, z + 0.004 * cos(i + j))
            )
            for j, (x, y, z) in enumerate(
                [
                    (0.029, -0.041, 0.117),
                    (0.062, -0.061, 0.099),
                    (0.091, -0.063, 0.061),
                    (0.102, -0.051, 0.019),
                    (0.107, -0.027, 0.003),
                    (0.112, 0.012, -0.012),
                    (0.108, 0.033, -0.036),
                ]
            )
        ]
        lock(pts, 0.0021, H, i % 2 == 0, 11.3)
    arc(
        [facepos(s * 139, -0.0, 1), facepos(s * 124, -31, 2), facepos(s * 119, -47, 1)],
        0.0016,
        H,
        blush,
        8,
        4,
    )
    for i in range(8):
        x = rand(66, 141)
        z = rand(-79, 42)
        bead(facepos(s * x, z, 0.6), 0.00079, H, fold)
wax = finish("Congealed gold", (0.637, 0.383, 0.101), 0.514, 0.264)
blood = finish("Coagulum", (0.188, 0.021, 0.009), 0.113, 0.336)
# Wax pressed into a toothless mouth. The pointed star sits clear
# of the irregular seal, which has a hanging edge and two ties.
w = group("Mouth")
p = seal
oval(p + 0.016 * Y, 0.059 * X, 0.022 * Y, 0.043 * Z, wax, w, 26, 14)
ring(p, 0.051 * X, 0.037 * Z, 0.004, w, brass, 23, 6)
ring(p + 0.007 * F, 0.024 * X, 0.024 * Z, 0.0026, w, copper, 19, 5)
for i in range(7):
    a = tau * i / 7
    b = a + 3 * tau / 7
    arc(
        [p + 0.009 * F + 0.023 * (X * cos(u) + Z * sin(u)) for u in (a, b)],
        0.0013,
        w,
        wood,
        3,
        4,
    )
    q = p + 0.014 * Y + X * (i - 3) * 0.015 - 0.021 * Z
    end = q - (0.021 + 0.049 * sin(13 * i) ** 2) * Z
    arc([q, q + 0.005 * F - 0.011 * Z, end], lambda t: 0.009 - 0.0073 * t, w, wax, 9, 6)
    bead(end, 0.0031, w, wax)
for s in sides:
    for j in [-1, 1]:
        arc(
            [
                p + s * 0.043 * X + 0.013 * j * Z,
                head + V((0.072 * s, -0.074, -0.069 + 0.021 * j)),
                head + V((0.089 * s, -0.028, -0.04 + 0.012 * j)),
            ],
            0.0029,
            H,
            wood,
            11,
            5,
        )
for s in sides:
    for i in range(5):
        pts = [
            facepos(s * (56 + 11 * i + 3 * j), -22 - 2 * i - 6 * j, 0.91)
            for j in range(7)
        ]
        arc(pts, 0.00031, H, fold, 8, 4)
    for i in range(6):
        x = 104 + 6 * i
        arc(
            [facepos(s * (x + j * 2), 88 + 11 * j + 2 * i, 1) for j in range(5)],
            0.00039,
            H,
            blush,
            5,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.226, 0.17, 0.904),
            (0.208, 0.157, 1.087),
            (0.158, 0.128, 1.279),
            (0.179, 0.144, 1.411),
            (0.211, 0.137, 1.519),
            (0.237, 0.128, 1.608),
            (0.172, 0.101, 1.683),
            (0.071, 0.068, 1.726),
        ],
        u,
    )
    fold = 0.004 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(256 + 8 * sin(tau * v), 377 - 124 * u),
    ),
    panel,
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
            + 0.003 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


hide = finish("Waxed leather", (0.053, 0.029, 0.018), 0.124, 0.632)
boot = finish("Curled calfskin", (0.039, 0.028, 0.022), 0.147, 0.614)
steel = finish("Worn pewter", (0.194, 0.166, 0.133), 0.762, 0.346)
blue = finish("Loam", (0.027, 0.036, 0.057), 0.661, 0.291)


def post(a, b, r, w, m, k=13, end=None):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def at(t, v):
        u, p = profile(
            [(0, 0.001), (0, 0.934), (0.052, 1), (0.94, 1), (1, 0.94), (1, 0.001)], t
        )
        return (
            a.lerp(b, u)
            + p
            * (r if end is None else r + (end - r) * u)
            * (x * cos(v * tau) + y * sin(v * tau)),
            w,
            (t, v),
        )

    grid(5, k, at, m)


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.103, 0.121, 0.101, 0.091, 0.073, 0.082, 0.078, 0.067, 0.059],
        lambda u, v: uv(416 + 14 * sin(v * tau), 744 + 184 * u),
    )
    oval(h - 0.066 * Y - 0.046 * Z, 0.078 * X, 0.159 * Y, 0.063 * Z, boot, shoe, 22, 13)
    oval(h - 0.072 * Y - 0.097 * Z, 0.082 * X, 0.151 * Y, 0.014 * Z, hide, shoe, 28, 14)
    oval(h - 0.151 * Y - 0.053 * Z, 0.078 * X, 0.063 * Y, 0.046 * Z, hide, shoe, 19, 11)
    for j in range(3):
        ring(
            h - (0.038 + 0.036 * j) * Y - 0.046 * Z,
            X * 0.076,
            Z * 0.054,
            0.009,
            shoe,
            hide,
        )
    stitch(
        lambda t: h
        - 0.154 * Y
        + 0.073 * X * cos(pi * t)
        - 0.086 * Y * sin(pi * t)
        - 0.043 * Z,
        shoe,
        linen,
        13,
        0.0015,
    )
    for j in range(4):
        p = h.lerp(k, 0.067 + j * 0.117)
        ring(
            p,
            X * (0.069 + j * 0.006),
            Y * (0.071 + j * 0.006),
            0.012,
            shin,
            hide,
            21,
            6,
        )
        ring(p + 0.077 * s * X, 0.019 * Y, 0.016 * Z, 0.004, shin, brass, 12, 5)
        bead(p + 0.083 * s * X, 0.005, shin, steel)
    # Soot-stained undershirt, ridged elbow and narrow wrist.
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.071, 0.084, 0.124, 0.137, 0.091, 0.072, 0.051, 0.042, 0.034],
        lambda u, v: uv(224 - 87 * u + 12 * sin(v * tau), 218 + 238 * u),
    )
    textile(a, 0.098 * X, 0.087 * Y, 0.083 * Z, group(upper), (227, 207))
    for i in range(3):
        t = 0.731 + i * 0.112
        tube(
            lambda v: sleeve(t + 0.016 * sin(v * tau * 3), v), 0.012, sw(t), hide, 20, 6
        )
        bead(sleeve(t, 0.44), 0.007, sw(t), brass)
    # Layered oil-slick mantle with ragged, separately shaded seams.
    for j in range(3):

        def mantle(t, v):
            a = s * (0.299 + 2.857 * v)
            r = (
                0.121
                + t * (0.331 - j * 0.066)
                + 0.021 * sin(a * 17 + 3 * t)
                + 0.011 * cos(31 * a - 6 * t)
            )
            w = mix("Chest", upper, (0.946 - 0.196 * j) * ease(t) * sin(a) ** 4)
            p = V(
                (
                    r * sin(a),
                    -0.011 - (0.147 + 0.156 * t - 0.029 * j * t) * cos(a),
                    1.799
                    - (0.536 - 0.191 * j) * t
                    + 0.054 * sin(a * 7) * t**4
                    + 0.017 * sin(a * 21) * t**7
                    + 0.021 * j * t,
                )
            )
            return p, w, uv(258 - 63 * t + 18 * sin(5 * v), 187 + 84 * t + 14 * v)

        grid(18, 46, mantle, panel, s > 0)
        tube(lambda t: mantle(1, t)[0], 0.005, lambda t: mantle(1, t)[1], ash, 41, 5)
    for j in range(2):

        def tail(t, v):
            a = s * (
                (0.246 if j == 1 else 0.097) + v * (pi - (0.245 if j == 1 else 0.096))
            )
            r = (
                0.257
                + (0.161 + 0.047 * j) * t
                + 0.026 * sin(15 * a + 2 * t)
                + 0.021 * sin(28 * a - 2 * t)
            )
            p = V(
                (
                    r * sin(a),
                    0.013 - r * (0.818 - 0.074 * j) * cos(a) + 0.144 * t,
                    1.273
                    - (0.951 + 0.097 * j) * t
                    + t**4
                    * (
                        0.071 * sin(a * 14)
                        + 0.041 * sin(a * 31)
                        + 0.047 * j
                        + 0.169 * sin(a) ** 2
                    ),
                )
            )
            return (
                p,
                mix("Root", f"Tail.{s}", ease(2 * t)),
                uv(168 + 21 * sin(a), 543 + 182 * t),
            )

        grid(26, 61, tail, panel, s < 0)

    def stole(t, v):
        p = V(
            (
                s * (0.226 - 0.031 * t + 0.074 * (v - 0.5) + 0.016 * sin(t * 12)),
                -0.201 - 0.103 * t - 0.014 * sin(v * 11 + 4 * t),
                1.685 - 1.119 * t + 0.07 * sin(v * 13) * t**5,
            )
        )
        return (
            p,
            mix("Chest", f"Seal.{s}", ease((t - 0.186) * 2.79)),
            uv(238 + 24 * v, 294 + 329 * t),
        )

    grid(32, 14, stole, panel)
    for t in [0.597, 0.739, 0.896]:
        p, w, u = stole(t, 0.52)
        post(p, p + 0.024 * F, 0.023, w, blood, 15)
        ring(p + 0.025 * F, 0.019 * X, 0.019 * Z, 0.002, w, copper, 14, 5)


def collar(t, v):
    a = (v - 0.5) * 5.779
    r = 0.091 + 0.101 * t + 0.016 * sin(9 * a + t)
    return (
        V((r * sin(a), -r * cos(a), 1.659 + 0.067 * t + 0.148 * t**5 * sin(a) ** 2)),
        torso,
        uv(316 + 13 * sin(a), 191 - 56 * t),
    )


grid(17, 47, collar, panel)
tube(lambda v: collar(1, v)[0], 0.006, torso, steel, 47, 5)


def tabard(t, v):
    r = 0.389 + 0.143 * t
    return (
        V(
            (
                r * (v - 0.5),
                -0.227 - 0.09 * t - 0.036 * sin(26 * v + t * 4),
                1.251
                - 0.783 * t
                - 0.102 * cos(v * 17) * t**4
                - 0.12 * t**5 * sin(v * 5) ** 2,
            )
        ),
        group("Hem"),
        uv(293 + 92 * v, 402 + 302 * t),
    )


grid(32, 49, tabard, panel)
for j in range(3):
    ring(
        root + 0.021 * F + (0.112 + 0.027 * j) * Z,
        0.238 * X,
        0.22 * Y,
        0.019,
        waist,
        hide,
        37,
        7,
    )


bone = finish("Fossil ivory", (0.49, 0.367, 0.239), 0.091, 0.392)
coin = finish("Blackened copper", (0.101, 0.067, 0.037), 0.593, 0.269)
for s in sides:
    # Thumb on the outside, long palm turned forward.
    u = 0.561 * s * X - 0.828 * Z
    v = 0.828 * s * X + 0.561 * Z
    p = arms[s][2]
    w = group(f"Hand.{s}")
    oval(p + 0.061 * u, 0.086 * u, 0.058 * v, 0.027 * F, skin, w, 21, 13)
    arc(
        [
            p + 0.027 * u + 0.03 * v,
            p + 0.059 * u + 0.06 * v + 0.016 * F,
            p + 0.062 * u + 0.092 * v + 0.014 * F,
            p + 0.091 * u + 0.114 * v + 0.026 * F,
        ],
        lambda t: 0.019 - 0.009 * t,
        w,
        skin,
        14,
    )
    for j in range(4):
        x = j - 1.5
        a = p + 0.112 * u + 0.026 * x * v
        d = (u + 0.156 * x * v) * (0.123 - 0.013 * abs(x))
        b = a + d + 0.028 * F
        arc(
            [a - 0.038 * u, a + 0.039 * u, a + 0.69 * d + 0.011 * F, b],
            lambda t: 0.014 - 0.006 * t,
            lambda t: mix(f"Hand.{s}", f"Fingers.{s}", ease(t * 3)),
            skin,
            13,
            7,
        )
        oval(b, 0.009 * v, 0.005 * Y, 0.012 * u, blush, group(f"Fingers.{s}"), 9, 5)
        arc(
            [
                p + 0.019 * u + 0.004 * x * v + 0.023 * F,
                p + 0.067 * u + 0.018 * x * v + 0.026 * F,
                a + 0.009 * F,
            ],
            0.0028,
            w,
            blush,
            9,
            4,
        )
    for i in range(3):
        arc(
            [
                p + (0.032 + 0.021 * i) * u - 0.034 * v + 0.022 * F,
                p + (0.043 + 0.021 * i) * u + 0.027 * F,
                p + (0.038 + 0.024 * i) * u + 0.026 * v + 0.023 * F,
            ],
            0.0011,
            w,
            fold,
            9,
            4,
        )
    # Twin rows of sleeping jaws above the counters.
    for i in range(2):
        p = V((s * 0.111, -0.238, 1.599 - i * 0.089))
        w = group(f"Jaws.{s}")
        points = [
            p - 0.076 * X + 0.033 * Z,
            p - 0.049 * X + 0.021 * F,
            p + 0.043 * F - 0.011 * Z,
            p + 0.049 * X + 0.021 * F,
            p + 0.075 * X + 0.033 * Z,
        ]
        arc(points, 0.011, w, bone, 17, 7)
        for j in range(9):
            q = path(points, 0.164 + 0.079 * j)
            post(q, q + (0.023 + 0.004 * cos(j)) * Z, 0.007, w, pearl, 7, 0.0047)
        for k in sides:
            bead(p + k * 0.072 * X + 0.034 * Z, 0.012, w, brass)
    for j in range(4):
        a = V((s * 0.021, -0.218, 1.454 - 0.046 * j))
        b = a + 0.18 * s * X
        post(a, b, 0.004, torso, brass, 9)
        for k in range(5):
            p = a.lerp(b, 0.151 + 0.145 * k)
            oval(
                p,
                0.013 * X,
                0.018 * Y,
                0.018 * Z,
                coin if k != j else brass,
                group(f"Beads.{s}"),
                11,
                7,
            )
for x in [-0.216, 0, 0.216]:
    p = V((x, -0.209, 1.262))
    post(p, p + 0.392 * Z, 0.017, torso, hide, 10)
    for i in range(5):
        bead(p + 0.017 * F + 0.093 * i * Z, 0.009, torso, brass)
for z in [1.254, 1.492, 1.659]:
    p = V((0, -0.209, z))
    post(p - 0.232 * X, p + 0.232 * X, 0.011, torso, hide, 11)
    post(p, p + 0.045 * F, 0.032, torso, brass, 7)
    bead(p + 0.048 * F, 0.015, torso, jet)
w = group("Ledger")
p = V((0.162, -0.291, 1.032))
for i in range(7):
    q = p + 0.008 * (i - 3) * F
    oval(q, 0.105 * X, 0.011 * Y, 0.155 * Z, linen if 0 < i < 6 else hide, w, 15, 9)
for i in [-1, 1]:
    post(
        p + 0.073 * i * X - 0.131 * Z + 0.024 * F,
        p + 0.073 * i * X + 0.131 * Z + 0.024 * F,
        0.013,
        w,
        leather,
        7,
    )
    q = p - 0.169 * Z + 0.033 * i * X
    post(q, q - 0.127 * Z, 0.021, w, linen, 11)
    ring(q - 0.064 * Z, 0.023 * X, 0.023 * Y, 0.005, w, hide, 11, 5)
ring(p, 0.104 * X, 0.056 * Y, 0.013, w, leather)
ring(p + 0.066 * F, 0.016 * X, 0.023 * Z, 0.005, w, brass, 11, 5)
w = group("Bell")
p = V((-0.079, -0.264, 1.149))
ring(p, 0.037 * X, 0.043 * Z, 0.006, w, brass, 19)
post(p - 0.043 * Z, p - 0.154 * Z, 0.024, w, brass, 19, 0.053)
ring(p - 0.154 * Z, 0.052 * X, 0.052 * Y, 0.006, w, copper, 18)
bead(p - 0.16 * Z, 0.015, w, steel)
mesh.finish("Vekh Tallowmouth • Appetite Assessor")


counts = dict(Idle=113, Move=42, Attack=96, Hit=27, Victory=139, Yield=93)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    brace = cue(0, 14, 19, 37)
    lift = cue(13, 34, 37, 53)
    show = cue(37, 54, 55, 81)
    settle = cue(57, 71, 79, 94)
    hit = beat("Hit", 0, 0.228, 0.287, 0.782)
    back = beat("Hit", 0.253, 0.591, 0.621, 0.978)
    salute = beat("Victory", 0.035, 0.339, 0.572, 0.924)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.038 * lift
            - 0.052 * show
            - 0.083 * hit,
            -0.012 * breath
            + 0.053 * brace
            - 0.294 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.129 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.201 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.296)))
    turn = Q(
        Z,
        0.119 * breath
        + 0.182 * step * sin(p)
        - 0.113 * lift
        + 0.091 * show
        + 0.251 * settle
        - 0.392 * hit
        - 0.291 * salute,
    ) @ Q(
        X,
        0.043 * breath
        + 0.118 * step
        + 0.164 * brace
        - 0.186 * lift
        + 0.341 * show
        - 0.253 * hit
        + 0.106 * back
        + 0.441 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.137
            - 0.143 * breath
            - 0.43 * brace
            + 0.118 * lift
            - 0.317 * show
            + 0.498 * search
            - 0.397 * salute
            + 0.487 * hit,
        )
        @ Q(
            X,
            -0.157
            + 0.057 * sin(2 * p)
            + 0.317 * brace
            - 0.186 * lift
            - 0.252 * show
            - 0.195 * hit
            + 0.164 * back
            - 0.287 * salute
            + 0.417 * bow,
        ),
    )
    key(
        "Mouth",
        Q(
            X,
            0.026 * breath
            + 0.138 * brace
            + 0.074 * step
            - 0.229 * show
            - 0.237 * hit
            + 0.161 * salute,
        ),
    )
    key(
        "Bell",
        Q(
            Y,
            0.193 * sin(3 * p)
            + 0.311 * step * cos(p)
            - 0.328 * lift
            + 0.641 * show
            - 0.391 * hit
            + 0.314 * salute,
        ),
    )
    key(
        "Ledger",
        Q(
            X,
            0.021 * breath
            - 0.16 * step
            + 0.088 * lift
            - 0.213 * show
            + 0.121 * hit
            - 0.123 * kneel,
        )
        @ Q(Y, 0.114 * breath + 0.264 * hit - 0.291 * show),
    )
    for s, (a, k, h) in arms.items():
        tally = cue(6 + 4 * s, 23 + 4 * s, 37 + 4 * s, 62 + 4 * s)
        key(
            f"Jaws.{s}",
            Q(
                X,
                0.049 * sin(2 * p + s)
                + 0.24 * tally
                + 0.21 * hit
                - 0.027 * step
                + 0.114 * salute,
            ),
        )
        key(
            f"Beads.{s}",
            Q(),
            s * X * (0.009 * sin(p) + 0.021 * tally - 0.011 * show + 0.013 * salute),
        )
        key(
            f"Seal.{s}",
            Q(
                Y,
                -s
                * (
                    0.023
                    + 0.034 * sin(p + s)
                    + 0.067 * step
                    + 0.169 * show
                    + 0.117 * kneel
                    + 0.063 * hit
                ),
            )
            @ Q(X, -0.017 * cos(p + s) - 0.114 * step - 0.161 * show - 0.087 * kneel),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.051
                    + 0.036 * sin(p + s)
                    + 0.071 * step
                    + 0.142 * show
                    + 0.093 * kneel
                    + 0.032 * hit
                ),
            )
            @ Q(X, 0.027 * cos(p + s) + 0.124 * step + 0.116 * show + 0.141 * kneel),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.121 * sin(2 * p + s) - 0.138 * hit + 0.27 * show + 0.117 * step)
            @ Q(Y, 0.118 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        # Price the debt with one raised hand at a time, then clap
        # both backward palms shut on the same beat.
        move = V(
            (
                s
                * (
                    0.019 * breath
                    - 0.359 * brace
                    + 0.242 * lift
                    - 0.401 * show
                    - 0.067 * settle
                    + 0.141 * hit
                    + 0.197 * salute
                    - 0.197 * bow
                ),
                0.192 * s * step * cos(p)
                - 0.031 * breath
                - 0.644 * show
                - 0.103 * lift
                - 0.334 * brace
                + 0.141 * hit
                - 0.172 * salute,
                0.031 * sin(2 * p + s)
                + 0.031 * step
                + (0.341 + 0.136 * s) * brace
                + 0.637 * lift
                + 0.312 * show
                + 0.213 * settle
                + (0.636 + 0.096 * s) * salute
                - 0.121 * bow
                + 0.221 * hit,
            )
        )
        rot = Q(
            X,
            -0.057 * breath
            - 1.221 * brace
            - 1.456 * show
            - 0.427 * settle
            + 0.181 * hit
            - 1.073 * salute,
        ) @ Q(
            Y,
            s
            * (
                0.067 * breath
                + 0.643 * brace
                - 0.861 * lift
                + 1.21 * show
                - 0.788 * salute
            ),
        )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.704 * X + 0.169 * Y - 0.396 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - h)
        key(
            f"Fingers.{s}",
            Q(
                X,
                -0.063 * breath
                - 0.041 * step
                - 0.532 * brace
                + 0.193 * lift
                - 0.551 * show
                - 0.211 * hit
                - 0.327 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
