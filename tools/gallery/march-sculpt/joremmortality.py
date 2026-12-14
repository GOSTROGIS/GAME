"""Jorem Mortality-Bearer • The Person Allowed to Resign. Blender 4.3 -- model.glb."""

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
    "Jorem Mortality-Bearer", bpy.data.armatures.new("Hearthmere")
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
rng = random.Random(271922)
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
    hip = V((s * 0.137, 0, 1.05))
    knee = V((s * 0.184, -0.061, 0.578))
    ankle = V((s * 0.208, 0.021 + s * 0.036, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.238, 0, 1.656))
    elbow = V((s * 0.352, -0.018, 1.352))
    wrist = V((-0.418, -0.124, 1.037)) if s < 0 else V((0.403, -0.322, 1.197))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

grip = arms[1][2] + 0.049 * X + 0.14 * F - 0.008 * Z
joint("Shackle", grip, grip + 0.102 * X, "Hand.1")
joint("Jaw", grip, grip + 0.051 * X + 0.074 * Z, "Shackle")
joint("Pouch", V((-0.152, -0.209, 1.119)), V((-0.165, -0.232, 0.968)), "Root")
for i in range(4):
    p = arms[-1][2] - 0.093 * Z - 0.024 * (i - 1.5) * X
    joint(f"Sign.{i}", p, p - 0.081 * Z + 0.042 * X, "Hand.-1")


