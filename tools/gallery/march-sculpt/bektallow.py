"""Bek Tallow • Patient Zero of Policy. Blender 4.3 -- model.glb."""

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
    "Bek Tallow", bpy.data.armatures.new("Hearthmere")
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
rng = random.Random(774321)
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
    shoulder = V((s * 0.236, 0, 1.656))
    elbow = V((s * 0.347, -0.018, 1.318))
    wrist = V((-0.428, -0.143, 1.046)) if s < 0 else V((0.466, -0.188, 1.039))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

tray = arms[1][1] + V((0.024, -0.214, -0.038))
joint("Tray", tray, tray + 0.186 * Z, "Forearm.1")
for i in range(5):
    p = tray + (i - 2) * 0.064 * Z + 0.023 * F
    joint(f"Row.{i}", p, p + 0.064 * X, "Tray")
joint("Bib", V((0, -0.178, 1.576)), V((0, -0.19, 1.213)), "Chest")
joint("Keys", V((0.103, -0.192, 1.176)), V((0.103, -0.201, 0.964)), "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Number forty-seven",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-bek_tallow_patient_zero_of_policy.webp",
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
    return (x / 655, 1 - y / 1000)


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


skin = finish("Hands", (0.253, 0.147, 0.104))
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
mm = 0.000477


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 78, -144, 74),
    (-242, 129, -115, 112),
    (-207, 153, -83, 149),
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
        + 53 * g(x, z + 38, 27, 52)
        + 47 * g(x, z + 85, 35, 34)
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
    f -= 9 * g(x - 22, z + 29, 12, 23)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Bek. Fine pores and liver spots wrap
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
    - 0.398 * dapple(80, 2, 61, 39)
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
pix[:, :, :3] = tone[:, :, None] * [0.639, 0.501, 0.391]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 323 + 0.212 * x - 0.013 * z
py = 59 - 0.186 * z - 0.016 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.841 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.12
tree = complexion.node_tree
im = bpy.data.images.new("Bek • weathered cheeks", width=W, height=D)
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
                        (0.231 + tint, 0.086 + tint, 0.057 + tint)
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
    x = 176 * (u - 0.5)
    z = (
        -160
        - 1.7 * abs(2 * u - 1) ** 2
        + 4.6 * (u - 0.5)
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
    [-0.078, -0.093, -0.081]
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
    lambda t, v: (base(t, v), H, uv(287 + 7 * sin(tau * v), 39 + 9 * t)),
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


# Thick asymmetric waves with a single silvered forelock. Both ears
# interrupt the hair mass, and a few locks pass under the jaw.
for s in sides:
    for i in range(18):
        f = i / 17
        pts = []
        for j in range(18):
            t = j / 17
            a = 0.189 + f * 2.733 + 0.792 * t + 0.081 * sin(17 * t + f * 9)
            b = 0.107 + 2.068 * t
            pts.append(
                head
                + V(
                    (
                        s * (0.117 + 0.012 * sin(13 * t + i)) * sin(a) * sin(b)
                        - 0.013 * (1 - t)
                        + 0.008 * sin(8 * t + i),
                        0.018
                        - (0.144 + 0.011 * sin(i * 7)) * cos(a) * sin(b)
                        + 0.018 * t,
                        0.146 * cos(b) - 0.036 * t + 0.014 * sin(i * 2 + 7 * t),
                    )
                )
            )
        lock(
            pts,
            0.012,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.611) * 2.459)),
            i % 8 == 2,
            12.3,
        )
    for j in range(5):
        pts = [
            head
            + V((s * x + 0.005 * sin(j + i), y + 0.005 * j, z + 0.007 * cos(j + i)))
            for i, (x, y, z) in enumerate(
                [
                    (0.012, -0.087, 0.142),
                    (0.033, -0.128, 0.136),
                    (0.052, -0.134, 0.107),
                    (0.064, -0.123, 0.089),
                    (0.082, -0.097, 0.062),
                    (0.094, -0.077, 0.019),
                    (0.106, -0.049, -0.017),
                    (0.098, -0.026, -0.041),
                ]
            )
        ]
        lock(pts, 0.004, H, j == 2 and s < 0, 9.361)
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
    for j in range(113):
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
for j in range(4):
    pts = [
        head + V((x + 0.0032 * sin(j + i), y + 0.0021 * j, z + 0.0027 * cos(i + j)))
        for i, (x, y, z) in enumerate(
            [
                (-0.041, -0.035, 0.121),
                (-0.006, -0.076, 0.136),
                (0.011, -0.109, 0.111),
                (-0.024, -0.126, 0.099),
                (-0.057, -0.121, 0.064),
                (-0.073, -0.111, 0.057),
                (-0.078, -0.101, 0.029),
            ]
        )
    ]
    lock(pts, 0.004, H, j == 1, 7.1)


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
        uv(240 + 12 * sin(tau * v), 352 - 147 * u),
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
boot = finish("Plague boots", (0.039, 0.028, 0.022), 0.147, 0.614)
steel = finish("Worn pewter", (0.194, 0.166, 0.133), 0.762, 0.346)
blue = finish("Wooden tally pins", (0.027, 0.036, 0.057), 0.661, 0.291)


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
        [0.113, 0.128, 0.108, 0.101, 0.072, 0.082, 0.078, 0.067, 0.059],
        lambda u, v: uv(391 + 21 * sin(v * tau), 683 + 207 * u),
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
        [0.071, 0.095, 0.111, 0.116, 0.084, 0.078, 0.062, 0.048, 0.036],
        lambda u, v: uv(197 - 46 * u + 11 * sin(v * tau), 201 + 239 * u),
    )
    textile(a, 0.093 * X, 0.091 * Y, 0.089 * Z, group(upper), (253, 198))
    for j in range(4):
        tube(
            lambda v: sleeve(0.407 + 0.051 * j + 0.013 * sin(v * tau * 5), v),
            0.013,
            sw(0.407 + 0.051 * j),
            linen,
            21,
            5,
        )
    for j in range(2):
        tube(
            lambda v: sleeve(0.901 + 0.031 * j, v),
            0.006,
            sw(0.901 + 0.031 * j),
            brass,
            21,
            5,
        )

    def tail(t, v):
        a = s * (0.497 + (pi - 0.492) * v)
        r = (
            0.241
            + 0.166 * t
            + 0.029 * sin(14 * a + 3 * t)
            + 0.011 * sin(23 * a - 2 * t)
        )
        p = V(
            (
                r * sin(a),
                0.021 - r * 0.826 * cos(a) + 0.119 * t,
                1.114
                - 0.72 * t
                + t**5 * (0.029 * sin(a * 21) + 0.037 * cos(a * 17) + 0.08 * v),
            )
        )
        return p, mix("Root", f"Tail.{s}", ease(2 * t)), uv(195 + 20 * v, 442 + 276 * t)

    grid(28, 39, tail, panel, s < 0)
    tube(lambda t: tail(t, 0.029)[0], 0.012, lambda t: tail(t, 0.029)[1], hide, 21, 5)
    stitch(lambda t: tail(t, 0.073)[0], lambda t: tail(t, 0.073)[1], hemp, 34, 0.002)


