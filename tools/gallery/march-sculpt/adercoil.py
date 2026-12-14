"""Ader Coil • Deaf Bellwright. Blender 4.3 -- model.glb."""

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
    "Ader Coil", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(670133)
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
    hip = V((s * 0.145, 0, 1.05))
    knee = V((s * 0.228, -0.056, 0.578))
    ankle = V((s * 0.269, 0.021 + s * 0.053, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.263, 0, 1.656))
    elbow = V((s * 0.383, -0.027, 1.369))
    wrist = V((-0.517, -0.173, 1.073)) if s < 0 else V((0.492, -0.216, 1.064))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

grip = arms[1][2] + 0.048 * F - 0.064 * Z
joint("Mallet", grip, grip + 0.274 * F, "Hand.1")
joint("Pouch", V((-0.251, -0.146, 1.041)), V((-0.301, -0.176, 0.796)), "Root")
joint("Rag", V((0.192, -0.243, 1.028)), V((0.207, -0.263, 0.746)), "Root")
joint("Veil", head + 0.153 * Z, head + 0.111 * Y - 0.186 * Z, "Head")
for s in sides:
    p = V((s * 0.169, -0.198, 1.057))
    joint(f"Ring.{s}", p, p - 0.173 * Z, "Root")
for i in range(4):
    p = arms[-1][2] - 0.103 * Z - 0.023 * (i - 1.5) * X
    joint(f"Sign.{i}", p, p - 0.081 * Z + 0.042 * X, "Hand.-1")


mesh.sculpt()
panel = mesh.front = paint(
    "Chalk leather",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-ader_coil_deaf_bellwright.webp",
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
    return (x / 661, 1 - y / 1000)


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


skin = finish("Hands", (0.274, 0.157, 0.121))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.051, 0.041, 0.037))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.00049


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 68, -142, 74),
    (-242, 119, -106, 112),
    (-207, 151, -78, 149),
    (-173, 164, -44, 175),
    (-121, 171, -21, 195),
    (-79, 187, -3, 213),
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
        + 47 * g(x, z + 38, 27, 52)
        + 36 * g(x, z + 85, 35, 34)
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


# Fit a separate complexion atlas to Ader. Fine pores and liver spots wrap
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
    - 0.43 * dapple(80, 2, 61, 39)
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
pix[:, :, :3] = tone[:, :, None] * [0.572, 0.414, 0.319]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 354 + 0.19 * x + 0.021 * z
py = 73 - 0.176 * z + 0.022 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.68 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.12
tree = complexion.node_tree
im = bpy.data.images.new("Ader • weathered cheeks", width=W, height=D)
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
oval(head - 0.179 * Z, 0.081 * X, 0.087 * Y, 0.166 * Z, skin, torso, 26, 17)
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
                        (0.116 + tint, 0.083 + tint, 0.049 + tint)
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
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 171 * (u - 0.5)
    z = (
        -160
        - 1.7 * abs(2 * u - 1) ** 2
        + 7 * (u - 0.5)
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
cloud = finish("Silver wave", (0.253, 0.216, 0.191))
shadow = finish("Natural umber", (0.039, 0.028, 0.024))
sleet = finish("Silvered roots", (0.171, 0.141, 0.129))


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
    lambda t, v: (base(t, v), H, uv(323 + 7 * sin(tau * v), 31 + 11 * t)),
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


# The artisan's curls gather beneath the narrow peak of the safety
# veil. Detail the salt-and-pepper beard in concentric rows over the
# jaw so that a chin is visible below the lower lip.
bun = head + V((-0.014, 0.065, 0.104))
oval(bun, 0.092 * X, 0.086 * Y, 0.066 * Z, ash, H, 22, 14)
for s in sides:
    q = head + V((s * 0.095, -0.014, -0.024))
    oval(q, 0.022 * X, 0.021 * Y, 0.039 * Z, skin, H, 16, 10)
    oval(q + 0.014 * s * X, 0.012 * X, 0.016 * Y, 0.027 * Z, blush, H, 13, 8)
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
    for i in range(21):
        f = i / 20
        pts = []
        for j in range(18):
            t = j / 17
            a = 0.311 + f * 2.708 + 1.072 * t + 0.126 * sin(19 * t + i)
            b = 0.194 + 1.931 * t
            pts.append(
                head
                + V(
                    (
                        s * (0.113 + 0.012 * sin(37 * t + i)) * sin(a) * sin(b)
                        - 0.011 * (1 - t)
                        + 0.009 * sin(17 * t + i),
                        0.019
                        - (0.127 + 0.014 * sin(i * 6)) * cos(a) * sin(b)
                        + 0.023 * t,
                        0.159 * cos(b) - 0.037 * t + 0.008 * sin(i * 3 + 19 * t),
                    )
                )
            )
        lock(
            pts,
            0.012,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.603) * 2.517)),
            i % 4 == 2,
            17.177,
        )
    for i in range(4):
        pts = [
            head
            + V(
                (
                    s * (0.026 + 0.117 * sin(t * 1.649)) + 0.007 * sin(31 * t + i),
                    -0.119 + 0.047 * t + 0.007 * sin(23 * t + i),
                    0.139 - 0.231 * t + 0.011 * cos(27 * t + i),
                )
            )
            for t in [j / 33 for j in range(34)]
        ]
        lock(pts, 0.0027, H, i % 2 == 0, 14)
    for i in range(22):
        x = 3 + i * 3.43
        z = -138 - 0.0027 * x * x
        arc(
            [
                facepos(s * x, z, 1.4),
                facepos(s * (x + 9), z - 8, 5),
                facepos(s * (x + 16), z - 25, 3),
            ],
            0.0017,
            H,
            rng.choice([ash, shadow, hair, sleet]),
            6,
            4,
        )
    for i in range(167):
        x = rand(6, 132)
        z = rand(-262, -204) + 0.006 * x * x
        if z < -239 and x > 82:
            continue
        p = facepos(s * x, z, 2)
        arc(
            [
                p,
                p + 0.006 * F - 0.004 * Z,
                p + 0.009 * F + 0.003 * s * X - rand(0.013, 0.022) * Z,
            ],
            lambda t: 0.0028 * (1.02 - t),
            H,
            rng.choice([cloud, sleet, ash, sleet, whisker]),
            5,
            4,
        )
