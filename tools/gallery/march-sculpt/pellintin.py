"""Pellin Tin • Public water taster. Blender 4.3 -- model.glb."""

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
    "Pellin Tin", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(6758)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.938))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.209 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.164, -0.018 - s * 0.092, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.239, 0, 1.616))
    elbow = V((s * 0.349, -0.028, 1.296))
    wrist = V((-0.175, -0.369, 1.359)) if s < 0 else V((0.319, -0.204, 1.126))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Vent.{s}", chest + s * 0.21 * X, chest + s * 0.24 * X - 0.506 * Z, "Root")
    point = head + V((s * 0.117, -0.021, -0.072))
    joint(f"Hoop.{s}", point, point - 0.052 * Z, "Head")
rail = arms[-1][2] + 0.089 * F
bail = arms[1][2] + 0.09 * F + 0.013 * Z
joint("Cup", rail, rail + 0.167 * X, "Hand.-1")
joint("Pipette", bail, bail + 0.201 * Z, "Hand.1")
amp = V((0.223, -0.189, 1.562))
joint("Phial", amp, amp - 0.197 * Z, "Chest")
lip0 = rail + 0.146 * X + 0.092 * Z
for i in range(9):
    joint(f"Water.{i}", lip0, lip0 - 0.085 * Y, "Root")
