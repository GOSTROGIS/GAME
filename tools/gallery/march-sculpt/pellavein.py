"""Pella Vein • Keeper of the Last Failure. Blender 4.3 -- model.glb."""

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
    "Pella Vein", bpy.data.armatures.new("Third Veto")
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
rng = random.Random(884612)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.159, 0, 1.05))
    knee = V((s * 0.227, -0.053, 0.578))
    ankle = V((s * 0.291, 0.019 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.266, 0, 1.629))
    elbow = V((s * 0.462, -0.036, 1.397))
    wrist = V((-0.347, -0.196, 1.197)) if s < 0 else V((0.698, -0.192, 1.278))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Panel.{s}", chest + 0.248 * s * X, chest + 0.346 * s * X - 0.554 * Z, "Root"
    )
    if s > 0:
        digits = [wrist + 0.064 * X + 0.058 * F + 0.019 * Z]
        digits += [wrist + 0.118 * X + (0.045 - 0.03 * i) * F for i in range(4)]
        for i, p in enumerate(digits):
            joint(f"Ceramic.{i}", p, p + 0.104 * X, "Hand.1")
            joint(f"Core.{i}", p + 0.049 * X, p + 0.097 * X, f"Ceramic.{i}")
for i in range(3):
    p = V((-0.134 + i * 0.092, -0.229, 1.139))
    joint(f"Key.{i}", p, p - 0.201 * Z, "Root")
joint("Towel", V((0.248, -0.143, 1.161)), V((0.319, -0.166, 0.689)), "Root")
joint("Pouch", V((-0.276, -0.113, 1.102)), V((-0.293, -0.121, 0.859)), "Root")
for i in range(5):
    p = digits[i]
    joint(f"Arc.{i}", p, p + 0.069 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Test apron",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-pella_vein_keeper_of_last_failure.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.720
shader.inputs["Specular IOR Level"].default_value = 0.145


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


skin = finish("Windburn", (0.199, 0.109, 0.073), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Close shave", (0.083, 0.061, 0.042), rough=0.728)
silver = finish("Salt ash", (0.602, 0.556, 0.507), rough=0.735)
ash = finish("Washed grey", (0.229, 0.201, 0.172), rough=0.84)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old brass", (0.271, 0.158, 0.079), 0.72, 0.36)
tar = finish("Nubuck", (0.026, 0.017, 0.014), 0.07, 0.67)
ebony = finish("Black glass", (0.009, 0.007, 0.011), 0.51, 0.171)
linen = finish("Unbleached gauze", (0.218, 0.177, 0.137), rough=0.911)
blue = finish("Soot blue", (0.029, 0.033, 0.043), rough=0.83)
gilt = finish("Embroidered flax", (0.274, 0.219, 0.156), rough=0.818)
violet = finish("Dried lavender", (0.103, 0.063, 0.126), rough=0.793)
cloak = finish("Twilit cloth", (0.021, 0.023, 0.029), rough=0.712)
brow = finish("Grey umber", (0.052, 0.031, 0.019), rough=0.813)
tide = finish("Ink of the ebb", (0.036, 0.078, 0.093), rough=0.883)
bone = finish("Tooth tags", (0.597, 0.467, 0.303), rough=0.667)
reed = finish("Brown hemp", (0.133, 0.101, 0.069), rough=0.87)
gold = finish("Measuring brass", (0.356, 0.211, 0.063), 0.743, 0.293)
wax = finish("Ochre canvas", (0.303, 0.131, 0.023), 0.013, 0.764)
rust = finish("Heat bloom", (0.197, 0.059, 0.016), 0.31, 0.447)
iron = finish("Tempered apron", (0.107, 0.082, 0.066), 0.607, 0.344)
ceramic = finish("Translucent porcelain", (0.796, 0.757, 0.716), 0.128, 0.166)
ceramic.use_nodes = True
ceramic.surface_render_method = "BLENDED"
node = ceramic.node_tree.nodes["Principled BSDF"]
node.inputs["Base Color"].default_value = (0.799, 0.726, 0.613, 1)
node.inputs["Alpha"].default_value = 0.462
node.inputs["Roughness"].default_value = 0.174
wire = finish("Copper thread", (0.814, 0.226, 0.065), 0.334, 0.232, 0.253)
wire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.604,
    0.149,
    0.029,
    1,
)
spark = finish("Test light", (0.793, 0.419, 0.088), 0.173, 0.215, 1.2)
spark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.741,
    0.361,
    0.074,
    1,
)