# Bib, seam and shirt placket. Cloth front samples the actual two
# digits from the source painting. Upper edge has its own thickness.
def bib(t, v):
    p = V(
        (
            (v - 0.5) * (0.276 + 0.017 * t),
            -0.205 + 0.023 * t + 0.019 * cos(t * 6) * sin(v * 9),
            1.568 - 0.336 * t + 0.009 * sin(v * 5 + t * 0.631),
        )
    )
    return p, group("Bib"), uv(268 + 115 * v, 238 + 114 * t)


grid(26, 32, bib, panel)
for edge in [0, 1]:
    tube(lambda t: bib(t, edge)[0] + 0.003 * F, 0.006, group("Bib"), hemp, 23, 5)
    tube(lambda t: bib(edge, t)[0] + 0.003 * F, 0.006, group("Bib"), linen, 28, 5)
    stitch(
        lambda t: bib(t, 0.024 + 0.939 * edge)[0] + 0.005 * F,
        group("Bib"),
        hemp,
        33,
        0.0012,
    )
    p = bib(0.051, 0.081 + edge * 0.838)[0]
    ring(p + 0.013 * F, 0.019 * X, 0.019 * Z, 0.004, group("Bib"), brass, 16)
    bead(p + 0.017 * F, 0.009, group("Bib"), gold)
    s = edge * 2 - 1
    pts = [
        p,
        V((s * 0.163, -0.162, 1.673)),
        V((s * 0.139, -0.019, 1.729)),
        V((s * 0.161, 0.133, 1.594)),
        V((s * 0.114, 0.149, 1.234)),
    ]
    arc(pts, 0.018, torso, hide, 27)
    ring(pts[1] + 0.024 * F, 0.026 * X, 0.016 * Z, 0.004, torso, brass, 13)
    arc(
        [
            V((s * 0.047, -0.216, 1.564)),
            V((s * 0.098, -0.152, 1.716)),
            V((s * 0.113, -0.047, 1.77)),
            V((s * 0.109, 0.089, 1.755)),
        ],
        0.026,
        torso,
        panel,
        16,
        5,
        sampled(278, 148, 8, 19),
    )