mesh.sculpt()
panel = mesh.front = paint(
    "Faded mourning cloth",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/jorem-mortality-bearer-v1.png",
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


skin = finish("Hands", (0.256, 0.144, 0.106))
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
mm = 0.000551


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


# Fit a separate complexion atlas to Jorem. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.478, 0.347, 0.272]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 518 + 0.334 * x + 0.021 * z
py = 142 - 0.367 * z + 0.014 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.57 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.12
tree = complexion.node_tree
pix[:, :, :3] *= (
    1
    - 0.921
    * np.clip((z - 142 + 133 * np.clip((0.811 - np.cos(a)) / 0.971, 0, 1)) / 8, 0, 1)
)[:, :, None]
im = bpy.data.images.new("Jorem • weathered cheeks", width=W, height=D)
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


grid(107, 126, lambda u, v: (skull(u, v), H, (v, u)), complexion)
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
                        (0.218 + tint, 0.131 + tint, 0.077 + tint)
                        if r <= 16
                        else (0.467, 0.386, 0.291)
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
    bead(aperture(0.483 - 0.047 * s, 0.731) + F * 0.00047, 0.00134, H, pearl)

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
        z = 39 + 11 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 14.7 * abs(2 * u - 1) ** 2
        + 3 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((3 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((11 if k else -16) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.401, 0.286, 0.241]) + grad * np.array(
    [-0.057, -0.084, -0.076]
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
ash = finish("Smoked wool", (0.022, 0.014, 0.013))
hemp = finish("Waxed cotton", (0.072, 0.05, 0.034))
cloud = finish("Silver wave", (0.102, 0.091, 0.08))
shadow = finish("Natural umber", (0.012, 0.009, 0.008))
sleet = finish("Silvered roots", (0.074, 0.062, 0.052))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (1.102 + 1.17 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.111 * sin(a) * sin(u),
            0.014 - 0.144 * cos(a) * sin(u),
            0.167 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(285 + 7 * sin(tau * v), 31 + 11 * t)),
    shadow,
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
        19,
        5,
    )
    for k in range(2):
        ang = tau * k / 2
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            14,
            3,
        )


# The crown has the same forehead and temple sections as the skull.
# A compressed nape and an irregular part keep the curls in silhouette.
def crown(t, v):
    a = tau * v - pi
    a -= 0.68 * sin(a)
    z = 135 - 167 * ease((0.867 - cos(a)) / 0.941) + 7 * cos(17 * a)
    u = (281 + z + (283 - z) * t) / 564
    p = skull(u, v)
    return p + (p - head).normalized() * (0.004 + 0.0014 * cos(39 * a + 4 * t))


grid(31, 78, lambda t, v: (crown(t, v), H, (t, v)), shadow)
for j in range(68):
    a = (j + 0.189) / 68

    def strand(t):
        u = 0.927 - 0.891 * t
        v = a + 0.042 * sin(pi * t) + 0.013 * sin(j * 7 + t * 6)
        p = crown(u, v)
        return p + (p - head).normalized() * (0.004 + 0.003 * sin(6 * t + j))

    tube(
        strand, lambda t: 0.0047 * (1 - 0.931 * t**3), H, hair if j % 4 else ash, 13, 4
    )
# Swept part and weathered, greying temples. Hair follows the scalp
# and gives way to separate tapered locks at the nape and fringe.
for s in sides:
    q = head + V((s * 0.099, -0.013, -0.027))
    oval(q, 0.021 * X, 0.025 * Y, 0.037 * Z, skin, H, 16, 10)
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
    for i in range(26):
        a = 0.136 + 2.842 * i / 26
        pts = []
        for j in range(19):
            t = j / 18
            b = t * (1.133 + 1.209 * ease((1.1 - cos(a)) / 0.933)) + 0.052
            h = a + 0.43 * sin(pi * t) + 0.076 * sin(11 * t + i)
            pts.append(
                head
                + V(
                    (
                        s * (0.121 + 0.005 * cos(i * 7)) * sin(h) * sin(b)
                        + 0.026 * (1 - t) ** 3
                        + 0.003 * sin(18 * t + i),
                        0.011
                        - (0.149 + 0.009 * sin(i * 7)) * cos(h) * sin(b)
                        + 0.015 * t,
                        0.171 * cos(b) - 0.012 * t + 0.005 * sin(i * 3 + 11 * t),
                    )
                )
            )
        lock(
            pts,
            0.011,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.63) * 2.617)),
            i in [8, 11, 21],
            13,
        )
    for i in range(11):
        t = i / 10
        q = head + V(
            (0.016 + 0.041 * s * t, -0.059 + 0.042 * t, 0.152 + 0.008 * sin(7 * i))
        )
        x = 0.018 + s * (0.025 + t * 0.069)
        p = head + V(
            (x, -0.123 + 0.066 * t * t, 0.061 + rand(-0.016, 0.037) - 0.029 * t)
        )
        lock(
            [
                q,
                q + 0.022 * s * X + 0.039 * F + 0.009 * Z,
                head + V((x + 0.019, -0.091 + 0.032 * t, 0.121)),
                p + 0.026 * X + 0.032 * Z + 0.007 * Y,
                p,
                p - 0.016 * X - 0.013 * Z,
            ],
            0.0033 + 0.0017 * sin(i * 9),
            H,
            False,
            11,
        )
    for i in range(19):
        x = 2 + i * 3.82
        z = -128 - 0.0027 * x * x
        arc(
            [
                facepos(s * x, z, 0.7),
                facepos(s * (x + 8), z - 8, 3),
                facepos(s * (x + 12), z - 19, 1.6),
            ],
            0.00049,
            H,
            rng.choice([sleet, ash, whisker]),
            4,
            4,
        )
    for i in range(221):
        x = rand(3, 148)
        z = rand(-267, -211) + 0.0046 * x * x
        if x > section(z)[0] - 4:
            continue
        p = facepos(s * x, z, 0.1)
        arc(
            [
                p,
                p + 0.0022 * F - 0.002 * Z,
                p + 0.0026 * F + 0.002 * s * X - rand(0.002, 0.004) * Z,
            ],
            lambda t: 0.00081 * (1.04 - t),
            H,
            rng.choice([cloud, sleet, ash, shadow, whisker]),
            3,
            3,
        )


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
        uv(279 + 19 * sin(tau * v), 329 - 111 * u),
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


hide = finish("Waxed leather", (0.029, 0.021, 0.016), 0.124, 0.632)
boot = finish("Cooling leather", (0.019, 0.014, 0.011), 0.147, 0.614)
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


patch = finish("Charcoal wool", (0.031, 0.027, 0.025), 0.026, 0.893)
twill = finish("Mill black", (0.016, 0.015, 0.016), 0.073, 0.824)
edging = finish("Coarse hemp", (0.137, 0.094, 0.063))
iron = finish("Pulse iron", (0.133, 0.101, 0.081), 0.832, 0.254)


