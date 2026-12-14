"""Arden Pike • Orchard Sexton. Blender 4.3 -- model.glb."""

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
    "Arden Pike", bpy.data.armatures.new("Keep the fallen")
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
rng = random.Random(62719)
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
    shoulder = V((s * 0.251, 0, 1.656))
    elbow = V((s * 0.345, -0.039, 1.321))
    wrist = V((-0.427, -0.321, 1.227)) if s < 0 else V((0.441, -0.115, 1.041))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

hub = V((-0.447, -0.394, 1.205))
joint("Spade", hub, hub + 0.19 * Z, "Hand.-1")
rootknot = hub + V((-0.052, 0.009, -0.21))
joint("Rootlets", rootknot, rootknot - 0.27 * Z, "Spade")
joint("Veil", head, head - 0.49 * Z, "Head")
lamp = V((0.232, -0.308, 1.201))
joint("Lantern", lamp, lamp - 0.168 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Orchard linen",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-arden_pike_orchard_sexton.webp",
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


skin = finish("Hands", (0.213, 0.121, 0.084))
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
mm = 0.00051


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -123, 0.1),
    (-270, 59, -109, 74),
    (-242, 108, -77, 116),
    (-207, 142, -52, 151),
    (-173, 149, -27, 179),
    (-121, 151, -11, 205),
    (-79, 167, -6, 211),
    (-41, 176, 2, 219),
    (0, 176, 19, 227),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the sexton’s blunt jaw, high cheekbones and deep temples.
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
    f = -28 * g(x - 113, z + 62, 56, 42) + 22 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 31 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 8 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 24 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 3.1 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 6.2 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 5.9 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 3.8 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Arden. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.567, 0.411, 0.331]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 347 + 0.196 * x
py = 62 - 0.198 * z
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
im = bpy.data.images.new("Arden • weathered cheeks", width=W, height=D)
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


grid(115, 139, lambda u, v: (skull(u, v), H, (v, u)), complexion)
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
                        (0.263 + tint, 0.284 + tint, 0.227 + tint)
                        if r <= 16
                        else (0.626, 0.562, 0.501)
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
    bead(aperture(0.483 - 0.047 * s, 0.687) + F * 0.00047, 0.00129, H, pearl)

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
        z = 33 + 13 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 149 * (u - 0.5)
    z = (
        -160
        - 13.3 * abs(2 * u - 1) ** 2
        + 1.7 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.481, 0.326, 0.271]) + grad * np.array(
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
    lambda t, v: (base(t, v), H, uv(311 + 8 * sin(tau * v), 46 + 31 * t)),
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


# Stiff grey curls tucked behind the ears and the three patches of greying whiskers.
for s in sides:
    for i in range(9):
        pts = []
        for j in range(13):
            t = j / 12
            pts.append(
                head
                + V(
                    (
                        s
                        * (
                            0.012 + 0.108 * sin(t * pi * 0.68) + 0.011 * sin(t * 17 + i)
                        ),
                        -0.109
                        + 0.013 * i
                        - 0.027 * sin(pi * t)
                        + 0.012 * cos(i + t * 14)
                        + 0.087 * t,
                        0.121
                        - 0.222 * t
                        + 0.04 * sin(t * pi)
                        + 0.008 * sin(i + 17 * t),
                    )
                )
            )
        lock(
            pts,
            rand(0.006, 0.013),
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.54) * 2)),
            i in [2, 5],
            6.91,
        )
    for i in range(153):
        x = rand(2, 138)
        z = -219 + 0.0055 * x * x + rand(-32, 23)
        if i < 48:
            x = rand(1, 68)
            z = -126 - 0.0041 * x * x + rand(-9, 13)
        top = facepos(s * x, z, rand(-1, 3.5))
        size = rand(0.009, 0.023)
        end = top + V(
            (s * size * (0.54 if i < 48 else -0.176), rand(-0.01, -0.004), -size)
        )
        arc(
            [top, top.lerp(end, 0.54) + 0.004 * F, end],
            lambda t: 0.00152 * (1 - t**2),
            H,
            rng.choice([sable, sleet, hair, cloud, shadow]),
            6,
            4,
        )
    for j in range(2):
        tube(
            lambda t: facepos(
                s * (41 + 96 * t),
                -21 - j * 8 - (17 + 2 * s) * sin(pi * t) + 3 * sin(7 * t + j) + 5 * t,
                1.7,
            ),
            lambda t: 0.00024 * sin(pi * t),
            H,
            fold,
            21,
            4,
        )
    for i in range(13):
        x = 25 + i * 7
        tube(
            lambda t: facepos(
                s * (x + 28 * t), 30 + sin(i * 0.277) * 9 + 17 * sin(t * 2.77), 3
            ),
            lambda t: 0.00154 * (1 - t),
            H,
            sleet,
            7,
            5,
        )
