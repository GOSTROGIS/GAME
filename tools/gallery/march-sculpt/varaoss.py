"""Vara Oss • Stiller of Last Returns. Blender 4.3 -- model.glb."""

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
    "Vara Oss", bpy.data.armatures.new("Last crossing")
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
rng = random.Random(773144)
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
    hip = V((s * 0.128, 0, 1.05))
    knee = V((s * 0.182, -0.039, 0.578))
    ankle = V((s * 0.243, 0.031 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.212, 0, 1.623))
    elbow = V((s * 0.311, 0.013, 1.348))
    wrist = V((-0.426, -0.184, 1.111)) if s < 0 else V((0.443, -0.112, 1.107))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.172 * s * X, chest + 0.231 * s * X - 0.557 * Z, "Root")
    ear = head + 0.091 * s * X - 0.039 * Z
    joint(f"Pearl.{s}", ear, ear - 0.083 * Z, "Head")
    if s > 0:
        for j in range(4):
            p = wrist - 0.091 * Z + 0.017 * s * X + (0.037 - 0.023 * j) * F
            joint(f"Finger.{j}", p, p - 0.088 * Z, "Hand.1")
flask = V((0.139, 0.252, 1.556))
tap = flask + 0.357 * X + 0.136 * Z
joint("Still", flask, flask + 0.257 * Z, "Chest")
joint("Tap", tap, tap - 0.264 * Z, "Still")
joint("Bulb", tap - 0.264 * Z, tap - 0.319 * Z, "Tap")
joint("Braid", V((-0.101, -0.074, 1.764)), V((-0.163, -0.241, 1.351)), "Chest")
joint("Scarf", V((-0.237, 0.033, 1.531)), V((-0.373, 0.064, 1.037)), "Chest")
joint("Coil", V((0.169, -0.218, 1.168)), V((0.307, -0.212, 0.704)), "Root")
end = V((0.354, -0.221, 0.672))
joint("Tassel", end, end - 0.457 * Z, "Coil")
cup = arms[-1][2] + V((0.011, -0.087, -0.056))
rimpoint = cup + 0.074 * F
joint("Cup", cup, cup - 0.149 * Z, "Hand.-1")
joint("Rim", rimpoint, rimpoint - 0.082 * Z, "Cup")
joint("Salt", rimpoint, rimpoint + 0.111 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Storm blue",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-vara_oss_stiller_last_returns.webp",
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


skin = finish("Windburn", (0.216, 0.13, 0.081), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Estuary", (0.032, 0.023, 0.017), rough=0.728)
silver = finish("Salt ash", (0.542, 0.488, 0.437), rough=0.735)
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
black = finish("Flooded braid", (0.022, 0.021, 0.016), 0.071, 0.49)
ash = finish("Mousy grey", (0.087, 0.076, 0.063), 0.078, 0.692)
sage = finish("Eel reed", (0.093, 0.092, 0.032), 0.059, 0.682)
olive = finish("Lesser rush", (0.047, 0.061, 0.021), 0.083, 0.622)
wood = finish("Split oak", (0.119, 0.077, 0.051), 0.141, 0.418)
glass = finish("Still water", (0.612, 0.711, 0.731), 0.892, 0.111)
fire = finish("Glass brine", (0.61, 0.867, 0.946), 0.073, 0.238, 1.236)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.511,
    0.812,
    0.918,
    1,
)
tin = finish("Tarnished cup", (0.387, 0.317, 0.242), 0.711, 0.314)
copper = finish("Red copper", (0.437, 0.179, 0.084), 0.748, 0.238)
chalk = finish("Salt crust", (0.663, 0.607, 0.514), 0.171, 0.45)


def uv(x, y):
    return (x / 475, 1 - y / 720)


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
mm = 0.000492


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-274, 0.1, -121, 0.1),
    (-258, 49, -113, 76),
    (-235, 108, -72, 126),
    (-201, 128, -51, 168),
    (-161, 144, -31, 186),
    (-113, 151, -21, 195),
    (-74, 163, -13, 211),
    (-31, 174, 3, 224),
    (0, 168, 12, 217),
    (58, 173, 16, 227),
    (116, 164, 18, 222),
    (176, 155, 25, 199),
    (228, 126, 33, 165),
    (264, 72, 35, 113),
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
    f = -31 * g(x - 107, z + 64, 58, 48) + 8 * g(x - 122, z + 142, 56, 47)
    f += 21 * g(x - 79, z - 3, 57, 31) - 24 * g(x - 77, z - 43, 64, 27)
    f -= (
        26 * g(x, z - 24, 21, 66)
        + 39 * g(x, z + 31, 25, 59)
        + 51 * g(x, z + 82, 29, 33)
    )
    f -= 19 * g(x - 32, z + 95, 16, 19) + 18 * g(x, z + 102, 14, 16)
    f += 10 * g(x - (46 - (z + 96) * 0.49), z + 138, 7, 42)
    f -= 19 * g(x, z + 148, 78, 43) + 5 * g(x - 11, z + 118, 5, 16)
    f += 8 * g(x, z + 197, 53, 12) - 16 * g(x, z + 236, 55, 29)
    f += 3 * g(x - 88, z + 37 + 0.004 * (x - 74) ** 2, 42, 6) + 4 * g(
        x - 146, z - 15, 25, 4
    )
    f += 4 * g(x - 12, z - 56, 5, 21)
    for j in range(3):
        f += 2.42 * g(x, z - 78 - j * 23 - 0.001 * x * x, 94, 3.4)
    return f + 3 * g(x - 84, z + 52, 43, 5) + 4 * g(x - 87, z + 149, 9, 31)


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
px = (241 + 0.143 * x + 0.006 * z) * aw / 475
py = (42 - 0.128 * z + 0.000025 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(741).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.534, 0.418, 0.347])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.643 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(97):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Windburned cheek", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Vara • Salt veil", width=W, height=D)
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
oval(head - 0.207 * Z, 0.073 * X, 0.071 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (38 + 83 * u),
            -4 + 3 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Salt grey " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Vara iris " + str(s), width=192, height=64)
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
                        (0.184 + tint, 0.168 + tint, 0.153 + tint)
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
# Side part, hair pinned over the shoulder and a salt streak at the brow.
oval(head + 0.07 * Y + 0.027 * Z, 0.097 * X, 0.059 * Y, 0.119 * Z, hair, H, 24, 17)
for s in sides:
    for i in range(192):
        p = head + V((s * rand(0.006, 0.029), rand(-0.049, 0.079), rand(0.126, 0.142)))
        q = head + V((s * rand(0.083, 0.113), rand(-0.089, 0.081), rand(0.047, 0.097)))
        r = head + V((s * rand(0.091, 0.128), rand(0.037, 0.119), rand(-0.119, -0.035)))

        def lock(t):
            return path(
                [p, p + 0.051 * s * X + 0.005 * Z, q, q + 0.038 * Y - 0.042 * Z, r], t
            ) + 0.006 * V((sin(19 * t + i), cos(21 * t + i), cos(18 * t + i)))

        tube(
            lock,
            lambda t: 0.008 * (1.041 - t) ** 0.704,
            H,
            rng.choice((hair, brow, hair, ash)),
            17,
            4,
        )
    w = group(f"Pearl.{s}")
    p = head + 0.096 * s * X - 0.044 * Z
    ring(p - 0.014 * Z, 0.009 * X, 0.016 * Z, 0.003, w, brass)
    for j in range(3):
        q = p - (0.031 + 0.019 * j) * Z
        oval(q, 0.008 * X, 0.008 * Y, 0.013 * Z, pearl, w)
        ring(q, 0.011 * X, 0.013 * Z, 0.0018, w, gold, 12, 4)