def buckle(p, x, z, k, w):
    for i in range(4):
        a = x * (-1) ** i + z * (-1) ** (i // 2)
        b = x * (-1) ** (i + 1) + z * (-1) ** (i // 2)
        if i % 2 == 0:
            post(p + a, p + b, k, w, steel)
        if i < 2:
            post(p + a, p + a - 2 * z, k, w, steel)
    post(p - x, p + 0.26 * x, k * 0.82, w, steel)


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
        [0.137, 0.147, 0.135, 0.126, 0.091, 0.094, 0.104, 0.076, 0.071],
        lambda u, v: uv(232 + 89 * (s > 0) + 10 * sin(v * tau), 473 + 198 * u),
    )
    oval(h - 0.063 * Y - 0.046 * Z, 0.083 * X, 0.157 * Y, 0.063 * Z, boot, shoe, 22, 13)
    oval(h - 0.07 * Y - 0.069 * Z, 0.091 * X, 0.163 * Y, 0.037 * Z, boot, shoe, 22, 11)
    oval(h - 0.072 * Y - 0.097 * Z, 0.091 * X, 0.169 * Y, 0.014 * Z, hide, shoe, 28, 14)
    oval(h - 0.166 * Y - 0.052 * Z, 0.083 * X, 0.076 * Y, 0.044 * Z, hide, shoe, 19, 11)
    stitch(
        lambda t: h
        - 0.153 * Y
        + 0.084 * X * cos(pi * t)
        - 0.086 * Y * sin(pi * t)
        - 0.044 * Z,
        shoe,
        edging,
        18,
        0.0015,
    )
    for i in range(6):
        p = h - 0.146 * Y + 0.013 * i * Y + 0.016 * i * Z
        for j in sides:
            ring(p + 0.032 * j * X, 0.007 * X, 0.005 * Z, 0.002, shoe, steel, 9, 4)
            arc(
                [
                    p + 0.032 * j * X,
                    p + 0.005 * F + 0.006 * Z,
                    p - 0.032 * j * X + 0.014 * Z + 0.01 * Y,
                ],
                0.0027,
                shoe,
                boot,
                7,
                5,
            )
    post(h - 0.013 * Z, h + 0.123 * Z, 0.079, shin, hide, 24)
    for j in range(4):
        p = h.lerp(k, 0.257 + j * 0.042)
        ring(p, 0.099 * X, 0.091 * Y + 0.011 * j * Z, 0.016, shin, patch, 26, 6)

    def repair(t, v):
        u = 0.276 + 0.144 * t + 0.146 * (s > 0)
        b = 0.5 + (v - 0.5) * 0.22
        return leg(u, b) + 0.004 * F, lw(u), (t, v)

    grid(14, 18, repair, patch)
    for v in [0.03, 0.97]:
        stitch(
            lambda t: repair(t, v)[0] + 0.001 * F,
            lambda t: repair(t, v)[1],
            edging,
            18,
            0.0012,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    arm, aw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.076, 0.092, 0.081, 0.078, 0.079, 0.081, 0.072, 0.059, 0.053],
        lambda u, v: uv(176 - 14 * u + 8 * sin(v * tau), 193 + 187 * u),
    )
    oval(
        a + 0.025 * s * X - 0.054 * Z,
        0.094 * X,
        0.106 * Y,
        0.109 * Z,
        twill,
        group(upper),
        22,
        15,
    )
    for u in [0.15, 0.46, 0.511, 0.56, 0.846, 0.891]:
        tube(lambda v: arm(u, v), 0.009, aw(u), patch, 24, 5)
    for u in [0.869, 0.899]:
        stitch(lambda v: arm(u, v) + 0.009 * F, aw(u), edging, 37)

    def elbow(t, v):
        u = 0.388 + 0.223 * t
        b = 0.126 + 0.231 * v
        return arm(u, b) + 0.007 * Y, aw(u), (t, v)

    grid(14, 16, elbow, patch)
    for v in [0.04, 0.96]:
        stitch(
            lambda t: elbow(t, v)[0] + 0.001 * Y, lambda t: elbow(t, v)[1], edging, 19
        )

    # Separate skirt panels with topstitched vents behind the legs.
    def tail(t, v):
        a = s * (0.424 + 0.192 * t + (pi - 0.439 - 0.241 * t) * v)
        r = (
            0.245
            + 0.135 * t
            + 0.011 * sin(11 * a + 2 * t)
            + 0.009 * sin(21 * a - 3 * t)
        )
        p = V(
            (
                r * sin(a),
                0.016 - r * 0.857 * cos(a) + 0.031 * t,
                1.291
                - 0.61 * t
                + t**4 * (0.006 * sin(a * 29) + 0.023 * cos(a * 4) - 0.045 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.427)),
            uv(211 + 9 * sin(v * 7), 233 + 181 * t),
        )

    grid(33, 45, tail, panel, s > 0)
    for v in [0.009, 0.98]:
        tube(lambda t: tail(t, v)[0], 0.004, lambda t: tail(t, v)[1], patch, 26, 5)
        stitch(
            lambda t: tail(t, v + 0.007)[0] + (0.003 * F if v < 0.5 else 0.003 * Y),
            lambda t: tail(t, v)[1],
            edging,
            44,
        )
    stitch(lambda v: tail(0.971, v)[0], lambda v: tail(0.971, v)[1], edging, 54, 0.0014)

    # Worsted front and pad-stitched lapels follow the chest turn.
    def coat(t, v):
        u = 0.238 + 0.732 * t
        a = s * (0.509 + (pi - 0.509) * v)
        return jerkin(u, a, 0.031), jw(u), uv(209 + 16 * cos(v * 29), 354 - 153 * t)

    grid(33, 49, coat, panel, s < 0)

    def lapel(t, v):
        u = 0.286 + 0.677 * t
        a = s * (0.419 + 0.329 * t + (0.198 + 0.374 * t) * v)
        extra = 0.039 + 0.018 * sin(pi * v)
        return (
            jerkin(u, a, extra) + Z * 0.047 * v * max(0, 1 - abs(0.826 - t) * 11),
            jw(u),
            (t, v),
        )

    grid(42, 14, lapel, twill, s < 0)
    for v in [0.04, 0.934]:
        tube(lambda t: lapel(t, v)[0], 0.0036, lambda t: lapel(t, v)[1], patch, 46, 5)
        stitch(
            lambda t: lapel(t, v)[0] + 0.003 * F, lambda t: lapel(t, v)[1], edging, 46
        )
    arc(
        [
            jerkin(0.962, s * 0.517, 0.041),
            jerkin(0.891, s * 0.364, 0.02),
            jerkin(0.669, 0.003, 0.021),
        ],
        0.016,
        torso,
        patch,
        19,
    )