for j in range(20):
    d = rand(-0.011, 0.018)
    x = rand(-0.029, 0.02)
    arc(
        [
            head + V((x, -0.073, 0.117)),
            head + V((x - 0.015, -0.106, 0.092 + d)),
            head + V((x - 0.036, -0.132, 0.071 + d)),
            head + V((x - 0.031, -0.124, 0.044 + d)),
            head + V((x - 0.052, -0.118, 0.016 + d)),
        ],
        lambda u: 0.0023 * (1 - u),
        H,
        rng.choice([sable, sleet, hair]),
        18,
        4,
    )
for j in range(36):
    x = rand(-119, 119)
    z = rand(-71, -28)
    if abs(x) > 52:
        bead(facepos(x, z, 0.33), rand(0.00037, 0.00126), H, blush)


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
        uv(334 + 16 * sin(tau * v), 388 - 94 * u),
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
        sampled(339, 172, 21, 26),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(308 + 33 * t, 391 + 16 * v)),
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


# Asymmetric slate cloak. One side is cut short to free the spade.
def tails(t, v):
    a = 0.25 + (tau - 0.5) * v
    r = 0.255 + 0.153 * (1 - t) ** 1.5 + 0.017 * sin(a * 15 + 2 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.034) * cos(a) + 0.018,
            0.607 + 0.681 * t + (0.055 * sin(a) + 0.046 * sin(5 * a)) * (1 - t),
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
    lambda t, v: (tails(t, v), tw(t, v), uv(278 + 32 * sin(v * 39), 647 - 188 * t)),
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

felt = finish("Rainfelt", (0.056, 0.038, 0.031))
flax = finish("Sewn flax", (0.383, 0.291, 0.184))
bark = finish("Bark", (0.21, 0.147, 0.094))


# Quilted orchard tabard, offset mend and mantle cut in two uneven layers.
def apron(t, v):
    return V(
        (
            (v - 0.5) * (0.301 + 0.195 * t) + 0.056 * sin(4 * t),
            -0.233 - 0.121 * t - 0.023 * sin(v * 14 + t * 3),
            1.24 - 0.622 * t + 0.027 * (sin(v * 11) + 0.21 * sin(v * 54)) * t**4,
        )
    )


def aw(t):
    return mix("Root", "Hem", ease(t * 2))


grid(33, 29, lambda t, v: (apron(t, v), aw(t), uv(312 + 97 * v, 428 + 259 * t)), panel)
for v in [0, 1]:
    tube(lambda t: apron(t, v), 0.0046, aw, bark, 31)
    stitch(lambda t: apron(t, 0.019 + 0.96 * v) + 0.003 * F, aw, flax, 46, 0.00173)
for u in [0.623, 0.826]:
    stitch(lambda t: apron(u, 0.3 + t * 0.31) + 0.009 * F, aw(u), flax, 13, 0.00191)