for j in range(47):
    q = head + V((rand(-0.049, -0.011), rand(-0.078, -0.051), 0.124))
    arc(
        [
            q,
            q + 0.023 * F - 0.022 * X,
            head - 0.064 * X + 0.091 * F + 0.061 * Z,
            head - 0.087 * X + 0.068 * F + 0.016 * Z,
            head - 0.091 * X + 0.029 * F - 0.047 * Z,
        ],
        lambda t: 0.005 * (1.04 - t),
        H,
        rng.choice((silver, ash, silver)),
        18,
        4,
    )
for j in range(104):
    x = rand(-141, -115)
    z = rand(-151, -72)
    bead(facepos(x, z, 3), rand(0.0009, 0.002), H, chalk)
for j in range(54):
    x = rand(-76, -47)
    z = rand(77, 129)
    bead(facepos(x, z, 2), rand(0.001, 0.002), H, chalk)
# Long locks across the nape end in the shadow of the scarf.
nap = random.Random(8422)
for j in range(81):
    a = nap.uniform(-1.23, 1.23)
    q = head + 0.109 * sin(a) * X + (0.067 + 0.073 * cos(a)) * Y + 0.048 * Z
    p = head + 0.068 * Y + 0.124 * Z
    d = nap.uniform(0.151, 0.248)

    def fall(t):
        return path(
            [
                p,
                p.lerp(q, 0.56) + 0.024 * Z,
                q,
                q + 0.011 * Y - 0.423 * d * Z,
                q - 0.009 * Y - d * Z,
            ],
            t,
        ) + V(
            (0.009 * sin(j + t * 16), 0.009 * cos(j + t * 15), 0.006 * sin(j + t * 17))
        )

    tube(
        fall,
        lambda t: 0.012 * (1.031 - t) ** 0.641,
        H,
        nap.choice((hair, ash, brow, hair)),
        15,
        4,
    )

