"""Roen Fitch • Dusk Gardener. Blender 4.3 -- model.glb."""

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
    "Roen Fitch", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(69123)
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
    shoulder = V((s * 0.221, 0, 1.656))
    elbow = V((s * 0.318, -0.029, 1.322))
    wrist = V((-0.381, -0.172, 1.043)) if s < 0 else V((0.371, -0.137, 1.031))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

basket = V((-0.127, 0.233, 1.32))
joint("Basket", basket, basket + 0.36 * Z, "Chest")
for j in range(5):
    p = basket + 0.381 * Z + (j - 2) * 0.051 * X
    joint(f"Sprig.{j}", p, p + 0.163 * Z, "Basket")
joint("Vial", V((0.204, -0.181, 1.157)), V((0.214, -0.194, 0.942)), "Root")
joint("Sash", V((0.109, -0.228, 1.189)), V((0.106, -0.236, 0.789)), "Root")
graft = V((0, -0.243, 1.573))
joint("Bloom", graft, graft + 0.073 * Z, "Root")
for i in range(7):
    joint(f"Pollen.{i}", graft, graft + 0.049 * F, "Bloom")


mesh.sculpt()
panel = mesh.front = paint(
    "Grafted vestments",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-roen_fitch_dusk_gardener.webp",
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
eye = finish("Umber iris", (0.041, 0.022, 0.011), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 658, 1 - y / 1000)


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


skin = finish("Hands", (0.262, 0.155, 0.114))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.021, 0.014, 0.012))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.00047


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 58, -137, 74),
    (-242, 115, -106, 112),
    (-207, 148, -71, 149),
    (-173, 158, -48, 175),
    (-121, 158, -19, 195),
    (-79, 169, -3, 213),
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
    f = -19 * g(x - 113, z + 62, 56, 42) + 22 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 32 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 42 * g(x, z + 38, 27, 52)
        + 41 * g(x, z + 85, 35, 34)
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
        f += 1.96 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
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


# Fit a separate complexion atlas to Roen. Fine pores and liver spots wrap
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
    - 0.354 * dapple(80, 2, 61, 39)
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
pix[:, :, :3] = tone[:, :, None] * [0.603, 0.456, 0.369]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 349 + 0.206 * x + 0.024 * z
py = 57 - 0.187 * z + 0.016 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.741 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.12
tree = complexion.node_tree
im = bpy.data.images.new("Roen • weathered cheeks", width=W, height=D)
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
oval(head - 0.199 * Z, 0.07 * X, 0.075 * Y, 0.173 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-13 + 25 * v + 4 * v * (1 - u)),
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
                        (0.182 + tint, 0.128 + tint, 0.062 + tint)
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
        z = 36 + 13 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
ash = finish("Smoked wool", (0.041, 0.03, 0.024))
hemp = finish("Waxed cotton", (0.072, 0.05, 0.034))
cloud = finish("Silver wave", (0.169, 0.13, 0.101))
shadow = finish("Natural umber", (0.011, 0.007, 0.006))
sleet = finish("Silvered roots", (0.084, 0.072, 0.064))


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
    lambda t, v: (base(t, v), H, uv(320 + 9 * sin(tau * v), 19 + 11 * t)),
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


