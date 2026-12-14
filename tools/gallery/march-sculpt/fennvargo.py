"""Fenn Vargo • Counter of Teeth. Blender 4.3 -- model.glb."""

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
    "Fenn Vargo", bpy.data.armatures.new("Last Ration")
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
rng = random.Random(993948)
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
    hip = V((s * 0.132, 0, 1.05))
    knee = V((s * 0.143, -0.058, 0.578))
    ankle = V((s * 0.179, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.213, 0, 1.642))
    elbow = V((s * 0.316, 0.016, 1.391))
    wrist = V((-0.361, -0.099, 1.111)) if s < 0 else V((0.368, -0.117, 1.099))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.211 * s * X, chest + 0.347 * s * X - 0.645 * Z, "Root")
    for j in range(4):
        pivot = wrist - 0.094 * Z + 0.019 * s * X + (0.035 - 0.022 * j) * F
        joint(f"Finger.{s}.{j}", pivot, pivot - 0.082 * Z, f"Hand.{s}")
rope = V((-0.201, -0.139, 1.147))
box = V((0.212, -0.151, 1.121))
loop = V((0, -0.192, 1.422))
joint("Ration", box, box - 0.269 * Z, "Root")
joint("Rope", rope, rope - 0.328 * Z, "Root")
joint("Count", loop, loop - 0.166 * Z, "Chest")
for i in range(11):
    p = loop + 0.091 * (sin(0.266 * (i - 5)) * X - cos(0.266 * (i - 5)) * Z)
    joint(f"Tag.{i}", p, p - 0.102 * Z, "Count")
    joint(f"Echo.{i}", p, p - 0.071 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Travel wool",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-fenn_vargo_counter_of_teeth.webp",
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


def uv(x, y):
    return (x / 471, 1 - y / 720)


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
mm = 0.000536


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-269, 54, -129, 63),
    (-248, 98, -108, 109),
    (-201, 137, -69, 158),
    (-161, 149, -41, 177),
    (-113, 162, -16, 197),
    (-74, 171, -9, 207),
    (-31, 172, 2, 219),
    (0, 174, 9, 213),
    (58, 178, 21, 227),
    (116, 174, 22, 218),
    (176, 155, 21, 201),
    (228, 128, 32, 167),
    (264, 76, 38, 113),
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
    f = -22 * g(x - 108, z + 61, 63, 51) + 17 * g(x - 114, z + 145, 46, 39)
    f += 18 * g(x - 84, z - 3, 55, 32) - 26 * g(x - 71, z - 39, 62, 24)
    f -= (
        27 * g(x, z - 16, 21, 63)
        + 36 * g(x, z + 34, 26, 59)
        + 47 * g(x, z + 79, 29, 33)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 17 * g(x, z + 107, 14, 18)
    f += 10 * g(x - (46 - (z + 92) * 0.47), z + 135, 7, 52)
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
        f += 2.68 * g(x, z - 79 - j * 21 - 0.001 * x * x, 96, 3.4)
        f += 3.19 * g(x - 142, z + 18 - j * 8 + 0.21 * (x - 117), 27, 2.8)
    f += 4 * g(x - 88, z + 66 + 0.007 * (x - 82) ** 2, 53, 7) + 4 * g(
        x - 79, z + 181, 7, 31
    )
    return f + 4 * g(x - 83, z + 141, 14, 39) - 7 * g(x - 57, z + 235, 26, 31)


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
px = (234 + 0.153 * x + 0.0004 * z) * aw / 471
py = (35 - 0.137 * z + 0.000043 * z * z + 0.002 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(914).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.522, 0.383, 0.318])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.539 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Pocked sallow", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Fenn • Ration stubble", width=W, height=D)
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
            -3 - 2 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Smoky hazel " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Fenn iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.49) * 82
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.051, 0.032, 0.024)
                if r < 8.02
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.292 + tint, 0.213 + tint, 0.158 + tint)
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
        + sin(pi * u) * ((14 if k else -18) * v + 2.3 * cos(5 * pi * u) * v)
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
    [-0.027, -0.093, -0.043]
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
# Sparse stubble follows the plane of both cheeks and a shaven crown.
for j in range(702):
    x = rand(-136, 136)
    z = rand(-243, -111)
    if abs(x) > section(z)[0] - 0.5 or (abs(x) < 77 and z > -211):
        continue
    p = facepos(x, z, 1.7)
    arc(
        [p, p - 0.0027 * Z + 0.0004 * F],
        0.00034,
        H,
        rng.choice((brow, hair, ash)),
        1,
        3,
    )