fabric = finish("Salt wash", (0.058, 0.049, 0.038), rough=0.724)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Oss • cross weave", width=512, height=512)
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
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.216, 0.237, 0.279)), 0, 1)
image.pixels.foreach_set(pix.ravel())
image.pack()
node = canvas.nodes.new("ShaderNodeTexImage")
node.image = image
canvas.links.new(node.outputs[0], canvas.nodes["Principled BSDF"].inputs["Base Color"])

B = group("Root")


def beadset(c, w, r, mat):
    oval(c, r * X, r * Y, r * Z, mat, w, 12, 8)


def tunic(u, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.206, 0.179, 0.981),
            (0.234, 0.186, 1.079),
            (0.19, 0.16, 1.213),
            (0.193, 0.157, 1.332),
            (0.216, 0.189, 1.469),
            (0.229, 0.158, 1.574),
            (0.18, 0.117, 1.641),
            (0.073, 0.076, 1.709),
        ],
        u,
    )
    d = 0.007 * sin(21 * a + 3 * u) + 0.005 * sin(16 * a - 9 * u)
    return (
        V(((x + d) * sin(a), -(y + d) * cos(a), z)),
        mix("Root", "Chest", ease((u - 0.181) / 0.246)),
        uv(240 + 14 * sin(a), 216 - 48 * u),
    )


grid(37, 72, tunic, panel)
oval(V((0, -0.019, 1.739)), 0.074 * X, 0.08 * Y, 0.159 * Z, skin, torso)
for s in sides:
    arc(
        [
            V((s * 0.063, -0.034, 1.869)),
            V((s * 0.05, -0.068, 1.799)),
            V((s * 0.012, -0.091, 1.713)),
        ],
        lambda t: 0.005 * sin(pi * t) + 0.005,
        torso,
        skin,
        13,
        8,
    )

    def tail(u, v):
        a = s * (0.049 + 3.112 * v - 0.041 * sin(2 * v + u))
        d = 0.014 * sin(v * 39 + 2 * u)
        return (
            V(
                (
                    (0.219 + 0.189 * u + d) * sin(a),
                    -(0.211 + 0.106 * u + d) * cos(a),
                    1.157
                    - u
                    * (
                        0.502
                        + 0.142 * v
                        - 0.084 * s
                        + 0.106 * sin(5 * v)
                        + 0.041 * cos(14 * v + s)
                    ),
                )
            ),
            mix("Root", f"Fold.{s}", ease(u / 0.421)),
            uv(195 + 51 * v, 281 + 143 * u),
        )

    grid(36, 61, tail, panel, s > 0)

    def layer(u, v):
        p, w, tex = tail(0.769 * u, v)
        a = s * (0.049 + 3.112 * v - 0.041 * sin(2 * v + 0.769 * u))
        return p + 0.034 * (sin(a) * X - cos(a) * Y) - 0.081 * v * Z, w, (v, u)

    grid(27, 55, layer, fabric, s > 0)
    for j in [0.806, 0.884, 0.96]:
        tube(
            lambda t: layer(j + 0.016 * cos(tau * t * 16), t)[0],
            0.006,
            group(f"Fold.{s}"),
            linen,
            97,
            4,
        )
    for i in range(86):
        for fn in [tail, layer]:
            p = fn(1, i / 85)[0]
            d = rand(0.016, 0.055)
            arc(
                [p, p - 0.012 * Z + 0.003 * X, p - d * Z],
                lambda t: 0.0036 * (1.07 - t),
                group(f"Fold.{s}"),
                rng.choice((reed, linen, tar)),
                5,
                4,
            )

    def cap(t, v):
        a = tau * v
        return (
            V(
                (
                    s * (0.197 + 0.101 * t) + (0.092 + 0.035 * t) * cos(a),
                    (0.135 + 0.021 * t) * sin(a),
                    1.648 - 0.176 * t + 0.013 * sin(16 * a) * t + 0.039 * cos(a) * s,
                )
            ),
            mix("Chest", f"Arm.{s}", ease((t + 0.264) / 1.184)),
            uv(292 + 11 * sin(a), 143 + 43 * t),
        )

    grid(18, 48, cap, panel, True)
    for j in range(55):
        p, w, _ = cap(1, j / 55)
        arc(
            [p, p - 0.018 * Z, p - rand(0.023, 0.047) * Z + 0.007 * s * X],
            lambda t: 0.0032 * (1.18 - t),
            w,
            linen,
            4,
            4,
        )
