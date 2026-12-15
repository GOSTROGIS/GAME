"""Bran Lowrush • North channel courier. Blender 4.3 -- model.glb."""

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
    "Bran Lowrush", bpy.data.armatures.new("Warden Reed")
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
rng = random.Random(86631)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.981))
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
    shoulder = V((s * 0.218, 0, 1.697))
    elbow = V((s * 0.389, -0.076, 1.312))
    wrist = V((-0.527, -0.317, 1.496)) if s < 0 else V((0.406, -0.247, 1.117))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

for s in sides:
    p = arms[s][2]
    joint(f"Cuff.{s}", p, p + 0.068 * Z, f"Forearm.{s}")
    for j in range(4):
        q = p + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * j) * Z
        m = q + 0.052 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.044 * F, f"Sign.{s}.{j}")
    q = p - 0.039 * s * X - 0.025 * Z
    joint(f"Thumb.{s}", q, q - 0.051 * Z + 0.031 * F, f"Hand.{s}")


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

    grid(5, 8, edge, m, x.cross(y).dot(z) < 0)


grip = arms[-1][2] + 0.043 * F - 0.083 * Z
book = arms[1][2] + 0.043 * F - 0.083 * Z
joint("Hazel", grip, grip + 0.291 * Z, "Hand.-1")
joint("Rush", grip + 0.296 * Z, grip + 0.579 * Z, "Hazel")
joint("Order", book, book - 0.174 * Z, "Hand.1")
joint("Seal", book - 0.176 * Z, book - 0.269 * Z, "Order")
joint("Flame", head + 0.174 * F + 0.116 * Z, head + 0.174 * F + 0.169 * Z, "Head")
joint(
    "Bag",
    root + 0.224 * X + 0.117 * F + 0.051 * Z,
    root + 0.291 * X + 0.176 * F - 0.231 * Z,
    "Root",
)
for s in sides:
    q = head + 0.094 * s * X + 0.157 * Y - 0.211 * Z
    joint(f"Ribbon.{s}", q, q + 0.174 * s * X + 0.461 * Y - 0.119 * Z, "Chest")


mesh.sculpt()
panel = mesh.front = paint(
    "Rushlight wool",
    Path(__file__).resolve().parents[3] / "site/factions/fen_post/bran_lowrush.png",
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
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.132)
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
    return (x / 573, 1 - y / 860)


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


skin = finish("Hands", (0.156, 0.061, 0.026))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.013, 0.009, 0.007))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000541


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 65, -137, 74),
    (-242, 103, -91, 112),
    (-207, 136, -73, 149),
    (-173, 143, -53, 175),
    (-121, 158, -17, 195),
    (-79, 171, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the courier’s hollow cheeks and sharp brow.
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
    f = -19 * g(x - 113, z + 62, 56, 42) + 13 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 37 * g(x, z + 38, 27, 52)
        + 33 * g(x, z + 85, 35, 34)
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
        f += 1.71 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Add folds at the edges of the eyes, cheeks and mouth.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.61 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.47 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Bran. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.379, 0.201, 0.106]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 266 + 0.137 * x + 0.036 * z
py = 71 - 0.136 * z - 0.013 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.273 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Bran • weathered cheeks", width=W, height=D)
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