for level in range(2):

    def cape(t, v):
        a = tau * v
        r = (
            0.124
            + (0.324 - level * 0.041) * t**0.732
            + 0.012 * sin(a * 21 + t * 2)
            + 0.085 * sin(pi * t) * sin(a) ** 2
        )
        return V(
            (
                r * sin(a),
                -(0.073 + r * 0.497) * cos(a) - 0.018,
                1.734
                - 0.31 * t
                + 0.119 * sin(pi * t) * sin(a) ** 2
                + level * 0.087 * t
                + t**3 * (0.098 * cos(a) + 0.018 * sin(13 * a)),
            )
        )

    grid(
        23,
        81,
        lambda t, v: (
            (cape(t, v), torso, uv(415 + 13 * sin(v * 52), 215 + 68 * t))
            if level
            else (cape(t, v), torso, uv(223 + 14 * sin(v * 47), 256 + 44 * t))
        ),
        panel,
    )
    stitch(lambda v: cape(0.962, v) + 0.012 * Z, torso, hemp, 104, 0.0021)
    tube(lambda v: cape(1, v), 0.003, torso, ash, 113)
    for j in range(123):
        p = cape(1, j / 123)
        arc(
            [p, p - Z * rand(0.006, 0.028) + X * rand(-0.006, 0.006)],
            lambda t: 0.003 * (1 - t),
            torso,
            hemp,
            3,
            4,
        )
for i in range(4):

    def foldneck(t):
        a = t * tau
        return V(
            (
                (0.112 + i * 0.022) * sin(a),
                -(0.139 + i * 0.045) * cos(a) - 0.021,
                1.751 - 0.047 * i - 0.069 * cos(a) + 0.021 * sin(a + i * 3),
            )
        )

    tube(
        foldneck,
        0.032,
        torso,
        panel,
        57,
        10,
        lambda t, v: uv(361 + 16 * sin(t * 24), 188 + 16 * v),
    )


# The veil forms a lined shell from crown to shoulder, opening around the cheek.
def veil(t, v, d=0):
    a = (0.671 + 0.125 * sin(9 * t) + 0.057 * cos(17 * t)) * (
        0.001 + 0.999 * ease(t * 4)
    ) * (1 - 2 * v) + tau * v
    r, z = profile(
        [
            (0.001, 0.178),
            (0.106, 0.157),
            (0.153, 0.116),
            (0.171, 0.044),
            (0.183, -0.075),
            (0.203, -0.164),
            (0.271, -0.248),
            (0.366, -0.258),
            (0.429, -0.349),
            (0.461, -0.43),
        ],
        t,
    )
    r += 0.023 * sin(16 * a + 5 * t) * t + 0.01 * sin(a * 28) * sin(t * pi) + d
    fall = (0.046 * sin(a) - 0.086 * cos(a) + 0.035 * sin(a * 12)) * t**5
    return head + V(
        (
            r * sin(a),
            -(r + 0.023 - 0.110 * t**2) * cos(a) + 0.012,
            z + fall + 0.008 * sin(17 * a + t * 7) * sin(t * pi),
        )
    )


def vw(t):
    return mix("Veil", "Chest", ease((t - 0.35) * 2.31))


grid(
    49,
    96,
    lambda t, v: (veil(t, v), vw(t), uv(273 + 12 * sin(116 * v), 139 + 148 * t)),
    panel,
    True,
)
grid(23, 65, lambda t, v: (veil(t, v, -0.006), vw(t), (v, t)), hemp)
for v in [0, 1, 0.037, 0.963]:
    tube(lambda t: veil(t, v, 0.002), 0.0038 if v in [0, 1] else 0.0023, vw, flax, 66)
    stitch(lambda t: veil(t, v + 0.009 * (1 - 2 * v), 0.004), vw, linen, 68, 0.00168)
for j in range(162):
    u = j / 162
    p = veil(1, u)
    arc(
        [p, p - Z * rand(0.009, 0.051) + X * rand(-0.022, 0.022)],
        lambda t: 0.00188 * (1 - t),
        torso,
        flax,
        4,
        4,
    )