# Tattered mantle layers lean across the shoulder opposite the copper still
for j in range(6):

    def wrap(t):
        a = tau * t
        return V(
            (
                (0.12 + 0.031 * j) * sin(a),
                -(0.108 + 0.021 * j) * cos(a),
                1.728
                - 0.032 * j
                - (0.051 + 0.012 * j) * max(0, cos(a)) ** 2
                + (0.054 + 0.018 * j) * sin(a)
                + 0.01 * sin(6 * a + j),
            )
        )

    tube(
        wrap,
        0.029,
        torso,
        panel,
        72,
        9,
        lambda t, v: uv(212 + 17 * sin(t * tau), 136 + j * 7 + 7 * v),
    )
    tube(lambda t: wrap(t) - 0.027 * Z, 0.007, torso, linen, 68, 6)


def scarf(u, v):
    a = pi * (v - 0.44)
    return (
        V(
            (
                -0.246 - 0.086 * u - 0.053 * cos(a),
                0.159 * sin(a) + 0.118 * u,
                1.596 - 0.59 * u - 0.067 * sin(5 * a) * u,
            )
        ),
        mix("Chest", "Scarf", ease(u / 0.387)),
        uv(142 + 16 * v, 221 + 67 * u),
    )


grid(29, 44, scarf, panel)
for j in range(5):

    def bind(t):
        a = tau * t
        return V(
            (
                (0.229 - 0.005 * j) * sin(a),
                -(0.201 - 0.004 * j) * cos(a),
                1.071 + 0.038 * j + 0.034 * sin(a + j * 3.2),
            )
        )

    tube(bind, 0.026, B, tar if j < 3 else reed, 49, 8)
p = V((0, -0.221, 1.166))
arc(
    [
        p + V((x, 0, z))
        for x, z in [
            (-0.041, -0.031),
            (0.041, -0.031),
            (0.041, 0.031),
            (-0.041, 0.031),
            (-0.041, -0.031),
        ]
    ],
    0.005,
    B,
    tin,
    19,
    6,
)
arc([p, p + 0.032 * Z], 0.003, B, brass)
# Heavy shoulder straps pass behind the coiled copper pipe
for s in sides:

    def strap(t):
        return path(
            [
                V((s * 0.121, 0.211, 1.394)),
                V((s * 0.171, 0.186, 1.684)),
                V((s * 0.176, -0.013, 1.732)),
                V((s * 0.182, -0.171, 1.592)),
                V((s * 0.141, -0.195, 1.37)),
                V((s * 0.181, -0.107, 1.154)),
            ],
            t,
        )

    grid(
        38,
        7,
        lambda t, v: (
            strap(t) + 0.047 * (v - 0.5) * X,
            torso,
            uv(267 + 8 * v, 131 + 51 * t),
        ),
        panel,
    )
    for h in [-1, 1]:
        tube(lambda t: strap(t) + h * 0.024 * X, 0.004, torso, reed, 36, 6)
    ring(strap(0.693) + 0.006 * F, 0.028 * X, 0.022 * Z, 0.004, torso, tin)
p = V((-0.212, -0.231, 0.871))
oval(p, 0.107 * X, 0.055 * Y, 0.121 * Z, panel, B, 19, 12, uv(162, 363))
arc(
    [p + 0.112 * Z, p + 0.027 * X + 0.184 * Z, p + 0.104 * X + 0.236 * Z], 0.017, B, tar
)
oval(
    p + 0.036 * F + 0.043 * Z,
    0.106 * X,
    0.027 * Y,
    0.066 * Z,
    panel,
    B,
    19,
    11,
    uv(169, 337),
)
bead(p + 0.069 * F + 0.029 * Z, 0.014, B, tin)


# Braid winds over the free shoulder
def plait(u):
    return path(
        [
            head - 0.092 * X + 0.067 * Y,
            head - 0.121 * X - 0.172 * Z + 0.106 * F,
            V((-0.141, -0.213, 1.592)),
            V((-0.156, -0.256, 1.399)),
            V((-0.177, -0.208, 1.185)),
        ],
        u,
    )


for j in range(3):
    tube(
        lambda t: plait(t)
        + 0.019 * (X * sin(tau * (9 * t + j / 3)) + Y * cos(tau * (9 * t + j / 3))),
        lambda t: 0.023 - 0.011 * t,
        lambda t: mix("Chest", "Braid", ease(t / 0.415)),
        [hair, ash, brow][j],
        111,
        7,
    )
