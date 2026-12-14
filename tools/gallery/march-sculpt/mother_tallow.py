"""Mother Tallow • The last draught. Blender 4.3 -- model.glb."""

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
    "Mother Tallow", bpy.data.armatures.new("The angel of hunger")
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
rng = random.Random(127417)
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
    hip = V((s * 0.122, 0, 1.05))
    knee = V((s * 0.152, -0.051, 0.578))
    ankle = V((s * 0.207, 0.012 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.235, 0, 1.638))
    elbow = V((s * 0.337, -0.031, 1.295))
    wrist = V((s * 0.422, -0.207, 1.103))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.247 * s * X, chest + 0.376 * s * X - 0.818 * Z, "Root")
    joint(
        f"Veil.{s}",
        head + 0.113 * s * X + 0.053 * Y,
        head + 0.224 * s * X + 0.185 * Y - 0.357 * Z,
        "Head",
    )
    joint(f"Drape.{s}", elbow, elbow - 0.33 * Z, "Root")
    w = V((0.122 * s, 0.127, 1.492))
    joint(f"Wing.{s}", w, w + 0.497 * s * X + 0.382 * Z, "Chest")
rail = arms[-1][2] + 0.106 * X + 0.078 * F + 0.058 * Z
bail = arms[1][2] + 0.087 * F
joint("Basin", rail, rail + 0.17 * Z, "Hand.-1")
joint("Spoon", bail, bail + 0.21 * Z, "Hand.1")