for j in range(376):
    z = rand(51, 228)
    a = rand(0.96, tau - 0.96)
    w, y, d = section(z)
    p = pt((1 + w) * sin(a), y - (d + 1) * cos(a), z)
    arc([p, p + 0.002 * Y - 0.002 * Z], 0.00042, H, hair, 1, 3)

# Loop the weave around the waist. This keeps the pale tooth and rope paint
# on their own shapes instead of repeating them in horizontal bands.
fabric = finish("Ash wool", (0.058, 0.049, 0.038), rough=0.846)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Vargo • cross weave", width=512, height=512)
yy, xx = np.mgrid[0:512, 0:512]
thread = np.random.default_rng(291).normal(0.934, 0.193, (512, 512))
thread += 0.071 * np.cos(tau * (17 * xx + 3 * yy) / 512) + 0.082 * np.sin(
    tau * (11 * xx - 4 * yy) / 512
)
thread += 0.061 * np.cos(tau * (63 * xx - 48 * yy) / 512) + 0.036 * np.sin(
    tau * (104 * xx + 11 * yy) / 512
)
thread += 0.021 * np.cos(tau * (xx + yy) / 2)
pix = np.ones((512, 512, 4), np.float32)
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.229, 0.201, 0.176)), 0, 1)
image.pixels.foreach_set(pix.ravel())
image.pack()
node = canvas.nodes.new("ShaderNodeTexImage")
node.image = image
canvas.links.new(node.outputs[0], canvas.nodes["Principled BSDF"].inputs["Base Color"])


# Patched travelling coat, with a real split rather than a painted stripe.
def jacket(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.213, 0.172, 1.041),
            (0.201, 0.15, 1.169),
            (0.214, 0.149, 1.283),
            (0.239, 0.154, 1.404),
            (0.241, 0.155, 1.54),
            (0.247, 0.133, 1.617),
            (0.21, 0.112, 1.661),
            (0.09, 0.088, 1.711),
        ],
        t,
    )
    d = 0.006 * sin(17 * a + 8 * t) + 0.011 * sin(27 * a - 11 * t)
    return (
        V(((x + d) * sin(a), -(y + d) * cos(a) - 0.012, z)),
        mix("Root", "Chest", ease((t - 0.078) / 0.216)),
        (v, t),
    )


grid(41, 68, jacket, fabric)
for s in sides:
    tube(
        lambda t: jacket(t, s * 0.011)[0] + 0.009 * F,
        0.009,
        lambda t: jacket(t, 0)[1],
        tar,
        31,
        6,
    )
for j in range(7):
    t = 0.123 * j + 0.14
    p, w, u = jacket(t, 0.012)
    bead(p + 0.016 * F, 0.012, w, brass)
# Cowl and two scalloped tiers. The highest arc of each tier falls across the back.
oval(V((0, 0, 1.753)), 0.073 * X, 0.076 * Y, 0.124 * Z, skin, torso)
for j in range(7):

    def wrap(t):
        a = tau * t
        r = 0.121 + 0.017 * sin(j * 0.521) + 0.009 * cos(4 * a + j)
        return V(
            (
                r * sin(a),
                -r * cos(a),
                1.656 + 0.022 * j - 0.061 * max(0, cos(a)) + 0.014 * sin(3 * a + j),
            )
        )

    tube(
        wrap,
        0.024,
        torso,
        panel,
        56,
        8,
        lambda t, v: uv(230 + 19 * sin(t * tau), 104 + 8 * cos(tau * v)),
    )