for t in [0.453, 0.602, 0.708, 0.864, 0.951]:
    ring(plait(t), 0.037 * X, 0.038 * Y, 0.006, group("Braid"), brass)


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
        [0.116, 0.121, 0.128, 0.128, 0.124, 0.101, 0.083, 0.074, 0.067],
        lambda u, v: uv(151 + 11 * sin(tau * v), 538 + 68 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(151 + 11 * sin(tau * v), 681 - u * 46)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (142, 676))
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
        [0.091, 0.102, 0.098, 0.093, 0.091, 0.074, 0.061, 0.051, 0.039],
        lambda u, v: uv(
            (323 + 13 * u if u < 0.564 else 332 + 14 * u) + 5 * sin(tau * v),
            (214 + 39 * u if u < 0.564 else 259 + 28 * u),
        ),
    )
    textile(a, 0.084 * X, 0.109 * Y, 0.094 * Z, group(upper), (296, 169))
    for j in [0.462, 0.517, 0.59]:
        tube(
            lambda v: sleeve(j + 0.011 * sin(v * tau * 4 + j * 27), v),
            0.017,
            sw(j),
            panel,
            29,
            8,
            lambda t, v: uv(121 + 13 * v, 249 + 9 * t),
        )
    for j in range(9):
        tube(
            lambda v: sleeve(0.733 + 0.029 * j + 0.017 * sin(tau * v + j), v),
            0.008,
            sw(0.733 + 0.029 * j),
            [reed, tar, wood][j % 3],
            25,
            6,
        )
    for j in [0.537, 0.611, 0.682, 0.834, 0.921]:
        tube(
            lambda t: leg(j + 0.033 * s * cos(tau * t + j * 19), t),
            0.011,
            lw(j),
            tar,
            32,
            7,
        )
    hand = group(f"Hand.{s}")
    if s > 0:
        oval(h - 0.046 * Z, 0.037 * X, 0.057 * Y, 0.081 * Z, skin, hand, 19, 11)
        arc(
            [
                h - 0.012 * X - 0.014 * Z,
                h - 0.028 * X + 0.041 * F - 0.056 * Z,
                h - 0.041 * X + 0.066 * F - 0.091 * Z,
                h - 0.048 * X + 0.071 * F - 0.112 * Z,
            ],
            lambda u: 0.017 - 0.007 * u,
            hand,
            skin,
            17,
            8,
        )
        for i in range(4):
            p = h - 0.091 * Z + 0.017 * X + (0.037 - 0.023 * i) * F
            length = [0.089, 0.098, 0.091, 0.078][i]
            w = group(f"Finger.{i}")

            def digit(t):
                return (
                    p - 0.031 * X * t * t - t * length * Z + 0.013 * (1.5 - i) * F * t
                )

            tube(
                digit,
                lambda u: 0.0121 + 0.0011 * cos(13 * u) - 0.0027 * u,
                w,
                skin,
                14,
                9,
            )
            oval(digit(1), 0.009 * X, 0.009 * Y, 0.01 * Z, skin, w, 9, 6)
            oval(
                digit(0.897) + 0.009 * X, 0.002 * X, 0.006 * Y, 0.009 * Z, reed, w, 8, 6
            )
            if i == 2:
                ring(p - 0.024 * Z, 0.013 * X, 0.012 * Y, 0.0025, w, brass, 12, 5)
    else:
        oval(
            h + 0.033 * F - 0.023 * X - 0.037 * Z,
            0.044 * X,
            0.041 * Y,
            0.054 * Z,
            skin,
            hand,
            18,
            11,
        )
        for i in range(4):
            p = cup - (0.018 + 0.021 * i) * Z
            arc(
                [
                    p - 0.046 * X + 0.073 * Y,
                    p - 0.079 * X + 0.046 * Y,
                    p - 0.083 * X + 0.018 * F,
                    p - 0.057 * X + 0.058 * F,
                ],
                lambda t: 0.014 - 0.004 * t,
                hand,
                skin,
                13,
                8,
            )
        arc(
            [
                h - 0.029 * X,
                h + 0.017 * X + 0.061 * F,
                cup + 0.016 * X + 0.021 * Z,
                cup + 0.017 * X + 0.026 * F - 0.028 * Z,
            ],
            lambda t: 0.019 - 0.008 * t,
            hand,
            skin,
            14,
            9,
        )

# The neck flows over the shoulder as a smooth quarter bend before the condenser.
w = group("Still")