for i in range(10):
    pts = [
        head + V((x + 0.007 * sin(i + j), y + 0.003 * i, z + 0.006 * sin(2 * i + j)))
        for j, (x, y, z) in enumerate(
            [
                (-0.063, -0.039, 0.133),
                (-0.021, -0.088, 0.151),
                (0.021, -0.101, 0.134),
                (0.042, -0.124, 0.109),
                (0.019, -0.137, 0.092),
                (0.037, -0.137, 0.052),
                (0.044, -0.135, 0.071),
            ]
        )
    ]
    lock(pts, 0.004, H, i % 3 == 1, 9.372)
veil = finish("Clear safety silk", (0.727, 0.691, 0.657), 0.07, 0.236)
veil.use_nodes = True
veil.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.246
veil.surface_render_method = "BLENDED"


def hood(t, v):
    a = (v - 0.5) * (tau - 1.115 * ease(t / 0.39))
    r, z = profile(
        [
            (0.004, 0.212),
            (0.087, 0.181),
            (0.141, 0.119),
            (0.181, 0.043),
            (0.201, -0.071),
            (0.236, -0.173),
            (0.221, -0.232),
        ],
        t,
    )
    r += 0.013 * sin(15 * a + t * 4) * t + 0.009 * sin(28 * a - 3 * t) * t
    p = head + V((r * sin(a), 0.011 + r * cos(a), z + 0.026 * t * sin(a * 4 + t)))
    return p, mix("Head", "Veil", ease((t - 0.22) * 1.81)), (t, v)


grid(39, 64, hood, veil)
for v in [0.004, 0.996]:
    tube(lambda t: hood(t, v)[0], 0.0023, lambda t: hood(t, v)[1], pearl, 37, 5)