grid(93, 107, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.191 * Z, 0.074 * X, 0.081 * Y, 0.187 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-16 + 27 * v + 4 * v * (1 - u)),
            3.1 + 9.6 * f,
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
                        else (0.521, 0.433, 0.391)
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
    bead(aperture(0.483 - 0.047 * s, 0.731) + F * 0.00047, 0.00128, H, pearl)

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
        z = 36 + 23 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00134 * (1.1 - t),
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
    x = 144 * (u - 0.5)
    z = (
        -160
        - 5.3 * abs(2 * u - 1) ** 2
        + 1.9 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((22 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.196, 0.071, 0.046]) + grad * np.array(
    [-0.078, -0.093, -0.081]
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
ash = finish("Smoked wool", (0.031, 0.019, 0.016))
hemp = finish("Waxed cotton", (0.049, 0.026, 0.019))
cloud = finish("Silver wave", (0.097, 0.081, 0.071))
shadow = finish("Natural umber", (0.019, 0.011, 0.007))
sleet = finish("Silvered roots", (0.061, 0.047, 0.036))


# Close the skull beneath the hair and headdress.


def base(t, v):
    a = v * tau
    u = t * (0.787 + 1.546 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.117 * sin(a) * sin(u),
            0.017 - 0.14 * cos(a) * sin(u),
            0.158 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(244 + 8 * sin(tau * v), 54 + 12 * t)),
    shadow,
    True,
)


frame = finish("Courier brass", (0.434, 0.193, 0.051), 0.719, 0.341)
nail = finish("Brook", (0.164, 0.079, 0.041))
boot = finish("Wet boot", (0.048, 0.021, 0.009), 0.068, 0.297)
wax = finish("Gate red", (0.197, 0.009, 0.004), 0.083, 0.473)
ink = finish("Fen soot", (0.011, 0.006, 0.003))
olive = finish("Reed green", (0.047, 0.034, 0.009))
teal = finish("North reach", (0.014, 0.059, 0.067))
light = finish("Headlight", (0.994, 0.329, 0.027), 0.074, 0.201, 2.437)
heart = finish("White heart", (0.994, 0.713, 0.216), 0.029, 0.181, 4.161)
for s in sides:
    for i in range(43):
        a = rand(0.021, 3.126)
        b = rand(0.036, 0.769 + 1.441 * ease((0.934 - cos(a)) / 0.849))
        q = head + V(
            (
                0.11 * s * sin(a) * sin(b),
                0.013 - 0.141 * cos(a) * sin(b),
                0.147 * cos(b),
            )
        )
        d = (q - head).normalized()
        u = d.cross(X).normalized()
        v = u.cross(d)

        def twist(t):
            return (
                q
                + d * (0.041 * t)
                + (0.013 + 0.004 * cos(t * 12))
                * (u * sin(22 * t + a) + v * cos(21 * t + a))
            )

        tube(
            twist,
            lambda t: 0.013 * (1 - t**3),
            H,
            rng.choice([hair, shadow, ash, ink]),
            23,
            5,
        )
    for i in range(17):
        p = head + 0.103 * s * X + 0.076 * Y + 0.009 * Z
        d = rand(0.056, 0.128)

        def curls(t):
            return (
                p
                + t * d * Y
                - 0.071 * t * Z
                + (0.023 * sin(19 * t + i) + 0.049 * t) * s * X
                + 0.021 * cos(17 * t + i) * Z
            )

        tube(
            curls,
            lambda t: 0.007 * (1 - t**3),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([ash, sleet, hair, ink]),
            23,
            5,
        )
    # A parted lip fringe sweeps toward the cheek, with short silvered stubble below.
    for j in range(31):
        k = j / 30
        x = 5 + 62 * k
        z = -113 - 7 * k + rand(-4, 4)
        w = rand(14, 26)
        arc(
            [
                facepos(s * x, z, 1),
                facepos(s * (x + 13), z - 10, 12),
                facepos(s * (x + w), z - 24 - 12 * k, 8),
                facepos(s * (x + w + 4), z - 36 - 14 * k, 4),
            ],
            lambda t: 0.0026 * (1 - t * t),
            H,
            rng.choice([shadow, ink, hair]),
            13,
            5,
        )
    for j in range(52):
        k = j / 51
        x = 4 + 126 * k
        z = -207 + 76 * k * k + 10 * sin(j * 2.1)
        q = facepos(s * x, z, 1)
        arc(
            [
                q,
                q + F * 0.004 - Z * 0.007,
                q + F * 0.002 - Z * (0.012 + 0.004 * sin(j)),
            ],
            lambda t: 0.0014 * (1 - t * t),
            H,
            sleet if j % 6 == 0 else hair,
            7,
            4,
        )
for i in range(4):
    ring(
        head + 0.013 * Y + (0.046 + 0.009 * i) * Z,
        0.131 * X,
        0.164 * Y,
        0.011,
        H,
        frame if i in [0, 3] else boot,
        39,
    )
p = head + 0.174 * F + 0.111 * Z
for h in [-0.051, 0.051]:
    post(p + (h - 0.009) * Z, p + (h + 0.009) * Z, 0.051, H, frame, 7)
for i in range(6):
    d = 0.041 * (X * cos(i * tau / 6) + Y * sin(i * tau / 6))
    post(p + d - 0.057 * Z, p + d + 0.057 * Z, 0.004, H, frame, 7)
post(p + 0.059 * Z, p + 0.084 * Z, 0.051, H, frame, 7, 0.011)
ring(p + 0.086 * Z, 0.036 * X, 0.031 * Z, 0.004, H, frame, 19)
w = group("Flame")
oval(p, 0.031 * X, 0.029 * Y, 0.049 * Z, light, w, 19, 11)
oval(p + 0.023 * F - 0.014 * Z, 0.013 * X, 0.011 * Y, 0.027 * Z, heart, w, 17, 9)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.181, 0.904),
            (0.208, 0.157, 1.087),
            (0.158, 0.128, 1.279),
            (0.179, 0.144, 1.411),
            (0.208, 0.169, 1.519),
            (0.214, 0.133, 1.608),
            (0.172, 0.101, 1.683),
            (0.071, 0.068, 1.726),
        ],
        u,
    )
    fold = 0.004 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(201 + 17 * sin(tau * v), 176 + 59 * u),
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