for s in sides:
    for i in range(16):
        f = i / 15
        pts = []
        for j in range(16):
            t = j / 15
            a = 0.346 + f * 2.627 + 0.77 * t + 0.119 * sin(17 * t + f * 9)
            b = 0.107 + 2.286 * t
            pts.append(
                head
                + V(
                    (
                        s * (0.111 + 0.016 * sin(13 * t + i)) * sin(a) * sin(b)
                        + 0.015 * (1 - t)
                        + 0.009 * sin(8 * t + i),
                        0.016
                        - (0.137 + 0.011 * sin(i * 7)) * cos(a) * sin(b)
                        + 0.027 * t,
                        0.144 * cos(b) - 0.036 * t + 0.014 * sin(i * 2 + 7 * t),
                    )
                )
            )
        lock(
            pts,
            0.014,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.611) * 2.459)),
            i % 13 == 3,
            12.3,
        )
    for j in range(4):
        pts = [
            head
            + V((s * x + 0.005 * sin(j + i), y + 0.005 * j, z + 0.007 * cos(j + i)))
            for i, (x, y, z) in enumerate(
                [
                    (0.017, -0.067, 0.119),
                    (0.036, -0.116, 0.132),
                    (0.056, -0.123, 0.097),
                    (0.067, -0.129, 0.079),
                    (0.091, -0.103, 0.051),
                    (0.094, -0.077, 0.019),
                    (0.106, -0.049, -0.017),
                    (0.098, -0.026, -0.041),
                ]
            )
        ]
        lock(pts, 0.007, H, j == 2 and s < 0, 9.361)
    q = head + V((s * 0.091, -0.014, -0.024))
    oval(q, 0.022 * X, 0.024 * Y, 0.041 * Z, skin, H, 15, 10)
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
    for j in range(179):
        x = rand(4, 132)
        z = rand(-236, -184) + 0.004 * x * x
        if z > -154 and x < 86:
            continue
        p = facepos(s * x, z, 1)
        arc(
            [p, p + rand(0.001, 0.003) * F - rand(0.002, 0.006) * Z],
            0.00032,
            H,
            rng.choice([ash, sleet, hair]),
            2,
            3,
        )
    # Gardening dust caught in a short forked beard.
    for j in range(24):
        x = j * 3.2 + 1
        z = -139 - 0.0027 * x * x
        arc(
            [
                facepos(s * x, z, 1.3),
                facepos(s * (x + 9), z - 9, 3),
                facepos(s * (x + 17), z - 23, 2.6),
            ],
            0.00114,
            H,
            rng.choice([ash, shadow, hair, hair]),
            6,
            4,
        )
# Tuck loose silvered hair back into the low side part.
for j in range(11):
    pts = [
        head
        + V(
            (
                x + 0.012 * sin(0.648 * j + 1.77 * i),
                y + 0.0029 * j,
                z + 0.006 * cos(j + i),
            )
        )
        for i, (x, y, z) in enumerate(
            [
                (-0.091, 0.011, 0.063),
                (-0.067, -0.027, 0.116),
                (-0.033, -0.073, 0.151),
                (0.007, -0.088, 0.147),
                (0.041, -0.119, 0.129),
                (0.035, -0.134, 0.104),
                (0.057, -0.123, 0.076),
                (0.074, -0.112, 0.048),
            ]
        )
    ]
    lock(pts, 0.0059, H, j == 6, 11.317)