tube(lambda t: hood(1, t)[0], 0.0037, lambda t: hood(1, t)[1], pearl, 57, 5)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.258, 0.197, 0.904),
            (0.241, 0.181, 1.087),
            (0.197, 0.147, 1.279),
            (0.209, 0.169, 1.411),
            (0.249, 0.174, 1.519),
            (0.257, 0.159, 1.608),
            (0.211, 0.137, 1.683),
            (0.103, 0.082, 1.726),
        ],
        u,
    )
    fold = 0.008 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(364 + 21 * sin(tau * v), 358 - 143 * u),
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
boot = finish("Cooling leather", (0.039, 0.028, 0.022), 0.147, 0.614)
steel = finish("Worn pewter", (0.194, 0.166, 0.133), 0.762, 0.346)
blue = finish("Boiled hide", (0.027, 0.036, 0.057), 0.661, 0.291)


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
        lambda u, v: uv(443 + 18 * sin(v * tau), 747 + 199 * u),
    )
    oval(h - 0.066 * Y - 0.046 * Z, 0.089 * X, 0.159 * Y, 0.063 * Z, boot, shoe, 22, 13)
    oval(h - 0.072 * Y - 0.097 * Z, 0.091 * X, 0.169 * Y, 0.014 * Z, hide, shoe, 28, 14)
    oval(h - 0.169 * Y - 0.053 * Z, 0.089 * X, 0.08 * Y, 0.046 * Z, hide, shoe, 19, 11)
    for j in range(3):
        ring(
            h - (0.038 + 0.036 * j) * Y - 0.046 * Z,
            X * 0.086,
            Z * 0.054,
            0.009,
            shoe,
            hide,
        )
    stitch(
        lambda t: h
        - 0.154 * Y
        + 0.084 * X * cos(pi * t)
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

    # Upper arm musculature and varnished bronze vibration rings.
    def samplearm(u, v):
        return uv(205 - 102 * u + 10 * sin(v * tau), 208 + 236 * u)

    arm, aw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.083, 0.106, 0.09, 0.082, 0.069, 0.081, 0.072, 0.051, 0.053],
        samplearm,
    )
    oval(
        a + 0.032 * s * X - 0.039 * Z,
        0.11 * X,
        0.121 * Y,
        0.128 * Z,
        skin,
        group(upper),
        22,
        15,
    )
    oval(
        a.lerp(k, 0.48) + 0.034 * F,
        0.082 * X,
        0.079 * Y,
        0.132 * Z + 0.043 * s * X,
        skin,
        group(upper),
        21,
        13,
    )
    ring(
        a + 0.071 * s * X - 0.021 * Z,
        0.136 * Y,
        0.147 * Z + 0.047 * s * X,
        0.019,
        group(upper),
        brass,
        41,
        8,
    )
    for j in range(7):
        u = 0.709 + j * 0.041
        tube(lambda v: arm(u, v), 0.009, aw(u), hide, 21, 5)
    for u in [0.294, 0.731]:
        tube(lambda v: arm(u, v), 0.016, aw(u), brass, 31, 8)
        for j in range(8):
            bead(arm(u, j / 8) + 0.012 * F, 0.006, aw(u), gold)
    # High-cut chalk leather vest and flared dust skirt.
    arc(
        [
            V((s * 0.172, -0.196, 1.51)),
            V((s * 0.19, -0.134, 1.681)),
            V((s * 0.226, -0.024, 1.741)),
            V((s * 0.192, 0.139, 1.602)),
            V((s * 0.167, 0.171, 1.274)),
        ],
        0.028,
        torso,
        hide,
        23,
    )
    for y, z in [(-0.203, 1.543), (-0.175, 1.624)]:
        ring(V((s * 0.182, y, z)), 0.037 * X, 0.018 * Z, 0.005, torso, brass, 12, 5)

    def tail(t, v):
        a = s * (0.283 + (pi - 0.28) * v)
        r = (
            0.279
            + 0.151 * t
            + 0.027 * sin(11 * a + 2 * t)
            + 0.013 * sin(21 * a - 3 * t)
        )
        p = V(
            (
                r * sin(a),
                0.016 - r * 0.859 * cos(a) + 0.096 * t,
                1.198
                - 0.806 * t
                + t**4 * (0.012 * sin(a * 29) + 0.047 * cos(a * 6) - 0.112 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(2 * t)),
            uv(223 + 27 * sin(v * 4), 666 + 119 * t),
        )

    grid(31, 44, tail, panel, s < 0)
    stitch(lambda t: tail(t, 0.04)[0], lambda t: tail(t, 0.04)[1], linen, 48, 0.0018)


def bib(t, v):
    p = V(
        (
            (v - 0.5) * (0.411 + 0.148 * t),
            -0.238 - 0.089 * t - 0.017 * sin(v * 23 + 2 * t),
            1.241 - 0.779 * t + t**4 * (0.072 * (v - 0.491) + 0.012 * sin(v * 28)),
        )
    )
    return p, group("Hem"), uv(245 + 191 * v, 538 + 216 * t)


grid(32, 47, bib, panel)
for s in sides:
    x = 0.447 + 0.012 * s
    stitch(
        lambda t: bib(t, x + 0.046 * t)[0] + 0.007 * F, group("Hem"), hide, 34, 0.0023
    )
    for j in range(16):
        t = 0.423 + 0.032 * j
        arc(
            [
                bib(t, 0.441 + 0.046 * t)[0] + 0.013 * F,
                bib(t + 0.016, 0.466 + 0.046 * t)[0] + 0.011 * F,
            ],
            0.002,
            group("Hem"),
            linen,
            3,
            4,
        )
for i in range(4):
    p = root + (0.183 + 0.028 * i) * Z + 0.018 * F
    ring(p, 0.241 * X, 0.207 * Y, 0.021, waist, hide, 34, 7)
    p = head - (0.213 + 0.021 * i) * Z
    ring(p, 0.107 * X, 0.108 * Y, 0.019, torso, hide, 28)
for z, y in [(1.673, -0.152), (1.277, -0.244)]:
    ring(
        V((0.041, y, z)),
        0.034 * X,
        0.018 * Z,
        0.005,
        torso if z > 1.5 else waist,
        brass,
        12,
    )
arc(
    [
        V((-0.207, -0.126, 1.281)),
        V((-0.114, -0.231, 1.369)),
        V((0.073, -0.231, 1.577)),
        V((0.168, -0.109, 1.717)),
        V((0.186, 0.101, 1.689)),
        V((-0.178, 0.159, 1.253)),
    ],
    0.026,
    torso,
    hide,
    26,
    8,
)
ring(
    V((-0.041, -0.253, 1.452)),
    0.027 * X + 0.027 * Z,
    0.017 * X - 0.017 * Z,
    0.006,
    torso,
    brass,
    12,
)


# Six fitted holders around the waist, and a seventh tool carried.
# Each fracture follows a different path over the bevelled crown.
def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.841), (-0.88, 1), (0.88, 1), (1, 0.841), (1, 0.001)], t
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.291
        return q + l * z + r * (x * square(u) + y * square(a)), w, (v, t)

    grid(10, 16, edge, m, x.cross(y).dot(z) < 0)