for s in sides:
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.113, 0.111, 0.101, 0.097, 0.089, 0.084, 0.071, 0.054, 0.047],
        lambda t, v: uv(197 + 11 * sin(v * tau), 457 + 67 * t),
    )
    oval(b + 0.067 * F - 0.047 * Z, 0.091 * X, 0.186 * Y, 0.061 * Z, boot, shoe, 19, 13)
    oval(b + 0.069 * F - 0.096 * Z, 0.096 * X, 0.196 * Y, 0.015 * Z, dark, shoe, 21, 13)
    post(b - 0.036 * Z, k, 0.074, shin, boot, 21, 0.109)
    for j in range(6):
        p = b.lerp(k, 0.119 + 0.091 * j)
        ring(
            p,
            (0.078 + 0.004 * j) * X,
            (0.081 + 0.004 * j) * Y + 0.023 * s * Z,
            0.013,
            shin,
            boot,
            19,
            5,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.099, 0.114, 0.104, 0.087, 0.089, 0.097, 0.073, 0.063, 0.051],
        lambda t, v: uv(153 + 29 * sin(tau * v), 213 + 18 * t),
    )
    oval(
        a - 0.023 * s * X,
        0.133 * X,
        0.137 * Y,
        0.121 * Z,
        panel,
        group(f"Arm.{s}"),
        21,
        13,
        uv(199, 198),
    )
    for j in range(4):
        u = 0.361 + 0.093 * j

        def roll(t):
            p = arm(u, t)
            return p + 0.011 * (p - path([a, k, b], u)).normalized()

        tube(roll, 0.019, aw(u), olive if j < 2 else straw, 29)

    def skirt(t, v):
        a = s * (0.061 + 0.341 * t + (3.163 - 0.341 * t) * v)
        r = 0.239 + 0.131 * t + 0.021 * cos(a * 17 - 4 * t)
        p = V(
            (
                r * sin(a),
                0.089 * t - 0.894 * r * cos(a),
                1.187 - (0.447 + 0.279 * v) * t + 0.039 * t * sin(17 * a),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.297)),
            uv(159 + 72 * v, 293 + 116 * t),
        )

    grid(37, 46, skirt, panel, s > 0)
    tube(lambda t: skirt(t, 0)[0], 0.007, lambda t: skirt(t, 0)[1], olive, 46)
    for i in range(33):
        p, w, _ = skirt(1, i / 33)
        arc(
            [p, p + 0.011 * Y - 0.011 * Z, p + 0.019 * Y - rand(0.016, 0.054) * Z],
            0.002,
            w,
            straw,
            7,
            4,
        )

    def ribbon(t, v):
        x = s * (0.097 + 0.211 * t + 0.036 * sin(t * 11)) + 0.073 * (v - 0.5)
        y = 0.147 + 0.541 * t + 0.021 * sin(v * 17 + t * 13)
        z = (
            1.764
            + 0.041 * cos(v * 6 + t * 13)
            - (0.114 + s * 0.071) * t
            + 0.026 * sin(21 * v) * t
        )
        return (
            V((x, y, z)),
            mix("Chest", f"Ribbon.{s}", ease(2 * t)),
            uv(347 + 34 * v, 164 + 19 * t),
        )

    grid(29, 17, ribbon, panel)
    for i in range(9):
        p, w, _ = ribbon(1, i / 9)
        arc(
            [p, p + 0.031 * Y - 0.014 * Z, p + rand(0.063, 0.117) * Y - 0.027 * Z],
            0.004,
            w,
            teal,
            7,
        )

    def strap(t, v):
        x = s * (-0.217 + 0.414 * t) + 0.047 * (v - 0.5)
        return (
            V((x, -0.227 + 0.739 * x * x, 1.117 + 0.539 * t - 0.043 * (v - 0.5))),
            torso,
            uv(266 + 7 * v, 246 + 11 * t),
        )

    grid(31, 4, strap, panel, s < 0)
    tube(lambda t: strap(t, 0)[0], 0.006, torso, wood, 27)
    for j in range(2):
        p = V((0.131 * s, -0.236, 1.411 + 0.089 * j + 0.027 * s))
        u = 0.073 * X + 0.021 * Z
        post(p - u, p + u, 0.039, torso, frame, 15)
        for i in sides:
            ring(
                p + 0.791 * i * u,
                0.039 * Y,
                0.037 * Z - 0.009 * X,
                0.009,
                torso,
                frame,
                23,
            )
        ring(p, 0.043 * Y, 0.043 * Z - 0.011 * X, 0.005, torso, linen, 19)
        oval(p + 0.043 * F, 0.021 * X, 0.013 * Y, 0.021 * Z, wax, torso, 17, 9)