def boiler(t):
    return profile(
        [
            (0.121, -0.422),
            (0.161, -0.392),
            (0.178, -0.321),
            (0.178, 0.08),
            (0.151, 0.131),
            (0.078, 0.169),
            (0.042, 0.211),
            (0.047, 0.263),
        ],
        t,
    )


def ket(t, v):
    a = tau * v
    r, z = boiler(t)
    return flask + V((r * sin(a), -r * cos(a), z)), w, (v, t)


grid(52, 47, ket, copper)
for j in [0.041, 0.162, 0.286, 0.435, 0.55, 0.761, 0.991]:
    tube(lambda t: ket(j, t)[0], 0.011, w, brass, 42, 8)
for j in range(12):
    tube(lambda t: ket(0.121 + t * 0.47, j / 12)[0], 0.019, w, wood, 15, 8)
    for i in [0.131, 0.542]:
        bead(
            ket(i, j / 12)[0] + 0.016 * (sin(tau * j / 12) * X - cos(tau * j / 12) * Y),
            0.009,
            w,
            brass,
        )
for j in [0.179, 0.398, 0.531]:
    tube(lambda t: ket(j, t)[0], 0.023, w, tar, 41, 9)
oval(flask - 0.414 * Z, 0.128 * X, 0.128 * Y, 0.019 * Z, copper, w)
oval(flask + 0.261 * Z, 0.051 * X, 0.051 * Y, 0.019 * Z, copper, w)


def bridge(t):
    return flask + 0.249 * Z + 0.1785 * (1 - cos(pi * t)) * X + 0.172 * sin(pi * t) * Z


tube(bridge, 0.017, w, copper, 56, 13)
arc([bridge(1), tap + 0.04 * Z, tap + 0.023 * X], 0.017, w, copper, 22, 12)
for t in [0.047, 0.937]:
    c = bridge(t)
    d = (bridge(t + 0.001) - bridge(t - 0.001)).normalized()
    ring(c, 0.02 * Y, 0.02 * d.cross(Y), 0.005, w, brass)
q = group("Tap")


def coil(t):
    a = tau * 5.5 * t
    return tap - 0.228 * t * Z + 0.042 * (cos(a) * X + sin(a) * Y)


tube(coil, 0.014, q, copper, 144, 8)
arc([coil(1), tap - 0.239 * Z, tap - 0.274 * Z], 0.016, q, copper)
ring(tap - 0.249 * Z, 0.024 * X, 0.024 * Y, 0.005, q, brass)
oval(tap - 0.305 * Z, 0.032 * X, 0.032 * Y, 0.056 * Z, glass, group("Bulb"))
beadset(tap - 0.333 * Z + 0.023 * F, group("Bulb"), 0.012, fire)
# A doubled line at the belt, four unequal coils and one hanging cord.
w = group("Coil")
ring(V((0.166, -0.204, 1.183)), 0.038 * X, 0.043 * Z, 0.008, B, tin)
for i in range(4):

    def loop(t):
        a = t * tau
        d = 0.129 + 0.033 * i
        return V(
            (
                0.219 + 0.026 * i + 0.082 * sin(a) - 0.061 * cos(a),
                -0.274 + 0.004 * i + 0.029 * sin(2 * a),
                1.109 - d * (1 - cos(a)),
            )
        )

    tube(loop, 0.017, w, reed, 52, 8)
    tube(
        lambda t: loop(t) + 0.016 * (X * cos(39 * tau * t) + Y * sin(39 * tau * t)),
        0.0034,
        w,
        linen,
        264,
        4,
    )
arc([loop(0.483), end + 0.096 * Z, end], 0.016, w, reed)


def loose(t):
    return end + (0.111 * t + 0.033 * sin(7 * t)) * X + 0.077 * t * Y - 0.426 * t * Z


q = group("Tassel")
tube(loose, 0.014, q, reed, 28, 9)
tube(
    lambda t: loose(t) + 0.014 * (X * cos(24 * tau * t) + Y * sin(24 * tau * t)),
    0.0027,
    q,
    linen,
    164,
    5,
)
for i in range(9):
    a = tau * i / 9
    arc(
        [
            loose(1),
            loose(1) - 0.032 * Z + 0.014 * (cos(a) * X + sin(a) * Y),
            loose(1) - 0.062 * Z + 0.024 * (cos(a) * X + sin(a) * Y),
        ],
        0.003,
        q,
        reed,
    )
# Model the inside of the cup, rolled rim and fluted foot separately.
w = group("Cup")