def uv(x, y):
    return (x / 474, 1 - y / 720)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000572


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -116, 0.1),
    (-269, 54, -107, 65),
    (-248, 93, -88, 108),
    (-201, 122, -48, 154),
    (-161, 149, -27, 183),
    (-113, 161, -11, 197),
    (-74, 179, -5, 206),
    (-31, 182, 3, 219),
    (0, 177, 11, 221),
    (58, 178, 17, 227),
    (116, 174, 22, 218),
    (176, 154, 26, 202),
    (228, 122, 31, 172),
    (264, 76, 39, 117),
    (283, 1, 36, 1),
]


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
    f = -24 * g(x - 104, z + 61, 63, 51) + 15 * g(x - 114, z + 145, 46, 39)
    f += 17 * g(x - 84, z - 3, 55, 32) - 23 * g(x - 71, z - 39, 62, 24)
    f -= (
        27 * g(x, z - 16, 21, 63)
        + 34 * g(x, z + 34, 26, 59)
        + 33 * g(x, z + 72, 29, 33)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 17 * g(x, z + 107, 14, 18)
    f += 5 * g(x - (46 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 19 * g(x, z + 154, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
    f += 8 * g(x, z + 201, 49, 13) - 13 * g(x, z + 241, 59, 29)
    f += 4 * g(x - 86, z + 39 + 0.004 * (x - 74) ** 2, 46, 6) + 3 * g(
        x - 152, z - 12, 28, 5
    )
    f += 3 * g(x - 13, z - 53, 6, 24) + 2 * cos(0.31 * z + 0.07 * x) * g(
        x - 119, z + 7, 38, 27
    )
    f += 4 * g(x - 91 + 0.37 * (z + 139), z + 157, 4, 43)
    for j in range(4):
        f += 1.04 * g(x, z - 79 - j * 21 - 0.001 * x * x, 96, 3.4)
        f += 1.67 * g(x - 142, z + 18 - j * 8 + 0.21 * (x - 117), 27, 2.8)
    f += 4 * g(x - 88, z + 66 + 0.007 * (x - 82) ** 2, 53, 7) + 4 * g(
        x - 79, z + 181, 7, 31
    )
    return f + 4 * g(x - 83, z + 141, 14, 39) - 11 * g(x - 58, z + 235, 26, 31)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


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


art = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
aw, ah = art.size
pixels = np.array(art.pixels[:]).reshape(ah, aw, 4)[::-1, :, :3]
px = (194 + 0.177 * x + 0.0041 * z) * aw / 474
py = (48 - 0.167 * z + 0.000021 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(413).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 46, 31) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.563, 0.403, 0.321])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.312 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Salt tan", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Pella • Firelight", width=W, height=D)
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
oval(head - 0.207 * Z, 0.063 * X, 0.064 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -3 - 2 * u + f * (-12 + 28 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Jet brown " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Pella iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.49) * 82
            dz = (v - 0.559) * 28 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.02
                else (
                    (0.118, 0.081, 0.032)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.197 + tint, 0.122 + tint, 0.043 + tint)
                        if r <= 16
                        else (0.402, 0.314, 0.251)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00131, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (15 if k else -11) * sin(pi * u), -0.27), v
            ) + 0.0013 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00095 if k else 0.00043,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 32 + 12 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00158 * (1.11 - t),
            H,
            rng.choice([brow, brow, hair]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.00066 * sin(pi * t),
        H,
        fold,
        25,
        5,
    )
    for i in [0, 1]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.00037 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 34, -96, 4.8), 0.0058 * X, 0.0021 * F, 0.0023 * Z, fold, H)
    ear = pt(s * 172, -21, -59)
    r = s * X
    oval(ear, 0.018 * X, 0.016 * Y, 0.029 * Z, skin, H)
    oval(ear + 0.008 * r - 0.023 * Z, 0.013 * X, 0.009 * Y, 0.011 * Z, skin, H)
    oval(ear + 0.012 * r + 0.011 * F, 0.008 * X, 0.005 * Y, 0.019 * Z, blush, H)
    rim = [
        ear + 0.013 * F - 0.024 * Z,
        ear + 0.017 * F + 0.009 * Z,
        ear + 0.022 * r + 0.014 * F + 0.029 * Z,
        ear + 0.029 * r + 0.027 * Z,
        ear + 0.024 * r + 0.004 * Y - 0.006 * Z,
        ear + 0.013 * r - 0.027 * Z,
    ]
    arc(rim, lambda u: 0.0026 + 0.0019 * sin(pi * u), H, skin, 21, 7)
    arc(
        [
            ear + 0.012 * r + 0.016 * F - 0.017 * Z,
            ear + 0.022 * r + 0.013 * F + 0.002 * Z,
            ear + 0.019 * r + 0.012 * F + 0.017 * Z,
        ],
        0.0022,
        H,
        skin,
        11,
        6,
    )
    bead(ear + 0.007 * r + 0.019 * F - 0.006 * Z, 0.005, H, skin)