ring(root + 0.066 * Z + 0.031 * F, 0.234 * X, 0.201 * Y, 0.036, waist, boot, 39)
ring(root + 0.066 * Z + 0.253 * F, 0.043 * X, 0.034 * Z, 0.009, waist, frame, 15)
for i in range(4):
    ring(
        head + 0.014 * Y - (0.189 + 0.029 * i) * Z,
        (0.193 + 0.019 * i) * X,
        (0.157 + 0.019 * i) * Y + 0.093 * Z,
        0.047,
        torso,
        olive if i % 2 else teal,
        39,
    )
w = group("Bag")
p = root + 0.291 * X + 0.144 * F - 0.099 * Z
arc(
    [p + 0.054 * Z, p + 0.176 * Z - 0.011 * X, V((0.211, -0.193, 1.181))],
    0.034,
    w,
    boot,
    21,
)
block(p, 0.114 * X, 0.063 * Y, 0.119 * Z, w, wood)
block(p + 0.061 * F + 0.051 * Z, 0.137 * X, 0.019 * Y, 0.077 * Z, w, boot)
block(p + 0.081 * F - 0.041 * Z, 0.026 * X, 0.014 * Y, 0.071 * Z, w, leather)
ring(p + 0.094 * F - 0.049 * Z, 0.026 * X, 0.029 * Z, 0.006, w, frame, 15)


w = group("Hazel")
post(grip - 1.203 * Z, grip + 0.351 * Z, 0.023, w, wood)
for j in range(9):
    ring(grip + (0.214 + 0.012 * j) * Z, 0.033 * X, 0.033 * Y, 0.009, w, straw, 18)
w = group("Rush")
for i in range(14):
    q = grip + 0.297 * Z
    dx = rand(-0.196, 0.197)
    dy = rand(-0.067, 0.071)
    h = rand(0.137, 0.286)

    def reed(t):
        return q + V((dx * t * t, dy * t, h * t + 0.043 * sin(t * pi)))

    tube(reed, lambda t: 0.006 * (1 - t * t), w, floss, 16, 5)
    if i % 3:
        p = reed(0.913)
        d = (p - reed(0.794)).normalized()
        oval(p, 0.013 * X, 0.013 * Y, 0.057 * d + 0.011 * Z, straw, w, 11, 7)
        for k in range(5):
            arc(
                [p, p + 0.044 * d, p + 0.061 * d + rand(0.014, 0.071) * X],
                lambda t: 0.0024 * (1 - t * t),
                w,
                linen,
                7,
                4,
            )
w = group("Order")


def scrap(t, v):
    x = (v - 0.5) * (0.174 - 0.091 * t) + 0.009 * sin(t * 29)
    q = book + V(
        (
            x - 0.046 * t,
            -0.023 + 0.019 * sin(11 * v + t * 6),
            0.021 - 0.197 * t + 0.017 * sin(18 * v) + 0.006 * cos(37 * v),
        )
    )
    return q, w, uv(381 + 14 * v, 391 + 21 * t)


grid(24, 32, scrap, panel)
for s in sides:
    arc(
        [
            scrap(0.417, 0.5 + s * 0.497)[0],
            book + 0.051 * s * X + 0.051 * F - 0.097 * Z,
            book + 0.071 * F - 0.154 * Z - 0.031 * X,
        ],
        0.003,
        w,
        wood,
        13,
    )