# Pale bracket fungi climb one side of the veil.
for t, v, r in [
    (0.363, 0.976, 0.039),
    (0.47, 0.952, 0.049),
    (0.591, 0.941, 0.057),
    (0.711, 0.961, 0.043),
    (0.855, 0.98, 0.052),
    (0.62, 0.079, 0.048),
    (0.673, 0.067, 0.033),
]:
    c = veil(t, v)
    s = 1 if v < 0.5 else -1
    m = vw(t)
    q = c + r * (0.61 * s * X + 0.569 * F + 0.55 * Z)
    arc([c, q], 0.008, m, flax, 5, 6)
    oval(q, X * r, Y * r * 0.833, Z * r * 0.253, linen, m, 19, 9)
    for i in range(11):
        a = tau * i / 11
        arc(
            [q - 0.006 * Z, q + 0.946 * r * (X * sin(a) + 0.83 * Y * cos(a))],
            0.0019,
            m,
            bark,
            3,
            4,
        )
    oval(q + 0.007 * Z, X * r * 0.76, Y * r * 0.71, Z * r * 0.212, hemp, m, 19, 7)
# Chest ticket on a double cord, patched seed pouch, ties, root lantern.
for s in sides:
    arc(
        [
            V((s * 0.107, -0.214, 1.59)),
            V((s * 0.059, -0.252, 1.531)),
            V((0.018, -0.279, 1.467)),
        ],
        0.006,
        torso,
        bark,
        13,
    )


def shoulder(t, d):
    return (
        path(
            [
                V((0.211, -0.232, 1.629)),
                V((0.054, -0.262, 1.47)),
                V((-0.071, -0.254, 1.281)),
                V((-0.185, -0.198, 1.119)),
                V((-0.258, 0.03, 1.133)),
                V((-0.163, 0.226, 1.284)),
                V((0.122, 0.273, 1.528)),
                V((0.194, 0.163, 1.737)),
            ],
            t,
        )
        + d * X
    )


leather_band(
    shoulder,
    lambda t: mix("Chest", "Root", ease((t - 0.141) * 7) * (1 - ease((t - 0.68) * 9))),
    0.069,
)
buckle(shoulder(0.208, 0), 0.448, torso, 0.032)
tag = V((0.023, -0.284, 1.404))
ring(tag + 0.069 * Z, 0.016 * X, 0.023 * Z, 0.005, torso, brass)
grid(
    12,
    13,
    lambda t, v: (
        tag
        + (v - 0.5) * 0.079 * X
        + (0.119 * (t - 0.5) - 0.019 * (2 * v - 1) ** 4 * t**3) * Z,
        torso,
        uv(367 + 26 * v, 339 - 48 * t),
    ),
    panel,
)
for i in range(2):
    pouch = V((-0.262 + 0.084 * i, -0.231 - 0.092 * i, 0.994))
    oval(
        pouch,
        X * 0.081,
        Y * 0.063,
        Z * 0.117,
        panel,
        waist,
        23,
        13,
        uv(222 + 48 * i, 485),
    )
    ring(pouch + 0.074 * Z, 0.061 * X, 0.044 * Y, 0.009, waist, wood)
    arc(
        [pouch + 0.073 * Z, pouch + 0.19 * Z, pouch + 0.234 * Z + 0.043 * Y],
        0.016,
        waist,
        shadow,
        9,
    )
    ring(pouch + 0.168 * Z + 0.016 * F, 0.015 * X, 0.023 * Z, 0.0037, waist, copper)