for i in range(5):
    t = 0.294 + 0.087 * i
    p = jerkin(t, 0.032, 0.014)
    post(p, p + 0.011 * F, 0.014, jw(t), iron, 15)
    for s in sides:
        bead(p + 0.013 * F + 0.004 * s * X, 0.002, jw(t), sable)
for j in range(3):
    ring(
        V((0, -0.022, 1.081 + j * 0.018)),
        0.259 * X,
        0.209 * Y,
        0.016,
        waist,
        hide,
        39,
        7,
    )
buckle(V((0.024, -0.254, 1.101)), 0.037 * X, 0.026 * Z, 0.005, waist)
p = V((-0.145, -0.243, 1.002))
w = group("Pouch")
block(p, 0.061 * X, 0.029 * Y, 0.089 * Z, w, hide)
block(p + 0.042 * Z + 0.031 * F, 0.063 * X, 0.013 * Y, 0.037 * Z, w, boot)
bead(p + 0.047 * F + 0.023 * Z, 0.01, w, steel)
for s in sides:
    stitch(
        lambda t: p + 0.053 * s * X + 0.033 * F + (0.071 * t - 0.074) * Z, w, edging, 9
    )


# The lock at the pulse point repeats at three scales. The two fixed
# bands buckle shut. The third has no tongue and stays open until contact.
for p, x, y, z, w in [
    (head - 0.183 * Z, 0.12, 0.125, 0.028, torso),
    (arms[-1][2] + 0.026 * Z, 0.066, 0.064, 0.022, group("Forearm.-1")),
]:

    def band(t, v):
        b = tau * v
        h, r = profile([(-1, 0.86), (-1, 1), (0.99, 1), (1, 0.86), (-1, 0.86)], t)
        return p + r * (x * X * cos(b) + y * Y * sin(b)) + z * h * Z, w, (t, v)

    grid(8, 40, band, iron)
    for i in sides:
        ring(p + z * i * Z, x * X, y * Y, 0.004, w, steel, 38, 6)
    buckle(p + (y + 0.006) * F, z * 1.117 * X, z * 0.754 * Z, 0.004, w)
    for i in range(6):
        a = 0.383 + i * 0.189
        bead(p + (x + 0.001) * X * sin(a) + (y + 0.001) * F * cos(a), 0.003, w, steel)