for j in range(5):
    pts = [
        head + V((x + 0.006 * sin(j + i), y + 0.0013 * j, z + 0.002 * cos(i + j)))
        for i, (x, y, z) in enumerate(
            [
                (0.013, -0.089, 0.121),
                (-0.009, -0.128, 0.113),
                (-0.027, -0.124, 0.078),
                (-0.054, -0.114, 0.061),
                (-0.083, -0.094, 0.027),
            ]
        )
    ]
    lock(pts, 0.0023, H, j == 3, 6.315)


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
        uv(348 + 24 * sin(tau * v), 369 - 83 * u),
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
boot = finish("Rootstock boots", (0.039, 0.028, 0.022), 0.147, 0.614)
steel = finish("Worn pewter", (0.194, 0.166, 0.133), 0.762, 0.346)
blue = finish("Smoked glass", (0.027, 0.036, 0.057), 0.661, 0.291)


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
        [0.126, 0.143, 0.128, 0.126, 0.095, 0.082, 0.078, 0.067, 0.059],
        lambda u, v: uv(406 + 16 * sin(v * tau), 712 + 207 * u),
    )
    oval(h - 0.066 * Y - 0.046 * Z, 0.078 * X, 0.159 * Y, 0.063 * Z, boot, shoe, 22, 13)
    oval(h - 0.072 * Y - 0.097 * Z, 0.082 * X, 0.169 * Y, 0.014 * Z, hide, shoe, 28, 14)
    oval(h - 0.169 * Y - 0.053 * Z, 0.078 * X, 0.08 * Y, 0.046 * Z, hide, shoe, 19, 11)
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
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.089, 0.107, 0.093, 0.094, 0.059, 0.056, 0.051, 0.046, 0.037],
        lambda u, v: uv(
            (
                (203 - 46 * u + 11 * sin(v * tau))
                if u < 0.58
                else 188 - 30 * (u - 0.58) + 6 * sin(v * tau)
            ),
            227 + 256 * u,
        ),
    )
    textile(a, 0.099 * X, 0.091 * Y, 0.077 * Z, group(upper), (234, 213))
    for j in range(4):
        u = 0.406 + 0.043 * j
        tube(
            lambda v: sleeve(u + 0.013 * sin(v * tau * 5), v),
            0.016,
            sw(u),
            panel,
            25,
            6,
            sampled(198, 309, 17, 23),
        )
    for j in range(5):
        u = 0.778 + j * 0.044
        tube(
            lambda v: sleeve(u + 0.029 * sin(v * tau * 2), v),
            0.011,
            sw(u),
            panel,
            18,
            5,
            sampled(163, 431, 13, 18),
        )

    def tail(t, v):
        a = s * (0.314 + (pi - 0.312) * v)
        r = (
            0.246
            + 0.142 * t
            + 0.024 * sin(15 * a + 3 * t)
            + 0.014 * sin(27 * a - 2 * t)
        )
        p = V(
            (
                r * sin(a),
                0.019 - r * 0.881 * cos(a) + 0.089 * t,
                1.304
                - 0.81 * t
                + t**5 * (0.017 * sin(a * 25) + 0.029 * cos(a * 17) + 0.052 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(2 * t)),
            uv(215 + 13 * sin(17 * v), 547 + 117 * t),
        )

    grid(25, 46, tail, panel, s < 0)
    tube(lambda t: tail(t, 0.093)[0], 0.008, lambda t: tail(t, 0.093)[1], hide, 21, 5)
    stitch(lambda t: tail(t, 0.066)[0], lambda t: tail(t, 0.066)[1], linen, 24, 0.002)

    # Embroidered pointed arch at either shoulder.
    def mantle(t, v):
        a = 0.05 + v * (pi - 0.04)
        r = 0.122 + 0.267 * t + 0.012 * cos(22 * a + 7 * t)
        w = mix("Chest", upper, 0.721 * ease(t) * sin(a) ** 4)
        p = V(
            (
                s * r * sin(a),
                -0.007 - (0.137 + 0.11 * t) * cos(a),
                1.753 - 0.266 * t + 0.027 * sin(3 * a + t) + 0.018 * sin(a * 19) * t**6,
            )
        )
        return (
            p,
            w,
            uv(289 - 98 * v * 3 if v < 0.32 else 226 + 14 * sin(13 * v), 157 + 102 * t),
        )

    grid(23, 48, mantle, panel, s > 0)
    for i in [0, 1]:
        tube(
            lambda t: mantle(0.851 + 0.128 * i, t)[0],
            0.007,
            lambda t: mantle(0.851 + 0.128 * i, t)[1],
            hide,
            38,
            5,
        )
    arc(
        [
            V((s * 0.026, -0.164, 1.716)),
            V((s * 0.124, -0.068, 1.749)),
            V((s * 0.133, 0.054, 1.753)),
            V((s * 0.088, 0.139, 1.698)),
            V((0, 0.155, 1.698)),
        ],
        0.037,
        torso,
        panel,
        17,
        7,
        sampled(298, 167, 15, 15),
    )


def apron(t, v):
    p = V(
        (
            (v - 0.5) * (0.39 + 0.12 * t),
            -0.196 - 0.097 * t - 0.018 * sin(v * 28 + 3 * t),
            1.296
            - 0.721 * t
            + t**5
            * (
                0.029 * cos(v * 11)
                + 0.021 * sin(v * 47)
                - 0.136 * exp(-172 * (v - 0.452) ** 2)
            ),
        )
    )
    return p, group("Hem"), uv(229 + 198 * v, 376 + 353 * t)


grid(42, 73, apron, panel)
for v in [0.026, 0.264]:
    stitch(lambda t: apron(t, v)[0] + 0.007 * F, group("Hem"), hemp, 31, 0.0016)


def sash(t, v):
    p = V(
        (
            0.091 + 0.131 * v - 0.049 * t + 0.031 * sin(7 * t),
            -0.258 - 0.097 * t - 0.013 * sin(v * 16 + t * 4),
            1.302 - 0.51 * t - 0.131 * t**3 * (1 - v),
        )
    )
    return p, group("Sash"), uv(379 + 29 * v, 378 + 158 * t)


grid(21, 26, sash, panel)
tube(lambda t: sash(1, t)[0], 0.006, group("Sash"), brass, 14, 5)
for j in range(3):
    p = root + 0.023 * F + (0.204 + 0.022 * j) * Z
    ring(p, 0.234 * X, 0.197 * Y, 0.018, waist, hide, 37, 7)
ring(
    root + 0.227 * Z + 0.239 * F,
    0.034 * X - 0.004 * Z,
    0.008 * X + 0.031 * Z,
    0.007,
    waist,
    steel,
    16,
)


for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2] - 0.04 * Z
    oval(p, 0.041 * X, 0.034 * Y, 0.073 * Z, skin, w, 18, 11)
    for i in range(4):
        q = p - 0.048 * Z + 0.017 * s * (i - 1.5) * X
        r = q + (0.071 - 0.008 * abs(i - 1.5)) * (-Z - 0.283 * s * X)
        arc(
            [q, q - 0.032 * Z + 0.009 * F, r, r - 0.012 * Y - 0.016 * s * X],
            lambda t: 0.012 - 0.004 * t,
            w,
            skin,
            14,
            8,
        )
        oval(r + 0.008 * F, 0.006 * X, 0.004 * Y, 0.011 * Z, blush, w, 8, 5)
    arc(
        [
            p - 0.022 * s * X,
            p - 0.036 * s * X + 0.017 * F - 0.013 * Z,
            p - 0.061 * s * X + 0.014 * F - 0.039 * Z,
            p - 0.058 * s * X - 0.062 * Z,
        ],
        0.014,
        w,
        skin,
        13,
    )