def mouth(u, v, k):
    x = 139 * (u - 0.5)
    z = (
        -165
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -19) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (5.8 + 3.9 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Wild rose", (0.13, 0.067, 0.043), rough=0.749)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.48, 0.336, 0.279]) + grad * np.array(
    [0.014, -0.091, -0.051]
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


# Dense shorn cap with a shaved seam over the right ear and two lighter temple patches.
def crop(t, v):
    a = tau * v
    b = 0.019 + t * (1.48 - 0.791 * cos(a) + 0.087 * sin(3 * a))
    swell = 0.003 * cos(37 * a + 11 * b) + 0.002 * sin(14 * a - 46 * b)
    return head + V(
        (
            (0.119 + swell) * sin(a) * sin(b),
            0.011 - (0.151 + swell) * cos(a) * sin(b),
            0.016 + (0.162 + swell) * cos(b),
        )
    )


grid(
    24, 71, lambda t, v: (crop(t, v), H, uv(159 + 13 * sin(tau * v), 23 + 17 * t)), brow
)
for i in range(784):
    t = rand(0.073, 0.981)
    v = rand(0, 1)
    if 0.209 < v < 0.221 and t > 0.458:
        continue
    p = crop(t, v)
    n = (p - head).normalized()
    arc(
        [p, p + 0.008 * n + 0.004 * Y, p + 0.003 * n + 0.016 * Y],
        lambda u: 0.0029 * (1.031 - u),
        H,
        rng.choice((hair, brow, ash) if t > 0.841 else (brow, hair, brow)),
        4,
        3,
    )
for j in range(183):
    a = j / 183
    p = crop(0.971, a)
    q = crop(1, a)
    end = q.lerp(head, 0.139) - 0.013 * Z
    arc(
        [p, q, end],
        lambda u: 0.0028 * (1.01 - u),
        H,
        rng.choice((brow, hair, hair)),
        5,
        4,
    )


# Heat-darkened scale plates overlap the quilted gambeson.
def bodice(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.256, 0.179, 1.061),
            (0.237, 0.177, 1.181),
            (0.219, 0.184, 1.267),
            (0.273, 0.194, 1.398),
            (0.289, 0.202, 1.497),
            (0.272, 0.152, 1.594),
            (0.197, 0.119, 1.671),
            (0.083, 0.084, 1.713),
        ],
        t,
    )
    d = 0.003 * cos(23 * a + 11 * t)
    return (
        V(((x + d) * sin(a), -(y + d) * cos(a) - 0.013, z)),
        mix("Root", "Chest", ease((t - 0.064) / 0.231)),
        uv(219 + 41 * sin(a), 261 - 98 * t),
    )