mesh.sculpt()
panel = mesh.front = paint(
    "Alabaster shroud",
    Path(__file__).resolve().parents[3]
    / "site/infirmary/procession/mother_tallow.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.721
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


skin = finish("Field skin", (0.289, 0.203, 0.142), rough=0.87)
blush = finish("Rosehip", (0.174, 0.079, 0.046), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Banked ash", (0.019, 0.014, 0.012), rough=0.728)
silver = finish("Temple grey", (0.114, 0.099, 0.089), rough=0.735)
ash = finish("Old walnut", (0.047, 0.038, 0.034), rough=0.84)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old brass", (0.438, 0.237, 0.081), 0.72, 0.36)
tar = finish("Nubuck", (0.026, 0.017, 0.014), 0.07, 0.67)
ebony = finish("Black glass", (0.009, 0.007, 0.011), 0.51, 0.171)
linen = finish("Unbleached gauze", (0.383, 0.273, 0.172), rough=0.911)
gilt = finish("Aureole", (0.771, 0.411, 0.139), 0.77, 0.32)
flax = finish("Waxed voile", (0.329, 0.244, 0.174), rough=0.865)
red = finish("Tarnish", (0.129, 0.063, 0.027), 0.381, 0.457)
charcoal = finish("Brocade", (0.241, 0.167, 0.088), 0.166, 0.652)
honey = finish("Last drop", (0.856, 0.389, 0.076), 0.216, 0.212, 0.376)


def uv(x, y):
    return (x / 721, 1 - y / 721)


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
mm = 0.000566


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-272, 56, -132, 67),
    (-253, 101, -97, 111),
    (-216, 128, -55, 156),
    (-167, 147, -33, 179),
    (-119, 164, -17, 194),
    (-71, 177, -2, 213),
    (-31, 184, 2, 218),
    (0, 179, 11, 221),
    (56, 172, 14, 221),
    (117, 179, 24, 218),
    (169, 167, 27, 206),
    (224, 135, 31, 169),
    (265, 81, 36, 113),
    (283, 1, 35, 1),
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
    f = -25 * g(x - 111, z + 61, 63, 51) + 26 * g(x - 113, z + 145, 46, 39)
    f += 24 * g(x - 84, z - 3, 55, 32) - 24 * g(x - 71, z - 39, 62, 24)
    f -= (
        29 * g(x, z - 16, 21, 63)
        + 32 * g(x, z + 32, 25, 59)
        + 64 * g(x, z + 77, 28, 37)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 17 * g(x, z + 107, 14, 18)
    f += 8 * g(x - (44 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 27 * g(x, z + 154, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
    f += 8 * g(x, z + 201, 49, 13) - 13 * g(x, z + 241, 59, 29)
    f += 4 * g(x - 86, z + 39 + 0.004 * (x - 74) ** 2, 46, 6) + 3 * g(
        x - 152, z - 12, 28, 5
    )
    f += 3 * g(x - 13, z - 53, 6, 24) + 2 * cos(0.31 * z + 0.07 * x) * g(
        x - 119, z + 7, 38, 27
    )
    f += 4 * g(x - 91 + 0.37 * (z + 139), z + 157, 4, 43)
    return f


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
px = (371 + 0.074 * x - 0.014 * z) * aw / 721
py = (68 - 0.118 * z + 0.000041 * z * z + 0.007 * x) * ah / 721
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(874).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 46, 31) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.589, 0.499, 0.409])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.42 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Angelic pallor", (0.169, 0.087, 0.054), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Mother Tallow • Hollow Abbey", width=W, height=D)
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
oval(head - 0.207 * Z, 0.071 * X, 0.075 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -4 + 2 * u + f * (-12 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel sap " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new(
        "Mother Tallow iris " + str(s), width=192, height=64
    )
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
                        (0.234 + tint, 0.227 + tint, 0.156 + tint)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00105, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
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
        z = 30 + 24 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00158 * (1.11 - t),
            H,
            rng.choice([hair, hair, fold]),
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
    ear = pt(s * 178, -22, -61)
    oval(ear, 0.017 * X, 0.019 * Y, 0.032 * Z, skin, H)
    ring(ear + s * 0.012 * X, Y * 0.014 + 0.006 * Z, Z * 0.029, 0.0037, H, skin)
    oval(ear + 0.014 * s * X + 0.004 * F, 0.005 * X, 0.011 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 147 * (u - 0.5)
    z = (
        -159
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
rgba[:, :, :3] = np.array([0.438, 0.309, 0.257]) + grad * np.array(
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
# Dark undercut and iron-grey corkscrew locks pressed out of the hood.
oval(head + 0.049 * Z + 0.027 * Y, 0.116 * X, 0.139 * Y, 0.133 * Z, hair, H, 31, 22)
for i in range(31):
    a = (i - 15) * 0.088
    base = head + V(
        (0.117 * sin(a), -0.09 + 0.089 * (1 - cos(a)), 0.131 * cos(a) + 0.042)
    )
    k = rand(0.068, 0.117) + 0.074 * abs(sin(a)) ** 3
    phase = rand(0, tau)

    def spiral(t):
        b = phase + 18 * t
        return base + V(
            (
                0.012 * cos(b) + 0.03 * sin(a) * t,
                0.01 * sin(b) - 0.024 * t,
                -k * t + 0.022 * (1 - cos(t * pi)),
            )
        )

    tube(
        spiral,
        lambda t: 0.008 - 0.005 * t,
        H,
        rng.choice([ash, ash, hair, silver]),
        34,
        6,
    )
    tube(lambda t: spiral(t) + 0.007 * F, 0.00185, H, silver, 34, 4)
for i in range(22):
    s = rng.choice(sides)
    a = rand(0.904, 1.499)
    b = rand(0, tau)

    def cork(t):
        return head + V(
            (
                s * (0.121 + 0.007 * cos(b + t * 24) + 0.022 * t),
                -0.081 + 0.017 * sin(t * 23 + b) + 0.032 * sin(a * 3),
                0.067 - t * (0.191 - 0.028 * cos(b)),
            )
        )

    tube(cork, lambda t: 0.0061 - 0.0045 * t, H, rng.choice([hair, ash, silver]), 43, 5)
for s in sides:
    # Pointed ears and the two spiralling horns.
    ear = pt(s * 177, -19, -61)
    arc(
        [
            ear,
            ear + 0.031 * Y + 0.011 * Z + 0.022 * s * X,
            ear + 0.071 * Y + 0.027 * Z + 0.067 * s * X,
        ],
        lambda t: 0.021 * (1 - t) ** 0.67,
        H,
        skin,
        16,
        9,
    )
    ring(ear + 0.021 * s * X - 0.027 * Z, 0.012 * X, 0.023 * Z, 0.0025, H, gilt)

    def horn(t):
        a = t * 4.3
        return head + V(
            (
                s * (0.086 + 0.136 * t),
                0.046 + 0.081 * sin(a) - 0.016 * t,
                0.058 + 0.061 * cos(a) - 0.043 * t,
            )
        )

    tube(horn, lambda t: 0.047 * (1 - t) ** 0.734, H, charcoal, 42, 14)
    for j in range(15):
        t = j * 0.06
        tube(
            lambda u: horn(t + 0.029 * u),
            0.048 * (1 - t) ** 0.734,
            H,
            gilt if j in [4, 5, 11] else brass,
            5,
            12,
        )
    w = group(f"Veil.{s}")

    def veil(t, v):
        return head + V(
            (
                s * (0.077 + 0.077 * t + 0.08 * (v - 0.5) + 0.021 * cos(7 * t)),
                0.019 + 0.234 * t + 0.023 * sin(7 * t + 7 * v),
                0.119 - 0.585 * t + 0.026 * sin(5 * v),
            )
        )

    grid(31, 16, lambda t, v: (veil(t, v), w, uv(303 + 17 * v, 107 + 54 * t)), panel)
    for v in [0, 1]:
        tube(lambda t: veil(t, v), 0.003, w, gilt, 33)
# Crown suspended behind the head, allowing a turn towards the bird.
base = head + 0.228 * Y
ring(base, 0.243 * X, 0.243 * Z, 0.006, torso, brass, 88)
for j in range(27):
    a = tau * j / 27
    dir = sin(a) * X + cos(a) * Z
    tube(
        lambda t: base + (0.207 + t * (0.126 if j % 3 == 0 else 0.061)) * dir,
        lambda t: 0.004 * (1 - t) ** 0.59,
        torso,
        gilt,
        7,
    )
    bead(base + 0.243 * dir, 0.008, torso, gilt)
# The tiny messenger alighting on a fork of red wax.
wax = finish("Waxen tongue", (0.252, 0.063, 0.046), rough=0.49)
tip = facepos(0, -159, 1)
bird = tip + 0.086 * F
arc([tip, tip + 0.029 * F + 0.007 * Z, bird], lambda t: 0.014 - 0.011 * t, H, wax, 14)
oval(bird, 0.011 * X, 0.026 * Y, 0.012 * Z, pearl, H)
bead(bird + 0.019 * F + 0.014 * Z, 0.009, H, linen)
for s in sides:
    for j in range(6):
        start = bird + 0.004 * s * X
        end = bird + 0.061 * s * X + 0.007 * (j - 2) * Y + (0.058 - 0.006 * j) * Z
        arc(
            [start, start + 0.036 * s * X + 0.019 * Z, end],
            lambda t: 0.006 * (1 - t**2),
            H,
            pearl,
        )
    bead(bird + 0.023 * F + 0.007 * s * X + 0.015 * Z, 0.0023, H, ebony)
bead(bird - 0.031 * Z, 0.005, H, honey)
# Neck tendons and gold thread on the wimple.
for s in sides:
    arc(
        [
            head + V((s * 0.054, 0.011, -0.119)),
            head + V((s * 0.051, -0.049, -0.177)),
            head + V((s * 0.022, -0.068, -0.261)),
        ],
        0.008,
        torso,
        skin,
        13,
    )


def wimple(t, v):
    a = (v - 0.5) * pi * 1.36
    r = 0.179 + 0.004 * cos(14 * a + 8 * t)
    return head + V(
        (
            0.127 * sin(a),
            0.017 + r * sin(1.71 * t) - 0.061,
            (r - 0.026 * t) * cos(a) * cos(1.61 * t) + 0.01,
        )
    )


grid(22, 43, lambda t, v: (wimple(t, v), H, uv(314 + 24 * v, 59 - 12 * t)), panel, True)
tube(lambda v: wimple(0, v), 0.004, H, brass, 51)


def jacket(t, a):
    x, y, z = profile(
        [
            (0.277, 0.206, 1.053),
            (0.234, 0.181, 1.174),
            (0.213, 0.179, 1.328),
            (0.251, 0.213, 1.477),
            (0.263, 0.186, 1.569),
            (0.257, 0.137, 1.633),
            (0.117, 0.111, 1.723),
        ],
        t,
    )
    d = 0.005 * sin(19 * a + 7 * t) + 0.003 * cos(39 * t - 9 * a)
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.074) / 0.236))


grid(
    36,
    74,
    lambda t, v: (
        jacket(t, v * tau),
        jt(t),
        uv(378 + 54 * sin(v * tau), 338 - 146 * t),
    ),
    panel,
)
for s in sides:
    for i in range(2):
        tube(
            lambda t: jacket(t, s * (0.014 + 0.037 * i + 0.331 * t)),
            0.008,
            jt,
            gilt if i else tar,
            41,
        )
    for i in range(7):
        t = 0.34 + 0.059 * i
        bead(jacket(t, s * (0.137 + 0.331 * t)), 0.012, jt(t), brass)


def skirt(t, v):
    a = v * pi
    d = (0.007 + 0.019 * t) * sin(19 * a + 2 * t) + 0.006 * cos(31 * a - 8 * t)
    return V(
        (
            (0.237 + 0.201 * t**0.91 + d) * sin(a),
            -(0.192 + 0.168 * t**0.76 + d) * cos(a),
            1.196 - 1.001 * t + 0.027 * sin(7 * a) * t**4,
        )
    )


def swt(t, v):
    q = ease(t * 1.37)
    f = ease((0.573 - abs(v)) / 0.318)
    fade = ease((1 - abs(v)) / 0.21)
    return (
        ("Root", 1 - q * fade),
        ("Hem", q * f * fade),
        (f"Flap.{1 if v>=0 else -1}", q * (1 - f) * fade),
    )


for layer in range(3):
    width = [1, 1, 0.461][layer]
    length = [1, 0.937, 0.811][layer]

    def skirtpoint(t, v):
        q = v * width
        a = q * pi
        return (
            skirt(t * length, q)
            + 0.016 * layer * (sin(a) * X - cos(a) * Y)
            + t**2 * layer * 0.028 * (1 - cos(a)) * Z
        )

    def weight(t, v):
        return swt(t * length, v * width)

    def grain(t, v):
        return uv(405 + 54 * v, 386 + 243 * t)

    grid(
        45,
        108,
        lambda t, v: (
            skirtpoint(t, v * 2 - 1),
            weight(t, v * 2 - 1),
            grain(t, v * 2 - 1),
        ),
        [panel, panel, panel][layer],
        True,
    )
    for t in [1, 0.976, 0.929]:
        tube(
            lambda v: skirtpoint(t, 2 * v - 1),
            0.006 if t == 1 else 0.003,
            lambda v: weight(t, 2 * v - 1),
            charcoal if t == 1 else gilt,
            121,
        )
    stitch(
        lambda v: skirtpoint(0.953, 2 * v - 1),
        lambda v: weight(0.953, 2 * v - 1),
        flax,
        int(width * 179) + 13,
        0.00152,
    )
    if layer == 2:
        for s in sides:
            tube(lambda t: skirtpoint(t, s), 0.006, lambda t: weight(t, s), tar, 51)
            stitch(lambda t: skirtpoint(t, 0.982 * s), lambda t: weight(t, s), flax, 53)
        for j in range(7):
            v = j / 3 - 1
            tube(lambda t: skirtpoint(t, v), 0.003, lambda t: weight(t, v), tar, 51)
for j in range(7):

    def cowl(v):
        a = tau * v
        return V(
            (
                (0.185 - 0.012 * j) * sin(a),
                -(0.182 - 0.013 * j) * cos(a),
                1.635 + 0.021 * j - 0.037 * cos(a) + 0.012 * sin(4 * a + j * 0.29),
            )
        )

    tube(cowl, 0.024, torso, linen if j % 2 == 0 else flax, 58)
    if j in [0, 4]:
        tube(
            lambda t: cowl(t) + 0.017 * (X * sin(t * tau) + F * cos(t * tau)),
            0.0029,
            torso,
            gilt,
            71,
        )
pin = V((0, -0.228, 1.502))
oval(pin, 0.046 * X, 0.024 * Y, 0.051 * Z, pearl, torso)
ring(pin, 0.05 * X, 0.054 * Z, 0.008, torso, brass)
for s in sides:
    for j in range(3):

        def cable(t):
            return pin.lerp(V((s * 0.242, -0.087, 1.675)), t) + sin(pi * t) * V(
                (s * 0.017, -0.053, -0.059 * j)
            )

        tube(cable, 0.004, torso, gilt, 26)
        for i in range(9):
            bead(cable(i / 9), 0.0064, torso, brass)


def girdle(v):
    a = tau * v
    return V((0.278 * sin(a), -0.232 * cos(a), 1.172 + 0.017 * sin(a * 2)))


for j in range(3):
    tube(
        lambda t: girdle(t) + 0.017 * j * Z, 0.012, waist, red if j == 1 else brass, 56
    )
for j in range(35):
    bead(girdle(j / 35) + 0.014 * Z, 0.011, waist, gilt)
c = V((-0.347, -0.124, 0.903))
arc([girdle(-0.167), c], 0.006, waist, brass)
oval(c, 0.074 * X, 0.072 * Y, 0.119 * Z, pearl, waist)
for j in range(8):
    a = tau * j / 8
    tube(
        lambda t: c
        + 0.075 * sin(t * pi) * (cos(a) * X + sin(a) * Y)
        + 0.128 * cos(t * pi) * Z,
        0.006,
        waist,
        brass,
        19,
    )
ring(c, 0.078 * X, 0.078 * Y, 0.007, waist, brass)
# Fan of hand-cut feathers. Each overlapping covert has a raised central quill.
for s in sides:
    wing = group(f"Wing.{s}")

    def bone(t):
        return V(
            (
                s * (0.117 + 0.493 * t),
                0.122 + 0.171 * t + 0.065 * sin(t * pi),
                1.497 + 0.394 * t - 0.133 * sin(tau * t),
            )
        )

    tube(bone, lambda t: 0.071 - 0.059 * t, wing, flax, 38, 11)
    for layer in range(4):
        for j in range(14):
            v = j / 13
            start = bone(v) - 0.016 * Z
            extent = (0.451 + 0.967 * v**1.63) * [1, 0.674, 0.383, 0.214][layer]
            reach = (0.043 + 0.411 * v) * [1, 0.915, 0.789, 0.522][layer]

            def spine(t):
                return start + V(
                    (
                        s * (reach * (1 - (1 - t) ** 2) - 0.103 * t**2),
                        0.091 * t + 0.049 * layer - 0.067,
                        -extent * t + 0.047 * sin(t * pi),
                    )
                )

            def plume(t, u):
                width = (
                    (0.061 + 0.027 * v)
                    * sin(pi * t) ** 0.514
                    * (1 + 0.06 * sin(47 * t + 2 * u))
                )
                return spine(t) + V(
                    (
                        s * width * (2 * u - 1),
                        0.031 * sin(pi * u) * sin(pi * t) + 0.029 * u,
                        0.036 * (2 * u - 1) * sin(t * pi),
                    )
                )

            grid(
                16,
                6,
                lambda t, u: (
                    plume(t, u),
                    wing,
                    uv(156 + u * 34 + sin(j) * 9, 183 + t * 149),
                ),
                panel,
                True,
            )
            tube(
                lambda t: plume(t, 0.51),
                lambda t: 0.0056 * (1 - t),
                wing,
                gilt if j % 4 == 0 else linen,
                18,
                5,
            )
            if j % 4 == 0:
                for q in [0.23, 0.58]:
                    bead(plume(q, 0.51), 0.009, wing, gilt)
            if layer == 0:
                tube(lambda t: spine(t), lambda t: 0.004 * (1 - t), wing, brass, 18, 5)
    for j in range(2):

        def garland(t):
            return bone(0.157 + t * 0.793) + V(
                (s * t * 0.129, 0.17, -0.044 - 0.123 * j - 0.202 * sin(pi * t))
            )

        tube(garland, 0.0044, wing, brass, 38)
        for ii in range(16):
            bead(garland(ii / 15), 0.008, wing, gilt)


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
        [0.102, 0.103, 0.101, 0.086, 0.069, 0.077, 0.065, 0.053, 0.046],
        lambda u, v: uv(327 + 11 * sin(tau * v), 484 + 94 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(327 + 19 * sin(tau * v), 621 - u * 63)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (322, 566))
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
        [0.085, 0.093, 0.079, 0.08, 0.079, 0.07, 0.058, 0.045, 0.039],
        lambda u, v: uv(
            (314 - 48 * u if u < 0.554 else 291 - 31 * u) + 10 * sin(tau * v),
            (206 + 123 * u if u < 0.554 else 244 + 102 * u),
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (321, 196))
    drape = group(f"Drape.{s}")

    def fall(t, v):
        a = tau * v
        return k + V(
            (
                s * (0.018 * t + (0.083 - 0.042 * t) * sin(a) + 0.019 * sin(5 * a + t)),
                (0.068 + 0.071 * t) * cos(a) + 0.021 * sin(9 * a - 6 * t),
                -0.544 * t
                + 0.021 * cos(a)
                + t**3 * (0.033 * cos(5 * a) + 0.107 * cos(2 * a)),
            )
        )

    grid(
        29,
        51,
        lambda t, v: (fall(t, v), drape, uv(261 + 23 * v, 311 + 141 * t)),
        panel,
        True,
    )
    for t in [0.058, 0.962, 1]:
        tube(lambda v: fall(t, v), 0.004, drape, brass if t == 1 else linen, 64)
    # Layered embroidered sleeve edges.
    for i in [0.164, 0.722, 0.756, 0.831, 0.891, 0.924]:
        tube(
            lambda t: sleeve(i + 0.008 * sin(tau * 5 * t), t),
            0.012 if i > 0.88 else 0.005,
            sw(i),
            red if i not in [0.722, 0.831] else gilt,
            29,
            7,
        )
    for j in range(8):
        for direction in [-1, 1]:

            def diamond(t):
                return sleeve(t * 0.717 + 0.081, j / 8 + direction * t * 0.41)

            tube(diamond, 0.0019, lambda t: sw(t * 0.717 + 0.081), gilt, 26, 4)
    w = group(f"Hand.{s}")
    oval(h, 0.055 * X, 0.049 * Y, 0.048 * Z, skin, w, 18, 12)
    ring(h - 0.017 * F, 0.058 * X, 0.058 * Z, 0.008, group(lower), red)
    if s < 0:
        oval(h + 0.048 * X + 0.041 * F, 0.072 * X, 0.064 * Y, 0.027 * Z, skin, w)
        for j in range(4):
            q = rail - 0.02 * Z + (0.013 + j * 0.027) * F
            pts = [
                q - 0.074 * X - 0.038 * Z,
                q + 0.009 * X - 0.033 * Z,
                q + 0.052 * X - 0.021 * Z,
                q + 0.085 * X + 0.019 * Z,
            ]
            arc(pts, lambda t: 0.015 - 0.005 * t, w, skin, 18, 8)
            oval(
                pts[-1] - 0.003 * X + 0.009 * F,
                0.007 * X,
                0.003 * Y,
                0.008 * Z,
                blush,
                w,
            )
        arc(
            [
                h + 0.02 * X,
                h + 0.011 * X + 0.046 * Z,
                h + 0.017 * X + 0.083 * Z + 0.025 * F,
                rail - 0.101 * X + 0.059 * Z + 0.015 * F,
            ],
            0.016,
            w,
            skin,
            16,
        )
        continue
    c = bail
    lateral = (X + 0.53 * Z).normalized()
    back = (Z - 0.53 * X).normalized()
    oval(h + 0.046 * F - 0.013 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.024 * back,
            q + 0.029 * F + 0.017 * back,
            q + 0.025 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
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


# A double shell, opposed normals on the inside lip.
def basin(c, r, h, w, m):
    def rim(t, v):
        a = tau * v
        b = pi * 0.489 * t
        return c + r * sin(b) * (X * cos(a) + Y * sin(a)) + h * (1 - cos(b)) * Z

    grid(19, 56, lambda t, v: (rim(t, v), w, (v, t)), m, True)
    for k in [1, 0.936, 0.349]:
        tube(lambda v: rim(k, v), 0.005 if k == 1 else 0.003, w, gilt, 58)
    for j in range(12):
        tube(lambda t: rim(t, j / 12), 0.0027, w, brass, 18)
    oval(c + h * 0.832 * Z, 0.923 * r * X, 0.923 * r * Y, 0.004 * Z, honey, w)


pot = group("Basin")
basin(rail, 0.162, 0.152, pot, linen)
oval(rail, 0.075 * X, 0.075 * Y, 0.022 * Z, brass, pot)
sp = group("Spoon")
cup = bail - 0.249 * X - 0.149 * Z
basin(cup, 0.077, 0.058, sp, brass)
arc(
    [
        cup + 0.055 * X + 0.032 * Z,
        bail - 0.129 * X - 0.073 * Z,
        bail,
        bail + 0.095 * X + 0.053 * Z,
    ],
    0.0094,
    sp,
    gilt,
    31,
    9,
)
ring(bail + 0.117 * X + 0.049 * Z, 0.025 * X, 0.026 * Z, 0.005, sp, gilt)
for j in [0, 1, 2]:
    oval(cup - (0.01 + j * 0.026) * Z, 0.005 * X, 0.005 * Y, 0.011 * Z, honey, sp)
mesh.finish("Last draught")
counts = dict(Idle=132, Move=46, Attack=96, Hit=30, Victory=114, Yield=90)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    wind = cue(1, 21, 26, 43)
    lift = cue(11, 29, 54, 74)
    strike = cue(28, 47, 48, 64)
    ripple = cue(39, 58, 61, 81)
    hit = beat("Hit", 0, 0.198, 0.26, 0.717)
    gasp = beat("Hit", 0.234, 0.524, 0.597, 0.946)
    celebrate = beat("Victory", 0.042, 0.447, 0.713, 0.976)
    raiseup = beat("Victory", 0.218, 0.387, 0.488, 0.651)
    nod = beat("Victory", 0.637, 0.756, 0.814, 0.937)
    kneel = beat("Yield", 0.039, 0.844)
    bow = beat("Yield", 0.248, 0.951)
    breath = sin(p)
    glance = beat("Idle", 0.16, 0.326, 0.432, 0.717)
    offset = V(
        (
            0.013 * breath
            + 0.041 * step * sin(p)
            + 0.061 * wind
            - 0.081 * strike
            + 0.09 * hit,
            -0.008 * breath
            + 0.126 * wind
            - 0.219 * strike
            + 0.086 * hit
            - 0.044 * gasp
            - 0.051 * bow,
            -0.027
            - 0.009 * breath
            - 0.039 * step
            - 0.016 * step * cos(2 * p)
            - 0.086 * wind
            - 0.106 * strike
            - 0.071 * hit
            - 0.039 * gasp
            - 0.112 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.158 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.185 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.025 * sin(2 * p + s)
                    + step * (0.084 + 0.033 * cos(phase))
                    + 0.099 * wind
                    + 0.119 * strike
                    + 0.167 * kneel
                ),
            )
            @ Q(
                X,
                0.019
                + 0.017 * cos(p + s)
                + 0.061 * step
                + 0.134 * strike
                - 0.029 * wind,
            ),
            0.063 * kneel * Z,
        )
    key(
        "Hem",
        Q(X, -0.027 - 0.121 * step - 0.111 * wind - 0.102 * hit - 0.232 * kneel),
        0.071 * kneel * Z,
    )
    turn = Q(
        Z,
        0.036 * breath
        + 0.121 * step * sin(p)
        + 0.441 * wind
        - 0.288 * strike
        - 0.326 * hit
        + 0.161 * gasp
        + 0.107 * glance,
    ) @ Q(
        X,
        0.021 * breath
        + 0.08 * step
        - 0.104 * wind
        + 0.347 * strike
        - 0.241 * hit
        + 0.139 * gasp
        + 0.222 * kneel
        - 0.106 * celebrate,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.761
            + 0.097 * breath
            - 0.191 * step
            - 0.461 * wind
            - 0.388 * strike
            - 0.466 * hit
            - 0.262 * bow
            - 0.257 * celebrate,
        )
        @ Q(
            X,
            -0.28
            + 0.042 * cos(p)
            + 0.132 * glance
            + 0.17 * wind
            + 0.157 * ripple
            + 0.331 * bow
            - 0.151 * celebrate,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.096
                    + 0.042 * breath
                    + 0.103 * step
                    + 0.344 * wind
                    + 0.536 * lift
                    - 0.437 * strike
                    + 0.154 * hit
                    + 0.584 * celebrate
                    - 0.208 * kneel
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.141 * breath
                    + 0.219 * wind
                    - 0.598 * strike
                    + 0.392 * hit
                    + 0.442 * bow
                ),
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                X,
                0.039 * cos(p + s)
                - 0.149 * step
                + 0.166 * strike
                - 0.164 * hit
                + 0.171 * bow,
            )
            @ Q(Y, -s * (0.034 + 0.022 * breath + 0.106 * wind + 0.091 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.297
                    + 0.021 * breath
                    - 0.116 * wind
                    - 0.207 * strike
                    - 0.171 * hit
                    - 0.066 * celebrate,
                    -0.219
                    + 0.041 * step * cos(p)
                    + 0.054 * wind
                    + 0.143 * strike
                    - 0.067 * celebrate
                    - 0.053 * bow,
                    0.057
                    + 0.014 * breath
                    + 0.061 * step
                    + 0.192 * wind
                    + 0.137 * strike
                    + 0.094 * hit
                    + 0.266 * celebrate
                    - 0.149 * bow,
                )
            )
            rotation = (
                Q(Y, 0.031 * breath + 0.16 * strike - 0.109 * celebrate)
                @ Q(Z, 0.041 * glance - 0.138 * strike)
                @ Q(X, 0.024 * cos(p) + 0.112 * strike - 0.071 * bow)
            )
        else:
            move = V(
                (
                    0.103
                    - 0.024 * breath
                    - 0.041 * glance
                    + 0.156 * wind
                    + 0.081 * lift
                    - 0.657 * strike
                    - 0.213 * ripple
                    + 0.086 * hit
                    - 0.054 * celebrate,
                    -0.035
                    - 0.048 * step * cos(p)
                    + 0.091 * wind
                    - 0.611 * strike
                    - 0.162 * ripple
                    - 0.069 * celebrate
                    - 0.129 * bow,
                    0.859
                    + 0.021 * breath
                    - 0.048 * glance
                    - 0.099 * step
                    + 0.077 * wind
                    + 0.091 * lift
                    - 0.527 * strike
                    - 0.263 * ripple
                    - 0.291 * hit
                    + 0.137 * celebrate
                    - 0.636 * bow,
                )
            )
            rotation = (
                Q(Z, 0.052 * breath - 0.132 * wind + 1.668 * strike + 0.437 * ripple)
                @ Q(
                    X,
                    0.059 * breath
                    - 0.291 * wind
                    - 0.537 * strike
                    + 0.274 * hit
                    + 0.158 * bow,
                )
                @ Q(Y, 0.026 * glance + 0.311 * lift - 0.243 * ripple)
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.671 + Y * 0.237 - Z * 0.767
        )
        key(
            f"Drape.{s}",
            Q(
                X,
                -0.064
                + 0.018 * breath
                - 0.198 * step
                - 0.316 * strike
                + 0.108 * wind
                - 0.251 * hit,
            )
            @ Q(Y, s * (-0.048 + 0.027 * cos(p) - 0.207 * lift)),
            start + top @ (k - a) - k,
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Basin")
    key("Spoon")


bake(rig, tuple(counts.values()), pose)
