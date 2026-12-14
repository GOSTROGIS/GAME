"""Sera Dusk • Grave Tithe. Blender 4.3 -- model.glb."""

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
    "Sera Dusk", bpy.data.armatures.new("The last collector")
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
rng = random.Random(62461)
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
    elbow = V((s * 0.315, -0.047, 1.32))
    wrist = V((s * 0.409, -0.136, 1.111))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

joints = {}
for s in sides:
    joint(
        f"Back.{s}",
        chest + 0.146 * s * X + 0.131 * Y,
        chest + 0.193 * s * X + 0.199 * Y - 0.619 * Z,
        "Root",
    )
    wrist = arms[s][-1]
    for j in range(5):
        a = wrist + V(
            (
                s * (0.006 - 0.002 * j),
                -0.03 + 0.021 * j,
                -0.091 + 0.004 * (1.5 - j) ** 2,
            )
        )
        if j == 4:
            a = wrist + V((-0.021 * s, -0.025, -0.037))
        b = a + V((-0.011 * s, (j - 1) * 0.006, -[0.046, 0.05, 0.047, 0.039, 0.053][j]))
        if j == 4:
            b += V((-0.006 * s, -0.022, 0))
        c = b + V((-0.019 * s, 0.004, -[0.032, 0.037, 0.035, 0.029, 0.038][j]))
        if j == 4:
            c = b + V((0.004 * s, -0.009, -0.038))
        joints[s, j] = a, b, c
        joint(f"Finger.{s}.{j}", a, b, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", b, c, f"Finger.{s}.{j}")
chain = V((0.047, -0.32, 1.196))
joint("Chain", chain, chain - 0.104 * Z, "Root")
for j in [0, 1]:
    p = chain - 0.082 * Z + 0.029 * (2 * j - 1) * X
    joint(f"Tally.{j}", p, p - 0.091 * Z, "Chain")
p = V((-0.204, -0.272, 1.257))
joint("Scope", p, p + 0.132 * Z, "Root")
for j in range(3):
    joint(f"Writ.{j}", chain, chain + 0.091 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Tithe black",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/grave-tithe/sera-dusk-v1.png",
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
eye = finish("Umber iris", (0.065, 0.059, 0.023), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 666.667, 1 - y / 1000)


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


skin = finish("Hands", (0.283, 0.167, 0.122))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.006, 0.004, 0.004))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.212, 0.166, 0.135))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000497


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 59, -132, 74),
    (-242, 94, -103, 112),
    (-207, 126, -71, 149),
    (-173, 143, -43, 175),
    (-121, 164, -18, 195),
    (-79, 166, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 166, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the collector’s narrow chin and high cheekbones.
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
    f = -21 * g(x - 113, z + 62, 56, 42) + 18 * g(x - 132, z + 129, 39, 46)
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
    f += 0.7 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.4 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Sera. Fine pores and liver spots wrap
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
        0.018
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.607, 0.442, 0.363]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 516 + 0.306 * x
py = 142 - 0.305 * z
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
pix[:, :, :3] += gate[:, :, None] * 0.48 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Sera • weathered cheeks", width=W, height=D)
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


grid(118, 142, lambda u, v: (skull(u, v), H, (v, u)), complexion)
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
            dx = (u - (0.468 if s < 0 else 0.498)) * 86
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (
                u - (0.468 if s < 0 else 0.498)
            )
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.31
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.214 + tint, 0.118 + tint, 0.044 + tint)
                        if r <= 16
                        else (0.656, 0.553, 0.483)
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
    bead(aperture(0.483 - 0.047 * s, 0.69) + F * 0.00047, 0.00116, H, pearl)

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
        z = 31 + 18 * sin(i * pi / 23) + s * 1 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00201 * (1.1 - t),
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
    oval(ear, 0.019 * X, 0.016 * Y, 0.033 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0042, H, blush)