w = group("Lantern")
light = finish("Saplight", (0.518, 0.347, 0.171), 0.2, 0.36, 1.466)
l = lamp - 0.178 * Z - 0.036 * Y
arc([lamp + 0.107 * Y, lamp, l], 0.016, w, wood, 4, 8)
oval(l, 0.048 * X, 0.043 * Y, 0.082 * Z, shadow, w, 19, 12)
for i in [-1, 1]:
    p = l + 0.087 * i * Z
    ring(p, 0.061 * X, 0.051 * Y, 0.011, w, copper)
    oval(p, 0.061 * X, 0.051 * Y, 0.009 * Z, brass, w)
    for s in sides:
        arc(
            [
                l + X * 0.039 * s + 0.041 * F * i - Z * 0.087,
                l + X * 0.039 * s + 0.041 * F * i + Z * 0.087,
            ],
            0.005,
            w,
            copper,
            4,
        )
for j in range(9):
    p = l + 0.051 * F + 0.069 * Z
    q = l + 0.051 * F + 0.027 * X * sin(j * 5) - 0.042 * Z
    arc(
        [p, p - 0.064 * Z, p.lerp(q, 0.823) + 0.003 * X * sin(j), q],
        lambda t: 0.0037 * (1 - 0.8 * t),
        w,
        light,
        14,
        4,
    )
# Lines of whip stitch follow a patched section on the darker under-veil.
for i in range(37):
    t = 0.156 + i * 0.0213
    arc(
        [veil(t, 0.962, 0.007), veil(t, 0.957, 0.007), veil(t + 0.006, 0.952, 0.007)],
        0.0019,
        vw(t),
        linen,
        5,
        4,
    )
cap = head + V((0, -0.059, 0.164))
oval(cap, 0.039 * X, 0.02 * Y, 0.018 * Z, hemp, group("Veil"))
ring(cap + 0.013 * F, 0.019 * X, 0.009 * Z, 0.003, group("Veil"), copper)


# Lay the embroidered front strip over both shoulder layers, free of the spade.
def edging(t, v):
    return path(
        [
            veil(0.389, 0.988),
            V((-0.149, -0.192, 1.804)),
            V((-0.173, -0.252, 1.706)),
            V((-0.194, -0.323, 1.632)),
            V((-0.212, -0.331, 1.522)),
            V((-0.204, -0.304, 1.408)),
        ],
        t,
    ) + V(
        (
            (v - 0.5) * (0.084 + 0.084 * t),
            0.016 * sin(10 * v + t * 4),
            0.071 * (v - 0.5) * t + 0.009 * sin(v * 16 + t * 10),
        )
    )


def ew(t):
    return mix("Veil", "Chest", ease(t * 2))


grid(26, 17, lambda t, v: (edging(t, v), ew(t), uv(261 + 35 * v, 136 + 166 * t)), panel)
for v in [0, 0.717, 1]:
    tube(lambda t: edging(t, v) + 0.002 * F, 0.0024, ew, flax, 42)
for i in range(48):
    t = i / 48
    arc(
        [edging(t, 0.648) + 0.005 * F, edging(t, 0.789) + 0.005 * F],
        0.00173,
        ew(t),
        linen,
        3,
        4,
    )
for i in range(23):
    p = edging(1, i / 22)
    arc([p, p - 0.037 * Z * rand(0.21, 1)], 0.0017, torso, bark, 4, 4)