for i in range(2):

    def cape(t, v):
        a = 0.631 + (tau - 1.262) * v
        fold = 0.009 * cos(31 * a + 2 * t) + 0.009 * sin(17 * a - 2 * t)
        x = 0.119 + (0.246 - 0.027 * i) * t**0.773 + fold
        y = 0.104 + 0.089 * t + fold
        z = (
            1.731
            - (0.319 - 0.122 * i) * t
            + 0.079 * sin(pi * t)
            - 0.077 * cos(2 * a) * t
            + 0.009 * sin(13 * a) * t
        )
        return (
            V((x * sin(a), -y * cos(a), z)),
            torso,
            uv((147 if i == 1 else 135) + 16 * sin(a), 125 + 42 * t + 31 * (1 - i)),
        )

    grid(23, 91, cape, panel)
    tube(lambda t: cape(1, t)[0], 0.008, torso, tar, 95, 5)
    for j in range(27):
        u = j / 26
        p = cape(0.943, u)[0]
        bead(p, 0.011, torso, brass)
        for k in range(3):
            q = cape(0.999, (u + 0.01 * k) % 0.999)[0]
            arc(
                [q, q + rand(0.002, 0.017) * Y - rand(0.012, 0.032) * Z],
                0.002,
                torso,
                reed,
                3,
                4,
            )
for s in sides:
    w = group(f"Flap.{s}")

    def skirt(t, v):
        a = s * (0.121 + (pi - 0.099) * v)
        d = 0.008 * sin(7 * t + 19 * v) + 0.012 * cos(17 * v)
        z = 1.193 - t * (0.682 + 0.117 * sin(a) ** 2 + 0.021 * sin(38 * v))
        return (
            V(((0.217 + 0.135 * t + d) * sin(a), -(0.174 + 0.121 * t + d) * cos(a), z)),
            mix("Root", f"Flap.{s}", ease(t / 0.662)),
            (v, t),
        )

    grid(41, 49, skirt, fabric, s > 0)
    for j in range(62):
        p = skirt(0.997, rand(0, 1))[0]
        arc(
            [p, p + rand(-0.016, 0.016) * X - rand(0.011, 0.038) * Z],
            rand(0.001, 0.003),
            w,
            rng.choice([tar, reed, cloak]),
            2,
            4,
        )
    for j in range(2):
        y = 0.451 + 0.318 * j + 0.09 * s
        x = 0.114 + 0.033 * j

        def repair(u, v):
            p, wt, _ = skirt(y + 0.112 * u, x + 0.104 * v)
            return p + 0.005 * s * X + 0.005 * F, wt, uv(162 + 15 * u, 462 + 17 * v)

        grid(7, 7, repair, fold if s < 0 else cloak, s > 0)
        for i in range(8):
            for edge in [0, 1]:
                u = (i + 0.5) / 8
                p, wt, _ = repair(u, edge)
                arc(
                    [p - 0.011 * s * X, p + 0.016 * F, p + 0.013 * s * X],
                    0.0018,
                    wt,
                    reed,
                    4,
                    4,
                )


def belt(t, v):
    a = tau * v
    return (
        V(
            (
                0.229 * sin(a),
                -0.188 * cos(a) - 0.013,
                1.122 + 0.074 * t + 0.015 * sin(a),
            )
        ),
        waist,
        uv(198 + 12 * sin(a), 295 - 11 * t),
    )


grid(6, 63, belt, tar)
for j in [0, 1]:
    tube(lambda t: belt(j, t)[0], 0.0047, waist, reed, 57, 5)
p = V((0, -0.219, 1.156))
for s in sides:
    arc(
        [p + 0.046 * s * X - 0.037 * Z, p + 0.046 * s * X + 0.037 * Z],
        0.007,
        waist,
        brass,
    )
    arc(
        [p - 0.046 * X + 0.037 * s * Z, p + 0.046 * X + 0.037 * s * Z],
        0.007,
        waist,
        brass,
    )