joint("Reservoir", lip0, lip0 + 0.075 * Z, "Cup")
puddle = V((0, -2.177, 0.007))
joint("Ripple", puddle, puddle + 0.079 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Pump leather",
    Path(__file__).resolve().parents[3] / "site/infirmary/pellin_tin.webp",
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
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Umber iris", (0.041, 0.022, 0.011), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.098))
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


skin = finish("Hands", (0.155, 0.074, 0.043))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.043, 0.031, 0.027))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.00057


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 91, -98, 112),
    (-207, 121, -67, 149),
    (-173, 136, -39, 175),
    (-121, 159, -18, 195),
    (-79, 169, -3, 213),
    (-41, 178, 4, 218),
    (0, 186, 11, 219),
    (59, 182, 14, 224),
    (114, 178, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the tester’s broad low brow and deep chin.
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
    f = -19 * g(x - 113, z + 62, 56, 42) + 21 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 2.9 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 3.8 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.81 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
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
    f += 1.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 12 * g(x - 34, z + 79, 25, 24) + 11 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Pellin. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4092).normal(0.851, 0.047, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.358 * dapple(80, 2, 61, 39)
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
pix[:, :, :3] = tone[:, :, None] * [0.389, 0.277, 0.203]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the sample-taker's freckles and the windburn along both cheeks.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 227 + 0.483 * x + 0.024 * z
py = 160 - 0.498 * z - 0.021 * x
samp = plate[
    np.clip(sh - 1 - py.astype(int), 0, sh - 1), np.clip(px.astype(int), 0, sw - 1)
]
gate = (
    np.clip((np.cos(a) - 0.34) / 0.36, 0, 1)
    * np.clip((z + 265) / 36, 0, 1)
    * np.clip((168 - z) / 51, 0, 1)
)
gate *= np.clip(
    1
    - 1.57 * dapple(86, 12, 72, 42)
    - 1.72 * dapple(0, -165, 91, 19)
    - 1.48 * dapple(21, -97, 43, 16),
    0,
    1,
)
gate *= np.clip((samp[:, :, 0] - 0.041) * 13, 0, 1)
albedo = np.clip(1.055 * samp ** (1 / 2.2) - 0.055, 0.02, 0.97)
pix[:, :, :3] += gate[:, :, None] * 0.822 * (albedo - pix[:, :, :3])
pix[:, :, :3] *= (1 - 0.171 * dapple(123, -72, 27, 41))[:, :, None]
for i in range(361):
    xi = rand(44, 145)
    zi = rand(-124, -22)
    cx = round((0.279 if i % 2 else 0.721) * W)
    # Undereye freckling follows the cheek rather than the scalp UV seam.
    rowidx = round((zi + 281) * D / 564)
    aidx = int(np.argmin(abs(x[rowidx, : W // 4] - xi)))
    ix = aidx if i % 2 else W - aidx - 1
    pix[rowidx : rowidx + rng.choice([1, 2, 3]), ix : ix + 2, :3] *= rand(0.715, 0.956)

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.098
tree = complexion.node_tree
im = bpy.data.images.new("Pellin • weathered cheeks", width=W, height=D)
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
oval(head - 0.197 * Z, 0.078 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 83 * u),
            -6 + 8 * u + f * (-9.6 + 19.4 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Smoked hazel " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Dun iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.483) * 83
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
                        (0.293 + tint, 0.174 + tint, 0.106 + tint)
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
        x = 26 + i * 4.47
        z = 37 + 11 * sin(i * pi / 23) + s * 3 + rand(-4, 4)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 6 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00141 * (1.1 - t),
            H,
            rng.choice([hair, wood, hair, sable]),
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
    oval(facepos(s * 30, -99, 7), 0.0049 * X, 0.003 * F, 0.0021 * Z, sable, H)
    ear = pt(s * 189, -8, -77)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.012 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)


def mouth(u, v, k):
    x = 168 * (u - 0.5)
    z = (
        -164
        - 8 * abs(2 * u - 1) ** 2
        - 7 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.334, 0.203, 0.156]) + grad * np.array(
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
tar = finish("Oiled hide", (0.019, 0.012, 0.009), 0.17, 0.47)
ash = finish("Licorice", (0.052, 0.033, 0.024))
hemp = finish("Rope hemp", (0.193, 0.138, 0.086))
cloud = finish("Ash white", (0.419, 0.342, 0.271))
shadow = finish("Brown-black", (0.021, 0.014, 0.012))
sleet = finish("Ash salt", (0.217, 0.192, 0.183))


# Short grey widow's peak. The hairline recedes over the temples but
# follows the occipital ridge down to the nape behind both ears.
def scalp(t, a, r=0):
    limit = (
        1.124
        + 0.643 * ease((0.967 - cos(a)) / 0.808)
        + 0.574 * ease((-cos(a) - 0.116) / 0.573)
    )
    b = t * (limit + 0.027 * sin(7 * a) + 0.031 * sin(15 * a))
    return head + V(
        (
            (0.116 + r) * sin(a) * sin(b),
            0.008 - (0.146 + r + 0.02 * max(0, -cos(a))) * cos(a) * sin(b),
            (0.17 + r) * cos(b),
        )
    )


grid(29, 74, lambda t, v: (scalp(t, tau * v), H, (t, v)), shadow, True)
# Hand-combed clumps break at the part. Highlight filaments sit above the
# ridged base and curl against the temple at the edge of each layer.
for ringnum, count in enumerate([16, 22, 29, 37, 47]):
    for j in range(count):
        a = tau * (j + rand(-0.294, 0.294)) / count
        height = ringnum * 0.188 + rand(-0.033, 0.027)
        side = 1 if sin(a - 0.527) > 0 else -1
        spread = rand(0.293, 0.628)
        clr = rng.choice([shadow, hair, hair, ash, shadow])
        edge = rng.choice(
            [hair, ash, sleet, sleet, cloud] if side < 0 else [hair, shadow, ash, sleet]
        )
        length = rand(0.179, 0.277)
        curl = rand(0.76, 1.325)

        def curlpos(t):
            return scalp(
                height + length * t,
                a + -spread * t + 0.122 * sin(t * tau * curl + a),
                -0.002 + 0.016 * sin(pi * t) + 0.005 * cos(t * 8.55 + j),
            )

        tube(
            curlpos,
            lambda t: 0.007 * (0.031 + 0.99 * sin(t * pi) ** 0.553) * (1 - t**7),
            H,
            clr,
            12,
            6,
        )
        for n in range(3):
            d = a + 2.1 * n

            def fil(t):
                p = curlpos(t)
                normal = (p - head).normalized()
                return (
                    p
                    + 0.0053 * normal
                    + 0.0041
                    * V((cos(d + t * 2.7), sin(d + t * 3.7), sin(d - t * 2.64)))
                )

            tube(
                fil,
                lambda t: 0.00134 * sin(pi * t) ** 0.43,
                H,
                edge if n == 0 else clr,
                11,
                4,
            )
for s in sides:
    for j in range(34):
        a = s * rand(0.041, 1.784)
        tube(
            lambda u: scalp(
                0.674 + 0.37 * u,
                a + s * 0.253 * sin(pi * u),
                0.013 + 0.009 * sin(u * tau + j),
            ),
            lambda u: 0.00093 * (1 - 0.921 * u),
            H,
            rng.choice([sleet, cloud, hair, shadow]),
            15,
            4,
        )
    # Small brass hoops, close to the lobe, with an engraved solder join.
    c = head + V((s * 0.117, -0.021, -0.072))
    w = group(f"Hoop.{s}")
    ring(c - 0.017 * Z, 0.011 * X + s * 0.008 * Y, 0.018 * Z, 0.0024, w, brass, 27)
    bead(c, 0.0039, w, copper)
    bead(c - 0.034 * Z, 0.0034, w, brass)
    # Malar sun lines, crows' feet and shallow notches in the brow.
    for i in range(3):
        tube(
            lambda t: facepos(
                s * (112 + 41 * t), -7 - 0.017 * (38 * t) ** 2 + (-8 + 12 * i) * t, 1.3
            ),
            lambda t: 0.00039 * sin(t * pi),
            H,
            blush,
            14,
            4,
        )
    for i in range(3):
        tube(
            lambda t: facepos(
                s * (48 + i * 7 + 37 * t + 3 * sin(6 * t)), -106 - 83 * t - i * 3, 1.12
            ),
            lambda t: 0.00023 * sin(pi * t),
            H,
            blush,
            16,
            4,
        )
    for i in range(3):
        tube(
            lambda t: facepos(
                s * (11 + 8 * i + 57 * t), 72 + 22 * i + 1.6 * sin(t * tau + i), 1.0
            ),
            lambda t: 0.00031 * sin(pi * t),
            H,
            blush,
            16,
            4,
        )
# The shorter crown grows across the part rather than radiating out
# from a single point. A few loose wisps carry the grey to the cheek.
for j in range(57):
    x = rand(-0.079, 0.082)
    y = rand(-0.103, 0.059)

    def whorl(t):
        xx = x + 0.017 * sin(t * 4.671 + j) + 0.012 * t
        yy = y + 0.061 * t
        z = 0.143 + 0.005 * sin(pi * t * 3)
        p = V((xx * 1.158, yy, z)).normalized()
        return head + V(
            (
                p.x * 0.109,
                p.y * 0.147 + 0.009,
                p.z * 0.169 - 0.014 + 0.019 * sin(pi * t),
            )
        )

    tube(
        whorl,
        lambda t: 0.0047 * sin(t * pi) ** 0.733,
        H,
        rng.choice([hair, ash, shadow]),
        16,
        6,
    )
    for i in range(2):
        tube(
            lambda t: whorl(t) + Z * 0.006 + X * 0.003 * i,
            lambda t: 0.00124 * sin(pi * t) ** 0.447,
            H,
            rng.choice([sleet, cloud, hair]),
            16,
            4,
        )
for s in sides:
    p = head + V((s * 0.116, -0.021, -0.069))
    oval(p, 0.008 * X, 0.009 * Y, 0.009 * Z, skin, H, 13, 7)
    for j in range(11):
        a = rand(-0.012, 0.017)
        arc(
            [
                head + V((s * 0.092, -0.082 + a, 0.049)),
                head + V((s * 0.116, -0.056 + a, 0.021)),
                head + V((s * 0.109, -0.052 + a, -0.013)),
                head + V((s * 0.102, -0.033 + a, -0.043)),
            ],
            lambda t: 0.0021 * (1 - t**2),
            H,
            rng.choice([hair, ash, sleet]),
            16,
            4,
        )
    # Edge of a freckled upper lid. The outer hairs end short of the temple.
    for j in range(10):
        p = facepos(s * (71 + j * 4.7), 7 + 3 * sin(pi * j / 9), 4.2)
        arc(
            [p, p + 0.00082 * F, p + 0.003 * F + 0.002 * Z + s * 0.001 * X],
            lambda t: 0.00059 * (1 - t),
            H,
            sable,
            5,
            4,
        )
    # Neck tendons return to the side of the jaw under the ear.
    arc(
        [
            head + V((s * 0.072, -0.018, -0.095)),
            head + V((s * 0.061, -0.049, -0.154)),
            head + V((s * 0.033, -0.074, -0.241)),
            head + V((s * 0.021, -0.079, -0.274)),
        ],
        lambda t: 0.011 * sin(pi * t) ** 0.7,
        torso,
        skin,
        21,
        7,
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
        uv(169 + 14 * sin(tau * v), 533 - 131 * u),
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
        sampled(206, 392, 32, 33),
    )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(76 + 19 * t, 462 + 16 * v)),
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


# A short tarred walking coat, fastened along the left breast with
# doubled welts and a high storm collar.
def jacket(t, v):
    a = 0.141 + (tau - 0.282) * v
    rx, ry, z = profile(
        [
            (0.381, 0.303, 0.609),
            (0.316, 0.273, 0.89),
            (0.305, 0.256, 1.064),
            (0.272, 0.212, 1.231),
            (0.283, 0.226, 1.437),
            (0.316, 0.224, 1.568),
            (0.296, 0.187, 1.681),
            (0.13, 0.144, 1.676),
        ],
        t,
    )
    ripple = 0.011 * cos(a * 16 + t * 7) + 0.007 * sin(a * 27 - t * 13)
    return V(
        (
            (rx + ripple) * sin(a),
            -(ry + ripple) * cos(a) - 0.023,
            z + 0.046 * sin(4 * a) * (1 - t) ** 3,
        )
    )


def jw2(t, v):
    if t < 0.42:
        return mix(
            "Root",
            f"Vent.{-1 if v>.5 else 1}",
            ease((0.42 - t) / 0.254) * ease(abs(v - 0.5) * 9),
        )
    return mix("Root", "Chest", ease((t - 0.42) * 4))


grid(
    51,
    108,
    lambda t, v: (jacket(t, v), jw2(t, v), uv(52 + 37 * sin(v * 19), 622 - 212 * t)),
    panel,
)
for j in [0, 1]:
    for i in range(2):
        v = j + (0.019 * i) * (1 - 2 * j)
        tube(
            lambda t: jacket(t, v) + 0.003 * F,
            0.009 if i == 0 else 0.003,
            lambda t: jw2(t, v),
            ash,
            55,
        )
        stitch(lambda t: jacket(t, v) + 0.009 * F, lambda t: jw2(t, v), hemp, 71)
    for i in range(9):
        t = 0.13 + 0.081 * i
        p = jacket(t, j) + 0.01 * F
        oval(p, 0.009 * X, 0.006 * F, 0.009 * Z, copper, jw2(t, j), 11, 6)
        bead(p + 0.006 * F, 0.003, jw2(t, j), brass)
tube(lambda t: jacket(0.008, t), 0.01, lambda t: jw2(0.008, t), tar, 117)
stitch(lambda t: jacket(0.028, t), lambda t: jw2(0.028, t), hemp, 157)
# Pleated scarf and high cut lapels. One collar point is bent out in the rain.
for j in range(5):
    a = (j - 2) * 0.72
    tube(
        lambda t: V(
            (
                (0.134 + 0.011 * j) * sin(tau * t),
                -(0.179 + 0.014 * j) * cos(tau * t) - 0.021,
                1.689 - 0.022 * j - 0.095 * cos(tau * t) + 0.054 * sin(tau * t + a),
            )
        ),
        0.029,
        torso,
        panel,
        47,
        8,
        sampled(174, 403, 34, 43),
    )
for s in sides:

    def lapel(t, v):
        c = path(
            [
                V((0.059 * s, -0.273, 1.439)),
                V((0.123 * s, -0.246, 1.622)),
                V((0.137 * s, -0.069, 1.732)),
                V((0.123 * s, 0.121, 1.704)),
                V((0, 0.159, 1.709)),
            ],
            t,
        )
        flap = path(
            [
                V((0.021 * s, -0.014, 0.02)),
                V((0.173 * s, -0.028, 0.043)),
                V((0.086 * s, 0.041, 0.076)),
                V((0.064 * s, 0.011, 0.063)),
                V((0, 0.026, 0.077)),
            ],
            t,
        )
        return c + flap * v + Z * 0.012 * sin(pi * v) * sin(17 * t)

    grid(
        26,
        13,
        lambda t, v: (lapel(t, v), torso, uv(54 + 24 * v, 433 + 143 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: lapel(t, 1), 0.008, torso, tar, 39)
    stitch(lambda t: lapel(t, 0.903) + 0.003 * Z, torso, hemp, 55)
    for j in [0.26, 0.52]:
        bead(lapel(j, 0.758) + 0.008 * Z, 0.009, torso, copper)


# Two reinforced pump straps with corrosion round the buckle studs.
def belt(t, d):
    return V((0.291 * sin(tau * t), -0.243 * cos(tau * t) - 0.021, 1.203 + d))


leather_band(belt, lambda t: waist, 0.089)
buckle(belt(0.039, 0), -0.13, waist, 0.041)
for s in sides:

    def strap(t, d):
        return (
            path(
                [
                    V((s * 0.193, -0.216, 1.191)),
                    V((s * 0.212, -0.229, 1.484)),
                    V((s * 0.209, -0.167, 1.711)),
                    V((s * 0.189, 0.031, 1.758)),
                    V((s * 0.164, 0.166, 1.665)),
                    V((s * 0.076, 0.222, 1.477)),
                    V((-s * 0.169, 0.191, 1.194)),
                ],
                t,
            )
            + X * d
        )

    def sw2(t):
        return mix("Root", "Chest", ease(min(t, 1 - t) * 6))

    leather_band(strap, sw2, 0.058)
    buckle(strap(0.227, 0) + 0.006 * F, -0.039 * s, torso, 0.027)
    for j in range(9):
        t = 0.043 + j * 0.089
        bead(
            strap(t, 0.013) + (0.005 * F if t < 0.5 else 0.005 * Y),
            0.0043,
            sw2(t),
            copper,
        )
    # Double-jointed cuff of dark, folded leather.
    for i in range(3):
        c = V((0.284 * s, 0.013, 1.598 - 0.042 * i))
        textile(c, 0.088 * X, 0.147 * Y, 0.053 * Z, group(f"Arm.{s}"), (87, 426))
for r in (0.046, 0.052):
    ring(V((0, 0.227, 1.406)), r * X, r * Z, 0.005, torso, brass)
# A stitched reinforcement patch where the sample case has worn through
# the right hip, and a folded chamois tied to the back of the belt.
for s in sides:
    v = 0.18 if s > 0 else 0.82
    for i in range(3):
        tube(
            lambda t: jacket(0.253 + t * 0.184, v + 0.018 * i) + 0.006 * s * X,
            0.004,
            waist,
            ash,
            14,
            5,
        )
        stitch(
            lambda t: jacket(0.251 + t * 0.176, v + 0.018 * i) + 0.009 * s * X,
            waist,
            hemp,
            13,
        )
for u in [0.063, 0.089, 0.378]:
    tube(
        lambda v: jacket(u, v),
        0.005 if u > 0.1 else 0.003,
        lambda v: jw2(u, v),
        tar if u > 0.1 else ash,
        111,
        5,
    )
    stitch(
        lambda v: jacket(u, v)
        + 0.005
        * V((sin(0.141 + (tau - 0.282) * v), -cos(0.141 + (tau - 0.282) * v), 0)),
        lambda v: jw2(u, v),
        hemp,
        126,
    )
for j in range(64):
    t = rand(0.084, 0.636)
    v = rand(0.011, 0.974)
    p = jacket(t, v)
    d = V((sin(0.141 + (tau - 0.282) * v), -cos(0.141 + (tau - 0.282) * v), 0))
    arc(
        [p, p + 0.004 * d + 0.004 * Z, p + 0.009 * Z + 0.002 * X],
        0.0019,
        jw2(t, v),
        hemp,
        3,
        4,
    )
# Hidden fastening at the top of the belt and square assay tags.
p = V((-0.214, 0.177, 1.192))
for j in range(4):
    q = p + V((j * 0.021, j * 0.014, -0.081 + 0.029 * sin(j)))
    textile(q, 0.021 * X, 0.018 * Y, 0.077 * Z, waist, (163, 412))
    ring(q + 0.061 * Z, 0.016 * X, 0.041 * Z, 0.003, waist, copper, 20, 5)
    bead(q + 0.019 * Y - 0.029 * Z, 0.006, waist, brass)
# A separate bandolier with a round seal follows the back muscles.
for j in range(6):
    a = tau * j / 6
    bead(V((0.048 * sin(a), 0.23, 1.406 + 0.048 * cos(a))), 0.006, torso, copper)
# The neckerchief crosses below the throat, with a ripped woven edge.
for s in sides:
    w = torso

    def collar(t, v):
        p = path(
            [
                V((0.094 * s, 0.022, 1.733)),
                V((0.122 * s, -0.113, 1.684)),
                V((0.059 * s, -0.202, 1.609)),
                V((-0.048 * s, -0.243, 1.573)),
            ],
            t,
        )
        return (
            p
            + V(
                (
                    0.033 * s * v,
                    -0.012 * cos(v * 9) + s * 0.014,
                    0.073 * v + 0.013 * cos(t * 15 + v),
                )
            )
            + 0.019 * s * Z
        )

    grid(
        23,
        12,
        lambda u, v: (collar(u, v), w, uv(222 + 33 * v, 398 + 34 * u)),
        panel,
        s < 0,
    )
    for i in [0.041, 0.947]:
        tube(lambda t: collar(t, i), 0.004, w, ash, 22, 5)
        stitch(lambda t: collar(t, i) + F * 0.003, w, hemp, 22)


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
            36 + 22 * sin(tau * v),
            421 + 221 * u,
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
    w = group(f"Hand.{s}")
    tube(lambda t: sleeve(0.917, t), 0.013, sw(0.917), tar, 37, 7)
    stitch(lambda t: sleeve(0.906, t), sw(0.906), hemp, 22)
    c = rail if s < 0 else bail
    oval(h + 0.041 * F + 0.017 * s * X, 0.053 * X, 0.07 * Y, 0.061 * Z, skin, w)
    for j in range(4):
        v = (j - 1.5) * 0.024
        p = c + v * Z
        d = 0.029 - 0.002 * j
        pts = [
            h + 0.021 * F + 0.036 * s * X + v * Z,
            p + 0.033 * s * X - 0.017 * F,
            p + 0.024 * F + s * d * X,
            p + 0.029 * F - 0.009 * s * X,
            p + 0.009 * F - 0.022 * s * X,
        ]
        arc(pts, lambda t: 0.014 - 0.004 * t, w, skin, 16, 8)
        oval(pts[3] + 0.0085 * F, 0.008 * X, 0.0028 * F, 0.008 * Z, blush, w, 9, 5)
        arc(
            [pts[2] + 0.01 * F - 0.009 * Z, pts[2] + 0.011 * F + 0.008 * Z],
            0.00063,
            w,
            blush,
        )
        arc(
            [
                h - 0.018 * F + 0.056 * s * X + v * Z,
                pts[1] + 0.012 * s * X,
                pts[2] + 0.012 * s * X,
            ],
            0.0013,
            w,
            blush,
            9,
        )
    arc(
        [
            c - 0.061 * F - 0.027 * s * X,
            c - 0.012 * F + 0.047 * Z - 0.017 * s * X,
            c + 0.023 * F + 0.053 * Z + 0.022 * s * X,
        ],
        0.017,
        w,
        skin,
        16,
    )
    for j in range(8):
        p = sleeve(0.866, j / 8)
        q = sleeve(0.919, j / 8)
        arc([p, p.lerp(q, 0.5) - 0.009 * Y, q], 0.004, sw(0.896), ash, 8, 5)
    for u in [0.292, 0.368, 0.72]:
        stitch(lambda t: sleeve(u, t), sw(u), hemp, 25)
    # Weathered boot facing, low buckle and iron eyelets.
    for i in range(5):
        x = legs[s][2] + V((0.067 * s, -0.047, 0.061 + i * 0.038))
        oval(x, X * 0.006, Y * 0.009, Z * 0.008, copper, shoe, 8, 5)
        bead(x + s * 0.004 * X, 0.002, shoe, ash)

# A stamped tin mug. The rolled lip, dents and punched measurements
# continue behind the handle. The interior has its own wall and floor.
tin = finish("Tarnished tin", (0.192, 0.159, 0.126), 0.682, 0.37)
dent = finish("Dull pewter", (0.069, 0.054, 0.039), 0.682, 0.408)
bright = finish("Bright lip", (0.423, 0.389, 0.307), 0.713, 0.243)
oxide = finish("Verdigris", (0.027, 0.054, 0.045), 0.36, 0.52)
wet = finish("Well water", (0.034, 0.146, 0.193), 0.186, 0.246, 0.261)
white = finish("Ripple", (0.442, 0.711, 0.682), 0.231, 0.141, 0.439)
w = group("Cup")
c = rail + 0.146 * X


def cup(u, v, inner=False):
    a = tau * v
    r = 0.092 + 0.004 * cos(pi * u)
    for phi, z, k in [
        (0.04, 0.23, 0.012),
        (-0.49, 0.77, 0.011),
        (0.88, 0.418, 0.014),
        (1.68, 0.667, 0.009),
        (2.06, 0.132, 0.007),
        (3.8, 0.481, 0.011),
        (4.44, 0.214, 0.008),
        (5.157, 0.56, 0.014),
    ]:
        dist = (1 - cos(a - phi)) / 0.033 + ((u - z) / 0.094) ** 2
        r += k * (0.29 * exp(-(((dist - 1.659) / 0.81) ** 2)) - exp(-dist))
    r += 0.0014 * sin(a * 14 + u * 24) * sin(pi * u) + 0.0011 * cos(13 * a + u * 31)
    r -= 0.004 * inner
    return c + r * (X * sin(a) + F * cos(a)) + Z * (-0.107 + 0.214 * u)


for side in [False, True]:
    grid(37, 66, lambda u, v: (cup(u, v, side), w, (v, u)), dent if side else tin, side)
for u in [0, 0.026, 0.971, 1]:
    tube(
        lambda v: cup(u, v),
        0.0046 if u == 1 else 0.003,
        w,
        bright if u == 1 else dent,
        57,
        7,
    )
oval(c - 0.104 * Z, 0.097 * X, 0.097 * Y, 0.004 * Z, tin, w, 32, 7)
oval(c + 0.075 * Z, 0.086 * X, 0.086 * Y, 0.003 * Z, wet, group("Reservoir"), 32, 6)
for i in range(3):
    ring(
        c + 0.078 * Z,
        (0.034 + 0.018 * i) * X,
        (0.032 + 0.019 * i) * Y,
        0.0012,
        group("Reservoir"),
        white,
        26,
        4,
    )
for i in range(43):
    v = rand(0.041, 0.95)
    u = rand(0.054, 0.918)
    tube(
        lambda t: cup(u + 0.026 * t, v + 0.006 * t),
        0.00097,
        w,
        bright if i % 3 else dent,
        4,
        4,
    )
for i in range(8):
    u = 0.162 + 0.097 * i
    tube(
        lambda t: cup(u, 0.103 + (0.062 if i % 3 == 0 else 0.041) * t),
        0.00165,
        w,
        dent,
        6,
        5,
    )
for s in sides:
    arc(
        [
            rail + 0.041 * Z * s,
            rail + 0.067 * Z * s + 0.011 * X,
            rail + 0.076 * X + 0.07 * Z * s,
        ],
        0.009,
        w,
        tin,
        15,
    )
    bead(rail + 0.059 * X + 0.071 * Z * s, 0.012, w, dent)
arc([rail - 0.061 * Z, rail + 0.061 * Z], 0.011, w, tin)


# Store the first sample in a capped tube with its own etched meniscus.
def vial(c, w, r, h):
    for s in sides:
        for d in [0.79, 0.951]:
            ring(c + s * d * h * Z, X * r, Y * r, r * 0.11, w, copper)
        oval(c + s * h * Z, X * r, Y * r, 0.025 * Z, brass, w)
        arc(
            [c + s * X * r + 0.882 * h * Z, c + s * X * r - 0.882 * h * Z],
            0.003,
            w,
            copper,
        )
    grid(
        13,
        19,
        lambda t, v: (
            c + Z * h * (t * 2 - 1) + r * 0.86 * (X * sin(v * tau) + F * cos(v * tau)),
            w,
            (t, v),
        ),
        wet,
    )
    ring(c + 0.011 * Z, X * r * 0.872, Y * r * 0.872, 0.0018, w, white)
    arc(
        [
            c - 0.34 * X * r + 0.848 * r * F - 0.067 * Z,
            c - 0.34 * X * r + 0.848 * r * F + 0.073 * Z,
        ],
        0.0016,
        w,
        white,
    )


vial(amp - 0.095 * Z + 0.059 * F, group("Phial"), 0.036, 0.094)
w = group("Pipette")
vial(bail + 0.124 * Z, w, 0.024, 0.081)
arc([bail + 0.052 * Z, bail - 0.121 * Z], lambda t: 0.012 - 0.009 * t, w, tin, 11)
# Nine separately timed ribbons leave the lip during the cast. Each
# carries its own bead-chain, foam rim and broken tail.
for i in range(9):
    w = group(f"Water.{i}")
    r = 0.036 - 0.004 * abs(i - 4)

    def tongue(t):
        return lip0 + V(
            (
                0.031 * sin(t * 7 + i),
                0.384 * t,
                0.127 * t - 0.09 * t * t + 0.027 * sin(6 * t + i),
            )
        )

    tube(tongue, lambda t: r * (1 - t) ** 0.67 + 0.001, w, wet, 17, 7)
    tube(lambda t: tongue(t) + r * (1 - t) ** 0.67 * Z, 0.003, w, white, 17, 4)
    for j in range(16):
        p = tongue(rand(0.073, 1.0)) + V(
            (rand(-0.045, 0.045), rand(-0.044, 0.044), rand(-0.048, 0.048))
        )
        a = rand(0.003, 0.013)
        oval(p, X * a, Y * a * 1.693, Z * a, white if j % 4 == 0 else wet, w, 7, 4)
# At the impact frame a thin broken ripple meets the ground.
w = group("Ripple")
for j in range(9):
    a = tau * j / 9

    def splash(t):
        v = a + 0.597 * t
        r = 0.416 + 0.081 * sin(11 * v) + 0.019 * cos(31 * v)
        return puddle + V((r * cos(v), r * sin(v), 0.009 + 0.024 * sin(pi * t)))

    tube(splash, lambda t: 0.009 * sin(pi * t), w, wet, 13, 5)
    for k in range(5):
        p = splash(k / 5) + rand(0.012, 0.085) * Z
        bead(p, rand(0.004, 0.012), w, white)
mesh.finish("Pellin Tin • Public water taster")
counts = dict(Idle=118, Move=48, Attack=90, Hit=26, Victory=102, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 90, b / 90, c / 90, d / 90)

    run = float(name == "Move")
    bend = cue(1, 16, 22, 39)
    draw = cue(11, 26, 27, 38)
    pour = cue(24, 38, 44, 64)
    flick = cue(33, 42, 47, 56)
    inspect = cue(53, 69, 73, 90)
    recoil = beat("Hit", 0, 0.217, 0.248, 0.754)
    recover = beat("Hit", 0.172, 0.591, 0.66, 1)
    toast = beat("Victory", 0.021, 0.268, 0.477, 0.869)
    taste = beat("Victory", 0.39, 0.66, 0.765, 0.957)
    lower = beat("Yield", 0.014, 0.791)
    slump = beat("Yield", 0.283, 0.971)
    wave = sin(p)
    offset = V(
        (
            -0.017 * wave
            + 0.044 * run * cos(p)
            + 0.082 * draw
            - 0.037 * pour
            + 0.119 * recoil,
            -0.024 * wave
            + 0.091 * bend
            - 0.164 * pour
            + 0.106 * recoil
            - 0.062 * taste,
            -0.026
            + 0.014 * wave
            - 0.041 * run
            - 0.02 * run * cos(p * 2)
            - 0.091 * bend
            - 0.073 * pour
            - 0.094 * recoil
            - 0.23 * lower,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        swing = run * max(0, sin(phase))
        to = h + 0.198 * run * cos(phase) * Y + 0.121 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.327 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.086) * 1.994)))
    turn = Q(
        Z,
        0.097 * wave
        + 0.17 * run * sin(p)
        - 0.492 * draw
        + 0.572 * pour
        - 0.312 * recoil
        - 0.138 * inspect,
    ) @ Q(
        X,
        0.026 * wave
        + 0.114 * run
        - 0.143 * draw
        + 0.171 * pour
        - 0.282 * recoil
        + 0.192 * recover
        + 0.335 * slump,
    )
    key("Chest", turn)
    headturn = Q(
        Z,
        -0.08
        - 0.137 * wave
        + 0.327 * draw
        - 0.482 * pour
        + 0.276 * inspect
        - 0.144 * recoil
        - 0.139 * taste,
    ) @ Q(
        X,
        0.012
        + 0.053 * sin(2 * p)
        + 0.175 * bend
        - 0.128 * pour
        + 0.295 * inspect
        + 0.164 * recover
        - 0.263 * toast
        - 0.112 * taste
        + 0.469 * slump,
    )
    key("Head", headturn)
    key(
        "Phial",
        Q(
            X,
            -0.035
            - 0.045 * wave
            - 0.266 * run
            - 0.162 * pour
            - 0.233 * recoil
            - 0.18 * slump,
        )
        @ Q(Y, 0.052 * wave + 0.122 * draw),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Hoop.{s}",
            Q(X, 0.163 * sin(p * 2 + s) + 0.283 * pour - 0.57 * recoil - 0.51 * lower)
            @ Q(Y, 0.137 * s * cos(p + s) + 0.262 * draw),
        )
        key(
            f"Vent.{s}",
            Q(
                Y,
                -s
                * (
                    0.032
                    + 0.028 * sin(2 * p + s)
                    + 0.089 * run
                    + 0.17 * lower
                    + 0.14 * recoil
                ),
            )
            @ Q(X, -0.063 + 0.07 * cos(p + s) - 0.136 * run - 0.175 * pour),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.027 * wave
                    - 0.19 * draw
                    + 0.154 * pour
                    - 0.114 * recoil
                    - 0.076 * toast
                    + 0.101 * taste
                    - 0.143 * lower,
                    -0.055 * run * cos(p)
                    - 0.054 * bend
                    + 0.096 * draw
                    - 0.34 * pour
                    + 0.071 * recoil
                    - 0.113 * inspect
                    - 0.128 * toast
                    + 0.237 * taste
                    - 0.179 * slump,
                    0.026 * wave
                    + 0.046 * run
                    - 0.132 * bend
                    + 0.418 * draw
                    + 0.238 * pour
                    + 0.087 * flick
                    + 0.083 * recoil
                    + 0.103 * inspect
                    + 0.493 * toast
                    + 0.284 * taste
                    - 0.189 * lower,
                )
            )
            rotation = Q(
                Y,
                -0.091 * wave
                + 0.128 * draw
                + 0.243 * pour
                - 0.252 * recoil
                - 0.096 * toast,
            ) @ Q(
                X,
                0.046 * run
                - 0.251 * draw
                + 1.113 * pour
                + 0.374 * flick
                - 0.23 * inspect
                - 0.122 * toast
                - 0.341 * taste
                + 0.32 * slump,
            )
        else:
            move = V(
                (
                    0.016 * wave
                    + 0.134 * bend
                    + 0.178 * pour
                    - 0.196 * inspect
                    + 0.184 * recoil
                    - 0.069 * taste
                    - 0.054 * lower,
                    0.152 * run * cos(p)
                    - 0.071 * bend
                    + 0.192 * pour
                    - 0.248 * inspect
                    - 0.214 * recoil
                    - 0.17 * toast
                    - 0.138 * lower,
                    0.027 * wave
                    + 0.079 * run
                    + 0.161 * bend
                    + 0.083 * pour
                    + 0.298 * inspect
                    + 0.283 * recoil
                    + 0.126 * toast
                    + 0.136 * lower,
                )
            )
            rotation = Q(
                Y,
                0.084 * wave
                - 0.09 * draw
                + 0.356 * pour
                - 0.287 * inspect
                + 0.352 * recoil,
            ) @ Q(
                X,
                0.034
                + 0.124 * run * cos(p)
                + 0.252 * pour
                + 0.085 * inspect
                + 0.153 * slump,
            )
        target = h + move
        if s < 0:
            lips = (
                chest
                + turn @ (head - chest)
                + turn @ headturn @ (facepos(0, -164, 6) - head)
            )
            # Set the rolled rim just outside the lips while she samples it.
            sip = (
                lips
                + F * 0.009
                - rotation @ (rail + 0.146 * X + 0.088 * Y + 0.107 * Z - h)
            )
            target = target.lerp(sip, taste)
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.811 + Y * 0.232 - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            source = target + offset + rotation @ (lip0 - h)
    key("Cup")
    key("Pipette")
    key("Reservoir", Q(), -0.139 * Z * cue(34, 47, 66, 88))
    key("Ripple", Q(), -offset)
    ripple = rig.pose.bones["Ripple"]
    ripple.scale = (0.0001 + cue(46, 51, 54, 65),) * 3
    ripple.keyframe_insert("scale", frame=round(t * counts[name]))
    # A cupful fans out from the tilted lip. Outer beads land last.
    for i in range(9):
        j = i - 4
        lag = abs(j)
        flight = cue(34 + lag, 48 + lag, 61, 79)
        splash = cue(45 + lag, 48 + lag, 49 + lag, 54 + lag)
        size = cue(32 + lag, 37 + lag, 48 + lag, 56 + lag)
        target = V((0.143 * j, -2.177 + 0.047 * lag, 0.043 + 0.034 * lag))
        at = source.lerp(target, flight) + Z * (
            (0.36 + 0.055 * lag) * sin(pi * flight) + splash * 0.117 * lag
        )
        label = f"Water.{i}"
        key(
            label,
            Q(Z, j * 0.094) @ Q(X, -0.123 + 1.386 * flight + 0.632 * splash),
            at - lip0 - offset,
        )
        b = rig.pose.bones[label]
        b.scale = (0.0001 + size,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