def sternum(t, v):
    p = V(
        (
            (v - 0.5) * (0.103 - 0.038 * t),
            -0.038 - 0.171 * t - 0.016 * sin(v * pi),
            1.81 - 0.255 * t,
        )
    )
    return p, torso, (t, v)


grid(18, 18, sternum, skin)
tube(
    lambda t: sternum(t, 0.494 + 0.041 * sin(17 * t))[0] + 0.003 * F,
    0.0027,
    torso,
    fold,
    33,
    5,
)
for i in range(9):
    t = 0.369 + 0.057 * i
    arc(
        [sternum(t, 0.409)[0] + 0.005 * F, sternum(t + 0.029, 0.573)[0] + 0.005 * F],
        0.0016,
        torso,
        blush,
        4,
    )


def rag(t, v):
    p = V(
        (
            (v - 0.5) * (0.373 + 0.093 * t),
            -0.192 - 0.112 * t - 0.017 * sin(v * 31 + t * 2),
            1.215 - 0.647 * t + t**5 * 0.021 * sin(21 * v),
        )
    )
    return p, group("Hem"), uv(236 + 135 * v, 387 + 326 * t)


grid(36, 46, rag, panel)
for v in [0.02, 0.974]:
    stitch(lambda t: rag(t, v)[0] + 0.007 * F, group("Hem"), hemp, 33, 0.0018)
for j in range(3):
    p = root + 0.021 * F + (0.127 + 0.021 * j) * Z
    ring(p, 0.209 * X, 0.194 * Y, 0.021, waist, hide, 36, 7)
ring(
    root + 0.174 * Z + 0.238 * F,
    0.039 * X - 0.017 * Z,
    0.012 * X + 0.031 * Z,
    0.006,
    waist,
    steel,
    13,
)
# Shirt returns fill the notch under the stand collar and narrow
# toward the donor seam. The side edges roll back under the braces.
for s in sides:

    def band(t, v):
        a = sternum(t, 1 if s > 0 else 0)[0]
        b = V((s * (0.123 + 0.074 * t), -0.091 - 0.083 * t, 1.737 - 0.178 * t))
        return (
            a.lerp(b, v) + 0.027 * sin(pi * v) * F,
            torso,
            uv(278 + 14 * v, 149 + 51 * t),
        )

    grid(17, 14, band, panel, s < 0)
    tube(lambda t: band(t, 0.027)[0], 0.004, torso, linen, 17, 6)


# The board straps to the elbow, leaving the hand and wrist free.
w = group("Tray")
p = tray
for i in range(15):
    a = p + Z * (i - 7) * 0.024
    post(a - 0.158 * X, a + 0.158 * X, 0.017, w, wood, 9)