# Right hand remains free to count down. The left thumb braces the
# hinge barrel while the folded fingertips support the lower jaw.
p = arms[-1][2] - 0.049 * Z
w = group("Hand.-1")
oval(p, 0.051 * X, 0.039 * Y, 0.062 * Z, skin, w, 23, 13)
for i in range(4):
    q = p - 0.044 * Z - 0.024 * (i - 1.5) * X
    w = group(f"Sign.{i}")
    tip = q - (0.084 - 0.007 * abs(i - 1)) * Z + 0.025 * X + 0.017 * F
    arc(
        [
            q + 0.012 * Z,
            q - 0.037 * Z + 0.004 * X,
            tip - 0.006 * X,
            tip + 0.012 * X + 0.007 * F,
        ],
        lambda t: 0.0142 - 0.004 * t,
        w,
        skin,
        13,
        8,
    )
    oval(tip + 0.007 * X + 0.011 * F, 0.008 * X, 0.003 * Y, 0.009 * Z, blush, w, 11, 6)
    arc(
        [
            q + 0.026 * F,
            q + 0.029 * F + 0.037 * Z,
            p + 0.027 * X + 0.018 * F + 0.067 * Z,
        ],
        0.003,
        group("Hand.-1"),
        skin,
        9,
        5,
    )
arc(
    [
        p + 0.013 * X,
        p + 0.04 * X + 0.017 * F,
        p + 0.06 * X + 0.027 * F - 0.017 * Z,
        p + 0.068 * X + 0.031 * F - 0.044 * Z,
    ],
    0.016,
    group("Hand.-1"),
    skin,
    12,
)
p = arms[1][2]
w = group("Hand.1")
oval(
    p + 0.046 * F + 0.035 * X - 0.014 * Z,
    0.063 * X,
    0.082 * Y,
    0.045 * Z,
    skin,
    w,
    21,
    14,
)
arc(
    [
        p + 0.026 * F,
        p + 0.054 * F + 0.029 * Z,
        p + 0.086 * F + 0.061 * Z + 0.033 * X,
        p + 0.113 * F + 0.056 * Z + 0.061 * X,
    ],
    0.017,
    w,
    skin,
    15,
)
oval(
    p + 0.115 * F + 0.068 * Z + 0.061 * X,
    0.009 * X,
    0.01 * Y,
    0.005 * Z,
    blush,
    w,
    9,
    7,
)
for i in range(4):
    q = grip + (0.008 + 0.026 * i) * X - 0.059 * Z
    arc(
        [
            p + (0.019 * i + 0.012) * X + 0.036 * F - 0.024 * Z,
            q - 0.042 * F - 0.003 * Z,
            q + 0.028 * F - 0.009 * Z,
            q + 0.043 * F + 0.013 * Z,
        ],
        lambda t: 0.0159 - 0.004 * t,
        w,
        skin,
        14,
        8,
    )
    oval(q + 0.055 * F + 0.012 * Z, 0.008 * X, 0.004 * Y, 0.009 * Z, blush, w, 10, 6)
for s in sides:
    w = group("Shackle" if s < 0 else "Jaw")

    def jaw(t, v):
        a = pi - t * (pi - 0.327)
        u, r = profile(
            [
                (-1, 0.043),
                (-1, 0.058),
                (-0.813, 0.063),
                (0.827, 0.063),
                (1, 0.057),
                (1, 0.043),
                (-1, 0.043),
            ],
            v,
        )
        return (
            grip + (0.052 + r * cos(a)) * X + s * r * sin(a) * Z + 0.036 * u * F,
            w,
            (t, v),
        )

    grid(36, 18, jaw, iron, s < 0)
    for v in [0.209, 0.613]:
        tube(lambda t: jaw(t, v)[0], 0.003, w, steel, 33, 5)
    block(jaw(1, 0.21)[0] - 0.032 * F, 0.009 * X, 0.034 * Y, 0.009 * Z, w, steel)
    for j in range(6):
        a = 0.461 + 0.234 * j
        v = cos(a) * X + s * sin(a) * Z
        block(
            grip + 0.052 * X + 0.041 * v,
            0.005 * (-sin(a) * X + s * cos(a) * Z),
            0.033 * Y,
            0.006 * v,
            w,
            brass,
        )
w = group("Shackle")
post(grip - 0.046 * F, grip + 0.044 * F, 0.021, w, steel, 21)
post(grip + 0.043 * F, grip + 0.048 * F, 0.014, w, iron, 16)
post(grip + 0.047 * F, grip + 0.053 * F, 0.007, w, brass, 12)
painting.scale(448, 672)
painting.pack()
mesh.finish("Jorem Mortality-Bearer • The Person Allowed to Resign")