def mallet(base, axis, u, v, w, i, r):
    q = base + r * 3.29 * axis
    post(base - axis * r * 2.47, q, r * 0.32, w, wood, 13)
    for j in range(5):
        p = base + (j - 2) * r * axis
        post(p, p + axis * r * 0.146, r * 0.364, w, copper, 9)
    if i in (1, 4):
        oval(q, r * 1.13 * u, 0.911 * r * v, 0.91 * r * axis, steel, w, 13, 9)
    elif i in (2, 5):
        post(q - u * 1.19 * r, q + u * 1.19 * r, r * 0.741, w, steel, 12)
    else:
        block(q, u * r * 1.271, v * r * 0.816, axis * r * 0.876, w, steel)
    for j in range(2):
        points = []
        for k in range(6):
            x = 0.321 * j - 0.204 + rand(-0.27, 0.27) + 0.068 * k * (-1) ** i
            z = 0.813 - 0.309 * k
            d = (
                0.91 * sqrt(max(0, 1 - 0.7 * x * x - 1.1 * z * z))
                if i in (1, 4)
                else sqrt(max(0.001, 0.759**2 - z * z)) if i in (2, 5) else 0.821
            )
            points.append(q + r * (x * u + z * axis + d * v))
        arc(points, 0.00195, w, sable, 11, 4)
    post(q + 0.84 * r * axis, q + 0.89 * r * axis, r * 0.26, w, copper, 11)


for z in [1.013, 1.042, 1.071]:
    ring(V((0, -0.031, z)), 0.321 * X, 0.241 * Y, 0.019, waist, hide, 45, 7)
for i in range(6):
    a = (i - 2.5) * 0.497
    x = X * cos(a) + Y * sin(a)
    n = X * sin(a) - Y * cos(a)
    p = V((0.352 * sin(a), -0.031 - 0.284 * cos(a), 1.056 + 0.019 * sin(i * 7)))
    mallet(p, Z + 0.073 * n, x, n, waist, i, 0.048 - 0.0023 * (i % 3))
    block(p - 0.022 * Z, 0.037 * x, 0.038 * n, 0.056 * Z, waist, hide)
    ring(p - 0.043 * Z, 0.039 * x, 0.041 * n, 0.004, waist, brass, 17, 5)
    for s in sides:
        bead(p + 0.04 * n + 0.027 * s * x, 0.005, waist, brass)