q = book + 0.061 * F - 0.161 * Z - 0.044 * X
oval(q, 0.031 * X, 0.013 * Y, 0.031 * Z, wax, w)
ring(q + 0.011 * F, 0.027 * X, 0.027 * Z, 0.003, w, leather, 21)
for s in sides:
    arc(
        [q, q + 0.009 * s * X - 0.031 * Z, q + 0.019 * s * X - 0.093 * Z],
        0.004,
        group("Seal"),
        linen,
    )


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, skin, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, skin, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            skin,
            9,
            7,
        )
        bead(m, 0.014, tip, skin)
        bead(n, 0.011, tip, skin)
        oval(
            n - 0.011 * F + 0.011 * s * X,
            0.0016 * X,
            0.008 * F,
            0.007 * Z,
            nail,
            tip,
            9,
            5,
        )
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, skin)
    thumb = group(f"Thumb.{s}")
    p = q - 0.039 * s * X - 0.025 * Z
    arc(
        [
            p,
            p + 0.039 * F - 0.012 * Z,
            p + 0.082 * F - 0.034 * Z,
            p + 0.091 * F - 0.042 * Z + 0.019 * s * X,
        ],
        lambda t: 0.019 - 0.006 * t,
        thumb,
        skin,
        14,
        8,
    )
    oval(
        p + 0.084 * F - 0.041 * Z + 0.007 * s * X,
        0.013 * X,
        0.004 * Y,
        0.012 * Z,
        nail,
        thumb,
        15,
        9,
    )
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.067 * normal, 0.067 * side, 0.009, cuff, linen if j else boot, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting.scale(456, 684)
painting.pack()
mesh.finish("Bran Lowrush • North channel courier")