grid(38, 67, bodice, panel)
oval(V((0, 0, 1.747)), 0.081 * X, 0.084 * Y, 0.128 * Z, skin, torso)
for s in sides:
    arc(
        [
            V((s * 0.028, -0.182, 1.536)),
            V((s * 0.117, -0.092, 1.748)),
            V((0, 0.129, 1.711)),
        ],
        0.029,
        torso,
        wax,
        19,
        9,
    )
    # Shoulder harness with two graduated brass buckles.
    points = [
        V((s * 0.222, -0.151, 1.258)),
        V((s * 0.174, -0.202, 1.521)),
        V((s * 0.189, -0.089, 1.678)),
        V((s * 0.168, 0.113, 1.69)),
        V((s * 0.092, 0.187, 1.471)),
        V((s * 0.164, 0.147, 1.213)),
    ]
    grid(
        28,
        7,
        lambda t, v: (
            path(points, t) + s * (v - 0.5) * 0.068 * X + F * 0.007 * sin(pi * v),
            torso,
            (t, v),
        ),
        tar,
        s > 0,
    )
    for side in sides:
        tube(
            lambda t: path(points, t) + s * side * 0.033 * X, 0.004, torso, reed, 29, 5
        )
    for i in range(2):
        p = path(points, 0.263 + 0.112 * i)
        ring(p + 0.019 * F, 0.046 * X, 0.057 * Z, 0.007, torso, brass)
        bead(p + 0.031 * F, 0.011, torso, gold)
    arc(
        [
            V((s * 0.19, -0.173, 1.272)),
            V((s * 0.219, -0.156, 1.304)),
            V((s * 0.252, -0.102, 1.354)),
        ],
        0.017,
        torso,
        iron,
    )
for j in range(3):
    t = 0.244 + 0.179 * j

    def edge(u):
        v = (u - 0.5) * 0.352
        return bodice(t + 0.044 * cos(3 * u), v)[0] + 0.008 * F

    tube(edge, 0.009, torso, iron, 39, 6)
    for i in range(10):
        bead(edge((i + 0.41) / 10) + 0.006 * F, 0.007, torso, brass)
for j in range(4):
    length = [0.656, 0.508, 0.361, 0.186][j]

    def lamina(t, v):
        x = 0.544 * (v - 0.5)
        depth = 0.173 + 0.033 * j + 0.058 * t - 0.041 * (x / 0.286) ** 2
        z = 1.167 - t * (length + (0.146 * v - 0.058) * (-1) ** j + 0.019 * sin(v * pi))
        return (
            V((x, -depth, z)),
            mix("Root", "Hem", ease(t / 0.538)),
            uv(133 + 115 * v, 304 + length * 295 * t),
        )

    grid(16, 27, lamina, panel, True)
    for edge in [0, 1, 2]:

        def hem(t):
            return lamina(1, t) if edge == 2 else lamina(t, edge)

        tube(lambda u: hem(u)[0], 0.006, lambda u: hem(u)[1], iron, 22, 6)
        if edge != 2:
            for j2 in range(4):
                p, w, _ = hem((j2 + 0.5) / 4)
                bead(p + 0.007 * F, 0.007, w, brass)
for s in sides:

    def placket(t, v):
        a = (0.657 + v * 2.517) * s
        d = 0.31 + 0.041 * t + 0.013 * sin(18 * v)
        return (
            V(
                (
                    d * sin(a),
                    -(0.211 + 0.049 * t) * cos(a),
                    1.163 - t * (0.531 + 0.037 * cos(4 * a)),
                )
            ),
            mix("Root", f"Panel.{s}", ease(t / 0.351)),
            uv(137 + 43 * v, 416 + 45 * t),
        )

    grid(28, 23, placket, panel, s > 0)
    tube(lambda u: placket(1, u)[0], 0.008, group(f"Panel.{s}"), iron, 24, 6)
for j in range(4):
    ring(V((0, 0, 1.139 + j * 0.019)), 0.278 * X, 0.219 * Y, 0.016, waist, tar, 53, 7)