arc([p - 0.048 * X, p + 0.016 * X - 0.009 * Y], 0.005, waist, brass)
for j in range(9):
    a = tau * (j + 0.51) / 9
    p = belt(0.51, a / tau)[0]
    n = V((sin(a), -cos(a), 0))
    arc(
        [
            p - 0.059 * Z,
            p - 0.038 * Z + 0.011 * n,
            p + 0.038 * Z + 0.011 * n,
            p + 0.059 * Z,
        ],
        0.013,
        waist,
        tar,
    )
    bead(p + 0.021 * n + 0.023 * Z, 0.005, waist, brass)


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
        [0.107, 0.116, 0.118, 0.111, 0.103, 0.091, 0.074, 0.067, 0.057],
        lambda u, v: uv(154 + 13 * sin(tau * v), 483 + 137 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(151 + 12 * sin(tau * v), 682 - u * 34)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (148, 686))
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
        [0.081, 0.084, 0.088, 0.091, 0.089, 0.067, 0.055, 0.046, 0.039],
        lambda u, v: uv(
            (151 - 64 * u if u < 0.564 else 134 - 44 * u) + 9 * sin(tau * v),
            (196 + 104 * u if u < 0.564 else 192 + 147 * u),
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (164, 174))
    for i in [0.324, 0.51, 0.573, 0.641, 0.766, 0.846]:
        tube(lambda t: sleeve(i + 0.011 * sin(tau * t), t), 0.007, sw(i), tar, 24, 5)
    a, k, h = arms[s]
    cuff = group(lower)
    tube(
        lambda t: h.lerp(k, t * 0.391),
        lambda t: 0.059 + 0.008 * cos(t * tau),
        cuff,
        panel,
        13,
        19,
        lambda t, v: uv(112 + 11 * sin(v * tau), 325 + 6 * cos(t * tau)),
    )
    hand = group(f"Hand.{s}")
    oval(h - 0.046 * Z, 0.033 * X, 0.052 * Y, 0.078 * Z, skin, hand, 19, 11)
    arc(
        [
            h - 0.012 * s * X - 0.014 * Z,
            h - 0.028 * s * X + 0.041 * F - 0.056 * Z,
            h - 0.041 * s * X + 0.066 * F - 0.091 * Z,
            h - 0.048 * s * X + 0.071 * F - 0.112 * Z,
        ],
        lambda t: 0.017 - 0.007 * t,
        hand,
        skin,
        17,
        8,
    )
    for i in range(4):
        p = h - 0.094 * Z + 0.019 * s * X + (0.035 - 0.022 * i) * F
        length = [0.092, 0.102, 0.093, 0.078][i]
        w = group(f"Finger.{s}.{i}")

        def digit(t):
            return p - 0.03 * s * X * t * t - t * length * Z + 0.013 * (1.5 - i) * F * t

        tube(
            digit, lambda u: 0.0117 + 0.0011 * cos(13 * u) - 0.0027 * u, w, skin, 14, 9
        )
        oval(digit(1), 0.009 * X, 0.009 * Y, 0.01 * Z, skin, w, 9, 6)
        oval(
            digit(0.897) + s * 0.009 * X, 0.002 * X, 0.006 * Y, 0.009 * Z, reed, w, 8, 6
        )
        arc(
            [p, p + 0.021 * Z + 0.003 * s * X, h + 0.019 * s * X],
            0.002,
            hand,
            skin,
            7,
            4,
        )

# One measured ring. Each counter has its own engraved number, joint and loose eye.
C = group("Count")
for s in sides:
    path0 = [
        loop + 0.069 * s * X + 0.069 * Z,
        V((s * 0.108, -0.174, 1.551)),
        V((s * 0.129, -0.102, 1.725)),
        V((s * 0.141, 0.084, 1.736)),
        V((s * 0.08, 0.171, 1.514)),
        V((0, 0.192, 1.438)),
    ]
    arc(path0, 0.018, torso, tar, 35, 9)
    for j in range(13):
        bead(path(path0, (j + 0.5) / 13) - 0.019 * Y, 0.004, torso, brass)