counts = dict(Idle=131, Move=39, Attack=87, Hit=28, Victory=181, Yield=103)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 87, b / 87, c / 87, d / 87)

    step = float(name == "Move")
    turn = mark(0, 9, 11, 23)
    hush = mark(9, 19, 21, 37)
    lift = mark(17, 31, 34, 48)
    drive = mark(33, 46, 51, 63)
    swing = mark(38, 48, 54, 71)
    draw = mark(52, 63, 71, 86)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    greet = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    search = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    offer = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    lower = beat("Victory", 0.566, 0.776, 0.856, 0.993)
    bow = beat("Yield", 0.017, 0.719)
    wait = beat("Yield", 0.364, 0.949)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.047 * step * cos(p)
            + 0.059 * turn
            - 0.097 * lift
            + 0.104 * drive
            - 0.091 * hit
            + 0.079 * offer,
            -0.019 * w
            + 0.083 * lift
            - 0.479 * drive
            - 0.092 * draw
            + 0.104 * hit
            + 0.099 * bow,
            -0.024
            - 0.014 * w
            - 0.097 * step
            - 0.034 * step * cos(2 * p)
            - 0.027 * lift
            - 0.108 * drive
            - 0.089 * hit
            - 0.148 * bow
            - 0.052 * lower,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.269 * cos(phase) * F + 0.143 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.291 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.077 - 0.051 * w - 0.206 * step - 0.107 * drive - 0.121 * bow))
    body = Q(
        Z,
        0.073 * w
        + 0.104 * step * sin(p)
        - 0.344 * turn
        - 0.297 * hush
        - 0.324 * lift
        + 0.587 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.203 * offer,
    ) @ Q(
        X,
        0.041
        + 0.027 * w
        + 0.229 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.239 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * greet
        + 0.417 * lower
        + 0.376 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.237
            - 0.341 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            - 0.391 * drive
            + 0.167 * draw
            + 0.317 * hit
            + 0.139 * greet
            + 0.143 * search
            - 0.234 * lower,
        )
        @ Q(
            X,
            -0.092
            + 0.045 * sin(2 * p)
            - 0.161 * turn
            + 0.144 * hush
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            + 0.291 * search
            + 0.147 * offer
            + 0.171 * lower
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Bag",
        Q(
            Y,
            -0.109
            + 0.097 * sin(2 * p)
            + 0.257 * turn
            - 0.241 * drive
            - 0.164 * step * cos(p)
            + 0.171 * hit,
        )
        @ Q(X, 0.153 + 0.071 * w + 0.311 * step + 0.271 * lift - 0.171 * drive),
    )
    key(
        "Seal",
        Q(
            Y,
            0.197 * sin(3 * p)
            - 0.431 * step
            - 0.317 * turn
            + 0.571 * lift
            - 0.437 * drive
            + 0.461 * offer,
        ),
    )
    key(
        "Rush",
        Q(
            Y,
            0.173 * cos(3 * p)
            + 0.294 * turn
            - 0.411 * hush
            + 0.163 * lift
            + 0.613 * drive
            - 0.341 * draw
            + 0.127 * hit
            - 0.291 * offer,
        ),
    )
    key(
        "Flame",
        Q(
            X,
            0.091 * sin(7 * p)
            + 0.071 * step
            - 0.134 * turn
            + 0.171 * drive
            - 0.121 * hit
            + 0.077 * greet,
        ),
    )
    for s in sides:
        key(
            f"Ribbon.{s}",
            Q(
                Z,
                0.246 * sin(2 * p + s * 0.291)
                + 0.331 * step
                - 0.209 * turn
                + 0.493 * lift
                - 0.311 * drive
                + 0.381 * draw
                - 0.217 * hit
                + 0.291 * offer,
            )
            @ Q(
                X,
                0.113 * sin(3 * p + s * 0.191)
                + 0.326 * step
                + 0.267 * drive
                + 0.193 * shake
                + 0.231 * bow,
            ),
        )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.081 * sin(2 * p + s))
            @ Q(
                X,
                0.067 * cos(p + s)
                + 0.121 * turn
                - 0.121 * drive
                - 0.191 * hit
                + 0.117 * offer,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.035
                    + 0.031 * sin(p + s)
                    + 0.077 * step
                    + 0.186 * drive
                    + 0.091 * bow
                ),
            )
            @ Q(X, 0.073 * cos(p + s) + 0.151 * step + 0.212 * drive + 0.153 * bow),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.029 * w
                    - 0.183 * turn
                    + 0.241 * hush
                    + 0.157 * lift
                    + 0.177 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * greet
                    - 0.171 * offer
                    - 0.117 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * hush
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * greet
                    - 0.257 * offer
                    - 0.131 * bow,
                    0.027
                    + 0.021 * w
                    + 0.047 * turn
                    + 0.132 * hush
                    + 0.041 * lift
                    + 0.127 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.461 * greet
                    + 0.164 * offer
                    - 0.031 * lower
                    + 0.117 * bow,
                )
            )
            rot = Q(
                Z,
                0.097
                + 0.081 * w
                - 0.213 * turn
                + 0.331 * hush
                - 0.097 * drive
                + 0.214 * hit
                - 0.497 * offer,
            )
        else:
            move = V(
                (
                    0.031 * w
                    - 0.116 * turn
                    + 0.061 * hush
                    - 0.079 * lift
                    + 0.433 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * greet
                    + 0.109 * lower
                    + 0.084 * bow,
                    -0.087
                    - 0.097 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * hush
                    + 0.033 * lift
                    - 0.563 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * greet
                    - 0.186 * lower
                    - 0.237 * bow,
                    0.048
                    + 0.039 * w
                    + 0.053 * turn
                    + 0.284 * hush
                    + 0.599 * lift
                    + 0.244 * drive
                    + 0.331 * draw
                    + 0.127 * hit
                    + 0.154 * greet
                    + 0.111 * lower
                    + 0.247 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    0.061 * w
                    - 0.224 * turn
                    - 0.349 * lift
                    + 0.164 * drive
                    - 0.194 * draw
                    - 0.247 * hit
                    + 0.136 * greet,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.046 * w
                    - 0.092 * turn
                    - 0.314 * hush
                    - 0.711 * lift
                    - 1.471 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.137 * greet
                    - 0.171 * offer
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w + 0.497 * lift - 0.083 * drive + 0.376 * draw)
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.641 * X + 0.087 * Y - 0.471 * Z
        )
        key(f"Arm.{s}", body.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.661
                + 0.021 * cos(p + i)
                + 0.022 * i
                + 0.119 * turn
                + 0.107 * lift
                + 0.136 * drive
                + 0.091 * hit
                - 0.112 * greet
                + 0.127 * search
                + 0.051 * offer
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * greet + 0.157 * lower)),
        )
    key("Hazel", Q())
    key("Order", Q())


bake(rig, tuple(counts.values()), pose)