for t in [0.389, 0.613, 0.837]:
    p = edging(t, 0.33)
    oval(p + F * 0.019, 0.034 * X, 0.041 * Y, 0.014 * Z, linen, ew(t), 18, 9)
    oval(p + F * 0.018 + 0.008 * Z, 0.031 * X, 0.035 * Y, 0.012 * Z, hemp, ew(t), 18, 9)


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
        [0.139, 0.142, 0.148, 0.151, 0.134, 0.123, 0.084, 0.072, 0.061],
        lambda u, v: uv(242 + 16 * sin(tau * v), 717 + 104 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(231 + 19 * sin(tau * v), 975 - 107 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (239, 914))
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
        [0.098, 0.104, 0.106, 0.095, 0.107, 0.101, 0.062, 0.051, 0.044],
        lambda u, v: uv(
            236 - 45 * u + 9 * sin(tau * v),
            317 + 89 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (219, 332))
    for i in [0.223, 0.314, 0.524, 0.576, 0.642, 0.695]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(203, 339 if i < 0.55 else 358, 14, 17),
        )
    tube(lambda t: sleeve(0.683, t), 0.021, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    oval(h, 0.042 * X, 0.043 * Y, 0.056 * Z, skin, w, 18, 14)
    if s < 0:
        oval(
            hub + 0.034 * Y - 0.018 * X,
            0.046 * X,
            0.036 * Y,
            0.071 * Z,
            skin,
            w,
            19,
            14,
        )
        for i in range(4):
            q = hub + (0.039 - 0.026 * i) * Z
            arc(
                [
                    q + 0.035 * Y - 0.029 * X,
                    q + 0.017 * Y - 0.047 * X,
                    q - 0.016 * Y - 0.049 * X,
                    q + 0.045 * F - 0.021 * X - 0.008 * Z,
                    q + 0.041 * F + 0.019 * X - 0.013 * Z,
                    q + 0.029 * F + 0.031 * X - 0.009 * Z,
                ],
                lambda t: 0.016 - 0.004 * t,
                w,
                skin,
                13,
                9,
            )
            oval(
                q + 0.04 * F + 0.021 * X - 0.012 * Z,
                0.011 * X,
                0.004 * Y,
                0.009 * Z,
                hemp,
                w,
                10,
                6,
            )
        arc(
            [
                h + 0.018 * Z,
                hub + 0.041 * X + 0.016 * Y + 0.043 * Z,
                hub + 0.049 * X + 0.046 * F + 0.031 * Z,
                hub + 0.029 * X + 0.061 * F + 0.008 * Z,
            ],
            lambda t: 0.024 - 0.011 * t,
            w,
            skin,
            13,
            9,
        )
    else:
        c = h + 0.008 * X - 0.061 * Z + 0.013 * F
        oval(c, 0.037 * X, 0.047 * Y, 0.069 * Z, skin, w, 21, 15)
        for i in range(4):
            p = c + (0.033 - i * 0.022) * F - 0.036 * Z
            q = p - (0.073 + 0.017 * sin(i)) * Z - 0.037 * X
            arc(
                [p, p + 0.016 * X - 0.032 * Z, q + 0.024 * X, q],
                lambda t: 0.014 - 0.005 * t,
                w,
                skin,
                15,
                9,
            )
            oval(q, 0.009 * X, 0.01 * Y, 0.01 * Z, skin, w, 10, 6)
        arc(
            [
                c + 0.025 * Z,
                c + 0.044 * F - 0.017 * X,
                c + 0.061 * F - 0.027 * X - 0.038 * Z,
                c + 0.073 * F - 0.021 * X - 0.069 * Z,
            ],
            lambda t: 0.022 - 0.011 * t,
            w,
            skin,
            13,
            9,
        )


w = group("Spade")
iron = finish("Foundry iron", (0.132, 0.116, 0.101), 0.618, 0.437)


def shaft(z):
    return V((hub.x, hub.y, z))


arc(
    [shaft(0.359), shaft(1.267)],
    0.026,
    w,
    panel,
    24,
    17,
    lambda u, v: uv(151 + 8 * sin(tau * v), 741 - 218 * u),
)
for s in sides:
    arc(
        [
            shaft(1.23),
            shaft(1.301) + 0.036 * s * X,
            shaft(1.346) + 0.066 * s * X,
            shaft(1.426) + 0.068 * s * X,
        ],
        0.012,
        w,
        iron,
        19,
        9,
    )
    bead(shaft(1.421) + 0.071 * s * X, 0.021, w, copper)
arc([shaft(1.421) - 0.073 * X, shaft(1.421) + 0.073 * X], 0.023, w, wood, 5, 12)
for i in range(6):
    ring(shaft(1.421) + X * (i - 2.5) * 0.022, 0.024 * Z, 0.024 * Y, 0.003, w, bark)
for z in [0.447, 0.493, 1.116, 1.24]:
    ring(shaft(z), 0.029 * X, 0.029 * Y, 0.0065, w, iron)
for i in range(16):
    tube(
        lambda t: shaft(0.993 + 0.008 * i + 0.015 * t)
        + 0.03 * (X * sin(t * tau) + F * cos(t * tau)),
        0.006,
        w,
        hemp if i % 3 else wood,
        23,
        5,
    )


# The edge is curved across its width and the scoop folds back at both shoulders.
def scoop(t, v, d=0):
    s = 2 * v - 1
    width = profile([(0.004,), (0.069,), (0.098,), (0.108,), (0.11,), (0.108,)], t)[0]
    return (
        shaft(
            0.0019 + 0.414 * t + 0.028 * t**8 * (1 - abs(s) ** 0.39) + 0.009 * s * s * t
        )
        + X * width * s
        + Y * (d - 0.026 * (1 - s * s) * sin(t * pi))
    )


for d in [0, 0.013]:
    grid(
        34,
        25,
        lambda t, v: (
            scoop(t, v, d),
            w,
            uv(147 + (v * 2 - 1) * 46 * (0.18 + 0.82 * min(1, t * 3)), 993 - 184 * t),
        ),
        panel,
        d > 0,
    )
for v in [0, 1]:
    tube(lambda t: scoop(t, v, 0.005), 0.0035, w, iron, 37)
    bead(scoop(0.951, 0.084 + 0.832 * v) - 0.004 * Y, 0.012, w, copper)
tube(lambda v: scoop(1, v, 0.005), 0.007, w, iron, 31)
arc(
    [shaft(0.328) + 0.026 * F, shaft(0.383) + 0.016 * F, shaft(0.445), shaft(0.503)],
    lambda t: 0.007 + 0.023 * sin(t * 1.75),
    w,
    iron,
    14,
    10,
)


# Veins of the orchard tree chased into the metal.
def chase(t, x):
    return scoop(t, 0.5 + x) + 0.005 * F


tube(
    lambda t: chase(0.831 - 0.663 * t, 0.023 * sin(11 * t)),
    lambda t: 0.0045 * (1 - t),
    w,
    bark,
    18,
)
for i in range(10):
    t = 0.771 - i * 0.049
    s = (-1) ** i
    arc(
        [
            chase(t, 0.023 * sin(11 * (0.831 - t) / 0.663)),
            chase(t - 0.043, 0.131 * s),
            chase(t - 0.118, 0.201 * s),
            chase(t - 0.136, 0.35 * s),
        ],
        lambda t: 0.0027 * (1 - t),
        w,
        bark,
        13,
        4,
    )
arc([shaft(1.05), rootknot, rootknot - 0.004 * Z], 0.009, w, wood, 11)
ring(rootknot, 0.023 * X, 0.027 * Y, 0.007, w, bark)
w = group("Rootlets")
for i in range(14):
    radius = rand(0.031, 0.109)
    theta = i * 2.4
    direction = cos(theta) * X + sin(theta) * F
    length = rand(0.176, 0.346)
    pts = [
        rootknot
        + radius * direction * (t**0.79)
        + V(
            (
                0.012 * sin(12 * t + i) * t - 0.038 * t,
                0.006 * sin(23 * t + i),
                -length * t,
            )
        )
        for t in [k / 8 for k in range(9)]
    ]
    arc(pts, lambda t: 0.009 * (1 - t**1.3), w, rng.choice([flax, hemp, bark]), 22, 7)
    for j in range(4):
        p = pts[3 + j]
        arc(
            [
                p,
                p + 0.027 * direction - 0.024 * Z,
                p + 0.039 * direction - 0.066 * Z,
                p + 0.057 * direction - 0.093 * Z,
            ],
            lambda t: 0.0027 * (1 - t),
            w,
            linen,
            8,
            4,
        )
mesh.finish("Arden Pike • The fallen harvest")
counts = dict(Idle=124, Move=48, Attack=98, Hit=29, Victory=119, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    step = float(name == "Move")
    brace = cue(1, 14, 24, 42)
    lift = cue(11, 33, 35, 50)
    show = cue(35, 50, 54, 82)
    settle = cue(53, 68, 72, 91)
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
            -0.012 * breath + 0.053 * brace - 0.219 * show + 0.071 * hit,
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
        to = h + step * 0.181 * cos(phase) * F + 0.091 * swing**2 * Z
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
        + -0.37 * brace
        + 0.34 * show
        + 0.183 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.361 * show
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
            carry = step * (0.091 + 0.032 * cos(p * 2))
            rise = cue(5, 16, 39, 50)
            elevation = cue(4, 14, 70, 91)
            twist = -0.481 * brace + 0.317 * lift - 0.167 * show + 0.27 * settle
            pitch = (
                -0.166 * step * cos(p)
                - 0.408 * brace
                - 2.276 * lift
                - 0.751 * show
                - 0.312 * settle
                - 0.572 * salute
                - 0.101 * hit
            )
            rotation = Q(Z, twist) @ Q(X, pitch) @ Q(Y, -0.057 * salute)
            dest = hub + V(
                (
                    -0.036 * step
                    - 0.07 * brace
                    - 0.032 * lift
                    + 0.241 * show
                    + 0.016 * settle
                    - 0.13 * salute,
                    -0.086 * step * sin(p)
                    - 0.025 * brace
                    - 0.127 * lift
                    - 0.469 * show
                    - 0.21 * settle
                    - 0.136 * salute
                    + 0.113 * hit,
                    carry
                    + 0.156 * rise
                    + 0.461 * lift
                    - 0.292 * show
                    + 0.021 * settle
                    + 0.297 * salute
                    + 0.132 * hit
                    + 0.089 * elevation,
                )
            )
            move = dest - offset - rotation @ (hub - h) - h
        else:
            move = V(
                (
                    -0.03 * breath
                    - 0.276 * brace
                    - 0.199 * lift
                    + 0.232 * show
                    + 0.077 * settle
                    - 0.113 * salute
                    + 0.112 * hit,
                    -0.136 * step * cos(p)
                    - 0.297 * brace
                    - 0.444 * lift
                    + 0.051 * show
                    - 0.21 * settle
                    - 0.227 * salute
                    - 0.268 * bow,
                    0.052 * step
                    + 0.361 * brace
                    + 0.229 * lift
                    + 0.153 * show
                    + 0.156 * settle
                    + 0.887 * salute
                    + 0.199 * kneel
                    + 0.189 * hit,
                )
            )
            rotation = Q(
                Y, -0.028 * breath + 0.132 * brace - 0.292 * salute + 0.119 * hit
            ) @ Q(
                X,
                -0.166
                - 0.462 * brace
                - 0.592 * lift
                + 0.311 * show
                - 0.114 * salute
                + 0.235 * bow,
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
            key("Spade")
            key(
                "Rootlets",
                Q(
                    X,
                    0.169 * sin(p * 2)
                    + 0.149 * step * cos(p)
                    + 0.56 * rise
                    + 0.607 * lift
                    - 0.23 * show
                    + 0.109 * settle,
                )
                @ Q(Y, 0.091 * breath + 0.169 * lift - 0.239 * show),
            )
    key(
        "Veil",
        Q(
            X,
            0.024 * sin(p * 2)
            + 0.057 * step
            - 0.089 * lift
            + 0.065 * show
            + 0.023 * hit,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            0.057 * breath
            + 0.119 * step * sin(p)
            - 0.179 * lift
            + 0.312 * show
            + 0.067 * salute,
        )
        @ Q(Y, 0.07 * cos(p) + 0.198 * step * cos(p) - 0.161 * show),
    )


bake(rig, tuple(counts.values()), pose)