for s in sides:
    w = group(f"Ring.{s}")
    ring(V((s * 0.167, -0.267, 0.941)), 0.036 * X, 0.044 * Z, 0.007, w, brass, 21)
    arc(
        [
            V((0.169 * s, -0.26, 1.057)),
            V((0.171 * s, -0.292, 0.988)),
            V((0.166 * s, -0.251, 0.989)),
        ],
        0.012,
        w,
        hide,
    )
w = group("Pouch")
p = V((-0.318, -0.224, 0.779))
block(p, 0.088 * X, 0.066 * Y, 0.122 * Z, w, hide)
block(p + 0.049 * Z + 0.041 * F, 0.094 * X, 0.044 * Y, 0.061 * Z, w, wood)
arc(
    [p + 0.083 * Z + 0.084 * F, p + 0.091 * F, p + 0.078 * F - 0.056 * Z],
    0.014,
    w,
    hide,
)
ring(p + 0.109 * F, 0.021 * X, 0.017 * Z, 0.004, w, brass, 12)
bead(p + 0.104 * F - 0.031 * Z, 0.006, w, gold)
arc([V((-0.268, -0.179, 1.074)), p + 0.143 * Z, p + 0.071 * Z], 0.017, w, hide, 13)


def rag(t, v):
    return (
        V(
            (
                0.201 + (v - 0.5) * (0.11 + 0.076 * t) + 0.024 * sin(7 * t),
                -0.321 - 0.047 * t - 0.022 * sin(v * 17 + t * 2),
                1.027 - 0.422 * t + 0.054 * t**5 * sin(v * 13),
            )
        ),
        group("Rag"),
        uv(426 + 27 * v, 559 + 121 * t),
    )


grid(26, 28, rag, panel)
for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2] - 0.054 * Z
    oval(p, 0.053 * X, 0.052 * Y, 0.076 * Z, hide, w, 19, 13)
    for j in range(4):
        q = p - 0.049 * Z + 0.023 * s * (j - 1.5) * X
        if s > 0:
            tip = q - 0.061 * Y + 0.036 * Z
            pts = [q, q - 0.012 * Z - 0.041 * Y, tip - 0.011 * Z - 0.009 * Y, tip]
        else:
            tip = q - 0.081 * Z - 0.024 * Y + 0.042 * X
            pts = [q, q - 0.051 * Z + 0.011 * X, tip, tip + 0.011 * X - 0.017 * Y]
        arc(
            pts,
            lambda t: 0.015 - 0.004 * t,
            w if s > 0 else group(f"Sign.{j}"),
            hide,
            11,
            7,
        )
        bead(q + 0.003 * F, 0.006, w, copper)
    arc(
        [
            p - 0.028 * s * X,
            p - 0.051 * s * X + 0.027 * F - 0.004 * Z,
            p - 0.06 * s * X + 0.058 * F - 0.021 * Z,
            p - 0.044 * s * X + 0.081 * F - 0.024 * Z,
        ],
        0.017,
        w,
        hide,
        13,
    )
mallet(grip, F, X, Z, group("Mallet"), 6, 0.089)
mesh.finish("Ader Coil • Deaf Bellwright")


