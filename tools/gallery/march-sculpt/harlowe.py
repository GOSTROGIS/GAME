"""Harlowe Nitt • Keeper of the South Wick. Blender 4.3 -- model.glb."""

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
    "Harlowe Nitt", bpy.data.armatures.new("The Rime Lanterns")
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
rng = random.Random(11382)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.079, 1.857))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Skirt", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.145, 0, 1.05))
    knee = V((s * 0.203, -0.047, 0.578))
    ankle = V((s * 0.22, 0.014 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.284, 0, 1.592))
    elbow = V((-0.532, -0.219, 1.752)) if s < 0 else V((0.438, -0.057, 1.253))
    wrist = V((-0.264, -0.353, 1.957)) if s < 0 else V((0.474, -0.271, 1.013))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")
handle = arms[1][2] + 0.061 * F - 0.091 * Z
wick = handle - 0.447 * Z
flask = V((-0.207, -0.293, 1.256))
jaw = head + V((0, -0.151, -0.132))
joint("Lantern", handle, handle - 0.248 * Z, "Hand.1")
joint("Wick", wick, wick + 0.091 * Z, "Lantern")
joint("Flask", flask, flask - 0.212 * Z, "Root")
joint("Beard", jaw, jaw - 0.107 * Z, "Head")
joint("Cord", flask + 0.061 * X, flask + 0.061 * X - 0.21 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "South Wick • storm watch",
    Path(__file__).resolve().parents[3] / "site/factions/rime_watch/harlowe_nitt.png",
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
eye = finish("Malt", (0.067, 0.117, 0.119), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 640, 1 - y / 960)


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


skin = finish("Sunburnt knuckles", (0.284, 0.129, 0.075))
blush = finish("Warm ochre", (0.181, 0.063, 0.034))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.149, 0.113, 0.089))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Split willow", (0.212, 0.092, 0.031))
sclera = finish("Ivory", (0.165, 0.103, 0.066))
dark = finish("Sealskin", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000681


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 61, -132, 74),
    (-242, 132, -98, 112),
    (-207, 157, -67, 149),
    (-173, 165, -39, 175),
    (-121, 174, -18, 195),
    (-79, 184, -3, 213),
    (-41, 192, 4, 218),
    (0, 185, 11, 219),
    (59, 185, 14, 224),
    (114, 185, 19, 221),
    (176, 171, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to a broad chin and aged cheeks.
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
    left = x < 0
    x = abs(x)
    f = -22 * g(x - 113, z + 62, 56, 42) + 17 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 32 * g(x - 72, z - 45, 67, 27)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 46 * g(x, z + 38, 29, 54)
        + 51 * g(x, z + 87, 41, 33)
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
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a heavy jaw and nasolabial crease.
    f += 5.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 11 * g(x - 114, z + 167, 42, 42) + 14 * g(x, z + 101, 26, 28)
    # The left cheek is leaner than the right and creased by the wind.
    f += (13 if left else 6) * g(x - 127, z + 102, 38, 44) - 10 * g(
        x - 136, z + 184, 35, 42
    )
    f -= 5.5 * g(x - 26, z + 97, 31, 14)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


frost = finish("Frozen spray", (0.64, 0.709, 0.758), 0.06, 0.4)
salt = finish("Salt-white", (0.54, 0.486, 0.381))
storm = finish("Winter blue", (0.024, 0.026, 0.034))
ice = finish("Blue ice", (0.134, 0.289, 0.462), 0.37, 0.295, 0.21)
flare = finish("Blubber flame", (0.982, 0.322, 0.041), 0.02, 0.44, 1.34)
green = finish("Moss wool", (0.046, 0.078, 0.024))
fleece = finish("Blue-black seal", (0.039, 0.043, 0.061), rough=0.89)
mist = finish("Silver guard hair", (0.156, 0.153, 0.168), rough=0.82)
sleet = finish("Smoke grey", (0.075, 0.079, 0.099), rough=0.89)
knuckles = finish("Salt-scoured knuckles", (0.232, 0.084, 0.058), rough=0.82)

# Fit a separate complexion atlas to Harlowe. Fine pores and liver spots wrap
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


tone = np.random.default_rng(5847).normal(0.87, 0.065, (D, W))
tone += (
    0.22 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.22 * dapple(82, 2, 57, 36)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.083
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(520):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.514, 0.325, 0.247]
pix[:, :, 0] += 0.069 * dapple(90, -54, 77, 60) + 0.081 * dapple(0, -91, 37, 39)
complexion = finish("Frostburn", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Harlowe • weathered cheeks", width=W, height=D)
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
oval(head - 0.143 * Z, 0.099 * X, 0.099 * Y, 0.134 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (36 + 91 * u),
            -8 + 4 * u + sin(pi * u) * (-8 + 18 * v),
            1.6 + 5 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.49 + s * 0.025, 0.42)
    for r, d, m in [(0.0078, 0.0022, eye), (0.0052, 0.0034, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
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
    for i in range(37):
        x = 16 + i * 3.22
        z = 22 + 18 * sin(i * pi / 36) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 13 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0032 * (1.1 - t),
            H,
            rng.choice([hair, whisker, salt, mist]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (37 + 92 * t), -2 + 19 * sin(pi * t), 1.6),
        lambda t: 0.0012 * sin(pi * t),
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
    oval(facepos(s * 28, -104, 1), 0.006 * X, 0.002 * F, 0.0026 * Z, fold, H)
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)


def mouth(u, v, k):
    x = 163 * (u - 0.5)
    z = (
        -169
        - 8 * abs(2 * u - 1) ** 2
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (4.5 + 4.2 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.446, 0.298, 0.221]) + grad * np.array(
    [-0.042, -0.107, -0.073]
)
gradient.pixels.foreach_set(rgba.ravel())
gradient.pack()
liptex.image = gradient
t.links.new(liptex.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
for k in [0, 1]:
    grid(42, 12, lambda u, v: (mouth(u, v, k), H, (u, v)), lip)
tube(lambda u: mouth(u, 0, 0) + F * 0.00052, 0.00126, H, fold, 34)
# Heavy frozen lashes and a divided copper beard. The moustache lies on
# the upper lip, leaving the pinched corners of the mouth under tension.
for s in sides:
    for j in range(19):
        t = 0.1 + 0.85 * j / 18
        p = aperture(t, 1)
        arc(
            [p, p + 0.004 * F, p + 0.007 * F + 0.002 * s * X + Z * rand(0.002, 0.007)],
            lambda t: 0.00091 * (1.05 - t),
            H,
            salt,
            4,
            3,
        )
    for j in range(86):
        x = rand(4, 67)
        z = rand(-145, -124) - 0.18 * x
        p = facepos(s * x, z, 2)
        q = facepos(s * (x + 26), z - 17, 9)
        end = facepos(s * (x + rand(24, 46)), z - 33 - 0.56 * x, 7)
        r = rand(0.0012, 0.0047)
        arc(
            [p, q, end + 0.005 * F],
            lambda t: r * (1.03 - t**2),
            H,
            rng.choice([leather, wood, hair, hair, whisker]),
            8,
            4,
        )
    for j in range(245):
        x = rand(3, 164)
        z = rand(-232, -196) + 0.0064 * x * x
        p = facepos(s * x, z, 1)
        end = jaw + V(
            (
                s * (x * 0.00059 + rand(-0.007, 0.012)),
                0.0000023 * x * x - 0.01,
                -0.114 + rand(-0.019, 0.031) + 0.000004 * x * x,
            )
        )
        q = p.lerp(end, 0.53) + F * 0.017 + X * s * 0.008
        r = rand(0.0013, 0.0044)
        w = group("Beard")

        def lock(t):
            return (
                path([p, q, end], t)
                + 0.0028 * X * sin(17 * t + j)
                + 0.0018 * F * sin(14 * t + j)
                + 0.0019 * Z * sin(t * 22)
            )

        tube(
            lock,
            lambda t: r * (1.035 - t * t),
            w,
            rng.choice([wood, wood, wood, hair, leather, whisker]),
            10,
            4,
        )
        if j % 5 == 0:
            tube(
                lambda u: lock(0.7 + 0.3 * u) + 0.003 * F,
                lambda u: 0.0018 * (1.06 - u),
                w,
                frost,
                4,
                3,
            )
            if j % 15 == 0:
                bead(lock(0.834) + F * 0.004, 0.0027, w, salt)


# A deep hood lined with ash fur. Ring geometry runs from the nape
# to the opening on the brow, with a triangular extension at the chin.
def hood(t, a):
    r = sin(t * pi * 0.64) ** 0.61
    d = -0.253 + 0.408 * t + 0.016 * cos(a * 3) * t * t
    return head + V(
        (
            (0.212 + 0.041 * sin(3 * a) * sin(t * pi) + 0.04 * t * (1 - cos(a)))
            * sin(a)
            * r,
            -d,
            0.253 * cos(a) * r
            - 0.007
            - 0.054 * (1 - cos(a)) * 0.5 * r
            - 0.062 * cos(a) * t**6,
        )
    )


grid(
    29,
    69,
    lambda t, v: (hood(t, tau * v), H, uv(218 + 29 * cos(2 * tau * v), 582 - 92 * t)),
    panel,
    True,
)


def furtrim(fn, w, n, r):
    # A directional mass of seal fur, matted into locks by freezing spray.
    tube(fn, r * 0.913, w, fleece, n, 12)
    for i in range(n * 3):
        t = i / (3 * n)
        p = fn(t)
        tangent = (fn(t + 0.001) - fn(t - 0.001)).normalized()
        a = rand(0, tau)
        out = (
            cos(a) * X
            + sin(a) * Z
            + F * rand(0.1, 1.31) * (1 if w == H else cos(t * tau))
        ).normalized()
        q = out * r
        flow = (tangent * 0.71 - 0.55 * Z + out * 0.22).normalized()
        end = p + q * 1.05 + flow * rand(0.029, 0.061)
        mid = p + q * 1.41 + flow * 0.017
        thick = rand(0.005, 0.013)
        arc(
            [p + q * 0.47, mid, end],
            lambda u: thick * (1.024 - u**1.65),
            w,
            rng.choice([hair, fleece, mist, sleet, fleece, sleet]),
            6,
            5,
        )
        arc(
            [p + q, mid + 0.008 * out, end + flow * 0.011],
            lambda u: 0.0024 * (1.13 - u),
            w,
            rng.choice([whisker, hair, mist, salt]),
            6,
            3,
        )
        if i % 8 == 0:
            bead(mid + 0.009 * out, 0.0036, w, salt)


furtrim(lambda t: hood(1, t * tau), H, 117, 0.037)
for i in range(2):
    tube(lambda t: hood(0.58 + 0.027 * i, t * tau), 0.004, H, storm, 68)

hemp = finish("Braided tar", (0.211, 0.136, 0.074))


def square(q):
    return (1 if q >= 0 else -1) * abs(q) ** 0.267


# The split watch coat hangs below a quilted leather cuirass. Herringbone
# edging follows the actual folds of the hem, even where it splits in front.
def coat(t, a):
    rx, d, z = profile(
        [
            (0.453, 0.359, 0.37),
            (0.435, 0.323, 0.645),
            (0.387, 0.286, 0.89),
            (0.328, 0.24, 1.145),
            (0.313, 0.229, 1.301),
            (0.357, 0.272, 1.464),
            (0.339, 0.238, 1.591),
            (0.193, 0.16, 1.673),
            (0.136, 0.146, 1.702),
        ],
        t,
    )
    q = (0.009 + 0.011 * (1 - t)) * (sin(14 * a + 2 * t) + 0.47 * sin(27 * a + 4 * t))
    return V(
        (
            (rx + q) * sin(a) - 0.149 * (1 - t) ** 4,
            -(d + q) * cos(a) + 0.042 * (1 - t) - 0.038 * t,
            z
            + (0.035 * sin(6 * a) + 0.012 * sin(13 * a) + 0.053 * sin(a))
            * (1 - t) ** 5,
        )
    )


def cw(t, a=0):
    if t < 0.39:
        return mix("Root", "Skirt", ease(cos(a) * 1.8) * ease(1 - t * 2.59))
    return mix("Root", "Chest", ease((t - 0.392) / 0.224))


def gap(t):
    return 0.012 + 0.169 * (1 - ease(t / 0.413))


def outer(t, a):
    return coat(t, a) + 0.005 * (F * cos(a) + X * sin(a))


def wrap(t, v):
    a = gap(t) + (tau - 2 * gap(t)) * v
    return coat(t, a), cw(t, a), uv(251 + 42 * sin(a * 3 + 0.7 * t), 659 - t * 141)


grid(56, 128, wrap, panel)
grid(
    25,
    54,
    lambda t, v: (
        coat(t * 0.53, (v - 0.5) * 1.51) - 0.049 * F,
        cw(t * 0.53),
        uv(311 + 14 * v, 658 - 113 * t),
    ),
    panel,
)
for s in sides:

    def bound(t, v):
        a = s * (gap(t) + v * 0.175 + 0.022)
        return outer(t, a)

    grid(
        68,
        9,
        lambda t, v: (
            bound(t * 0.81, v),
            cw(t * 0.81),
            uv(349 + 13 * v, 677 - 119 * t),
        ),
        panel,
        s < 0,
    )
    for j in [0, 1]:
        tube(
            lambda t: bound(t * 0.812, j),
            0.004,
            lambda t: cw(t * 0.812),
            hemp if j else wood,
            62,
        )
    for i in range(27):
        t = 0.006 + 0.0291 * i
        tube(
            lambda u: bound(t + 0.018 * (1 - abs(u * 2 - 1)), u) + F * 0.003,
            0.0036,
            cw(t),
            linen,
            10,
            4,
        )
for i in [0, 0.011, 0.052]:
    tube(
        lambda v: outer(i, gap(i) + (tau - 2 * gap(i)) * v),
        0.006,
        lambda v: cw(i, v * tau),
        linen if i else dark,
        148,
    )
for i in range(83):
    a = gap(0) + i * (tau - 2 * gap(0)) / 83
    tube(
        lambda u: outer(0.012 + 0.034 * u, a + 0.036 * (1 - abs(2 * u - 1))),
        0.0036,
        cw(0.01, a),
        linen,
        8,
        4,
    )
# Storm flaps and paired scrimshaw fasteners. Bone toggles alternate
# with knotted dark leather loops, each with its own inlaid chevrons.
for i, t in enumerate([0.324, 0.543, 0.635, 0.727]):
    p = outer(t, 0) + 0.033 * F
    w = cw(t)
    arc(
        [p - 0.071 * X, p + 0.071 * X - 0.012 * Z],
        lambda u: 0.017 + 0.006 * cos(tau * u),
        w,
        panel,
        19,
        10,
        sampled(289, 205, 27, 12),
    )
    for j in range(4):
        arc(
            [
                p
                + X * (0.024 * j - 0.061)
                + 0.012 * k * Z
                + 0.021 * F
                + X * 0.009 * abs(k)
                for k in [-1, 0, 1]
            ],
            0.0017,
            w,
            wood,
            4,
            4,
        )
    for j in [-1, 1]:
        ring(p + (0.022 + j * 0.006) * X, 0.026 * F, 0.026 * Z, 0.004, w, leather)
        arc(
            [
                p + 0.029 * X + 0.02 * j * Z,
                p + 0.092 * X - 0.014 * F + 0.013 * j * Z,
                p + 0.121 * X - 0.037 * F,
            ],
            0.006,
            w,
            leather,
        )
    bead(p + 0.121 * X - 0.037 * F, 0.014, w, brass)


def belt(t, v):
    a = tau * v
    return V(
        (0.354 * sin(a), -0.268 * cos(a) - 0.018, 1.217 + 0.077 * t - 0.019 * sin(a))
    )


grid(7, 84, lambda t, v: (belt(t, v), waist, uv(274 + 67 * v, 349 - 15 * t)), panel)
for t in [0, 0.96]:
    tube(lambda v: belt(t, v), 0.004, waist, wood, 68)
    stitch(lambda v: belt(t, v) + 0.004 * F, waist, whisker, 104, 0.0013)
p = belt(0.5, 0) + F * 0.015
tube(
    lambda t: p + X * 0.063 * square(sin(t * tau)) + Z * 0.041 * square(cos(t * tau)),
    0.006,
    waist,
    brass,
    37,
)
arc([p - 0.064 * X, p + 0.026 * X + 0.006 * F], 0.005, waist, copper)
for j in range(5):
    ring(
        belt(0.5, 0.034 + 0.018 * j) + F * 0.006,
        0.006 * X,
        0.006 * Z,
        0.002,
        waist,
        brass,
        12,
        5,
    )


# Reinforced rear yoke and brass rivets, edged with seal fur.
def yoke(u, v):
    a = 1.05 + (tau - 2.1) * v
    return outer(0.515 + 0.261 * u + 0.056 * cos(a) * (1 - u), a) + 0.017 * (
        F * cos(a) + X * sin(a)
    )


grid(
    18,
    59,
    lambda u, v: (yoke(u, v), torso, uv(216 + 35 * sin(11 * v), 589 - 76 * u)),
    panel,
)
for i in [0, 1]:
    tube(lambda t: yoke(i, t), 0.007, torso, wood, 74)
for j in range(23):
    bead(yoke(0.062, j / 22), 0.0075, torso, brass)


def wrapneck(t, v):
    a = v * tau
    r = 0.175 + 0.044 * (1 - t) + 0.011 * cos(19 * t + sin(a * 5))
    return V(
        (
            r * sin(a),
            -0.061 - (r - 0.011) * cos(a),
            1.521 + 0.224 * t + 0.027 * cos(3 * a + 2 * t) - 0.062 * cos(a),
        )
    )


grid(
    25,
    68,
    lambda u, v: (wrapneck(u, v), torso, uv(302 + 21 * cos(tau * v), 171 - 16 * u)),
    panel,
)
for j in range(3):
    tube(lambda t: wrapneck(0.19 + j * 0.132, t), 0.007, torso, wood, 51)
furtrim(
    lambda t: V(
        (
            0.294 * sin(t * tau),
            -0.267 * cos(t * tau) - 0.02,
            1.649 - 0.107 * cos(t * tau) + 0.019 * sin(t * 7 * tau),
        )
    ),
    torso,
    98,
    0.049,
)
# A flask of whale oil on one hip, beside the boy's salt-stiff birth
# cord. Both knots remain visible when the coat swings sideways.
oil = group("Flask")
arc(
    [flask + 0.056 * Z, flask - 0.034 * Z, flask - 0.094 * Z + F * 0.021],
    0.013,
    oil,
    leather,
    12,
    8,
)
ring(flask - 0.076 * Z + F * 0.018, 0.029 * X, 0.034 * Z, 0.0055, oil, brass)
fc = flask - 0.213 * Z + F * 0.032


def vial(t, v):
    r, z = profile(
        [
            (0.014, -0.077),
            (0.057, -0.061),
            (0.071, -0.01),
            (0.062, 0.034),
            (0.033, 0.061),
            (0.019, 0.103),
            (0.023, 0.121),
            (0.002, 0.129),
        ],
        t,
    )
    return fc + X * r * sin(v * tau) + F * r * cos(v * tau) + Z * z


grid(
    23,
    29,
    lambda t, v: (vial(t, v), oil, uv(231 + 16 * cos(v * tau), 488 - 48 * t)),
    panel,
)
for i in [0.217, 0.584, 0.721, 0.77, 0.832]:
    tube(lambda t: vial(i, t), 0.0045, oil, brass, 25)


def twine(t):
    return (
        flask
        + X * (0.06 + 0.059 * t + 0.009 * sin(t * 13))
        + F * (0.015 + 0.044 * t)
        - Z * 0.242 * t
    )


for i in range(3):
    tube(
        lambda t: twine(t)
        + 0.005 * (X * cos(27 * t + i * tau / 3) + F * sin(27 * t + i * tau / 3)),
        0.0047,
        group("Cord"),
        linen,
        50,
    )
for i in [0.576, 0.824]:
    for j in range(3):
        ring(twine(i + 0.024 * j), X * 0.014, F * 0.014, 0.0056, group("Cord"), hemp)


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
        [0.143, 0.146, 0.131, 0.102, 0.091, 0.094, 0.082, 0.068, 0.061],
        lambda u, v: uv(192 + 13 * sin(v * tau), 776 + 108 * u),
    )
    for i in range(7):
        tube(lambda t: leg(0.693 + 0.037 * (i + t), t), 0.006, lw(0.79), leather, 26)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.46 * t * t
        return h + V(
            (
                0.088 * sin(a) * q,
                -(0.14 * q * cos(a) + 0.056 - 0.042 * t),
                -0.1106 + 0.164 * t - 0.067 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        40,
        lambda u, v: (boot(u, v), shoe, uv(179 + 20 * sin(tau * v), 927 - u * 44)),
        panel,
    )
    for i in [0.068, 0.174]:
        tube(lambda v: boot(i, v), 0.007, shoe, wood, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.089 * X, 0.141 * Y, 0.0098 * Z, dark, shoe, 26, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.069 * Z, shoe, (179, 877))
    for i in range(4):
        arc(
            [
                h
                + V(
                    (
                        0.053 * k,
                        -0.098 + 0.024 * i,
                        0.027 - 0.013 * i + 0.023 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.004,
            shoe,
            straw,
            8,
        )
    for j in range(5):
        t = 0.637 + 0.057 * j
        tube(lambda v: leg(t + 0.044 * sin(v * tau), v), 0.006, lw(t), whisker, 34)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [
            0.141,
            0.156,
            0.15,
            0.133,
            0.116,
            0.127,
            0.118,
            0.121,
            0.124,
            0.103,
            0.085,
            0.073,
        ],
        lambda u, v: uv(218 + 27 * sin(tau * v), 568 - 73 * u),
    )
    textile(a, 0.141 * X, 0.147 * F, 0.147 * Z, group(upper), (232, 549))
    for j in [0.17, 0.34, 0.57, 0.71]:
        tube(
            lambda t: sleeve(j + 0.018 * cos(t * 5 * tau), t),
            0.007,
            sw(j),
            panel,
            39,
            6,
            sampled(203, 575, 28, 19),
        )
    # Double herringbone cuffs with horn piping.
    for j in [0.723, 0.877, 0.903]:
        tube(lambda t: sleeve(j, t), 0.005, sw(j), linen, 37)
    for j in range(14):
        tube(
            lambda t: sleeve(0.73 + 0.134 * t, (j + 0.61 * (1 - abs(2 * t - 1))) / 14),
            0.005,
            sw(0.8),
            linen,
            9,
            5,
        )
    w = group(f"Hand.{s}")
    textile(h, 0.078 * X, 0.083 * Y, 0.073 * Z, group(lower), (230, 549))
    if s < 0:
        # The bare hand shields the lashes, thumb folded in on the windward side.
        palm = h + 0.069 * X + 0.012 * F + 0.018 * Z
        oval(palm, 0.087 * X, 0.069 * F, 0.035 * Z, knuckles, w, 26, 15)
        oval(h + 0.023 * X, 0.076 * X, 0.051 * F, 0.046 * Z, knuckles, w, 18, 11)
        for j in range(4):
            c = palm + 0.043 * X + 0.028 * F * (j - 1.5)
            mid = c + 0.068 * X + Z * (0.011 - 0.005 * j)
            end = (
                c
                + X * (0.122 - 0.009 * abs(1 - j) - 0.023 * (j == 3))
                + 0.009 * (j - 1.5) * F
                - Z * (0.011 + 0.008 * j)
            )
            arc(
                [c, mid, end],
                lambda u: 0.0163 - 0.004 * u + 0.0011 * cos(3 * tau * u),
                w,
                knuckles,
                17,
                9,
            )
            oval(
                c + 0.029 * X + 0.006 * Z,
                0.023 * X,
                0.015 * Y,
                0.017 * Z,
                knuckles,
                w,
                12,
                9,
            )
            oval(end, 0.013 * X, 0.012 * Y, 0.012 * Z, knuckles, w, 12, 8)
            oval(
                end + 0.008 * Z + 0.004 * X,
                0.009 * X,
                0.008 * Y,
                0.004 * Z,
                linen,
                w,
                10,
                7,
            )
            for n in range(3):
                ring(
                    mid + X * 0.006 * n - 0.002 * n * Z,
                    0.013 * Y,
                    0.013 * Z,
                    0.0007,
                    w,
                    blush,
                    12,
                    4,
                )
        arc(
            [
                palm + 0.039 * Y,
                palm + 0.073 * Y + 0.033 * X - 0.013 * Z,
                palm + 0.071 * Y + 0.093 * X - 0.031 * Z,
            ],
            lambda t: 0.026 - 0.011 * t,
            w,
            knuckles,
            12,
            9,
        )
    else:
        mitten = handle + 0.042 * Z + 0.009 * F
        textile(mitten, 0.083 * X, 0.074 * F, 0.081 * Z, w, (464, 412), 24, 17)
        for j in range(9):
            p = mitten + X * (j - 4) * 0.016
            arc(
                [
                    p + 0.008 * Z,
                    p + 0.066 * F + 0.008 * Z,
                    p + 0.051 * F - 0.052 * Z,
                    p - 0.013 * F - 0.07 * Z,
                ],
                0.012,
                w,
                panel,
                14,
                7,
                sampled(447, 399, 11, 34),
            )
        arc(
            [
                mitten - 0.062 * X + 0.021 * Z,
                mitten - 0.088 * X - 0.025 * F,
                mitten - 0.064 * X - 0.049 * F - 0.052 * Z,
                mitten - 0.021 * X - 0.038 * F - 0.068 * Z,
            ],
            lambda t: 0.028 - 0.006 * t,
            w,
            panel,
            15,
            8,
            sampled(449, 392, 14, 26),
        )
        for j in range(3):
            ring(h + Z * (0.01 * j - 0.012), 0.082 * X, 0.076 * F, 0.008, w, green)

# Ice lantern. A fixed brass bail rotates about the palm and two rings
# capture the axle of the hammered cap. The flame has its own sway.
L = group("Lantern")
for j in [-1, 1]:
    arc(
        [
            handle,
            handle + 0.089 * j * X - 0.021 * Z,
            handle + 0.115 * j * X - 0.084 * Z,
            handle + 0.116 * j * X - 0.169 * Z,
        ],
        0.0081,
        L,
        brass,
        21,
        8,
    )
    ring(handle + j * 0.116 * X - 0.171 * Z, 0.023 * X, 0.028 * Z, 0.005, L, brass)
    oval(handle + j * 0.117 * X - 0.179 * Z, 0.013 * X, 0.027 * Y, 0.013 * Z, copper, L)
hub = handle - 0.397 * Z


def dome(t, v):
    r, z = profile(
        [
            (0.133, 0.149),
            (0.125, 0.189),
            (0.086, 0.205),
            (0.054, 0.231),
            (0.026, 0.236),
            (0.023, 0.264),
            (0.001, 0.267),
        ],
        t,
    )
    return hub + V((r * sin(tau * v), -r * cos(tau * v), z))


grid(
    25,
    46,
    lambda u, v: (dome(u, v), L, uv(466 + 22 * cos(tau * v), 516 - 41 * u)),
    panel,
)
for t in [0.061, 0.185, 0.302, 0.54, 0.747, 0.82]:
    tube(lambda v: dome(t, v), 0.0035, L, brass, 43)
ring(hub + 0.271 * Z, 0.016 * X, 0.018 * Z, 0.004, L, copper, 17)


def crystal(t, a):
    a += 0.453 * t
    r = 0.124 + 0.005 * cos(8 * a - 4 * t) + 0.003 * cos(13 * a + 7 * t)
    return hub + V((sin(a) * r, -cos(a) * r, 0.327 * (t - 0.5)))


# Each facet samples a clean stretch of glacial grain. The visible wick
# emerges between two converging fractures on the keeper's side.
start = len(mesh.faces)
grid(
    12,
    17,
    lambda u, v: (
        crystal(u, v * tau),
        L,
        uv(438 + 15 * sin(v * tau * 3), 633 - 96 * u),
    ),
    panel,
)
mesh.flat.update(range(start, len(mesh.faces)))
for j in range(17):
    a = tau * j / 17
    tube(
        lambda t: crystal(t, a + 0.038 * sin(11 * t + j)),
        lambda t: 0.0012 + 0.0008 * sin(7 * t + j),
        L,
        ice,
        15,
        4,
    )
    p = crystal(0, a)
    arc(
        [p, p - 0.027 * Z, p - Z * rand(0.027, 0.076)],
        lambda t: 0.006 * (1.01 - t),
        L,
        ice,
        5,
        5,
    )
    for k in range(2):
        u = rand(0.03, 0.72)
        tube(
            lambda t: crystal(u + 0.147 * t, a + 0.227 * t),
            lambda t: 0.00136 * (1.01 - t),
            L,
            salt,
            6,
            3,
        )
for s in sides:
    p = hub + s * 0.159 * Z
    for k in [-1, 0, 1]:
        ring(
            p + k * 0.013 * Z, 0.13 * X, 0.13 * Y, 0.009, L, brass if k else copper, 44
        )
    for j in range(16):
        a = j * tau / 16
        n = X * sin(a) + F * cos(a)
        q = p + 0.136 * n
        bead(q, 0.0096, L, dark)
        ring(q, (X * cos(a) - F * sin(a)) * 0.012, 0.012 * Z, 0.0025, L, brass, 10, 4)
p = hub - 0.18 * Z
oval(p, 0.101 * X, 0.101 * Y, 0.032 * Z, copper, L)
oval(p - 0.025 * Z, 0.058 * X, 0.058 * Y, 0.023 * Z, brass, L)
arc([p - 0.024 * Z, p - 0.071 * Z], 0.011, L, copper)
bead(p - 0.073 * Z, 0.018, L, brass)
W = group("Wick")
for j in range(3):
    p = wick + 0.126 * F + 0.016 * (j - 1) * X - 0.039 * Z
    arc(
        [
            p,
            p + 0.041 * Z + 0.006 * F,
            p + 0.073 * Z + 0.01 * X,
            p + Z * (0.138 - 0.039 * abs(j - 1)) - 0.009 * X,
        ],
        lambda t: (0.011 if j != 1 else 0.018) * sin(pi * t) ** 0.7 + 0.0004,
        W,
        flare,
        14,
        7,
    )
for j in range(16):
    p = wick + F * 0.125 + X * rand(-0.045, 0.045) + Z * rand(-0.067, 0.106)
    bead(p, rand(0.0013, 0.0037), W, flare)


mesh.finish("South Wick • three wrecks")
counts = dict(Idle=116, Move=46, Attack=80, Hit=24, Victory=96, Yield=82)


def pose(name, t, p, key, beat):

    def cue(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    step = float(name == "Move")
    gasp = cue(0, 16, 17, 32)
    turn = cue(24, 39, 41, 53)
    sink = cue(43, 57, 58, 74)
    hit = beat("Hit", 0, 0.263, 0.28, 0.73)
    echo = beat("Hit", 0.24, 0.68, 0.683, 1)
    trophy = beat("Victory", 0, 0.319, 0.582, 0.944)
    bow = beat("Victory", 0.413, 0.743, 0.748, 1)
    tired = beat("Yield", 0.043, 0.893)
    breath = sin(p)
    offset = V(
        (
            0.014 * breath
            + 0.047 * step * sin(p)
            - 0.042 * gasp
            + 0.037 * turn
            - 0.073 * hit
            + 0.113 * tired,
            -0.015 * breath + 0.042 * gasp - 0.074 * turn + 0.062 * hit - 0.024 * echo,
            -0.012
            - 0.009 * breath
            - 0.025 * gasp
            - 0.014 * turn
            - 0.043 * step
            - 0.023 * step * cos(2 * p)
            - 0.042 * hit
            - 0.054 * echo
            - 0.018 * bow
            - 0.151 * tired,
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
    key("Skirt", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    chest_turn = (
        Q(
            Z,
            0.059 * breath
            + 0.156 * step * sin(p)
            + -0.142 * gasp
            + -0.237 * turn
            + 0.154 * sink
            - 0.334 * hit
            + 0.115 * echo
            + 0.212 * trophy,
        )
        @ Q(
            X,
            0.029 * breath
            + 0.119 * step
            - 0.131 * gasp
            + 0.138 * turn
            - 0.225 * hit
            + 0.119 * echo
            - 0.096 * trophy
            + 0.272 * bow
            + 0.31 * tired,
        )
        @ Q(F, 0.067 * gasp + 0.089 * hit - 0.164 * tired)
    )
    key("Chest", chest_turn)
    key(
        "Head",
        Q(
            Z,
            -0.119
            - 0.143 * breath
            - 0.147 * gasp
            + 0.11 * turn
            + 0.193 * hit
            - 0.374 * trophy,
        )
        @ Q(
            X,
            -0.055
            + 0.045 * sin(2 * p)
            + 0.232 * gasp
            - 0.169 * turn
            + 0.163 * sink
            - 0.189 * hit
            + 0.175 * echo
            - 0.191 * trophy
            + 0.161 * bow
            + 0.151 * tired,
        ),
    )
    shade = cue(2, 17, 22, 44)
    draw = cue(2, 20, 22, 37)
    strike = cue(24, 42, 42.11, 61)
    coast = cue(44, 55, 56, 76)
    # The shading hand follows the brow until the signal. Then it drops
    # below the jaw and out to the side to counterbalance the lantern.
    for s, (a, k, h) in arms.items():
        start = chest + chest_turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.047
                    + 0.024 * breath
                    - 0.192 * shade
                    - 0.351 * strike
                    - 0.149 * coast
                    - 0.186 * hit
                    - 0.127 * step
                    - 0.197 * tired
                    - 0.196 * trophy,
                    0.029 * breath
                    + 0.017 * shade
                    + 0.176 * strike
                    + 0.082 * coast
                    + 0.07 * step
                    + 0.032 * hit
                    - 0.016 * trophy,
                    0.049
                    + 0.016 * sin(2 * p)
                    - 0.136 * shade
                    - 0.612 * strike
                    - 0.23 * coast
                    - 0.252 * hit
                    - 0.143 * step
                    - 0.61 * tired
                    - 0.341 * trophy
                    - 0.188 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    -0.049
                    - 0.036 * breath
                    + 0.84 * strike
                    + 0.52 * coast
                    + 0.49 * hit
                    + 0.59 * trophy
                    + 0.71 * tired,
                )
                @ Q(Z, 0.112 + 0.098 * breath + 0.38 * shade + 0.41 * strike)
                @ Q(X, 0.179 - 0.188 * strike)
            )
        else:
            move = V(
                (
                    0.021 * breath
                    + 0.098 * draw
                    - 0.305 * strike
                    + 0.056 * coast
                    + 0.074 * trophy
                    + 0.038 * tired,
                    -0.018 * breath
                    + 0.154 * draw
                    - 0.364 * strike
                    - 0.148 * coast
                    + 0.098 * hit
                    - 0.125 * trophy
                    + 0.105 * step * cos(p),
                    0.032
                    + 0.013 * breath
                    + 0.161 * draw
                    + 0.243 * strike
                    + 0.163 * coast
                    + 0.121 * hit
                    + 0.449 * trophy
                    + 0.167 * bow
                    + 0.103 * tired
                    + 0.066 * step,
                )
            )
            rotation = Q()
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.005
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.84 + Y * 0.55 - Z * (0.48 if s < 0 else 1)
        )
        key(f"Arm.{s}", chest_turn.inverted() @ top, chest_turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    # The weighted bell starts late. Align its farthest reach with the
    # impact frame, then carry the weight past the centre of the wrist.
    key(
        "Lantern",
        Q(
            X,
            0.053 * breath
            + 0.251 * step * sin(p)
            + 0.431 * draw
            - 1.356 * strike
            + 0.262 * coast
            + 0.27 * hit
            - 0.137 * trophy
            + 0.12 * tired,
        )
        @ Q(Y, -0.079 + 0.052 * breath - 0.082 * draw + 0.154 * coast),
    )
    key("Wick", Q(Y, 0.069 * sin(7 * p) + 0.062 * hit + 0.11 * coast))
    key(
        "Beard",
        Q(
            X,
            0.056 * sin(2 * p)
            + 0.092 * step
            + 0.238 * hit
            - 0.15 * strike
            - 0.175 * tired,
        ),
    )
    key(
        "Cord",
        Q(Y, 0.087 * sin(3 * p) + 0.27 * coast - 0.16 * draw)
        @ Q(X, -0.23 - 0.33 * step - 0.456 * strike),
    )
    key(
        "Flask",
        Q(
            X,
            -0.111
            + 0.054 * breath
            - 0.163 * step
            - 0.233 * strike
            - 0.119 * coast
            - 0.161 * hit,
        )
        @ Q(Y, 0.12 + 0.079 * sin(2 * p) + 0.244 * draw),
    )


bake(rig, tuple(counts.values()), pose)