ivy = finish("Woad", (0.051, 0.081, 0.019), 0.02, 0.67)
pollen = finish("Anthers", (0.871, 0.487, 0.069), 0.18, 0.39, 0.46)
porcelain = finish("Alabaster petals", (0.748, 0.631, 0.417), 0.13, 0.39, 0.11)


def flower(q, n, w, r=0.044, count=11):
    n.normalize()
    a = n.orthogonal().normalized()
    b = n.cross(a)
    for j in range(count):
        t = tau * j / count
        d = cos(t) * a + sin(t) * b + rand(-0.267, 0.347) * n
        k = n.cross(d)

        def petal(u, v):
            return (
                q
                + r
                * (
                    d * u
                    + (v - 0.5) * 0.519 * sin(pi * u) ** 0.46 * k
                    + (0.292 * sin(pi * u) + 0.32 * (v - 0.5) ** 2) * n
                ),
                w,
                (u, v),
            )

        grid(6, 4, petal, porcelain if j % 4 else pearl)
    oval(
        q + n * 0.213 * r, 0.276 * r * a, 0.276 * r * b, 0.241 * r * n, pollen, w, 11, 7
    )


# A pear-shaped respirator cast around its single graft, twin
# filters and the two loops where the harness fastens.
p = graft
oval(p + 0.011 * Y, 0.124 * X, 0.079 * Y, 0.139 * Z, hide, torso, 26, 18)
oval(p + 0.039 * F, 0.109 * X, 0.066 * Y, 0.126 * Z, blue, torso, 27, 19)
for s in sides:
    q = p + 0.102 * s * X - 0.077 * Z + 0.031 * F
    d = 0.863 * F + 0.507 * s * X
    n = d.cross(Z)
    post(q, q + 0.088 * d, 0.048, torso, brass, 24)
    post(q + 0.088 * d, q + 0.097 * d, 0.039, torso, jet, 21)
    for i in range(3):
        ring(
            q + (0.031 * i + 0.016) * d,
            0.048 * n,
            0.048 * Z,
            0.004,
            torso,
            steel,
            18,
            5,
        )
    for i in range(5):
        z = 0.012 * (i - 2)
        u = sqrt(0.038**2 - z * z)
        arc(
            [q + 0.098 * d + z * Z - u * n, q + 0.098 * d + z * Z + u * n],
            0.0023,
            torso,
            copper,
            2,
            4,
        )
    pts = [
        q,
        V((s * 0.096, -0.224, 1.64)),
        V((s * 0.104, -0.148, 1.738)),
        V((s * 0.139, -0.025, 1.795)),
        V((s * 0.169, 0.153, 1.698)),
        basket + 0.127 * X + 0.156 * s * X + 0.161 * Z,
    ]
    arc(pts, 0.017, torso, hide, 32, 7)
    for j in [1, 2]:
        q = pts[j] + 0.018 * F
        bead(q, 0.007, torso, steel)
        ring(q, 0.022 * X, 0.014 * Z, 0.003, torso, brass, 12, 4)