def mouth(u, v, k):
    x = 156 * (u - 0.5)
    z = (
        -160
        - 5.8 * abs(2 * u - 1) ** 2
        + -4 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((2 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((16 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.508, 0.336, 0.29]) + grad * np.array(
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
ash = finish("Smoked wool", (0.022, 0.017, 0.019))
hemp = finish("Waxed cotton", (0.139, 0.105, 0.078))
cloud = finish("Silver wave", (0.334, 0.279, 0.245))
shadow = finish("Natural umber", (0.008, 0.005, 0.007))
sleet = finish("Lowlight", (0.036, 0.025, 0.019))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (1.021 + 1.398 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.106 * sin(a) * sin(u),
            0.017 - 0.14 * cos(a) * sin(u),
            0.147 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(328 + 11 * sin(tau * v), 36 + 13 * t)),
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
    for k in range(4):
        ang = tau * k / 4
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            21,
            3,
        )


# A high part sweeps to the nape. Narrow loose locks move at either temple.
for i in range(20):
    s = -1 if i < 10 else 1
    d = i % 10
    pts = []
    for j in range(11):
        t = j / 10
        a = 0.621 + 0.026 * d + 1.822 * t
        theta = 0.495 + t * 1.982
        pts.append(
            head
            + V(
                (
                    0.011
                    - 0.019 * t
                    + s * (0.012 + 0.008 * d) * sin(theta)
                    + 0.012 * sin(t * 7 + i),
                    -0.119 * cos(theta) - 0.011 * sin(theta * 2) + 0.003 * d,
                    0.156 * sin(a)
                    - 0.009 * t
                    + 0.007 * sin(9 * t + i)
                    - 0.00044 * d * d,
                )
            )
        )
    lock(pts, 0.011, H, False, 3.6)
for s in sides:
    for i in range(12):
        d = i * 0.006
        pts = [
            head
            + V(
                (
                    s * x + 0.017 * (1 - t / 8) + 0.009 * sin(1.63 * i + t),
                    y + d,
                    z + 0.011 * cos(i + 1.61 * t),
                )
            )
            for t, (x, y, z) in enumerate(
                [
                    (-0.013, -0.084, 0.081),
                    (0.034, -0.116, 0.114),
                    (0.067, -0.106, 0.106),
                    (0.094, -0.087, 0.064),
                    (0.104, -0.041, 0.031),
                    (0.102, 0.027, 0.021),
                    (0.086, 0.093, -0.016),
                    (0.042, 0.119, -0.069),
                    (0.002, 0.112, -0.097),
                ]
            )
        ]
        lock(pts, 0.007 + 0.0019 * sin(i), H, False, 4.892)
    for i in range(19):
        d = rand(-0.007, 0.021)
        arc(
            [
                head + V((x * s + rand(-0.009, 0.009), y + d, z + rand(-0.011, 0.011)))
                for x, y, z in [
                    (0.059, -0.097, 0.111),
                    (0.091, -0.085, 0.062),
                    (0.094, -0.073, 0.009),
                    (0.087, -0.091, -0.049),
                    (0.101, -0.069, -0.098),
                    (0.093, -0.059, -0.138),
                ]
            ],
            lambda t: 0.0016 * (1 - t**2),
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.31) * 2)),
            rng.choice([hair, sable, sleet]),
            25,
            4,
        )
for j in range(16):
    a = j * tau / 16
    p = head + 0.137 * Y - 0.063 * Z
    arc(
        [
            p
            + V(
                (
                    0.069 * cos(a + t * 2) * sin(t * pi),
                    0.091 * t,
                    0.067 * sin(a + t * 2) * sin(t * pi),
                )
            )
            for t in [k / 10 for k in range(11)]
        ],
        0.014,
        H,
        rng.choice([shadow, hair, sable]),
        17,
        7,
    )