for s in sides:
    p = V((0.139, -0.209, 1.17))
    arc(
        [p + 0.052 * s * X - 0.044 * Z, p + 0.052 * s * X + 0.044 * Z],
        0.009,
        waist,
        brass,
    )
    arc(
        [p - 0.052 * X + 0.044 * s * Z, p + 0.052 * X + 0.044 * s * Z],
        0.009,
        waist,
        brass,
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
            + 0.0038 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0025 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    span = 0.559 if upper.startswith("Arm") else 1
    grid(
        38,
        27,
        lambda u, v: (point(u * span, v), weights(u * span), patch(u * span, v)),
        wax if upper.startswith("Thigh") else panel,
    )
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
        [0.134, 0.137, 0.132, 0.124, 0.121, 0.101, 0.092, 0.083, 0.071],
        lambda u, v: uv(105 + 14 * sin(tau * v), 503 + 77 * u),
    )

    def shell(u, v, d):
        c = path([a, k, h], u)
        p = leg(u, v)
        return p + (p - c).normalized() * d

    def spat(t, v):
        u = 0.709 + 0.281 * t
        return shell(u, v, 0.012), lw(u), uv(84 + 11 * sin(tau * v), 607 + 44 * t)

    grid(21, 28, spat, panel)
    for u in [0.543, 0.706, 0.791, 0.913]:
        tube(
            lambda t: shell(u + 0.011 * sin(t * tau), t, 0.017),
            0.013,
            lw(u),
            tar,
            26,
            6,
        )
        ring(shell(u, 0.721, 0.022), X * 0.026, Z * 0.019, 0.004, lw(u), brass)
    for j in range(11):
        for d in [-1, 1]:
            tube(
                lambda t: shell(0.222 + 0.477 * t, j / 11 + d * 0.377 * t, 0.001),
                0.0024,
                lambda t: lw(0.222 + 0.477 * t),
                reed,
                23,
                4,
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
                0.084 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(72 + 14 * sin(tau * v), 689 - u * 47)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (74, 681))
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
        [0.114, 0.117, 0.118, 0.119, 0.111, 0.076, 0.057, 0.044, 0.037],
        lambda u, v: uv(
            (97 - 69 * u if u < 0.564 else 134 - 44 * u) + 9 * sin(tau * v),
            (152 + 74 * u if u < 0.564 else 192 + 147 * u),
        ),
    )
    textile(a, 0.103 * X, 0.111 * Y, 0.109 * Z, group(upper), (88, 169))
    # Ochre sleeve quilted to the elbow. Narrow cuff layered over the ceramic joint.
    for i in [0.134, 0.243, 0.359, 0.451, 0.519]:
        tube(lambda u: sleeve(i + 0.016 * sin(tau * u), u), 0.006, sw(i), reed, 27, 5)
    for j in range(8):
        tube(
            lambda u: sleeve(0.468 * u + 0.049, j / 8 + 0.0041 * sin(31 * u)),
            0.003,
            lambda u: sw(0.468 * u + 0.049),
            reed,
            23,
            4,
        )
    h = arms[s][2]
    w = group("Hand." + str(s))
    q = group(f"Forearm.{s}")
    elbow = arms[s][1]
    u = (h - elbow).normalized()
    e = u.orthogonal().normalized()
    f = u.cross(e)
    for t, r, m in [
        (0, 0.114, linen),
        (0.076, 0.106, tar),
        (0.118, 0.103, brass),
        (0.186, 0.093, iron),
        (0.241, 0.085, gold),
        (0.933, 0.054, brass),
    ]:
        ring(elbow.lerp(h, t), r * e, r * f, 0.015, q, m, 21, 6)
    if s < 0:
        tube(lambda t: h.lerp(elbow, t), lambda t: 0.044 + 0.039 * t, q, skin, 13, 12)
        tube(
            lambda t: h.lerp(elbow, t * 0.479),
            lambda t: 0.05 + 0.024 * t,
            q,
            tar,
            9,
            12,
        )
        oval(
            h + 0.033 * X + 0.048 * F - 0.021 * Z,
            0.066 * X,
            0.041 * Y,
            0.052 * Z,
            skin,
            w,
        )
        for i in range(4):
            p = h + 0.054 * X + 0.067 * F + (0.021 - 0.022 * i) * Z
            arc(
                [
                    p,
                    p + 0.051 * X + 0.016 * F,
                    p + 0.084 * X - 0.016 * Z,
                    p + 0.094 * X + 0.016 * Y - 0.037 * Z,
                ],
                lambda t: 0.013 - 0.004 * t,
                w,
                skin,
                13,
                8,
            )
        arc(
            [h + 0.067 * Z, h + 0.048 * X + 0.079 * Z, h + 0.084 * X + 0.062 * Z],
            0.015,
            w,
            skin,
            10,
            8,
        )
    else:
        tube(
            lambda t: h.lerp(elbow, 0.869 * t),
            lambda t: 0.044 + 0.039 * t + 0.004 * sin(t * tau * 2),
            q,
            ceramic,
            21,
            18,
        )
        tube(lambda t: h.lerp(elbow, t), lambda t: 0.021 + 0.026 * t, q, iron, 13, 11)
        for j in range(5):

            def lead(t):
                a = j * tau / 5 + 0.6 * t
                return h.lerp(elbow, 0.872 * t) + (0.032 + 0.029 * t) * (
                    e * cos(a) + f * sin(a)
                )

            tube(lead, 0.006, q, wire, 13, 6)
        oval(h + 0.061 * X, 0.091 * X, 0.079 * Y, 0.034 * Z, ceramic, w, 24, 14)
        ring(h + 0.059 * X, 0.041 * X, 0.044 * Y, 0.006, w, wire)
        for i, p in enumerate(digits):
            n = group(f"Ceramic.{i}")
            end = group(f"Core.{i}")
            arc([h, h + 0.069 * X, p], 0.005, w, wire, 10, 6)
            e = p + 0.049 * X
            fingertip = e + X * [0.042, 0.058, 0.07, 0.062, 0.048][i] + 0.007 * Z
            if i == 0:
                fingertip = s * 0.041 * X + e + 0.026 * Z
            for a, b, weight in ((p, e, n), (e, fingertip, end)):
                tube(
                    lambda t: a.lerp(b, t),
                    lambda t: 0.0124 + 0.0021 * cos(pi * t),
                    weight,
                    ceramic,
                    9,
                    11,
                )
                arc([a, b], 0.0047, weight, wire, 5, 6)
                bead(a, 0.0125, weight, brass)
            oval(fingertip, 0.012 * X, 0.012 * Y, 0.012 * Z, ceramic, end, 10, 7)