ring(p + 0.061 * F, 0.108 * X, 0.128 * Z, 0.009, torso, brass, 31, 6)
arc(
    [
        p - 0.098 * Z + 0.089 * F,
        p - 0.032 * X - 0.048 * Z + 0.102 * F,
        p + 0.028 * Z + 0.117 * F,
    ],
    0.006,
    torso,
    ivy,
    12,
)
for s in sides:
    oval(
        p + 0.097 * F + 0.037 * s * X - 0.035 * Z,
        0.033 * X + 0.016 * s * Z,
        0.008 * Y,
        0.009 * Z,
        ivy,
        torso,
        9,
        6,
    )
flower(p + 0.113 * F + 0.026 * Z, F + 0.198 * Z, group("Bloom"), 0.053, 15)
# Slatted basket and hooped rim. Split the spray into individually
# swaying boughs so the flowers turn at different rates.
w = group("Basket")


def pot(t, v):
    a = tau * v
    z, r = profile(
        [
            (0, 0.001),
            (0, 0.151),
            (0.318, 0.196),
            (0.381, 0.203),
            (0.381, 0.187),
            (0.289, 0.182),
            (0.291, 0.007),
        ],
        t,
    )
    return (
        basket + r * (X * cos(a) + Y * 0.564 * sin(a)) + z * Z,
        w,
        uv(185 + 7 * sin(4 * a), 231 - 32 * t),
    )


grid(13, 32, pot, panel)
for i in range(22):
    a = tau * i / 22
    d = X * cos(a) + Y * 0.564 * sin(a)
    post(
        basket + 0.151 * d,
        basket + 0.201 * d + 0.371 * Z,
        0.012,
        w,
        wood if i % 3 else hide,
        7,
    )
for i in [0, 0.16, 0.331, 0.371]:
    r = 0.161 + 0.144 * i
    ring(basket + i * Z, r * X, r * 0.589 * Y, 0.012, w, straw, 28, 5)
for i in range(5):
    w = group(f"Sprig.{i}")
    p = basket + 0.314 * Z + 0.053 * (i - 2) * X
    q = p + V((-0.128 + 0.027 * i, 0.062 * sin(3 * i), 0.211 + 0.113 * sin(0.768 * i)))
    arc([p, p + 0.089 * Z, q + 0.014 * X - 0.074 * Z, q], 0.009, w, ivy, 14, 6)
    flower(q, V((cos(i * 2), sin(i * 2) - 0.213, 0.639)), w, 0.043 + 0.009 * cos(i))
    for j in range(5):
        a = j * 2.49 + i
        b = p.lerp(q, 0.397 + 0.129 * j)
        d = 0.046 * (cos(a) * X + sin(a) * Y) + 0.023 * Z
        oval(
            b + d,
            d,
            0.013 * V((-sin(a), cos(a), 0)),
            0.006 * Z,
            ivy if j % 2 else straw,
            w,
            9,
            5,
        )
        if j == 3:
            flower(b + 2 * d, d.copy(), w, 0.027, 7)