# Loose curls break the brow line and curl around the ear.
for s in sides:
    for i in range(21):
        d = rand(-0.016, 0.021)
        pts = [
            head
            + V(
                (
                    s * (x + d * 0.671) + 0.004 * sin(i * 2.91 + j),
                    y + 0.01 * sin(1.257 * i + j),
                    z + d,
                )
            )
            for j, (x, y, z) in enumerate(
                [
                    (0.016, -0.086, 0.12),
                    (0.047, -0.139, 0.119),
                    (0.069, -0.128, 0.093),
                    (0.083, -0.107, 0.054),
                    (0.092, -0.097, 0.026),
                    (0.079, -0.099, -0.019),
                    (0.088, -0.078, -0.061),
                ]
            )
        ]
        if s > 0:
            pts = [p + Y * 0.021 + Z * 0.017 for p in pts]
        arc(
            pts,
            lambda t: 0.0027 * (1 - t**1.41),
            H,
            rng.choice([shadow, hair, sable, ash]),
            22,
            4,
        )
    for i in range(11):
        arc(
            [
                head
                + V(
                    (
                        s * x + rand(-0.009, 0.009),
                        y + rand(-0.008, 0.008),
                        z + rand(-0.006, 0.006),
                    )
                )
                for x, y, z in [
                    (0.069, -0.093, 0.088),
                    (0.096, -0.066, 0.057),
                    (0.11, -0.02, 0.02),
                    (0.109, 0.037, 0.008),
                    (0.092, 0.063, -0.017),
                    (0.071, 0.082, -0.073),
                ]
            ],
            lambda t: 0.0027 * (1 - t**1.41),
            H,
            rng.choice([shadow, hair, ash]),
            19,
            4,
        )
for s in sides:
    for i in range(17):
        a = rand(-0.011, 0.014)
        pts = [
            head
            + V((s * x + 0.007 * sin(i * 2.75 + j), y + 0.008 * sin(i + j * 2), z + a))
            for j, (x, y, z) in enumerate(
                [
                    (0.009, -0.046, 0.143),
                    (0.019, -0.098, 0.134),
                    (0.058, -0.122, 0.112),
                    (0.099, -0.089, 0.087),
                    (0.104, -0.038, 0.047),
                    (0.092, 0.009, -0.007),
                    (0.104, 0.04, -0.047),
                ]
            )
        ]
        arc(
            pts,
            lambda t: 0.00141 * (1 - t**3),
            H,
            rng.choice([ash, sable, shadow]),
            25,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.241, 0.176, 0.904),
            (0.213, 0.149, 1.087),
            (0.174, 0.127, 1.279),
            (0.187, 0.149, 1.411),
            (0.221, 0.182, 1.519),
            (0.225, 0.141, 1.608),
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
        uv(313 + 12 * sin(tau * v), 359 - 101 * u),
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
        sampled(347, 166, 21, 26),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(326 + 26 * t, 367 + 16 * v)),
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


crimson = finish("Cordovan", (0.057, 0.012, 0.008))
coal = finish("Grazed hide", (0.029, 0.021, 0.018), 0.077, 0.481)
cloth = finish("Raven", (0.017, 0.016, 0.018), 0, 0.841)
# Separate back and fore quarters. Every free edge has its own rolled lining.
for s in sides:
    for rear in [False, True]:
        bone = f"Back.{s}" if rear else f"Tail.{s}"

        def pw(t):
            return mix("Root", bone, ease((t - 0.061) * 2.416))

        def quarter(t, v, d=0):
            gap = (0.041 + 0.161 * t**2) if rear else (0.018 + 0.217 * t**1.5)
            a = gap + (pi * 0.5 - 0.047 * t - gap) * v
            a = (pi - a) * s if rear else a * s
            r = (
                0.232
                + 0.179 * t
                + 0.013 * sin(15 * a + 4 * t)
                + 0.011 * cos(21 * a + 6 * t) * t
                + d
            )
            z = (
                1.278
                - t
                * (0.824 + 0.093 * rear - 0.139 * v + 0.071 * cos(4 * a) + 0.018 * s)
                + t**6 * (0.016 * sin(v * 32) + 0.009 * cos(61 * v))
            )
            return V(
                (
                    r * sin(a) + (0.024 if rear else 0.094) * (1 - v) ** 2,
                    -(0.838 * r + 0.033) * cos(a) - 0.009,
                    z,
                )
            )

        grid(
            26,
            33,
            lambda t, v: (
                quarter(t, v),
                pw(t),
                uv(312 + 15 * sin(12 * v), 619 + 69 * t),
            ),
            panel,
            (s > 0) == rear,
        )
        grid(
            11,
            24,
            lambda t, v: (quarter(t, v, -0.005), pw(t), (v, t)),
            cloth,
            (s > 0) != rear,
        )
        for v in [0, 0.023, 1]:
            tube(
                lambda t: quarter(t, v, 0.004),
                0.0047,
                pw,
                crimson if not rear else coal,
                34,
            )
            stitch(
                lambda t: quarter(t, 0.037 if v < 1 else 0.977, 0.009),
                pw,
                hemp,
                42,
                0.0009,
            )
        for i in range(40):
            v = i / 40
            p = quarter(1, v)
            arc(
                [p, p - 0.016 * Z + 0.003 * X, p - Z * rand(0.019, 0.044)],
                lambda t: 0.0041 * (1 - t),
                group(bone),
                rng.choice([cloth, ash, coal]),
                5,
                4,
            )
        tube(lambda v: quarter(0.986, v, 0.003), 0.002, group(bone), crimson, 56)