ring(loop, 0.093 * X, 0.093 * Z, 0.008, C, brass, 51, 9)
numbers = [
    "abcefg",
    "cf",
    "acdeg",
    "acdfg",
    "bcdf",
    "abdfg",
    "abdefg",
    "acf",
    "abcdefg",
    "abcdfg",
]
strokes = dict(
    a=(0, 2, 1, 2),
    b=(0, 1, 0, 2),
    c=(1, 1, 1, 2),
    d=(0, 1, 1, 1),
    e=(0, 0, 0, 1),
    f=(1, 0, 1, 1),
    g=(0, 0, 1, 0),
)
pulse = finish("Memory", (0.684, 0.136, 0.017), 0.133, 0.37, 1.46)
pulse.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.592,
    0.087,
    0.029,
    1,
)
echoes = []
for i in range(11):
    a = 0.266 * (i - 5)
    p = loop + 0.091 * (sin(a) * X - cos(a) * Z)
    w = group(f"Tag.{i}")
    ring(p, 0.017 * Y, 0.016 * Z, 0.004, w, brass, 16, 5)

    def tooth(t, v):
        a = v * tau
        d, z, r = profile(
            [
                (0, 0.009, 0.004),
                (0.014, 0.012, 0.013),
                (0.028, 0.013, 0.017),
                (0.053, 0.021, 0.016),
                (0.091, 0.031, 0.001),
            ],
            t,
        )
        return (
            p - d * Z + z * F + r * (cos(a) * X + 0.721 * sin(a) * Y),
            w,
            uv(238, 243),
        )

    grid(14, 12, tooth, bone, True)
    digits = str(i + 1)
    for j, d in enumerate(digits):
        start = (
            p
            + 0.026 * F
            - 0.041 * Z
            + (0.009 * (j - (len(digits) - 1) / 2) - 0.003) * X
        )
        for letter in numbers[int(d)]:
            x1, y1, x2, y2 = strokes[letter]
            arc(
                [
                    start + x * 0.006 * X + y * 0.006 * Z
                    for x, y in ((x1, y1), (x2, y2))
                ],
                0.00096,
                w,
                tar,
                1,
                5,
            )
    echoes.append(p)
    n = group(f"Echo.{i}")
    ring(p, 0.061 * X, 0.061 * Z, 0.008, n, pulse, 17, 6)
    tube(
        lambda t: p - 0.176 * t * Z,
        lambda t: 0.041 * (1.004 - t) ** 0.61,
        n,
        bone,
        8,
        9,
    )
    bead(p, 0.041, n, pulse)
q = group("Rope")
for i in range(4):

    def coil(t):
        a = t * tau
        return rope + V(
            (
                -0.043 - 0.029 * sin(a) - 0.088 * sin(a),
                -0.061 - 0.019 * i + 0.039 * cos(a),
                -0.149 + 0.019 * i + 0.176 * cos(a),
            )
        )

    for j in range(3):
        tube(
            lambda t: coil(t)
            + 0.006 * V((cos(121 * t + tau * j / 3), sin(121 * t + tau * j / 3), 0)),
            0.006,
            q,
            reed,
            121,
            4,
        )
for j in range(4):
    ring(
        rope + V((-0.04, -0.087, -0.031 - 0.009 * j)),
        0.084 * X,
        0.068 * Y,
        0.008,
        q,
        reed,
    )
arc(
    [
        rope + 0.04 * X + 0.071 * Z,
        rope - 0.031 * X + 0.023 * Z - 0.081 * Y,
        rope - 0.083 * X - 0.114 * Z - 0.089 * Y,
    ],
    0.022,
    q,
    reed,
)
q = group("Ration")
p = box + 0.023 * X + 0.039 * F
arc([box + 0.069 * Z, p, p - 0.092 * Z], 0.026, q, tar)
tube(
    lambda t: p - 0.034 * Z - 0.208 * t * Z,
    lambda t: 0.063 + 0.008 * sin(pi * t),
    q,
    ebony,
    16,
    24,
)
for j in (0, 0.11, 0.869, 1):
    ring(p - (0.034 + 0.208 * j) * Z, 0.071 * X, 0.071 * Y, 0.006, q, brass, 26, 6)