# Leather pouch, three tools, belt mister.
w = waist
q = V((-0.16, -0.289, 1.043))
oval(q, 0.124 * X, 0.057 * Y, 0.114 * Z, hide, w, 26, 16)
ring(q + 0.056 * Z, 0.124 * X, 0.056 * Y, 0.009, w, leather, 21, 5)
for j in [-1, 0, 1]:
    a = q + 0.071 * j * X + 0.046 * Z
    b = a + 0.154 * Z + 0.024 * j * X
    post(a, b, 0.014, w, wood, 9)
    ring(a + 0.103 * Z + 0.017 * j * X, 0.017 * X, 0.016 * Y, 0.004, w, brass, 11)
    if not j:
        oval(b + 0.028 * Z, 0.036 * X, 0.008 * Y, 0.071 * Z, steel, w, 14, 8)
    else:
        for k in range(-1, 2 if j > 0 else 1):
            arc(
                [
                    b - 0.019 * Z,
                    b + 0.019 * k * X + 0.017 * Z,
                    b + 0.026 * k * X + 0.07 * Z - 0.026 * Y,
                ],
                0.005,
                w,
                steel,
                8,
                5,
            )
arc(
    [
        q - 0.086 * X + 0.079 * Z,
        V((-0.216, -0.173, 1.261)),
        V((-0.158, -0.172, 1.433)),
        V((-0.091, -0.241, 1.536)),
    ],
    0.028,
    torso,
    hide,
    24,
)
w = group("Vial")
q = V((0.213, -0.201, 1.098))
post(q, q - 0.134 * Z, 0.049, w, copper, 21)
post(q, q + 0.131 * Z, 0.013, w, brass, 13)
for i in range(3):
    ring(q - 0.061 * i * Z, 0.051 * X, 0.051 * Y, 0.005, w, brass, 21, 5)
ring(q + 0.047 * Z - 0.031 * X, 0.036 * X, 0.03 * Z, 0.006, w, brass, 17, 5)
# The ring of shed petals is concealed behind the graft at rest.
for i in range(7):
    q = graft + 0.089 * F + 0.026 * Z
    petal = group(f"Pollen.{i}")
    oval(q, 0.009 * X, 0.007 * Y, 0.022 * Z, porcelain, petal, 11, 7)
    bead(q + 0.019 * Z, 0.008, petal, pollen)
mesh.finish("Roen Fitch • Dusk Gardener")