counts = dict(Idle=117, Move=40, Attack=102, Hit=28, Victory=143, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 102, b / 102, c / 102, d / 102)

    step = float(name == "Move")
    brace = cue(1, 17, 22, 38)
    lift = cue(16, 37, 41, 54)
    show = cue(41, 55, 57, 82)
    settle = cue(58, 74, 81, 99)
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
            - 0.335 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.112 * show
            - 0.081 * hit
            - 0.114 * kneel,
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
        -0.064 * breath
        + 0.221 * step * sin(p)
        - 0.341 * brace
        + 0.521 * lift
        - 0.487 * show
        - 0.103 * settle
        - 0.416 * hit
        + 0.126 * salute,
    ) @ Q(
        X,
        0.024 * breath
        + 0.094 * step
        - 0.123 * lift
        + 0.263 * show
        - 0.237 * hit
        + 0.089 * back
        + 0.37 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.187
            + 0.151 * breath
            + 0.26 * brace
            - 0.591 * lift
            + 0.237 * show
            - 0.304 * settle
            - 0.361 * search
            + 0.408 * hit,
        )
        @ Q(
            X,
            -0.094
            + 0.043 * sin(2 * p)
            + 0.291 * brace
            - 0.091 * lift
            - 0.076 * show
            + 0.097 * settle
            - 0.169 * hit
            + 0.241 * back
            + 0.196 * salute
            + 0.466 * bow,
        ),
    )
    key(
        "Veil",
        Q(Y, 0.039 * sin(p) - 0.082 * brace + 0.124 * lift - 0.096 * show + 0.121 * hit)
        @ Q(
            X,
            0.028 * sin(2 * p)
            + 0.063 * step
            - 0.054 * lift
            + 0.083 * show
            - 0.067 * hit
            + 0.059 * bow,
        ),
    )
    key(
        "Rag",
        Q(
            X,
            0.034 * breath
            - 0.073 * step
            - 0.094 * lift
            - 0.184 * show
            + 0.044 * hit
            - 0.091 * kneel,
        ),
    )
    key(
        "Pouch",
        Q(
            Y,
            0.116 * sin(2 * p)
            + 0.174 * step * cos(p)
            - 0.214 * lift
            + 0.361 * show
            - 0.238 * hit
            + 0.134 * salute,
        ),
    )
    key("Mallet", Q())
    for s, (a, k, h) in arms.items():
        key(
            f"Ring.{s}",
            Q(
                Y,
                0.143 * sin(3 * p + s)
                + 0.267 * step * cos(p)
                - 0.476 * lift
                + 0.564 * show
                + 0.184 * settle
                - 0.493 * hit
                + 0.142 * salute,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.062
                    + 0.036 * sin(p + s)
                    + 0.041 * step
                    + 0.168 * show
                    + 0.137 * kneel
                    + 0.064 * hit
                ),
            )
            @ Q(X, 0.038 * cos(p + s) + 0.129 * step + 0.136 * show + 0.131 * kneel),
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
                    - 0.216 * brace
                    + 0.062 * lift
                    - 0.491 * show
                    + 0.046 * settle
                    - 0.161 * hit
                    - 0.167 * bow,
                    0.169 * step * cos(p)
                    - 0.021 * breath
                    - 0.631 * show
                    + 0.167 * lift
                    - 0.197 * brace
                    + 0.141 * hit,
                    0.037 * sin(2 * p)
                    + 0.026 * step
                    + 0.35 * brace
                    + 0.871 * lift
                    + 0.256 * show
                    + 0.124 * settle
                    + 0.353 * salute
                    - 0.027 * bow,
                )
            )
            rot = Q(
                Z,
                -0.063
                - 0.071 * breath
                - 0.177 * brace
                + 0.261 * lift
                - 0.159 * show
                + 0.272 * settle
                - 0.167 * hit,
            ) @ Q(
                X,
                1.138
                - 0.114 * breath
                - 0.604 * brace
                - 2.277 * lift
                - 0.944 * show
                + 0.151 * settle
                + 0.196 * hit
                - 1.22 * salute,
            )
        else:
            move = V(
                (
                    0.317 * brace
                    - 0.139 * lift
                    - 0.141 * show
                    + 0.117 * settle
                    + 0.138 * bow
                    + 0.382 * salute,
                    -0.171 * step * cos(p)
                    + 0.036 * breath
                    + 0.314 * show
                    - 0.216 * lift
                    - 0.267 * brace
                    - 0.142 * bow
                    - 0.361 * salute,
                    0.023 * breath
                    + 0.429 * brace
                    + 0.317 * lift
                    + 0.11 * show
                    + 0.087 * settle
                    + 0.581 * salute
                    + 0.081 * bow
                    + 0.232 * hit,
                )
            )
            rot = Q(
                Y,
                0.19 * breath
                - 0.212 * step
                - 0.463 * lift
                + 0.276 * show
                - 0.132 * hit,
            ) @ Q(
                X,
                -0.116
                - 1.539 * brace
                - 0.761 * lift
                - 0.482 * hit
                - 2.292 * salute
                + 0.217 * search,
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.639 * X + 0.216 * Y - 0.318 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - h)
    # Count the hours back into the unoccupied glove, one at a time.
    for i in range(4):
        sign = beat(
            "Victory",
            0.152 + 0.061 * i,
            0.259 + 0.061 * i,
            0.443 + 0.064 * i,
            0.586 + 0.064 * i,
        )
        key(
            f"Sign.{i}",
            Q(
                X,
                -0.083 * breath
                - 0.097 * step
                + 0.131 * brace
                - 0.384 * show
                - 0.49 * hit
                + 0.128 * salute
                - 1.067 * sign
                - 0.384 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