oval(p - 0.038 * Z, 0.071 * X, 0.071 * Y, 0.017 * Z, tar, q)
oval(p - 0.241 * Z, 0.071 * X, 0.071 * Y, 0.014 * Z, tar, q)
seal = finish("Red office", (0.156, 0.029, 0.016), 0.071, 0.439)
arc(
    [p - 0.017 * Z, p + 0.075 * F - 0.042 * Z, p + 0.076 * F - 0.194 * Z],
    0.006,
    q,
    reed,
)
oval(p + 0.077 * F - 0.114 * Z, 0.028 * X, 0.016 * Y, 0.029 * Z, seal, q)
ring(p + 0.091 * F - 0.114 * Z, 0.019 * X, 0.019 * Z, 0.003, q, brass)
mesh.finish("Last Ration")
counts = dict(Idle=116, Move=42, Attack=86, Hit=28, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    step = float(name == "Move")
    wind = cue(2, 12, 19, 37)
    lift = cue(8, 23, 35, 58)
    strike = cue(21, 41, 48, 66)
    follow = cue(42, 54, 57, 77)
    hit = beat("Hit", 0, 0.226, 0.304, 0.784)
    gasp = beat("Hit", 0.314, 0.567, 0.611, 0.963)
    grant = beat("Victory", 0.024, 0.426, 0.704, 0.984)
    drink = beat("Victory", 0.241, 0.449, 0.516, 0.689)
    nod = beat("Victory", 0.639, 0.784, 0.828, 0.946)
    kneel = beat("Yield", 0.074, 0.836)
    bow = beat("Yield", 0.216, 0.932)
    breath = sin(p)
    glance = beat("Idle", 0.134, 0.316, 0.478, 0.711)
    offset = V(
        (
            0.009 * breath
            + 0.037 * step * sin(p)
            + 0.042 * wind
            - 0.104 * strike
            + 0.051 * hit,
            -0.006 * breath
            + 0.081 * wind
            - 0.142 * strike
            + 0.052 * hit
            - 0.037 * gasp
            - 0.073 * bow,
            -0.022
            - 0.007 * breath
            - 0.038 * step
            - 0.019 * step * cos(2 * p)
            - 0.083 * wind
            - 0.091 * strike
            - 0.052 * hit
            - 0.047 * gasp
            - 0.224 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + step * (
            0.216 * cos(phase) * Y + 0.141 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, disp = solve(a, k, h, a + offset, target, F + 0.147 * s * X)
        key(f"Thigh.{s}", uq, disp)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Flap.{s}",
            Q(
                X,
                -0.043
                + 0.163 * step * cos(phase)
                - 0.087 * strike
                + 0.084 * wind
                - 0.188 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.017
                    + 0.022 * sin(p + s)
                    + 0.079 * step
                    + 0.163 * hit
                    + 0.19 * kneel
                ),
            ),
            0.076 * kneel * Z,
        )
    key("Hem", Q(X, 0.036 * breath - 0.127 * step - 0.271 * hit))
    turn = Q(
        Z,
        0.048 * breath
        + 0.148 * step * cos(p)
        - 0.304 * wind
        + 0.341 * strike
        + 0.217 * hit
        - 0.15 * gasp
        + 0.116 * glance,
    ) @ Q(
        X,
        0.022 * cos(p)
        + 0.103 * step
        - 0.114 * wind
        + 0.221 * strike
        - 0.221 * hit
        + 0.181 * gasp
        + 0.384 * kneel
        - 0.061 * grant,
    )
    key("Chest", turn)
    look = Q(
        Z,
        -0.057
        + 0.11 * breath
        - 0.294 * glance
        + 0.201 * wind
        - 0.236 * strike
        + 0.216 * hit
        + 0.179 * nod,
    ) @ Q(
        X,
        -0.058
        + 0.024 * cos(2 * p)
        + 0.043 * step
        + 0.296 * wind
        - 0.202 * strike
        + 0.117 * follow
        - 0.121 * hit
        + 0.242 * gasp
        + 0.538 * bow
        + 0.184 * grant
        - 0.271 * drink,
    )
    key("Head", look)
    key(
        "Ration",
        Q(
            X,
            0.036 * sin(p)
            - 0.108 * step * cos(p)
            - 0.267 * wind
            + 0.246 * strike
            - 0.318 * hit
            - 0.304 * bow,
        )
        @ Q(Y, -0.096 - 0.116 * wind - 0.263 * gasp),
    )
    key(
        "Rope",
        Q(
            X,
            0.051 * sin(2 * p)
            + 0.117 * step * cos(p)
            + 0.136 * wind
            - 0.218 * strike
            - 0.317 * bow,
        )
        @ Q(Y, 0.041 + 0.171 * step + 0.157 * strike + 0.179 * hit),
    )
    count = Q(
        X,
        0.037 * sin(2 * p)
        + 0.07 * step
        + 0.089 * wind
        + 0.191 * strike
        - 0.108 * follow
        + 0.127 * hit,
    )
    key("Count", count)
    for s, (a, k, h) in arms.items():
        pos = V((0.413 * s, -0.127 - 0.147 * s * step * cos(p), 1.069 + 0.084 * step))
        pos += (
            V((0.142 * s, 0.126, 0.149)) * hit + V((0.018 * s, -0.116, -0.157)) * gasp
        )
        pos += V((-0.117 * s, -0.14, 0.318)) * kneel
        if s > 0:
            pos += (
                V((-0.117, -0.183, 0.118)) * wind
                + V((0.081, -0.146, 0.309)) * lift
                + V((-0.172, -0.134, 0.033)) * strike
            )
            pos += V((-0.24, -0.224, 0.317)) * grant
        else:
            pos += (
                V((0.102, -0.141, 0.101)) * wind
                + V((0.119, -0.062, 0.312)) * lift
                + V((0.097, -0.226, 0.268)) * strike
            )
            pos += V((0.107, -0.184, 0.161)) * grant
        start = chest + turn @ (a - chest)
        uq, lq, disp = solve(a, k, h, start, pos, X * s * 0.633 + Y * 0.244 - Z * 0.687)
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ disp)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(
            f"Hand.{s}",
            lq
            @ Q(
                X, -0.071 - 0.124 * lift - 0.233 * strike + 0.213 * wind + 0.116 * gasp
            ),
            pos - h,
        )
        for j in range(4):
            key(
                f"Finger.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.143
                        + 0.058 * j
                        + 0.072 * cos(p + j)
                        + 0.766 * wind
                        - 0.281 * strike
                        + 0.572 * hit
                        + 0.387 * grant
                        + 0.431 * bow
                    ),
                ),
            )
    for i, q in enumerate(echoes):
        a = tau * i / 11
        tag = Q(
            Y,
            -0.147 * (i - 5)
            + 0.048 * sin(p + 0.17 * i)
            + 0.14 * wind
            - 0.176 * strike
            + 0.224 * hit,
        ) @ Q(
            X,
            0.052 * sin(2 * p + 0.081 * i)
            - 0.091 * step
            - 0.061 * wind
            + 0.203 * strike
            + 0.137 * kneel,
        )
        key(f"Tag.{i}", tag)
        fire = cue(23 + 1.318 * i, 47, 51, 68 + i * 0.82)
        origin = chest + turn @ (loop - chest + count @ (q - loop)) + offset
        end = V((0.559 * sin(a), -2.091 - 0.559 * cos(a), 0.341 + 0.066 * sin(2 * a)))
        location = origin.lerp(end, fire) + sin(pi * fire) * (
            0.237 * Z + 0.159 * cos(a) * X
        )
        n = f"Echo.{i}"
        key(n, Q(Z, a * fire) @ Q(X, 0.5 * tau * fire), location - offset - q)
        rig.pose.bones[n].scale = (0.011 + 0.989 * fire,) * 3
        rig.pose.bones[n].keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