counts = dict(Idle=126, Move=44, Attack=106, Hit=29, Victory=159, Yield=89)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    step = float(name == "Move")
    brace = cue(0, 21, 28, 44)
    lift = cue(24, 43, 46, 61)
    show = cue(46, 60, 64, 82)
    settle = cue(67, 78, 87, 104)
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
            - 0.082 * show
            - 0.083 * hit,
            -0.012 * breath
            + 0.053 * brace
            - 0.403 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.082 * show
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
        + 0.153 * step * sin(p)
        - 0.216 * brace
        + 0.682 * lift
        - 0.494 * show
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
            0.073
            + 0.116 * breath
            + 0.579 * brace
            - 0.623 * lift
            + 0.401 * show
            + 0.244 * settle
            + 0.384 * search
            + 0.408 * hit,
        )
        @ Q(
            X,
            -0.023
            + 0.045 * sin(2 * p)
            + 0.412 * brace
            - 0.071 * lift
            - 0.076 * show
            + 0.097 * settle
            - 0.169 * hit
            + 0.241 * back
            + 0.283 * salute
            + 0.466 * bow,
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
    key("Shackle", Q())
    key(
        "Jaw",
        Q(
            Y,
            0.037 * sin(2 * p)
            + 0.094 * brace
            - 0.132 * lift
            + 0.321 * cue(54, 60, 68, 78)
            - 0.119 * salute,
        ),
    )
    for s, (a, k, h) in arms.items():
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
                    0.021 * breath
                    - 0.204 * brace
                    + 0.097 * lift
                    - 0.476 * show
                    + 0.064 * settle
                    - 0.097 * hit
                    - 0.139 * bow
                    - 0.145 * salute
                    + 0.119 * search,
                    0.188 * step * cos(p)
                    - 0.039 * breath
                    - 0.481 * show
                    + 0.211 * lift
                    - 0.149 * brace
                    + 0.108 * hit
                    - 0.15 * search,
                    0.027 * sin(2 * p)
                    + 0.053 * step
                    + 0.227 * brace
                    + 0.516 * lift
                    + 0.144 * show
                    - 0.149 * settle
                    + 0.37 * salute
                    - 0.061 * bow
                    - 0.194 * search,
                )
            )
            rot = (
                Q(
                    Z,
                    -0.056
                    - 0.063 * breath
                    - 0.186 * brace
                    + 0.271 * lift
                    - 0.717 * show
                    + 0.164 * settle
                    - 0.212 * hit
                    - 0.183 * salute,
                )
                @ Q(
                    X,
                    -0.047
                    - 0.071 * breath
                    - 0.322 * brace
                    - 0.571 * lift
                    + 0.195 * show
                    + 0.238 * settle
                    + 0.244 * hit
                    - 0.262 * salute,
                )
                @ Q(
                    Y,
                    -0.203 * breath
                    + 0.281 * brace
                    - 0.424 * lift
                    + 0.684 * show
                    - 0.184 * salute,
                )
            )
        else:
            move = V(
                (
                    0.142 * brace
                    - 0.209 * lift
                    - 0.064 * show
                    + 0.04 * settle
                    + 0.093 * bow
                    + 0.274 * salute,
                    -0.196 * step * cos(p)
                    + 0.033 * breath
                    + 0.238 * show
                    - 0.379 * lift
                    - 0.192 * brace
                    - 0.126 * bow
                    - 0.37 * salute,
                    0.022 * breath
                    + 0.133 * brace
                    + 0.384 * lift
                    + 0.122 * show
                    + 0.059 * settle
                    + 0.493 * salute
                    + 0.092 * bow
                    + 0.246 * hit,
                )
            )
            rot = Q(
                Y,
                -0.106 * breath
                - 0.119 * step
                - 0.471 * lift
                + 0.417 * show
                - 0.202 * hit
                - 0.371 * salute,
            ) @ Q(
                X,
                -0.08
                - 0.463 * brace
                - 1.115 * lift
                - 0.481 * hit
                - 1.918 * salute
                + 0.374 * search,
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
    # Four pulse beats before resignation.
    for i in range(4):
        sign = beat(
            "Victory",
            0.218 + 0.067 * i,
            0.292 + 0.067 * i,
            0.558 + 0.027 * i,
            0.636 + 0.027 * i,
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