def belt(t, d):
    a = t * tau
    return V((0.245 * sin(a), -0.244 * cos(a) - 0.027, 1.273 + d))


leather_band(belt, lambda t: waist, 0.068)
buckle(belt(0.049, 0), -0.03, waist, 0.031)
for i in [-1, 1]:

    def cross(t, d):
        a = t * tau
        return V(
            (
                (0.257 - 0.011 * i) * sin(a),
                -(0.249 - 0.009 * i) * cos(a) - 0.016,
                1.197 + i * 0.104 * sin(a) + d,
            )
        )

    leather_band(cross, lambda t: waist, 0.043)
    buckle(cross(0.069 * i, 0) + 0.01 * F, -0.343 * i, waist, 0.023)
for j in [0, 1]:

    def cape(t, v):
        a = tau * v
        r = (
            0.127
            + (0.261 - 0.024 * j) * t**0.711
            + 0.067 * sin(pi * t) * sin(a) ** 2
            + 0.008 * sin(23 * a + t * 7)
        )
        z = (
            1.727
            - 0.257 * t
            + 0.087 * sin(pi * t) * sin(a) ** 2
            + 0.024 * j
            + 0.024 * t * sin(6 * a)
            - 0.043 * t**3 * cos(a + 1.34)
        )
        return V((r * sin(a), -(0.059 + 0.512 * r) * cos(a) - 0.031, z))

    grid(
        21,
        71,
        lambda t, v: (cape(t, v), torso, uv(259 + 18 * sin(v * 54), 194 + 47 * t)),
        panel,
        True,
    )
    tube(lambda v: cape(1, v), 0.005, torso, crimson, 96)
    stitch(lambda v: cape(0.94, v) + 0.003 * Z, torso, hemp, 154)
    for i in range(37):
        p = cape(1, i / 37)
        arc(
            [p, p - Z * rand(0.008, 0.033)],
            lambda t: 0.0035 * (1 - t),
            torso,
            coal,
            3,
            4,
        )


# Stand collar opens above the crossed wool scarf.
def collar(t, v):
    a = 0.212 + (0.297 * t) + (tau - 0.424 - 0.594 * t) * v
    r = 0.124 + 0.053 * t
    return V(
        (
            r * sin(a),
            -(r + 0.013) * cos(a) - 0.012,
            1.583 + t * 0.182 + 0.061 * t * sin(a * 0.5) - 0.029 * cos(a),
        )
    )