for j in range(3):
    p = V((-0.134 + j * 0.092, -0.248, 1.139))
    w = group(f"Key.{j}")
    hook = p - 0.066 * Z
    arc([p, p + 0.079 * Z], 0.012, waist, tar)
    ring(p, 0.024 * X, 0.034 * Z, 0.005, w, brass)
    if j == 0:
        arc(
            [hook, hook - 0.056 * X - 0.086 * Z, hook + 0.056 * X - 0.086 * Z, hook],
            0.012,
            w,
            gold,
            11,
            7,
        )
        arc([hook - 0.081 * Z, hook - 0.176 * Z], 0.011, w, gold)
        bead(hook - 0.181 * Z, 0.016, w, gold)
    elif j == 1:
        arc([p - 0.032 * Z, hook - 0.066 * Z], 0.006, w, ash)
        for s in sides:
            arc(
                [
                    hook - 0.061 * Z,
                    hook - 0.078 * Z + 0.019 * s * X,
                    hook - 0.142 * Z + 0.019 * s * X,
                ],
                0.007,
                w,
                ash,
                7,
                6,
            )
    else:
        arc([p - 0.031 * Z, hook], 0.008, w, brass)
        oval(hook, 0.032 * X, 0.013 * Y, 0.031 * Z, bone, w)
        bead(hook + 0.012 * F, 0.007, w, ebony)
    arc([p - 0.022 * Z, p - 0.062 * Z], 0.006, w, brass)
p = V((-0.323, -0.121, 0.997))
w = group("Pouch")
oval(p, 0.103 * X, 0.096 * Y, 0.144 * Z, tar, w)
arc(
    [
        p - 0.071 * X + 0.096 * F + 0.044 * Z,
        p + 0.07 * F + 0.051 * Z,
        p + 0.071 * X + 0.096 * F + 0.044 * Z,
    ],
    0.024,
    w,
    reed,
)
bead(p + 0.111 * F + 0.047 * Z, 0.018, w, brass)
w = group("Towel")