def vessel(t, v):
    a = tau * v
    r, z = profile(
        [
            (0.051, -0.162),
            (0.054, -0.141),
            (0.069, -0.046),
            (0.076, -0.006),
            (0.071, 0.001),
            (0.064, -0.042),
            (0.049, -0.151),
        ],
        t,
    )
    return (
        cup + (r + 0.002 * cos(18 * a)) * (sin(a) * X - cos(a) * Y) + z * Z,
        w,
        (v, t),
    )


grid(34, 67, vessel, tin)
ring(cup, 0.075 * X, 0.075 * Y, 0.005, w, tin, 47, 7)
ring(cup - 0.156 * Z, 0.054 * X, 0.054 * Y, 0.006, w, brass)
oval(cup - 0.154 * Z, 0.051 * X, 0.051 * Y, 0.006 * Z, tin, w)
for i in range(18):
    tube(lambda t: vessel(0.09 + 0.338 * t, i / 18)[0], 0.0026, w, brass, 8, 5)
# A suspended ring of salt grows from the cup and breaks on contact.
w = group("Salt")
for r in [0.347, 0.57]:
    ring(rimpoint, r * X, r * Y, 0.007, w, fire, 62, 6)
for j in range(35):
    a = tau * j / 35
    d = sin(a) * X + cos(a) * Y
    q = rimpoint + rand(0.317, 0.571) * d
    h = rand(0.093, 0.416)
    arc(
        [
            q,
            q + 0.052 * d + 0.054 * Z,
            q + 0.084 * d + h * 0.76 * Z,
            q + 0.079 * d + h * Z,
        ],
        lambda t: 0.019 * (1.021 - t),
        w,
        fire,
        9,
        5,
    )
    beadset(q + 0.079 * d + (h + 0.033) * Z, w, 0.013, chalk)