grid(
    18,
    47,
    lambda t, v: (collar(t, v), torso, uv(308 + 16 * sin(26 * v), 195 - 26 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: collar(t, v), 0.005, torso, crimson, 18)
    stitch(lambda t: collar(t, 0.019 + 0.962 * v), torso, hemp, 19)
tube(lambda v: collar(1, v), 0.005, torso, crimson, 59)
for i in range(4):

    def scarf(t):
        a = t * tau
        return V(
            (
                (0.117 + 0.009 * i) * sin(a),
                -(0.129 + 0.023 * i) * cos(a) - 0.023,
                1.779 - 0.031 * i - 0.036 * cos(a) + 0.027 * sin(a + 2 * i),
            )
        )

    tube(
        scarf,
        0.029,
        torso,
        panel,
        54,
        10,
        lambda t, v: uv(353 + 17 * sin(31 * t), 158 + 22 * v),
    )


def sash(t, d):
    return (
        path(
            [
                V((-0.237, -0.032, 1.706)),
                V((-0.206, -0.19, 1.65)),
                V((-0.088, -0.277, 1.624)),
                V((0.113, -0.281, 1.545)),
                V((0.211, -0.215, 1.478)),
                V((0.232, -0.016, 1.461)),
                V((0.127, 0.271, 1.488)),
                V((-0.101, 0.203, 1.598)),
                V((-0.225, 0.081, 1.68)),
                V((-0.237, -0.032, 1.706)),
            ],
            t,
        )
        + Z * d
    )


leather_band(sash, lambda t: torso, 0.042)
for i in [0.204, 0.325, 0.399]:
    buckle(sash(i, 0) + 0.006 * F, 0.413, torso, 0.022)
for i in range(17):
    bead(sash(0.12 + 0.019 * i, 0) + 0.004 * F, 0.0035, torso, brass)


# Leather run from the shoulder of the mantle to the field ledger.
def strap(t, d):
    return (
        path(
            [
                V((0.137, -0.245, 1.545)),
                V((0.164, -0.214, 1.378)),
                V((0.132, -0.247, 1.245)),
                V((-0.023, -0.295, 1.077)),
                V((-0.118, -0.333, 0.989)),
            ],
            t,
        )
        + d * X
    )


leather_band(strap, lambda t: mix("Chest", "Root", ease((t - 0.191) * 3)), 0.039)
for i in [0.273, 0.681]:
    buckle(strap(i, 0), 0.281 if i < 0.5 else 0.713, torso if i < 0.5 else waist, 0.021)
bag = V((-0.211, -0.284, 0.891))


def box(t, v):
    a = tau * v
    power = lambda x: (1 if x > 0 else -1) * abs(x) ** 0.31
    r = 1 - 0.077 * t * t
    return bag + V(
        (
            0.122 * power(sin(a)) * r,
            -0.079 * power(cos(a)) * r,
            0.319 * (t - 0.5) + 0.027 * sin(a),
        )
    )


powerbox = lambda x: (1 if x > 0 else -1) * abs(x) ** 0.31
grid(
    16,
    51,
    lambda t, v: (
        box(t, v),
        waist,
        uv(244 + 44 * powerbox(sin(v * tau)), 598 - 104 * t),
    ),
    panel,
)
for t in [0, 1]:
    tube(lambda v: box(t, v), 0.005, waist, wood, 57)
    oval(bag + 0.312 * Z * (t - 0.5), X * 0.116, Y * 0.082, Z * 0.022, wood, waist)
for s in sides:
    p = bag + X * 0.094 * s + F * 0.085
    arc([p + 0.131 * Z, p - 0.176 * Z], 0.012, waist, wood, 6)
    buckle(p - 0.033 * Z, 0.07, waist, 0.02)


def flap(t, v):
    return bag + V(
        (
            0.121 * (v * 2 - 1),
            -0.091 + 0.018 * t**4 + 0.012 * (v - 0.5),
            0.157 - 0.137 * t + 0.038 * (v - 0.5) + 0.019 * (v - 0.5) ** 2,
        )
    )


grid(16, 32, lambda t, v: (flap(t, v), waist, uv(216 + 63 * v, 489 + 58 * t)), panel)
tube(lambda v: flap(1, v), 0.005, waist, wood, 31)
stitch(lambda v: flap(0.918, v) + 0.003 * F, waist, hemp, 29)
for i in range(2):
    p = bag + 0.081 * X * (2 * i - 1) + 0.101 * F
    arc(
        [p + 0.079 * Z, p - 0.133 * Z - 0.005 * X, p - 0.189 * Z],
        0.014,
        waist,
        shadow,
        12,
    )
    buckle(p - 0.007 * Z + 0.013 * F, 0.07, waist, 0.021)
    for k in range(6):
        bead(p + 0.015 * F - Z * (0.04 + 0.016 * k), 0.0024, waist, brass)
# Pair of calibrated brass telescopes, with knurled collars, leather clamps and lenses.
glass = finish("Smoked crystal", (0.021, 0.039, 0.048), 0.392, 0.188)
for j in range(3):
    w = group("Scope") if j < 2 else waist
    d = (Z + 0.197 * X).normalized() if j < 2 else (Z - 0.17 * X).normalized()
    axis = Y.cross(d).normalized()
    c = (
        V((-0.217 + 0.069 * j, -0.301 - 0.011 * j, 1.255 + 0.019 * j))
        if j < 2
        else bag + 0.134 * X + 0.081 * F
    )
    scale = 1 if j < 2 else 0.504

    def at(t):
        return c + scale * t * d

    arc([at(-0.134), at(0.129)], 0.032, w, coal, 8, 14)
    arc([at(0.116), at(0.169)], 0.024, w, ash, 5, 14)
    for z in [-0.133, -0.115, -0.044, 0.081, 0.122, 0.163]:
        r = 0.036 if z < 0.13 else 0.028
        ring(
            at(z),
            r * axis,
            r * Y,
            0.004,
            w,
            brass if z in [-0.133, 0.163, 0.122] else copper,
        )
    for i in range(11):
        a = i * tau / 11
        p = 0.032 * (cos(a) * Y + sin(a) * axis)
        arc([at(0.093) + p, at(0.112) + p], 0.002, w, hemp, 4, 4)
    oval(at(0.164), 0.022 * axis, 0.022 * Y, 0.004 * d, glass, w)
    oval(at(-0.134), 0.031 * axis, 0.031 * Y, 0.006 * d, glass, w)
    ring(at(-0.021), 0.036 * axis, 0.036 * Y, 0.009, w, wood)
    buckle(at(-0.021) + 0.036 * F, 0.22, w, 0.017)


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
            + 0.0038 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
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
        lambda u, v: uv(421 + 12 * sin(tau * v), 654 + 144 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(184 + 12 * sin(tau * v), 954 - 96 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (194, 886))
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
        [0.081, 0.085, 0.079, 0.081, 0.075, 0.066, 0.058, 0.053, 0.044],
        lambda u, v: uv(
            244 - 47 * u + 11 * sin(tau * v),
            242 + 208 * u,
        ),
    )
    textile(a, 0.089 * X, 0.094 * Y, 0.086 * Z, group(upper), (245, 268))
    for i in [0.223, 0.314, 0.637, 0.728, 0.806, 0.868]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(216 if i < 0.55 else 186, 331 if i < 0.55 else 422, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    for t in [0.737, 0.764, 0.916]:
        tube(
            lambda v: sleeve(t, v), 0.0057, sw(t), crimson if t < 0.74 else coal, 38, 7
        )
    for i in [0.693, 0.824]:
        tube(lambda v: leg(i + 0.007 * sin(tau * v), v), 0.012, lw(i), coal, 28, 7)
        buckle(leg(i, 0.5) + 0.006 * F, 0.187 * s, lw(i), 0.017)
    hand = f"Hand.{s}"
    w = group(hand)
    palm = h - 0.048 * Z
    oval(h, 0.044 * X, 0.049 * Y, 0.033 * Z, coal, w, 17, 11)
    oval(palm, 0.033 * X, 0.053 * Y, 0.062 * Z, coal, w, 18, 13)
    for j in range(5):
        a, b, c = joints[s, j]
        f = f"Finger.{s}.{j}"
        tip = f"Tip.{s}.{j}"

        def gw(t):
            if t < 0.287:
                return mix(hand, f, ease(t / 0.287))
            return mix(f, tip, ease((t - 0.538) / 0.241))

        r = 0.0173 if j == 4 else 0.0126
        pathpoints = [a + 0.019 * Z, a, b, c]
        arc(
            pathpoints,
            lambda t: r * (1.183 - 0.497 * t**2 + 0.061 * sin(11 * t)),
            gw,
            coal,
            19,
            9,
        )
        oval(c, X * r * 0.73, Y * r * 0.73, Z * r * 0.91, coal, group(tip), 10, 7)
        tube(
            lambda t: path(pathpoints, t) + X * s * r * (1.071 - 0.42 * t),
            0.00095,
            gw,
            hemp,
            14,
            5,
        )
        if j < 4:
            tube(
                lambda t: h.lerp(a, t) + s * 0.033 * X * sin(pi * t),
                0.0024,
                w,
                ash,
                12,
                5,
            )
            oval(a, X * 0.014, Y * 0.012, Z * 0.013, ash, group(f), 11, 7)
        for t in [0.521, 0.686]:
            p = path(pathpoints, t)
            ring(p, X * r * 0.936, Y * r * 0.936, 0.0013, gw(t), shadow, 11, 5)
    # Glove top, worn gusset and three narrow burnished bands.
    for i in range(3):
        t = 0.689 + 0.079 * i
        tube(lambda v: sleeve(t + 0.004 * sin(v * tau), v), 0.006, sw(t), coal, 32)
    for i in range(5):
        q = sleeve(0.718 + 0.044 * i, 0.473)
        bead(q, 0.0041, sw(0.718 + 0.044 * i), brass)


w = group("Chain")
for i in range(7):
    ring(
        chain - 0.012 * i * Z,
        X * 0.007 if i % 2 else Y * 0.008,
        0.011 * Z,
        0.002,
        w,
        copper,
        13,
        6,
    )
for i in [0, 1]:
    p = chain - 0.082 * Z + 0.029 * (2 * i - 1) * X
    arc([p, p.lerp(chain - 0.059 * Z, 0.43), chain - 0.059 * Z], 0.003, w, copper, 6)
    w = group(f"Tally.{i}")
    ring(p, X * 0.009, Z * 0.012, 0.003, w, brass, 14)
    grid(
        11,
        6,
        lambda t, v: (
            p + X * (v - 0.5) * 0.049 - Z * (0.013 + 0.084 * t) + 0.004 * F,
            w,
            uv(365 + 13 * v, 458 + 27 * t),
        ),
        panel,
    )
    for s in sides:
        arc(
            [p + X * 0.024 * s - Z * 0.012, p + X * 0.024 * s - Z * 0.097],
            0.0027,
            w,
            brass,
            4,
        )
        arc([p + X * 0.024 * s - Z * 0.097, p - Z * 0.097], 0.0027, w, brass, 4)
    for j in range(i + 3):
        arc(
            [
                p + 0.009 * F - 0.012 * X - Z * (0.033 + j * 0.012),
                p + 0.009 * F + 0.011 * X - Z * (0.033 + j * 0.012),
            ],
            0.00156,
            w,
            wood,
            3,
        )
    w = group("Chain")
# Unclaimed names flash on the three summons. Their values echo the hanging badges.
fire = finish("Pale summons", (0.642, 0.846, 0.851), 0.28, 0.4, 1.75)
for i in range(3):
    w = group(f"Writ.{i}")
    r = 0.142
    for s in sides:
        arc(
            [chain + X * r * 0.47 * s + Z * r, chain + X * r * 0.47 * s - Z * r],
            0.007,
            w,
            fire,
            6,
        )
        arc(
            [chain - X * r * 0.47 + Z * r * s, chain + X * r * 0.47 + Z * r * s],
            0.005,
            w,
            fire,
            6,
        )
    ring(chain + Z * 0.177, X * 0.036, Z * 0.036, 0.006, w, fire, 19)
    for j in range(i + 3):
        arc(
            [
                chain + 0.036 * X - 0.047 * Z + 0.019 * j * Z,
                chain - 0.036 * X - 0.054 * Z + 0.019 * j * Z,
            ],
            0.004,
            w,
            fire,
            4,
        )
    for k in range(7):
        p = chain + 0.11 * X * cos(2.391 * k) + 0.187 * Z * sin(2.391 * k)
        bead(p, 0.009, w, fire)
mesh.finish("Sera Dusk • Names unclaimed")
counts = dict(Idle=112, Move=40, Attack=84, Hit=24, Victory=102, Yield=78)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    step = float(name == "Move")
    brace = cue(1, 15, 18, 33)
    lift = cue(6, 21, 23, 38)
    show = cue(21, 34, 44, 61)
    settle = cue(38, 56, 64, 81)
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
            + 0.036 * step * cos(p)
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
        to = h + step * 0.177 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    turn = Q(
        Z,
        0.088 * breath
        + 0.168 * step * sin(p)
        + 0.274 * brace
        - 0.442 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.144 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.154
            - 0.112 * breath
            - 0.202 * brace
            + 0.527 * show
            + 0.114 * lift
            + 0.623 * search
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
                    + 0.134 * step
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
        key(
            f"Back.{s}",
            Q(
                X,
                0.067
                + 0.098 * step * (1 + s * cos(p))
                + 0.119 * show
                + 0.054 * hit
                + 0.142 * bow,
            )
            @ Q(Y, -s * (0.039 + 0.059 * step + 0.036 * sin(p + s) + 0.094 * lift)),
        )
        if s < 0:
            move = V(
                (
                    0.019 * breath
                    + 0.227 * brace
                    + 0.071 * lift
                    - 0.123 * show
                    + 0.153 * hit
                    + 0.238 * salute
                    + 0.108 * bow,
                    0.136 * step * cos(p)
                    - 0.296 * brace
                    - 0.246 * lift
                    + 0.093 * show
                    - 0.252 * settle
                    - 0.297 * salute
                    - 0.168 * hit
                    - 0.266 * bow,
                    0.072 * step
                    + 0.372 * brace
                    + 0.296 * lift
                    + 0.136 * show
                    + 0.163 * settle
                    + 0.312 * hit
                    + 0.525 * salute
                    + 0.145 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.107 * breath
                - 0.61 * lift
                - 0.419 * show
                - 0.229 * hit
                - 0.518 * salute,
            ) @ Q(
                X,
                0.141 * step
                - 1.147 * brace
                - 0.839 * lift
                - 0.643 * settle
                - 0.683 * salute
                - 0.378 * bow,
            )
        else:
            move = V(
                (
                    -0.018 * breath
                    - 0.166 * brace
                    - 0.031 * lift
                    - 0.347 * show
                    + 0.125 * settle
                    - 0.104 * search
                    + 0.087 * hit
                    - 0.124 * kneel,
                    -0.151 * step * cos(p)
                    - 0.236 * brace
                    - 0.119 * lift
                    - 0.623 * show
                    - 0.241 * settle
                    - 0.361 * search
                    - 0.258 * bow,
                    0.058 * step
                    + 0.249 * brace
                    + 0.589 * lift
                    + 0.413 * show
                    + 0.131 * settle
                    + 0.808 * search
                    + 0.154 * hit
                    + 0.282 * kneel,
                )
            )
            rotation = Q(
                Y, 0.086 * breath + 0.139 * brace - 0.149 * salute + 0.251 * hit
            ) @ Q(
                X,
                -0.071
                - 0.426 * brace
                - 2.119 * lift
                - 1.671 * show
                - 0.51 * settle
                - 2.14 * search
                - 0.313 * bow,
            )
        rotation = rotation @ Q(
            Z, -s * (0.779 - 0.34 * lift - 0.51 * show + 0.086 * sin(p))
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
        for j in range(5):
            curl = (
                0.087 * sin(p + j * 0.567)
                + 0.177 * step
                + 0.461 * brace
                + 0.165 * lift
                + 0.36 * hit
                - 0.137 * salute
                + 0.211 * bow
            )
            curl += (-0.31 + 0.065 * j) * show if s > 0 else 0.339 * show
            if j == 4:
                curl *= -0.372
            key(f"Finger.{s}.{j}", Q(Y, s * curl) @ Q(X, 0.108 * (j - 1.5) * show))
            key(f"Tip.{s}.{j}", Q(Y, s * (curl + 0.058)))
        if s > 0:
            origin = target + offset + rotation @ V((0, 0, -0.163))
    key(
        "Scope",
        Q(Y, 0.026 * breath + 0.049 * step * sin(p) + 0.067 * brace + 0.112 * hit)
        @ Q(X, 0.086 * show),
    )
    key(
        "Chain",
        Q(
            X,
            -0.052
            + 0.061 * sin(p)
            + 0.166 * step * cos(p)
            + 0.149 * lift
            - 0.299 * show,
        ),
    )
    for j in [0, 1]:
        key(
            f"Tally.{j}",
            Q(
                Y,
                0.135 * (2 * j - 1)
                + 0.189 * step * cos(p + j)
                + 0.104 * sin(p + j)
                + 0.24 * show
                - 0.164 * settle,
            ),
        )
    for j in range(3):
        bloom = cue(24 + j * 2, 35 + j * 2, 49 + j, 65 + j)
        flight = cue(29 + j * 2, 42 + j * 2, 66 + j, 81 + j)
        goal = V(
            ((j - 1) * 0.189, -2.292 + 0.051 * abs(j - 1), 1.213 + 0.103 * (1 - j))
        )
        key(
            f"Writ.{j}",
            Q(Y, bloom * ((j - 1) * 0.292 + 0.714 * sin(2 * p + j)))
            @ Q(Z, 0.162 * sin(p + j)),
            origin.lerp(goal, flight) - chain - offset,
        )
        b = rig.pose.bones[f"Writ.{j}"]
        b.scale = (0.0001 + bloom,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