for s in sides:
    a = p + s * 0.143 * X
    post(a - 0.18 * Z, a + 0.183 * Z, 0.017, w, hide, 9)
    for j in range(5):
        bead(a + 0.016 * F + Z * (j - 2) * 0.077, 0.008, w, brass)
    arc(
        [p + s * 0.12 * X + 0.18 * Z, p + s * 0.091 * X + 0.209 * Z, p + 0.231 * Z],
        0.011,
        w,
        hide,
        12,
    )
    arc(
        [
            p + s * 0.106 * X + 0.073 * Z,
            p + s * 0.08 * X + 0.106 * Y + 0.061 * Z,
            arms[1][1] + 0.076 * s * X,
        ],
        0.014,
        w,
        hide,
        15,
    )
for i in range(6):
    a = p + Z * (i - 2.5) * 0.064 + 0.021 * F
    post(a - 0.139 * X, a + 0.139 * X, 0.007, w, steel, 10)
for i in range(5):
    g = group(f"Row.{i}")
    for j in [0, 1, 2]:
        a = p + 0.049 * F + Z * (i - 2) * 0.064 + X * (j - 1) * 0.083
        metal = brass if j == (i + 1) % 3 else steel
        post(a, a + 0.014 * F, 0.028, g, metal, 19)
        ring(a + 0.015 * F, X * 0.023, Z * 0.023, 0.0017, g, copper, 17, 4)
        for k in range(1 + (i + j) % 3):
            q = a + X * (k - 1) * 0.008 + 0.017 * F
            post(q - 0.009 * Z, q + 0.009 * Z, 0.002, g, tar, 5)
    if i in [0, 3]:
        q = p + 0.129 * X + Z * (i - 2) * 0.064 + 0.029 * F
        bead(q, 0.007, g, gold)
p = tray + 0.218 * Z
post(p, p + 0.029 * F, 0.038, w, brass, 22)
ring(p + 0.029 * F, 0.03 * X, 0.03 * Z, 0.003, w, gold, 17)
arc([p, p + 0.024 * F + 0.058 * Z, arms[1][1] + 0.031 * Z - 0.056 * Y], 0.009, w, hide)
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
p = V((-0.242, -0.137, 1.036))
oval(p, 0.069 * X, 0.074 * Y, 0.114 * Z, hide, waist)
arc(
    [p - 0.051 * X + 0.047 * Z, p - 0.089 * Y, p + 0.054 * X + 0.047 * Z],
    0.006,
    waist,
    leather,
)
bead(p - 0.083 * Y, 0.011, waist, brass)
for j in range(3):
    p = V((0.073 + 0.021 * j, -0.243, 1.103 - 0.031 * j))
    w = group("Keys")
    ring(p, 0.017 * X, 0.021 * Z, 0.004, w, steel, 16, 5)
    post(p - 0.019 * Z, p - 0.097 * Z, 0.004, w, steel, 9)
    for k in range(2):
        q = p - Z * (0.079 + 0.016 * k)
        post(q, q + 0.014 * X, 0.004, w, brass, 7)
mesh.finish("Bek Tallow • Patient Zero of Policy")