mesh.finish("Last crossing")
counts = dict(Idle=118, Move=46, Attack=94, Hit=30, Victory=112, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    gather = cue(2, 21, 26, 39)
    pour = cue(23, 37, 49, 72)
    recoil = cue(51, 63, 69, 87)
    hit = beat("Hit", 0, 0.174, 0.263, 0.649)
    back = beat("Hit", 0.251, 0.521, 0.66, 0.913)
    look = beat("Idle", 0.101, 0.358, 0.614, 0.861)
    cry = beat("Victory", 0.061, 0.384, 0.642, 0.934)
    taste = beat("Victory", 0.146, 0.418, 0.597, 0.839)
    kneel = beat("Yield", 0.049, 0.804)
    drop = beat("Yield", 0.359, 0.978)
    b = sin(p)
    shift = V(
        (
            0.016 * b
            + 0.044 * walk * sin(p)
            - 0.041 * gather
            + 0.113 * pour
            - 0.072 * hit,
            0.017 * cos(p) + 0.138 * gather - 0.212 * pour + 0.09 * hit - 0.06 * kneel,
            -0.013
            + 0.009 * b
            - 0.045 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.061 * gather
            - 0.083 * pour
            - 0.081 * hit
            - 0.154 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.229 * cos(phase) * Y + 0.149 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.211 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                -0.041
                - 0.094 * walk
                + 0.111 * walk * cos(phase)
                - 0.164 * pour
                + 0.117 * gather
                - 0.214 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.058
                    + 0.026 * sin(2 * p)
                    + 0.156 * walk
                    + 0.137 * hit
                    + 0.14 * kneel
                ),
            ),
            0.106 * kneel * Z,
        )
    turn = Q(
        Z,
        0.043 * b
        + 0.106 * walk * cos(p)
        - 0.331 * gather
        + 0.383 * pour
        - 0.143 * recoil
        - 0.259 * hit
        + 0.151 * look,
    ) @ Q(
        X,
        0.022 * cos(p)
        + 0.067 * walk
        - 0.107 * gather
        + 0.247 * pour
        - 0.164 * hit
        + 0.128 * back
        + 0.334 * kneel
        - 0.151 * cry,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.064
            + 0.131 * b
            + 0.304 * look
            + 0.214 * gather
            - 0.362 * pour
            - 0.184 * back
            + 0.235 * cry,
        )
        @ Q(
            X,
            -0.196
            + 0.047 * cos(2 * p)
            + 0.158 * look
            + 0.117 * gather
            + 0.036 * pour
            + 0.168 * hit
            - 0.191 * cry
            + 0.129 * taste
            + 0.393 * drop,
        ),
    )
    key(
        "Still",
        Q(
            X,
            0.029 * sin(p)
            + 0.039 * walk * cos(2 * p)
            - 0.034 * gather
            + 0.046 * pour
            + 0.061 * hit,
        ),
    )
    key("Tap", Q())
    key(
        "Bulb",
        Q(
            X,
            0.067 * b
            + 0.201 * walk
            - 0.296 * gather
            + 0.251 * pour
            - 0.295 * hit
            + 0.177 * cry,
        ),
    )
    key(
        "Braid",
        Q(Y, 0.037 * b - 0.091 * walk + 0.156 * gather - 0.214 * pour + 0.204 * hit)
        @ Q(
            X,
            -0.106 + 0.063 * sin(2 * p) - 0.173 * gather - 0.036 * pour - 0.294 * kneel,
        ),
    )
    key(
        "Scarf",
        Q(
            X,
            0.041 * b
            + 0.177 * walk
            - 0.103 * gather
            + 0.154 * pour
            - 0.296 * recoil
            + 0.164 * hit
            - 0.143 * drop,
        ),
    )
    key(
        "Coil",
        Q(X, -0.058 + 0.062 * sin(p) - 0.124 * walk - 0.127 * pour - 0.159 * kneel)
        @ Q(Y, -0.079 + 0.068 * b - 0.089 * walk - 0.13 * hit),
    )
    key(
        "Tassel",
        Q(
            X,
            0.129 * sin(p + 0.3)
            + 0.234 * walk * cos(p)
            - 0.213 * gather
            + 0.383 * pour
            - 0.235 * recoil
            + 0.219 * hit
            + 0.153 * cry
            - 0.041 * drop,
        )
        @ Q(Y, 0.033 * sin(2 * p) - 0.143 * walk - 0.046 * kneel),
    )
    for s in sides:
        key(
            f"Pearl.{s}",
            Q(
                X,
                0.069 * sin(p + s)
                + 0.153 * walk
                - 0.214 * gather
                + 0.194 * pour
                + 0.192 * hit
                - 0.068 * drop,
            ),
        )
    for s, (a, k, h) in arms.items():
        if s > 0:
            pos = (
                h
                + V((0.084, 0.123, 0.139)) * hit
                + V((0.047, 0.226 * cos(p), 0.051)) * walk
                + V((-0.129, -0.171, 0.384)) * gather
                + V((0.164, 0.217, 0.141)) * pour
                + V((-0.294, -0.211, 0.389)) * cry
                + V((0.095, -0.156, 0.121)) * kneel
            )
            rot = Q(
                X, -0.086 - 0.77 * gather - 0.559 * cry + 0.203 * hit - 0.379 * kneel
            )
        else:
            rot = (
                Q(Z, 0.059 * b + 0.121 * gather - 0.093 * pour)
                @ Q(
                    X,
                    -0.036
                    + 0.037 * b
                    + 0.153 * walk * cos(p)
                    - 0.264 * gather
                    + 1.812 * pour
                    + 0.289 * recoil
                    + 0.194 * hit
                    + 0.099 * taste
                    + 0.281 * kneel,
                )
                @ Q(
                    Y,
                    0.043 * cos(p)
                    + 0.089 * gather
                    - 0.241 * pour
                    + 0.143 * hit
                    - 0.017 * cry,
                )
            )
            pos = (
                h
                + V((-0.036, -0.113 * cos(p), 0.047 * max(0, sin(p)))) * walk
                + V((-0.037, 0.096, 0.432)) * gather
                + V((0.231, -0.42, 0.431)) * pour
                + V((-0.068, 0.047, 0.157)) * recoil
                + V((-0.073, 0.06, 0.055)) * hit
                + V((0.304, -0.123, 0.616)) * cry
            )
            out = cue(35, 53, 58, 79)
            start = pos + rot @ (rimpoint - h)
            point = (
                start.lerp(V((0, -2.312, 0.034)) - shift, out)
                + 0.489 * sin(pi * out) * Z
            )
            key("Salt", Q(Z, 0.751 * out), point - rimpoint)
            scale = 0.002 + 0.118 * cue(33, 40, 47, 53) + 0.998 * cue(48, 53, 58, 65)
            mark = rig.pose.bones["Salt"]
            mark.scale = (scale,) * 3
            mark.keyframe_insert("scale", frame=round(t * counts[name]))
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.491 + Y * 0.377 - Z * 0.763
        )
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    key("Cup", Q())
    key("Rim", Q())
    for i in range(4):
        key(
            f"Finger.{i}",
            Q(
                Y,
                0.161
                + 0.071 * i
                + 0.084 * cos(2 * p + i)
                + 0.424 * gather
                + 0.347 * hit
                + 0.216 * kneel
                - 0.183 * cry,
            ),
        )


bake(rig, tuple(counts.values()), pose)