counts = dict(Idle=104, Move=48, Attack=94, Hit=31, Victory=136, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    brace = cue(2, 17, 28, 41)
    lift = cue(8, 26, 36, 46)
    show = cue(32, 46, 51, 78)
    settle = cue(52, 66, 73, 91)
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
            - 0.194 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.162 * kneel,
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
        0.094 * breath
        + 0.157 * step * sin(p)
        + 0.369 * lift
        - 0.562 * show
        + 0.271 * settle
        - 0.469 * hit
        + 0.292 * salute,
    ) @ Q(
        X,
        0.023 * breath
        + 0.148 * step
        - 0.121 * brace
        + 0.206 * show
        - 0.218 * hit
        + 0.127 * back
        + 0.43 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.067
            - 0.13 * breath
            - 0.409 * lift
            + 0.363 * show
            + 0.511 * search
            - 0.47 * salute
            + 0.445 * hit,
        )
        @ Q(
            X,
            -0.139
            + 0.046 * sin(2 * p)
            + 0.523 * brace
            - 0.193 * lift
            - 0.111 * show
            - 0.176 * hit
            + 0.194 * back
            - 0.226 * salute
            + 0.291 * bow,
        ),
    )
    key(
        "Basket",
        Q(
            Y,
            0.032 * sin(2 * p)
            - 0.102 * lift
            + 0.149 * show
            + 0.069 * step
            - 0.191 * hit
            - 0.083 * kneel,
        ),
    )
    key(
        "Vial",
        Q(
            Y,
            0.078 * sin(3 * p)
            + 0.211 * step * cos(p)
            - 0.124 * lift
            + 0.44 * show
            - 0.244 * hit
            + 0.18 * salute,
        ),
    )
    key(
        "Sash",
        Q(
            X,
            0.043 * breath
            - 0.112 * step
            + 0.08 * lift
            - 0.25 * show
            + 0.061 * hit
            - 0.083 * kneel,
        ),
    )
    for j in range(5):
        sway = cue(37 + j, 48 + j, 53 + j, 79 + j)
        key(
            f"Sprig.{j}",
            Q(
                X,
                0.083 * sin(2 * p + j)
                + 0.191 * sway
                + 0.163 * hit
                - 0.097 * step
                - 0.096 * salute,
            )
            @ Q(Y, 0.074 * cos(p + j) - 0.139 * sway + 0.093 * back),
        )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.046
                    + 0.037 * sin(p + s)
                    + 0.067 * step
                    + 0.115 * show
                    + 0.086 * kneel
                    + 0.039 * hit
                ),
            )
            @ Q(X, 0.021 * cos(p + s) + 0.124 * step + 0.116 * show + 0.141 * kneel),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.091 * sin(2 * p + s) - 0.109 * hit + 0.16 * show + 0.075 * step)
            @ Q(Y, 0.057 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.012 * breath
                    - 0.207 * brace
                    - 0.109 * lift
                    - 0.382 * show
                    + 0.21 * settle
                    - 0.184 * hit
                    - 0.121 * bow,
                    0.199 * step * cos(p)
                    - 0.033 * breath
                    - 0.593 * show
                    - 0.163 * lift
                    - 0.171 * brace
                    + 0.141 * hit
                    - 0.249 * salute,
                    0.017 * sin(2 * p)
                    + 0.021 * step
                    + 0.221 * brace
                    + 0.261 * lift
                    + 0.493 * show
                    + 0.241 * settle
                    + 0.781 * salute
                    - 0.037 * bow,
                )
            )
            rot = Q(Z, -0.279 * show + 0.371 * salute) @ Q(
                X,
                -0.084 * breath
                - 1.166 * brace
                - 0.517 * lift
                - 1.813 * show
                - 0.669 * settle
                + 0.196 * hit
                - 2.42 * salute,
            )
        else:
            move = V(
                (
                    0.221 * brace
                    + 0.124 * lift
                    - 0.281 * show
                    + 0.088 * settle
                    + 0.062 * bow
                    + 0.227 * salute,
                    -0.175 * step * cos(p)
                    + 0.027 * breath
                    + 0.247 * show
                    - 0.114 * lift
                    - 0.218 * brace
                    - 0.115 * bow
                    - 0.261 * salute,
                    0.018 * breath
                    + 0.342 * brace
                    + 0.138 * lift
                    + 0.151 * show
                    + 0.043 * settle
                    + 0.391 * salute
                    + 0.053 * bow
                    + 0.321 * hit,
                )
            )
            rot = Q(
                Y,
                0.13 * breath
                - 0.147 * step
                - 0.317 * lift
                + 0.216 * show
                + 0.126 * hit,
            ) @ Q(
                X, -0.116 - 0.671 * brace - 0.814 * lift - 0.473 * hit - 1.271 * salute
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.669 * X + 0.287 * Y - 0.276 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - h)
    # Release the graft after the hands part, send it out over the
    # leading palm, and draw it back into the glass on recovery.
    toss = cue(28, 53, 54, 72)
    launch = cue(41, 53, 54, 68)
    shift = chest + turn @ (graft - chest) - graft
    key(
        "Bloom",
        turn @ Q(Y, 4.62 * toss + 1.79 * salute) @ Q(X, 0.42 * toss),
        shift
        + 0.613 * F * toss
        + 1.31 * F * launch
        + 0.174 * Z * toss
        + 0.29 * Z * salute,
    )
    for i in range(7):
        a = i * tau / 7
        flutter = cue(39 + i, 52 + i, 55 + i, 69 + i)
        spread = 0.171 * flutter + 0.074 * salute
        key(
            f"Pollen.{i}",
            Q(Y, a * flutter) @ Q(X, -1.24 * flutter),
            spread * (cos(a) * X + sin(a) * Z)
            - (0.04 + 0.074 * i) * flutter * F
            + (0.034 * toss + 0.051 * salute) * F,
        )


bake(rig, tuple(counts.values()), pose)