counts = dict(Idle=126, Move=46, Attack=91, Hit=29, Victory=118, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 91, b / 91, c / 91, d / 91)

    step = float(name == "Move")
    brace = cue(1, 12, 18, 32)
    lift = cue(13, 31, 33, 49)
    show = cue(34, 49, 50, 73)
    settle = cue(51, 63, 65, 87)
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
            + 0.088 * lift
            - 0.112 * show
            - 0.083 * hit,
            -0.012 * breath
            + 0.053 * brace
            - 0.379 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.112 * show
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
        -0.046 * breath
        + 0.194 * step * sin(p)
        - 0.177 * brace
        + 0.542 * lift
        - 0.484 * show
        + 0.121 * settle
        - 0.321 * hit
        + 0.231 * salute,
    ) @ Q(
        X,
        0.019 * breath
        + 0.138 * step
        + 0.136 * lift
        + 0.276 * show
        - 0.263 * hit
        + 0.097 * back
        + 0.31 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.113
            + 0.128 * breath
            + 0.329 * brace
            - 0.326 * lift
            + 0.472 * show
            - 0.117 * settle
            + 0.443 * search
            + 0.415 * hit,
        )
        @ Q(
            X,
            -0.174
            + 0.064 * sin(2 * p)
            + 0.341 * brace
            + 0.171 * lift
            - 0.091 * show
            - 0.176 * hit
            + 0.194 * back
            - 0.266 * salute
            + 0.419 * bow,
        ),
    )
    key(
        "Bib",
        Q(
            X,
            0.027 * breath
            + 0.043 * step
            - 0.078 * lift
            - 0.126 * show
            + 0.042 * hit
            - 0.036 * kneel,
        ),
    )
    key(
        "Keys",
        Q(
            Y,
            0.111 * sin(3 * p)
            + 0.357 * step * cos(p)
            - 0.418 * lift
            + 0.53 * show
            - 0.379 * hit
            + 0.331 * salute,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.046
                    + 0.038 * sin(p + s)
                    + 0.056 * step
                    + 0.134 * show
                    + 0.093 * kneel
                    + 0.044 * hit
                ),
            )
            @ Q(X, 0.037 * cos(p + s) + 0.135 * step + 0.143 * show + 0.136 * kneel),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.12 * sin(2 * p + s) - 0.109 * hit + 0.162 * show + 0.084 * step)
            @ Q(Y, 0.062 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.016 * breath
                    - 0.281 * brace
                    + 0.161 * lift
                    - 0.443 * show
                    + 0.1 * settle
                    - 0.211 * hit
                    - 0.167 * bow,
                    0.088 * step * cos(p)
                    - 0.033 * breath
                    - 0.491 * show
                    - 0.198 * lift
                    - 0.231 * brace
                    + 0.141 * hit,
                    0.037 * sin(2 * p)
                    + 0.026 * step
                    + 0.34 * brace
                    + 0.196 * lift
                    + 0.38 * show
                    + 0.144 * settle
                    + 0.561 * salute
                    - 0.041 * bow,
                )
            )
            rot = Q(
                X,
                -0.129 * breath
                - 0.271 * brace
                - 0.417 * lift
                - 0.641 * show
                + 0.196 * hit
                - 0.289 * salute,
            )
        else:
            move = V(
                (
                    0.277 * brace
                    - 0.164 * lift
                    - 0.117 * show
                    + 0.088 * settle
                    + 0.114 * bow,
                    -0.175 * step * cos(p)
                    + 0.067 * breath
                    + 0.211 * show
                    - 0.271 * lift
                    - 0.392 * brace
                    - 0.137 * bow,
                    0.018 * breath
                    + 0.428 * brace
                    + 0.557 * lift
                    + 0.074 * show
                    + 0.123 * settle
                    + 0.614 * salute
                    + 0.053 * bow
                    + 0.311 * hit,
                )
            )
            rot = Q(
                Y,
                0.191 * breath
                - 0.217 * step
                - 0.617 * lift
                + 0.286 * show
                + 0.126 * hit,
            ) @ Q(
                X, -0.116 - 0.861 * brace - 1.514 * lift - 0.473 * hit - 1.731 * salute
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a,
            k,
            h,
            start,
            target,
            s * 0.536 * X + (0.287 * Y if s < 0 else -0.631 * Y) - 0.276 * Z,
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - h)
        if s > 0:
            plate = Q(
                Z,
                -0.104 * breath
                + 0.159 * step
                - 0.243 * brace
                + 0.553 * lift
                - 0.566 * show
                + 0.389 * hit,
            ) @ Q(
                X,
                -0.041 * breath
                - 0.117 * brace
                - 0.262 * lift
                + 0.241 * show
                + 0.403 * hit
                - 0.531 * salute,
            )
            key("Tray", bottom.inverted() @ bottom.slerp(plate, 0.106))
    for i in range(5):
        sign = 1 if i % 2 else -1
        shuffle = cue(2 + 3 * i, 12 + 3 * i, 51 + 3 * i, 69 + 3 * i)
        key(
            f"Row.{i}",
            Q(X, 0.031 * breath + 0.26 * shuffle + 0.182 * hit - 0.221 * salute),
            sign * (0.014 * sin(2 * p + i) + 0.026 * shuffle) * X + 0.017 * show * F,
        )


bake(rig, tuple(counts.values()), pose)
