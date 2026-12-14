"""Kell Argo • Steward of the Shared Exhale. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Kell Argo", bpy.data.armatures.new("Ember Gate"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(65193)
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
    elbow = V((s * 0.328, -0.018, 1.319))
    wrist = V((s * 0.413, -0.087, 1.029))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

spindle = V((-0.724, 0.239, 1.618))
loop = spindle + 0.251 * Z
joint("Hanger", spindle, loop, "Root")
joint("Spare", spindle, spindle - 0.611 * Z, "Hanger")
joint("Ribbon", loop, loop - 0.215 * Z, "Hanger")
for s in sides:
    p = spindle + s * 0.171 * X - 0.072 * Z
    joint(f"Empty.{s}", p, p - 0.594 * Z, "Spare")
    c = arms[s][1].lerp(arms[s][2], 0.671)
    joint(f"Dial.{s}", c, c + 0.089 * F, f"Forearm.{s}")
    joint(f"Breath.{s}", chest, chest + 0.168 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Gate wool",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-kell_argo_steward_shared_exhale.webp",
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
    return (x / 647, 1 - y / 1000)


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


skin = finish("Hands", (0.289, 0.158, 0.107))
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
mm = 0.000478


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -123, 0.1),
    (-270, 59, -109, 74),
    (-242, 127, -89, 116),
    (-207, 155, -62, 149),
    (-173, 161, -35, 178),
    (-121, 159, -17, 199),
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


# Adapt the Reed Sisters face loft to the steward’s full square jaw and angular cheekbones.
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
    f = -23 * g(x - 113, z + 62, 56, 42) + 14 * g(x - 132, z + 129, 39, 46)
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


# Fit a separate complexion atlas to Kell. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.627, 0.463, 0.371]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 376 + 0.193 * x
py = 56 - 0.184 * z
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
im = bpy.data.images.new("Kell • weathered cheeks", width=W, height=D)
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
        - 10.6 * abs(2 * u - 1) ** 2
        + 4.1 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.527, 0.334, 0.281]) + grad * np.array(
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
            0.01 - 0.148 * cos(a) * sin(u),
            0.152 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(361 + 12 * sin(tau * v), 46 + 31 * t)),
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
        26,
        7,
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


# Broad grey forelock, windblown above the darker curls at the right temple.
oval(head + 0.103 * Z, 0.093 * X, 0.106 * Y, 0.057 * Z, shadow, H, 19, 12)
for s in sides:
    for i in range(14):
        pts = []
        for k in range(14):
            t = k / 13
            a = 0.68 + i * 0.137 + t * 0.65
            q = 0.16 + 2.239 * t
            p = V(
                (
                    s * 0.148 * sin(q) * sin(a),
                    0.011 - 0.161 * sin(q) * cos(a),
                    0.157 * cos(q),
                )
            )
            p += V(
                (
                    0.014 * cos(16 * t + i * 1.38),
                    0.013 * sin(19 * t + i),
                    0.017 * cos(17 * t + i * 1.31),
                )
            )
            pts.append(head + p)
        lock(
            pts,
            rand(0.009, 0.019),
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.626) * 2)),
            s > 0 and i % 5 == 1,
            7.64,
        )
    for i in range(9):
        d = 0.006 * i
        pts = [
            head
            + V(
                (
                    x * s + 0.013 * sin(i + j),
                    y + d + 0.009 * sin(i + j * 0.74),
                    z + 0.011 * cos(i * 2 + j),
                )
            )
            for j, (x, y, z) in enumerate(
                [
                    (-0.019, -0.09, 0.112),
                    (0.002, -0.122, 0.137),
                    (0.041, -0.132, 0.128),
                    (0.069, -0.129, 0.088),
                    (0.103, -0.104, 0.078),
                    (0.084, -0.111, 0.046),
                    (0.114, -0.093, 0.024),
                    (0.101, -0.076, -0.014),
                    (0.127, -0.046, -0.033),
                    (0.12, -0.027, -0.062),
                ]
            )
        ]
        lock(
            pts,
            0.008,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.5) * 2)),
            s > 0 and i in [0, 2, 4],
            8.212,
        )
    for i in range(50):
        x = rand(5, 41)
        p = facepos(x * s, -124 + rand(-12, 11), 2.9)
        q = facepos(s * rand(79, 107), -161 + rand(-16, 3), 4.1)
        arc(
            [
                p,
                p.lerp(q, 0.35) + 0.01 * F + 0.002 * Z,
                p.lerp(q, 0.71) + 0.008 * F,
                q - 0.007 * Z,
            ],
            lambda t: 0.00216 * (1.091 - t * t),
            H,
            rng.choice([sable, hair, hair, ash, shadow, sleet]),
            9,
            4,
        )
    for i in range(113):
        x = rand(2, 125)
        z = -232 + 0.003 * x * x + rand(-28, 21)
        start = facepos(x * s, z, rand(1, 5))
        arc(
            [
                start,
                start + 0.004 * F - 0.004 * Z,
                start + V((rand(-0.002, 0.002), -0.003, -rand(0.006, 0.014))),
            ],
            lambda t: 0.00134 * (1 - t * 0.841),
            H,
            rng.choice([sleet, ash, whisker, hair]),
            4,
            4,
        )
    for i in range(26):
        x = rand(22, 113)
        tube(
            lambda t: facepos(
                s * (x + t * 22), 35 + 18 * sin(x / 123 * pi) + 9 * sin(pi * t), 3
            ),
            lambda t: 0.00146 * (1 - t),
            H,
            rng.choice([sable, hair, sleet]),
            6,
            4,
        )
for i in range(10):
    dx = 0.0038 * i
    pts = [
        head
        + V(
            (
                x - 0.004 + dx,
                y + 0.004 * cos(j + i),
                z + 0.009 * sin(j * 0.733 + i * 0.591),
            )
        )
        for j, (x, y, z) in enumerate(
            [
                (-0.073, -0.092, 0.092),
                (-0.051, -0.114, 0.123),
                (-0.012, -0.126, 0.097),
                (-0.017, -0.125, 0.074),
                (-0.034, -0.119, 0.065),
                (-0.053, -0.11, 0.042),
                (-0.06, -0.096, 0.047),
            ]
        )
    ]
    lock(pts, 0.0045, H, i in (3, 7), 7.66)
# Knotted curl rows overlap the part down to his nape.
for i in range(7):
    pts = []
    for j in range(12):
        t = j / 11
        a = 0.59 + 2.14 * t
        x = (i - 3) * 0.016 + 0.018 * cos(t * 10 + i * 0.8)
        pts.append(
            head
            + V(
                (
                    x,
                    0.017
                    + (0.171 - 0.49 * abs(x)) * sin(a)
                    + 0.009 * sin(i * 0.9 + 15 * t),
                    0.156 * cos(a) + 0.009 * sin(t * 16 + i * 0.7),
                )
            )
        )
    lock(pts, 0.019, H, i == 2, 9.3)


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
        uv(391 + 8 * sin(tau * v), 331 - 72 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.153 + j * 0.11
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(294 + 18 * t, 262 + 16 * v)),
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


# Asymmetric slate cloak. One side is cut short to free the pendulum.
def tails(t, v):
    a = 0.317 + (tau - 0.634) * v
    r = 0.255 + 0.153 * (1 - t) ** 1.5 + 0.017 * sin(a * 15 + 2 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.034) * cos(a) + 0.018,
            0.507 + 0.781 * t + (0.055 * sin(a) + 0.046 * sin(5 * a)) * (1 - t),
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
    lambda t, v: (tails(t, v), tw(t, v), uv(303 + 18 * sin(v * 39), 632 - 118 * t)),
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

hide = finish("Waxed straps", (0.053, 0.027, 0.015), 0.083, 0.59)
blood = finish("Oxblood", (0.169, 0.024, 0.016))
golden = finish("Worn gold", (0.417, 0.263, 0.117), 0.76, 0.312)
silver = finish("Silvered watch", (0.274, 0.243, 0.212), 0.599, 0.398)
parchment = finish("Ledger paper", (0.582, 0.453, 0.31))


# Slotted brass respirator with raised edge beads and throat grill.
def gorget(t, v):
    a = tau * v
    r = 0.111 + 0.018 * (2 * t - 1) ** 2 + 0.007 * cos(a * 4)
    return head + V(
        (
            r * sin(a),
            -(r + 0.014) * cos(a) - 0.015,
            -0.232 + 0.105 * t - 0.069 * (1 - t) ** 2 * max(0, cos(a)) ** 6,
        )
    )


grid(18, 46, lambda t, v: (gorget(t, v), torso, (v, t)), copper)
for i in [0, 0.086, 0.913, 1]:
    tube(lambda v: gorget(i, v), 0.0047 if i in [0, 1] else 0.0024, torso, golden, 51)
for i in range(7):
    v = (i - 3) * 0.026
    tube(lambda t: gorget(0.174 + 0.583 * t, v) + 0.004 * F, 0.0066, torso, shadow, 11)
    tube(
        lambda t: gorget(0.168 + 0.598 * t, v + 0.012) + 0.008 * F,
        0.0021,
        torso,
        golden,
        11,
    )
for j in range(14):
    bead(gorget(0.233, j / 14), 0.007, torso, golden)
# A navy lapel and an ivory shirt peek out between two overlapping shoulder gussets.
for s in sides:

    def lapel(t, v):
        return path(
            [
                V((0.137 * s, -0.017, 1.709)),
                V((0.171 * s, -0.144, 1.705)),
                V((0.196 * s, -0.224, 1.621)),
                V((0.146 * s, -0.237, 1.486)),
                V((0.089 * s, -0.206, 1.284)),
            ],
            t,
        ) + V(
            (
                s * 0.115 * (v - 0.5) * (1 - t**4),
                -0.024 * sin(v * pi),
                -0.04 * (v - 0.5),
            )
        )

    grid(
        29, 14, lambda t, v: (lapel(t, v), torso, uv(321 + 17 * v, 177 + 79 * t)), panel
    )
    for v in [0, 1]:
        tube(lambda t: lapel(t, v), 0.0034, torso, hide, 24)
        stitch(lambda t: lapel(t, 0.03 + 0.94 * v) + 0.005 * F, torso, hemp, 31)
    arc(
        [
            V((0.092 * s, -0.116, 1.684)),
            V((0.063 * s, -0.196, 1.617)),
            V((0, -0.238, 1.524)),
        ],
        lambda t: 0.021 * (1 - 0.54 * t),
        torso,
        panel,
        12,
        8,
        sampled(353, 174, 13, 19),
    )

    def gusset(t, v):
        a = pi * v
        return V(
            (
                s * (0.106 + (0.168 + 0.11 * t + 0.041 * sin(t * pi)) * sin(a)),
                (0.167 + 0.039 * t) * cos(a) - 0.018,
                1.761 - 0.244 * t + 0.012 * sin(pi * t) * sin(a) - 0.061 * abs(cos(a)),
            )
        )

    grid(
        21,
        29,
        lambda t, v: (gusset(t, v), torso, uv(245 + 34 * v, 181 + 59 * t)),
        panel,
        s < 0,
    )
    tube(lambda v: gusset(1, v), 0.0041, torso, hide, 29)
    stitch(lambda v: gusset(0.953, v), torso, hemp, 51)


def harness(t, d):
    return (
        path(
            [
                V((-0.225, 0.184, 1.603)),
                V((-0.244, -0.019, 1.746)),
                V((-0.218, -0.183, 1.643)),
                V((-0.141, -0.254, 1.451)),
                V((-0.084, -0.263, 1.259)),
                V((-0.059, -0.297, 1.119)),
            ],
            t,
        )
        + X * d
    )


leather_band(harness, lambda t: mix("Chest", "Root", ease((t - 0.621) * 4)), 0.061)
for i in [0.521, 0.797]:
    buckle(harness(i, 0) + 0.007 * F, -0.261, torso if i < 0.618 else waist, 0.029)


def cog(c, r, w, u=X, v=Z):
    ring(c, r * u, r * v, r * 0.19, w, golden, 26, 6)
    for i in range(9):
        a = i * tau / 9
        d = u * sin(a) + v * cos(a)
        arc([c + d * r, c + d * r * 1.324], r * 0.134, w, golden, 3, 4)


# Bound ledger, gear crest and pen set.
book = V((0.194, -0.241, 1.115))


def leaf(t, v, d):
    return book + V(
        ((v - 0.5) * 0.192 + 0.041 * (1 - t), d, 0.28 * (t - 0.5) - 0.037 * (v - 0.5))
    )


for d in [-0.046, 0.041]:
    grid(
        14,
        19,
        lambda t, v: (leaf(t, v, d), waist, uv(439 + 51 * v, 481 - 77 * t)),
        panel,
    )
    for i in [0, 1]:
        tube(lambda u: leaf(i, u, d), 0.005, waist, hide, 19)
        tube(lambda u: leaf(u, i, d), 0.005, waist, hide, 16)
for j in [0, 1]:
    grid(11, 18, lambda t, v: (leaf(j, v, 0.078 * (t - 0.5)), waist, (v, t)), parchment)
    grid(
        12,
        17,
        lambda t, v: (leaf(v, j, 0.078 * (t - 0.5)), waist, (v, t)),
        parchment if j else wood,
    )
cog(leaf(0.667, 0.5, -0.051), 0.031, waist)
for j in range(3):
    arc(
        [leaf(0.036, -0.084 * j, -0.041), leaf(1.031, -0.084 * j, -0.041)],
        0.008,
        waist,
        wood if j != 1 else copper,
        4,
        8,
    )
    bead(leaf(1.029, -0.084 * j, -0.041), 0.01, waist, golden)


# Embroidered sash and keyring.
def sash(t, v):
    return V(
        (
            -0.022 + (v - 0.5) * 0.147 - 0.029 * t,
            -0.266 - 0.137 * t + 0.011 * sin(v * 11 + 3 * t),
            1.217 - 0.539 * t - 0.044 * v * t,
        )
    )


grid(
    28,
    21,
    lambda t, v: (
        sash(t, v),
        mix("Root", "Hem", ease(t * 2)),
        uv(338 + 54 * v, 419 + 163 * t),
    ),
    panel,
)
cog(sash(0.821, 0.5) + 0.012 * F, 0.038, group("Hem"))
for i in range(26):
    p = sash(1, i / 25)
    arc([p, p - Z * rand(0.027, 0.063) + 0.007 * X], 0.0022, group("Hem"), hemp, 5, 4)
p = V((-0.187, -0.247, 1.21))
ring(p, 0.026 * X, 0.037 * Z, 0.005, waist, golden)
for i in range(4):
    q = p - 0.052 * Z + X * (i - 1.5) * 0.017
    ring(q, 0.009 * X, 0.016 * Z, 0.004, waist, copper, 13)
    a = q - 0.097 * Z + X * (i - 1.5) * 0.019
    arc([q, a], 0.005, waist, brass, 6)
    arc([a, a + 0.018 * X], 0.005, waist, golden, 4)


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
            + 0.004 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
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
        lambda u, v: uv(261 + 21 * sin(tau * v), 716 + 133 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(232 + 21 * sin(tau * v), 965 - 102 * u)),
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
        [0.098, 0.104, 0.106, 0.095, 0.086, 0.067, 0.057, 0.046, 0.044],
        lambda u, v: uv(
            256 - 32 * u + 11 * sin(tau * v),
            242 + 157 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (272, 238))
    for i in [0.223, 0.314, 0.524, 0.576, 0.642, 0.695]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(215, 299 if i < 0.55 else 319, 14, 17),
        )
    tube(lambda t: sleeve(0.654, t), 0.014, sw(0.926), tar, 34)

    for u in [0.693, 0.734, 0.797]:
        tube(lambda t: leg(u + 0.016 * sin(t * tau), t), 0.0089, lw(u), hide, 24)
    for u in [0.546, 0.604, 0.661]:
        tube(
            lambda t: sleeve(u + 0.016 * sin(t * 14), t),
            0.018,
            sw(u),
            panel,
            28,
            7,
            sampled(222, 309, 21, 13),
        )
    for u in [0.794, 0.832, 0.941, 0.972]:
        tube(lambda t: sleeve(u, t), 0.0083, sw(u), copper, 24, 7)
    grid(
        11,
        27,
        lambda t, v: (
            sleeve(0.801 + 0.163 * t, v)
            + 0.007
            * (
                sleeve(0.801 + 0.163 * t, v) - path([a, k, h], 0.801 + t * 0.163)
            ).normalized(),
            group(lower),
            (v, t),
        ),
        hide,
    )
    axis = V((s * 0.012, -0.081, 0.013))
    c = k.lerp(h, 0.671) + axis
    w = group(lower)
    oval(c, 0.061 * X, 0.014 * Y, 0.061 * Z, golden, w, 22, 13)
    oval(c + 0.011 * F, 0.052 * X, 0.012 * Y, 0.052 * Z, parchment, w, 22, 13)
    ring(c + 0.017 * F, 0.053 * X, 0.053 * Z, 0.0057, w, copper)
    for j in range(12):
        direction = X * sin(j * tau / 12) + Z * cos(j * tau / 12)
        arc(
            [c + 0.024 * F + 0.04 * direction, c + 0.024 * F + 0.047 * direction],
            0.0017,
            w,
            shadow,
            3,
            4,
        )
    arc(
        [c + 0.024 * F - 0.036 * Z, c + 0.024 * F + 0.039 * Z],
        0.0024,
        group(f"Dial.{s}"),
        blood,
        5,
    )
    bead(c + 0.026 * F, 0.006, w, golden)
    w = group(f"Hand.{s}")
    b = h - 0.049 * Z - 0.003 * Y
    oval(h, 0.047 * X, 0.046 * Y, 0.053 * Z, skin, w, 16, 12)
    oval(b, 0.037 * X, 0.048 * Y, 0.07 * Z, skin, w, 19, 15)
    for j in range(4):
        p = b + F * (0.036 - j * 0.023) - 0.041 * Z
        q = p - Z * (0.076 + 0.017 * sin(j)) - 0.027 * X * s
        arc(
            [p, p - 0.034 * Z + 0.009 * X * s, q + 0.017 * X * s + 0.011 * Z, q],
            lambda t: 0.014 - 0.005 * t,
            w,
            skin,
            14,
            9,
        )
        bead(q, 0.009, w, skin)
        bead(p + 0.009 * X * s, 0.013, w, skin)
        oval(
            q + 0.006 * X * s + 0.008 * Z,
            X * 0.004,
            Y * 0.006,
            Z * 0.009,
            hemp,
            w,
            10,
            7,
        )
    arc(
        [
            b + 0.026 * Z,
            b + 0.041 * F - 0.018 * X * s,
            b + 0.051 * F - 0.032 * X * s - 0.032 * Z,
            b + 0.049 * F - 0.037 * X * s - 0.056 * Z,
        ],
        lambda t: 0.021 - 0.009 * t,
        w,
        skin,
        15,
        8,
    )


# The spare hangs off a padded brass horizontal yoke fixed to the pack.
w = group("Root")
arc(
    [
        V((0.172, 0.161, 1.461)),
        V((0, 0.221, 1.524)),
        V((-0.318, 0.206, 1.594)),
        spindle,
    ],
    0.031,
    w,
    hide,
    21,
    10,
)
for j in range(5):
    p = spindle + (j + 1) * 0.093 * X
    ring(p, 0.038 * Y, 0.038 * Z, 0.006, w, golden)
arc(
    [V((-0.061, 0.198, 1.191)), V((-0.218, 0.228, 1.381)), V((-0.428, 0.21, 1.593))],
    0.018,
    w,
    copper,
    11,
    9,
)
w = group("Hanger")


def pole(z):
    return V((spindle.x, spindle.y, z))


arc(
    [pole(0.169), loop],
    0.018,
    w,
    panel,
    27,
    11,
    lambda u, v: uv(180 + 6 * sin(v * tau), 934 - 192 * u),
)
for z in [0.192, 0.219, 0.308, 0.631, 1.247, 1.667, 1.731, 1.832]:
    ring(pole(z), X * 0.023, Y * 0.023, 0.0055, w, copper)
ring(loop, 0.049 * X, 0.051 * Z, 0.009, w, golden, 29, 9)
bead(loop - 0.041 * X - 0.041 * Z, 0.023, w, blood)
# A hollow garment with two independent dangling sleeves. Its open front
# and rolled neck let the hanger show through the fabric.
w = group("Spare")
arc(
    [
        spindle - 0.168 * X - 0.07 * Z,
        spindle + 0.079 * Z,
        spindle + 0.168 * X - 0.07 * Z,
    ],
    0.014,
    w,
    wood,
    17,
)


def other(t, v, d=0):
    a = 0.231 + 0.09 * t + (tau - 0.462 - 0.18 * t) * v
    r, z = profile(
        [
            (0.074, 0.082),
            (0.112, 0.047),
            (0.191, -0.061),
            (0.196, -0.149),
            (0.162, -0.346),
            (0.17, -0.588),
            (0.18, -0.743),
            (0.192, -0.963),
            (0.217, -1.131),
        ],
        t,
    )
    r += d + 0.014 * t * sin(18 * a + t * 5)
    return spindle + V(
        (
            r * sin(a),
            -(r * 0.594 + 0.034) * cos(a),
            z + 0.044 * t * t * sin(a * 3) + 0.022 * (1 - t) ** 4 * cos(a),
        )
    )


grid(
    44,
    69,
    lambda t, v: (other(t, v), w, uv(124 + 21 * sin(v * 32), 232 + 364 * t)),
    panel,
    True,
)
grid(
    21,
    34,
    lambda t, v: (other(t, v, -0.013), w, uv(98 + 17 * sin(v * 44), 534 + 127 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: other(t, v), 0.005, w, hemp, 54)
    stitch(lambda t: other(t, 0.013 + 0.974 * v) + 0.004 * F, w, linen, 91)
for i in [0, 0.051, 0.996]:
    tube(lambda v: other(i, v), 0.006, w, hemp, 54)
for j in [0, 1]:
    tube(lambda v: other(0.413 + 0.022 * j, v, 0.011), 0.014, w, hide, 54)
buckle(other(0.422, 0.89, 0.021), 0.058, w, 0.024)
for i in range(7):
    p = other(0.217 + 0.079 * i, 0.017, 0.003)
    bead(p, 0.008, w, copper)
for s in sides:
    shoulder = spindle + s * 0.171 * X - 0.072 * Z
    arm = f"Empty.{s}"

    def slack(t, v):
        a = tau * v
        r = 0.077 + 0.008 * sin(7 * a + 9 * t) - 0.014 * t
        q = V(
            (
                s * 0.107 * sin(t * 2.671),
                (0.119 if s > 0 else -0.187) * sin(t * 1.728),
                -0.609 * t + 0.039 * cos(t * pi),
            )
        )
        return shoulder + q + V((r * sin(a), r * cos(a), 0.012 * sin(a * 3 + t * 12)))

    def mw(t):
        return mix("Spare", arm, ease(t * 4))

    grid(
        29,
        22,
        lambda t, v: (slack(t, v), mw(t), uv(81 + 16 * sin(tau * v), 291 + 188 * t)),
        panel,
    )
    for t in [0.043, 0.326, 0.885, 1.0]:
        tube(lambda v: slack(t, v), 0.011 if t > 0.88 else 0.004, mw(t), hemp, 26)
    grid(
        8,
        25,
        lambda t, v: (
            slack(0.9 + 0.1 * t, v)
            - (0.012 - 0.012 * t) * V((sin(tau * v), cos(tau * v), 0)),
            group(arm),
            (v, t),
        ),
        shadow,
    )
    oval(shoulder, 0.078 * X, 0.084 * Y, 0.086 * Z, panel, w, 18, 12, uv(113, 329))
    stitch(lambda t: slack(t, 0.49) + 0.003 * F, mw, linen, 43)
# The red ribbon on the ring streams behind the motion.
w = group("Ribbon")
for s in sides:

    def pennant(t, v):
        return (
            loop
            - 0.041 * (X + Z)
            + V(
                (
                    -0.136 * t
                    + 0.024 * sin(7 * t) * t
                    + s * 0.031 * t
                    + 0.043 * (v - 0.5),
                    -0.063 * t + 0.018 * sin(t * 7 + v * 2),
                    -0.213 * t - 0.039 * s * t + 0.013 * abs(v - 0.5) * t,
                )
            )
        )

    grid(21, 9, lambda t, v: (pennant(t, v), w, uv(119 + 11 * v, 163 + 37 * t)), panel)
    tube(lambda t: pennant(t, 0.97), 0.002, w, blood, 18)
# Two pulses converge on one point as the hands turn together.
glow = finish("Shared breath", (0.497, 0.826, 0.857), 0.29, 0.349, 1.213)
for s in sides:
    w = group(f"Breath.{s}")
    ring(chest, 0.319 * X, 0.313 * Z, 0.007, w, glow, 44)
    for i in range(12):
        a = tau * i / 12
        q = X * sin(a) + Z * cos(a)
        arc([chest + q * 0.289, chest + q * 0.346], 0.006, w, glow, 3)
    arc([chest - 0.247 * Z, chest + 0.233 * Z], 0.008, w, glow, 6)
    bead(chest, 0.017, w, glow)
mesh.finish("Kell Argo • The Shared Exhale")


counts = dict(Idle=114, Move=44, Attack=94, Hit=27, Victory=109, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    brace = cue(1, 14, 18, 34)
    lift = cue(9, 27, 29, 45)
    show = cue(29, 42, 49, 77)
    settle = cue(44, 61, 66, 87)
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
            -0.012 * breath + 0.053 * brace - 0.155 * show + 0.071 * hit,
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
        + -0.163 * brace
        + 0.094 * show
        + 0.16 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.208 * show
        - 0.334 * hit
        + 0.166 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.061
            - 0.15 * breath
            + 0.126 * brace
            - 0.178 * show
            - 0.16 * lift
            - 0.628 * search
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
        shift = (-0.088 if s > 0 else 0.099) * step * cos(p)
        advance = cue(27 + 4 * s, 41 + 3 * s, 48 + 3 * s, 76 + 4 * s)
        move = V(
            (
                s
                * (
                    0.014 * breath
                    - 0.188 * brace
                    - 0.263 * lift
                    - 0.211 * advance
                    + 0.048 * settle
                    - 0.116 * salute
                    - 0.096 * bow
                    + 0.013 * hit
                ),
                shift
                - 0.144 * brace
                - 0.296 * lift
                - 0.643 * advance
                - 0.137 * settle
                - 0.274 * salute
                - 0.133 * hit
                - 0.268 * bow,
                0.038 * step
                + 0.318 * brace
                + 0.521 * lift
                + 0.492 * advance
                + 0.046 * settle
                + 0.309 * hit
                + 0.532 * salute
                + 0.199 * bow,
            )
        )
        rotation = Q(Z, -s * (0.481 + 0.317 * step + 0.673 * advance)) @ Q(
            X,
            -0.688 * brace
            - 1.403 * lift
            - 1.74 * advance
            - 0.82 * salute
            - 0.353 * hit
            - 0.268 * bow,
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
        key(
            f"Dial.{s}",
            Q(
                Y,
                s
                * (
                    0.373 * breath
                    + 0.077 * step
                    + 2 * pi * (show + lift)
                    + 0.719 * hit
                    + 3.25 * salute
                ),
            ),
        )
        # At the crest of the gesture the two clock faces expand out of the wrists.
        flight = cue(37 + 2 * s, 54, 67, 87)
        expansion = cue(34 + 2 * s, 49, 57, 68)
        home = start + bottom @ (h - k) + top @ (k - a) + offset
        goal = V((0.146 * s, -2.246, 1.189))
        q = home.lerp(goal, flight) + Z * 0.133 * sin(flight * pi)
        key(f"Breath.{s}", Q(Y, s * 2 * p), q - chest - offset)
        b = rig.pose.bones[f"Breath.{s}"]
        b.scale = (0.0001 + expansion,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    key(
        "Hanger",
        Q(Y, 0.021 * breath + 0.037 * step - 0.029 * show)
        @ Q(X, 0.029 * sin(p) + 0.069 * step * cos(p) + 0.149 * hit - 0.067 * lift),
    )
    key(
        "Spare",
        Q(
            Z,
            -0.122 * breath
            + 0.125 * step * cos(p)
            + 0.194 * show
            - 0.114 * hit
            + 0.119 * search,
        )
        @ Q(Y, 0.021 + 0.017 * cos(p) + 0.044 * step + 0.041 * show),
    )
    for s in sides:
        key(
            f"Empty.{s}",
            Q(
                X,
                0.039 * sin(p + s)
                + 0.19 * step * cos(p + s)
                - (0.441 if s < 0 else -0.11) * lift
                + 0.212 * settle
                + 0.076 * hit,
            )
            @ Q(
                Y,
                0.036 * breath
                + 0.078 * step * sin(p)
                + (0.417 if s < 0 else -0.042) * show,
            ),
        )
    key(
        "Ribbon",
        Q(X, 0.153 * sin(p * 2) + 0.253 * step + 0.38 * hit - 0.492 * show)
        @ Q(Y, 0.119 * cos(p) - 0.226 * step + 0.161 * lift),
    )


bake(rig, tuple(counts.values()), pose)
