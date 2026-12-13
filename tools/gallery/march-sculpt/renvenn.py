"""Ren Venn • Interpreter of last requests. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Ren Venn", bpy.data.armatures.new("Exact Word"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(5172)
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
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.323, -0.041, 1.285))
    wrist = V((-0.164, -0.378, 1.385)) if s < 0 else V((0.249, -0.322, 1.286))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.086 * F - 0.017 * Z
joint("Stylus", rail, rail + 0.14 * Z, "Hand.-1")
joint("Tablet", bail, bail + 0.18 * Z, "Hand.1")
stamp = V((-0.128, -0.431, 1.377))
for j in range(3):
    joint(f"Script.{j}", stamp, stamp + 0.16 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Witness cloth",
    Path(__file__).resolve().parents[3] / "site/infirmary/ren_venn.webp",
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


skin = finish("Hands", (0.168, 0.087, 0.057))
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
mm = 0.000548


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 97, -98, 112),
    (-207, 129, -67, 149),
    (-173, 147, -39, 175),
    (-121, 162, -18, 195),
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


# Adapt the Reed Sisters face loft to the interpreter’s bevelled chin and high cheekbones.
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
    f = -19 * g(x - 113, z + 62, 56, 42) + 14 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ren. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.492, 0.361, 0.286]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 224 + 0.478 * x + 0.043 * z
py = 141 - 0.478 * z - 0.059 * x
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
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ren • weathered cheeks", width=W, height=D)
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
oval(head - 0.198 * Z, 0.074 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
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
                        (0.226 + tint, 0.139 + tint, 0.098 + tint)
                        if r <= 16
                        else (0.478, 0.403, 0.32)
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
    bead(aperture(0.483 - 0.047 * s, 0.731) + F * 0.00047, 0.00112, H, pearl)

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
        z = 37 + 13 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 166 * (u - 0.5)
    z = (
        -160
        - 1.7 * abs(2 * u - 1) ** 2
        + 11 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.406, 0.278, 0.224]) + grad * np.array(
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


for i in range(17):
    a = 0.971 + (tau - 1.942) * (i + 0.5) / 17
    s = 1 if a < pi else -1
    pts = []
    for j in range(10):
        t = j / 9
        alpha = a + 0.143 * sin(t * 12 + i) + 0.24 * t
        q = 0.055 + t * 2.347
        p = head + V(
            (
                0.146 * sin(alpha) * sin(q),
                0.017 - 0.164 * cos(alpha) * sin(q),
                0.158 * cos(q),
            )
        )
        pts.append(p + 0.013 * Z * sin(i + 10 * t))
    lock(
        pts,
        0.019,
        lambda t: mix("Head", f"Lock.{s}", ease((t - 0.51) * 2)),
        False,
        3.38,
    )
# Start the strong silver wave in the same off-centre part as the portrait.
for s in sides:
    for i in range(10):
        d = i * 0.0064
        pts = [
            head
            + V(
                (
                    s * x + 0.024 * max(0, 1 - abs(x) * 7),
                    y + d,
                    z + 0.009 * sin(i * 1.67),
                )
            )
            for x, y, z in [
                (0, -0.113, 0.078),
                (0.037, -0.135, 0.113),
                (0.069, -0.14, 0.118),
                (0.089, -0.137, 0.095),
                (0.103, -0.122, 0.054),
                (0.143, -0.101, 0.019),
                (0.141, -0.071, -0.012),
                (0.122, -0.067, -0.046),
                (0.151, -0.049, -0.091),
                (0.144, -0.032, -0.118),
                (0.105, 0.024, -0.133),
            ]
        ]
        for j, p in enumerate(pts):
            p.x += 0.018 * sin(i * 1.31 + j * 0.963) + 0.011 * s * sin(j * 2.31 + i)
            p.z += 0.014 * sin(i * 0.81 + j * 0.771)
            p.y += 0.012 * cos(i * 0.671 + j * 0.852)
        lock(
            pts,
            0.009 if i < 5 else 0.014,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.38) * 3)),
            s < 0 and i in [0, 2, 4],
            6.8,
        )
    for i in range(45):
        d = rand(-0.016, 0.053)
        arc(
            [
                head
                + V((s * (x + rand(-0.016, 0.016)), y + d, z + rand(-0.016, 0.016)))
                for x, y, z in [
                    (0.01, -0.113, 0.094),
                    (0.066, -0.153, 0.127),
                    (0.108, -0.121, 0.067),
                    (0.156, -0.081, 0.023),
                    (0.136, -0.085, -0.041),
                    (0.158, -0.061, -0.084),
                    (0.117, -0.033, -0.132),
                ]
            ],
            lambda t: 0.00125 * (1 - t * 0.86),
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.38) * 3)),
            rng.choice([sleet, cloud, hair] if s < 0 else [ash, hair]),
            27,
            4,
        )
# A dark underlayer and combed waves bridge the part. Sink both ends
# below the crown, following its curvature to avoid a straight hairline.
oval(head + V((0, 0.003, 0.117)), 0.097 * X, 0.122 * Y, 0.042 * Z, shadow, H, 24, 15)
for i in range(17):
    s = 1 if i % 2 else -1
    x = (i - 8) * 0.0091
    r = rand(0.006, 0.013)
    height = 0.161 - 0.031 * (x / 0.075) ** 2
    pts = [
        head + V((x * 0.68 + 0.014, -0.077, 0.053 + rand(-0.011, 0.006))),
        head + V((x * 0.81 - 0.001, -0.099, 0.099 + rand(-0.009, 0.009))),
        head + V((x - 0.013, -0.079, height - 0.008 + rand(-0.008, 0.007))),
        head + V((x - 0.023, -0.023, height + 0.007 + rand(-0.008, 0.006))),
        head + V((x + 0.012, 0.039, height + 0.002 + rand(-0.005, 0.006))),
        head + V((x + 0.026, 0.097, 0.124 + rand(-0.011, 0.008))),
        head + V((x, 0.106, 0.047 + rand(-0.012, 0.007))),
    ]
    arc(pts, lambda t: r * sin(pi * t) ** 0.52, H, shadow if i % 3 else hair, 31, 8)
    for j in range(3):
        arc(
            [p + r * 0.82 * Z + j * 0.004 * X for p in pts],
            lambda t: 0.00131 * sin(t * pi),
            H,
            ash if i % 4 else sleet,
            24,
            4,
        )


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
        uv(206 + 16 * sin(tau * v), 475 - 108 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(74 + 19 * t, 413 + 16 * v)),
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


# Asymmetric slate cloak. One side is cut short to free the tablet arm.
def tails(t, v):
    a = 0.48 + (tau - 0.96) * v
    r = 0.255 + 0.153 * (1 - t) ** 1.5 + 0.017 * sin(a * 15 + 2 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.034) * cos(a) + 0.018,
            0.397 + 0.891 * t + (0.166 * sin(a) + 0.046 * sin(5 * a)) * (1 - t),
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
    lambda t, v: (tails(t, v), tw(t, v), uv(49 + 22 * sin(v * 39), 495 + 76 * t)),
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
buckle(belt(0.978, 0), 0.01, waist, 0.034)


# Short folded mantle with a broken ring clasp and loose fringe.
def mantle(t, v):
    a = tau * v
    r = 0.119 + 0.259 * sin(t * 1.54) ** 0.83 + 0.012 * sin(16 * a + t)
    return V(
        (
            r * sin(a),
            -(0.124 + 0.16 * t) * cos(a) - 0.008 + 0.016 * sin(7 * a),
            1.745 - 0.24 * t**1.8 + 0.025 * cos(5 * a) + 0.021 * sin(a),
        )
    )


grid(
    21,
    84,
    lambda t, v: (mantle(t, v), torso, uv(172 + 43 * sin(v * 21), 413 + 63 * t)),
    panel,
)
for j in range(6):

    def foldline(v):
        a = tau * v
        return V(
            (
                (0.114 + 0.042 * j) * sin(a),
                -(0.143 + 0.021 * j) * cos(a) - 0.029,
                1.73
                - 0.027 * j
                - 0.075 * cos(a)
                + 0.06 * sin(a + 0.24 * j)
                + 0.011 * sin(3 * a - 0.73 * j),
            )
        )

    tube(
        foldline,
        0.021 + 0.0017 * j,
        torso,
        panel,
        62,
        10,
        sampled(126 + j * 8, 411, 44, 35),
    )
    stitch(lambda t: foldline(t) + 0.027 * Z, torso, ash, 58)
for j in range(108):
    v = j / 108
    p = mantle(1, v)
    tube(
        lambda t: p
        + V(
            (
                0.006 * sin(6 * t + j),
                0.003 * cos(t * 5),
                -(0.031 + 0.014 * sin(j * 2.34)) * t,
            )
        ),
        0.0014,
        torso,
        ash,
        4,
        4,
    )
clasp = V((-0.229, -0.224, 1.602))
oval(clasp, 0.071 * X, 0.036 * Y, 0.072 * Z, tar, torso)
for j in range(2):
    r = 0.048 + 0.008 * j
    ring(clasp + 0.035 * F, r * X, r * Z, 0.003, torso, brass if j else copper, 40)
for j in range(8):
    bead(
        clasp + 0.04 * F + 0.053 * (X * cos(j * pi / 4) + Z * sin(j * pi / 4)),
        0.0041,
        torso,
        brass,
    )
arc(
    [
        clasp + 0.04 * F - 0.057 * X - 0.019 * Z,
        clasp + 0.049 * F + 0.038 * X + 0.035 * Z,
    ],
    0.003,
    torso,
    copper,
)
# Hood folded down over the spine, threaded around the neck.
for i in range(6):
    tube(
        lambda t: V(
            (
                0.167 * cos(pi * t),
                0.07 + 0.203 * sin(pi * t),
                1.703 - 0.03 * i - (0.29 - 0.019 * i) * sin(pi * t),
            )
        ),
        0.035,
        torso,
        panel,
        35,
        8,
        sampled(139, 405, 55, 73),
    )
# A dash, a pair of dots and a long line repeat at the bottom of the hood.
for i in range(15):
    v = 0.295 + 0.41 * i / 14
    p = tails(0.069, v) + 0.009 * Y
    d = (tails(0.071, v + 0.009) - p).normalized()
    arc([p - 0.013 * d, p + 0.009 * d], 0.0017, tw(0.069, v), hemp, 4)
    bead(p + 0.016 * d, 0.0022, tw(0.069, v), brass)
    bead(p + 0.024 * d, 0.0022, tw(0.069, v), brass)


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
        lambda u, v: (boot(u, v), shoe, uv(48 + 15 * sin(tau * v), 521 - u * 53)),
        panel,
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
        [0.098, 0.104, 0.106, 0.095, 0.099, 0.087, 0.091, 0.087, 0.044],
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
        (
            ring(
                q + 0.016 * F + 0.033 * back, X * 0.015, F * 0.015, 0.0025, w, brass, 12
            )
            if j == 1
            else None
        )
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

w = group("Tablet")
wax = finish("Honey wax", (0.463, 0.321, 0.195), rough=0.731)
cut = finish("Incisions", (0.139, 0.058, 0.018))
light = finish("Witness fire", (0.97, 0.567, 0.207), 0.26, 0.39, 1.18)
c = bail - 0.128 * X + 0.066 * Z + 0.023 * Y
ax = 0.128 * X - 0.023 * Z
up = 0.184 * Z + 0.027 * X


def board(u, v):
    return c + ax * (2 * u - 1) + up * (2 * v - 1)


for s in sides:
    grid(
        18,
        25,
        lambda u, v: (board(u, v) + s * Y * 0.014, w, uv(287 + 87 * u, 586 - 75 * v)),
        panel,
        s < 0,
    )
for j in [0, 1]:
    for s in [0, 1]:
        tube(lambda t: board(s, t) if j else board(t, s), 0.019, w, wax, 16, 9)
for j in range(9):
    for i in range(4):
        u = 0.083 + 0.181 * i
        v = 0.861 - 0.074 * j
        tube(
            lambda t: board(u + t * 0.159, v + 0.009 * sin(pi * t * 8 + j)) + 0.016 * F,
            0.0016,
            w,
            cut,
            18,
            4,
        )
for j in range(35):
    u = rand(0.04, 0.93)
    v = rand(0.042, 0.969)
    bead(board(u, v) + 0.014 * F, 0.002, w, wax)
# A wax stylus with a spatulate end and a tapered point.
w = group("Stylus")
d = (0.765 * X - 0.644 * Z).normalized()
arc(
    [rail - 0.148 * d, rail, rail + 0.106 * d, rail + 0.15 * d],
    lambda u: 0.011 * (1 - u**5) + 0.00051,
    w,
    linen,
    14,
    10,
)
for j in [-1, 1]:
    for i in range(4):
        ring(
            rail + j * d * (0.061 + 0.008 * i),
            0.011 * Y,
            0.011 * (0.644 * X + 0.765 * Z),
            0.0015,
            w,
            brass,
        )
# Three lifted strokes reproduce the hesitation marks in a witness deposition.
for j in range(3):
    w = group(f"Script.{j}")

    def stroke(t):
        return stamp + V(
            (
                0.393 * (t - 0.5) + 0.019 * sin(t * 12 + j),
                0.021 * sin(t * tau),
                0.053 * sin(7 * t * pi) + 0.045 * (j - 1),
            )
        )

    tube(stroke, lambda t: 0.005 * sin(pi * t) ** 0.6, w, light, 47, 6)
    for i in range(7):
        p = stroke((i + 0.5) / 7)
        bead(p + 0.037 * Z, 0.008, w, light)
mesh.finish("Ren Venn • The last request")
counts = dict(Idle=114, Move=44, Attack=86, Hit=24, Victory=100, Yield=82)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    step = float(name == "Move")
    brace = cue(1, 15, 22, 41)
    lift = cue(13, 32, 33, 47)
    show = cue(30, 43, 43.01, 69)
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
            - 0.124 * kneel,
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
        + 0.317 * brace
        - 0.392 * show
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
                    0.021 * breath
                    + 0.121 * brace
                    - 0.161 * lift
                    + 0.127 * show
                    - 0.146 * hit,
                    -0.046 * step * cos(p)
                    - 0.08 * brace
                    - 0.092 * lift
                    - 0.231 * show
                    - 0.076 * bow,
                    0.021 * breath
                    + 0.031 * step
                    + 0.088 * brace
                    + 0.285 * lift
                    + 0.126 * show
                    + 0.058 * hit
                    + 0.201 * salute
                    - 0.066 * kneel,
                )
            )
            rotation = Q(
                Y,
                0.024 * breath
                - 0.47 * lift
                + 0.27 * show
                - 0.142 * hit
                - 0.35 * salute,
            ) @ Q(X, 0.141 * step - 0.421 * show + 0.19 * salute + 0.32 * bow)
        else:
            move = V(
                (
                    -0.016 * breath
                    - 0.042 * brace
                    + 0.123 * lift
                    + 0.116 * show
                    - 0.104 * search
                    + 0.042 * hit
                    + 0.045 * kneel,
                    -0.049 * step * cos(p)
                    - 0.01 * breath
                    - 0.11 * lift
                    - 0.116 * show
                    - 0.133 * settle
                    - 0.133 * salute
                    - 0.121 * bow,
                    0.02 * breath
                    + 0.037 * step
                    + 0.084 * brace
                    + 0.079 * lift
                    - 0.09 * show
                    + 0.089 * settle
                    + 0.168 * hit
                    + 0.23 * salute
                    - 0.055 * kneel,
                )
            )
            rotation = Q(
                Y, -0.08 * breath + 0.184 * lift - 0.176 * salute + 0.092 * hit
            ) @ Q(X, -0.17 - 0.29 * brace + 0.051 * show - 0.195 * salute + 0.11 * bow)
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Tablet")
    key("Stylus")
    for j in range(3):
        stroke = cue(24 + j * 3, 36 + j * 2, 45 + j * 2, 54 + j * 2)
        flight = cue(29 + j, 42 + j, 49 + j, 76)
        goal = V(
            (0.046 * (j - 1), -2.168 + 0.064 * abs(j - 1), 1.283 + 0.214 * (j - 1))
        )
        key(
            f"Script.{j}",
            Q(Z, 0.49 * stroke * sin(p + j)),
            (goal - stamp - offset) * flight,
        )
        b = rig.pose.bones[f"Script.{j}"]
        b.scale = (0.0001 + stroke * 1.77,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