def towel(t, v):
    p = V(
        (
            0.274 + 0.063 * t + 0.14 * (v - 0.5),
            -0.158 - 0.139 * t + 0.026 * cos(14 * v),
            1.147 - 0.403 * t - 0.11 * t**4 * (v - 0.5),
        )
    )
    return p, w, uv(279 + 27 * v, 317 + 74 * t)


grid(22, 21, towel, linen)
for t in [0.694, 0.726, 0.818]:
    tube(lambda v: towel(t, v)[0] + 0.004 * F, 0.005, w, rust, 31, 6)
for i, p in enumerate(digits):
    w = group(f"Arc.{i}")
    ring(p, 0.114 * X, 0.117 * Z, 0.008, w, spark, 20, 6)
    for j in sides:
        arc(
            [
                p + 0.13 * j * X,
                p + 0.057 * Z,
                p + 0.031 * j * Y - 0.068 * Z,
                p + 0.129 * F - 0.143 * Z,
            ],
            0.011,
            w,
            spark,
            12,
            6,
        )
    bead(p, 0.041, w, wire)
mesh.finish("Third Veto")
counts = dict(Idle=116, Move=42, Attack=86, Hit=28, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    step = float(name == "Move")
    pull = cue(0, 14, 24, 33)
    send = cue(17, 32, 58, 77)
    signal = cue(19, 34, 63, 74)
    stop = cue(60, 68, 71, 84)
    hit = beat("Hit", 0, 0.239, 0.304, 0.667)
    shake = beat("Hit", 0.292, 0.534, 0.626, 0.938)
    check = beat("Idle", 0.102, 0.364, 0.574, 0.819)
    right = beat("Victory", 0.07, 0.314, 0.629, 0.937)
    oath = beat("Victory", 0.231, 0.457, 0.578, 0.817)
    kneel = beat("Yield", 0.056, 0.738)
    sink = beat("Yield", 0.318, 0.946)
    b = sin(p)
    shift = V(
        (
            0.019 * b
            + 0.034 * step * sin(p)
            - 0.064 * send
            + 0.067 * pull
            - 0.091 * hit,
            0.006 * cos(p) + 0.099 * pull - 0.174 * send + 0.136 * hit - 0.089 * kneel,
            -0.017
            + 0.013 * b
            - 0.052 * step
            - 0.024 * step * cos(2 * p)
            - 0.063 * pull
            - 0.019 * send
            - 0.078 * hit
            - 0.20 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + step * (
            0.237 * cos(phase) * Y + 0.154 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, disp = solve(a, k, h, a + shift, target, F + 0.173 * s * X)
        key(f"Thigh.{s}", uq, disp)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Panel.{s}",
            Q(
                X,
                -0.017
                + 0.149 * step * cos(phase)
                - 0.061 * send
                + 0.085 * pull
                - 0.171 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.023
                    + 0.019 * sin(p + s)
                    + 0.046 * step
                    + 0.117 * hit
                    + 0.139 * kneel
                ),
            ),
            0.063 * kneel * Z,
        )
    key("Hem", Q(X, -0.036 + 0.028 * b - 0.181 * step - 0.197 * hit - 0.338 * kneel))
    body = Q(
        Z,
        0.051 * b
        + 0.143 * step * cos(p)
        + 0.309 * pull
        - 0.391 * send
        + 0.167 * stop
        - 0.236 * hit
        - 0.164 * check,
    ) @ Q(
        X,
        0.022 * cos(p)
        + 0.061 * step
        - 0.101 * pull
        + 0.176 * send
        - 0.241 * hit
        + 0.166 * shake
        + 0.406 * kneel
        - 0.107 * right,
    )
    key("Chest", body)
    gaze = Q(
        Z,
        0.116
        + 0.112 * b
        + 0.376 * check
        - 0.241 * pull
        + 0.184 * send
        - 0.231 * shake
        + 0.361 * right,
    ) @ Q(
        X,
        -0.109
        + 0.037 * cos(2 * p)
        + 0.277 * check
        + 0.184 * pull
        - 0.154 * send
        + 0.189 * hit
        + 0.212 * right
        - 0.254 * oath
        + 0.446 * sink,
    )
    key("Head", gaze)
    key(
        "Towel",
        Q(
            X,
            0.041 * b
            - 0.173 * step * cos(p)
            - 0.273 * pull
            + 0.347 * send
            - 0.277 * hit
            - 0.316 * sink,
        )
        @ Q(Y, -0.049 - 0.153 * pull - 0.153 * shake),
    )
    key(
        "Pouch",
        Q(
            X,
            0.044 * sin(2 * p)
            + 0.121 * step * cos(p)
            + 0.14 * pull
            - 0.219 * send
            - 0.288 * sink,
        ),
    )
    for j in range(3):
        key(
            f"Key.{j}",
            Q(
                X,
                -0.236
                + 0.073 * sin(p + j)
                - 0.174 * step
                + 0.142 * pull
                - 0.337 * send
                + 0.102 * stop
                - 0.316 * hit
                - 0.376 * kneel,
            )
            @ Q(
                Z,
                0.178 * sin(2 * p + 0.21 * j)
                + 0.39 * step
                + 0.447 * send
                - 0.383 * pull,
            ),
        )
    for s, (a, k, h) in arms.items():
        if s < 0:
            pos = (
                h
                + V((-0.109, 0.116, 0.139)) * hit
                + V((-0.104, 0.019, -0.095)) * step
                + V((0.039, -0.117, 0.221)) * pull
                + V((-0.072, 0.067, -0.17)) * send
                + V((0.079, -0.168, 0.171)) * kneel
            )
            rot = Q(Z, 0.083 + 0.179 * hit - 0.251 * pull) @ Q(
                Y, 0.06 + 0.641 * send + 0.184 * step
            )
        else:
            pos = (
                h
                + V((-0.193, 0.119, -0.168)) * step
                + V((-0.328, -0.071, 0.158)) * pull
                + V((-0.529, -0.446, 0.242)) * send
                + V((0.176, 0.061, -0.147)) * stop
                + V((-0.069, 0.041, 0.104)) * hit
                + V((-0.228, -0.097, 0.451)) * right
                + V((-0.21, -0.107, -0.221)) * kneel
            )
            rot = (
                Q(Z, -0.208 + 0.082 * b - 0.217 * check - 1.231 * send - 0.431 * right)
                @ Q(
                    Y,
                    -0.129
                    + 0.047 * cos(p)
                    + 0.774 * step
                    - 0.641 * pull
                    + 0.126 * send
                    + 0.463 * hit
                    - 0.427 * right
                    + 0.743 * kneel,
                )
                @ Q(X, 0.872 + 0.112 * check - 0.347 * send)
            )
            hand = pos + shift
            handrot = rot
        start = chest + body @ (a - chest)
        uq, lq, disp = solve(a, k, h, start, pos, X * s * 0.481 + Y * 0.498 - Z * 0.761)
        key(f"Arm.{s}", body.inverted() @ uq, body.inverted() @ disp)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    for i, q in enumerate(digits):
        f = 36 + 7 * i
        release = cue(f - 12, f, f + 1, f + 17)
        curl = (
            0.189
            + 0.091 * sin(2 * p + 0.711 * i)
            + 0.193 * step
            + 0.171 * check
            + 0.632 * pull
            - 0.136 * send
            - 0.261 * release
            + 0.671 * hit
            + 0.181 * right
            - 0.322 * oath
            + 0.561 * sink
        )
        rot = Q(Z, (-0.833 if i == 0 else 0.148 * (i - 2.5)) - 0.079 * send) @ Q(
            Y, -curl
        )
        fold = Q(Y, -0.784 * curl)
        key(f"Ceramic.{i}", rot)
        key(f"Core.{i}", fold)
        source = hand + handrot @ (
            q - arms[1][2] + rot @ (0.049 * X + fold @ (0.042 * X))
        )
        end = V(((i - 2) * 0.22, -1.995, 0.391 + 0.057 * i))
        loc = source.lerp(end, release) + (0.173 * Z + 0.074 * cos(i) * X) * sin(
            pi * release
        )
        n = f"Arc.{i}"
        key(n, Q(Z, tau * release) @ Q(X, 0.616 * release), loc - shift - q)
        rig.pose.bones[n].scale = (0.011 + 1.067 * release,) * 3
        rig.pose.bones[n].keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
