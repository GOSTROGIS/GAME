"""Harra Twelve • Keeper of spare limbs. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Harra Twelve", bpy.data.armatures.new("Dunmire"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(79361)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.064, 1.918))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.184, 0, 1.05))
    knee = V((s * 0.213, -0.051, 0.578))
    ankle = V((s * 0.247, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.294, 0, 1.656))
    elbow = V((s * 0.496, -0.079, 1.343))
    wrist = V((-0.559, -0.341, 1.449)) if s < 0 else V((0.341, -0.451, 1.284))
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
joint("Signer", grip, grip + 0.271 * Z, "Hand.-1")
joint("Casket", book, book + 0.156 * Z, "Hand.1")
joint("Moth", grip + 0.497 * Z, grip + 0.577 * Z, "Signer")
for s in sides:
    q = V((s * 0.119, 0.179, 1.549))
    joint(f"Wing.{s}", q, q + 0.371 * s * X + 0.437 * Z, "Chest")
    joint(
        f"Fan.{s}",
        V((0.501 * s, 0.319, 2.229)),
        q + 0.553 * s * X - 0.347 * Z,
        f"Wing.{s}",
    )
    for j in range(3):
        a = head + V((s * (0.047 + 0.023 * j), -0.077, -0.093))
        joint(f"Jaw.{s}.{j}", a, a + 0.044 * s * X - 0.104 * Z, "Head")
    for j in range(2):
        p = root + V((s * (0.071 + 0.101 * j), -0.311, 0.097 - 0.031 * j))
        joint(f"Petition.{s}.{j}", p, p - 0.144 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Charnel damask",
    Path(__file__).resolve().parents[3]
    / "site/factions/charnel_night/harra_twelve.png",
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


skin = finish("Hands", (0.127, 0.052, 0.041))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.277, 0.216, 0.204))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000581


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 76, -127, 74),
    (-242, 109, -96, 112),
    (-207, 138, -65, 149),
    (-173, 163, -37, 175),
    (-121, 181, -21, 195),
    (-79, 189, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the grandmother’s blind gaze and rounded cheeks.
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
    f = -27 * g(x - 113, z + 62, 56, 42) + 27 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 27 * g(x, z + 38, 27, 52)
        + 47 * g(x, z + 85, 35, 34)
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
        f += 5.19 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 5.96 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 6.19 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Harra. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.392, 0.236, 0.194]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 295 + 0.127 * x
py = 94 - 0.131 * z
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
pix[:, :, :3] += gate[:, :, None] * 0.181 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Harra • weathered cheeks", width=W, height=D)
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
oval(head - 0.181 * Z, 0.092 * X, 0.088 * Y, 0.158 * Z, skin, torso, 26, 17)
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
                (0.521, 0.487, 0.591)
                if r < 7.65
                else (
                    (0.349, 0.299, 0.411)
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
        z = 37 + 18 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 18.3 * abs(2 * u - 1) ** 2
        + 1.3 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -27) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.189, 0.073, 0.059]) + grad * np.array(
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
ash = finish("Smoked wool", (0.277, 0.212, 0.197))
hemp = finish("Waxed cotton", (0.359, 0.311, 0.301))
cloud = finish("Silver wave", (0.626, 0.601, 0.544))
shadow = finish("Natural umber", (0.136, 0.103, 0.094))
sleet = finish("Silvered roots", (0.467, 0.381, 0.369))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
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
        25,
        6,
    )
    for k in range(2):
        ang = tau * k / 2
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            19,
            3,
        )


bone = finish("Dissenter ivory", (0.627, 0.467, 0.339), 0.081, 0.354)
lead = finish("Signing bronze", (0.209, 0.101, 0.057), 0.774, 0.317)
marrow = finish("Finger rose", (0.241, 0.129, 0.119), 0.02, 0.437)
damask = finish("Damson hem", (0.071, 0.009, 0.027))
for s in sides:
    for j in range(31):
        a = 0.104 * s * j
        p = head + 0.015 * Y + 0.071 * Z
        side = X * sin(a) + F * cos(a)
        h = 0.054 + 0.071 * cos(a)
        q = head + (0.107 - 0.013 * cos(a)) * side + h * Z
        arc(
            [
                p,
                p + (0.093 + 0.019 * sin(14 * a)) * Z + 0.031 * side,
                q + 0.056 * Z + 0.018 * side,
                q + 0.011 * side,
                q - 0.011 * Z,
            ],
            lambda t: 0.019 + 0.004 * sin(t * 21 + a),
            H,
            rng.choice([shadow, ash, sleet, hemp]),
            17,
        )
    for j in range(7):

        def braid(t):
            a = t * pi * s
            n = 12 * a + s * j * tau / 7
            p = 0.141 + 0.017 * cos(n) - 0.014 * cos(a)
            return head + V(
                (
                    p * sin(a),
                    -p * cos(a),
                    0.051 + 0.054 * cos(a) + 0.018 * sin(n) + 0.011 * cos(12 * a),
                )
            )

        tube(braid, 0.009, H, rng.choice([sleet, ash, cloud]), 97, 5)
    p = head + 0.123 * s * X
    for i in range(8):
        q = p + 0.029 * F + 0.016 * Y * i
        arc(
            [
                p + 0.087 * Z,
                q,
                q + 0.019 * s * X - 0.049 * Z,
                q - 0.014 * s * X - 0.078 * Z,
                q - 0.089 * Z,
            ],
            lambda t: 0.008 * (1 - t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([sleet, ash, shadow]),
            14,
        )
    for j in range(3):
        w = group(f"Jaw.{s}.{j}")
        for i in range(2):
            k = i + j * 2
            q = head + V(
                (s * (0.036 + 0.014 * k), -0.094 + 0.007 * k, -0.102 + 0.008 * k)
            )
            m = q + V((s * (0.009 + 0.016 * k), -0.061 + 0.007 * k, -0.117 + 0.013 * k))
            n = m + s * 0.024 * X - 0.047 * Z + 0.014 * F
            tip = n - 0.019 * s * X - 0.048 * Z
            arc(
                [q + 0.039 * Z, q, m, n, tip, tip + 0.012 * F - 0.02 * Z],
                lambda t: 0.017 - 0.009 * t**3,
                w,
                marrow,
                22,
                7,
            )
            for b in [m, n]:
                ring(b, 0.015 * X, 0.014 * Y, 0.002, w, skin, 13, 4)
            oval(
                tip + 0.011 * F - 0.012 * Z,
                0.008 * X,
                0.006 * Y,
                0.014 * Z,
                bone,
                w,
                9,
                5,
            )
for i in range(37):
    a = i * tau / 37
    u = X * sin(a) + F * cos(a)
    q = head + 0.134 * u + (0.064 + 0.054 * cos(a)) * Z
    p = q - 0.026 * u + 0.023 * Z
    arc(
        [
            q,
            q + 0.017 * u + 0.011 * X + 0.011 * Z,
            p + 0.016 * u + 0.028 * Z,
            p - 0.034 * u + 0.016 * Z,
            p - 0.047 * u,
        ],
        lambda t: 0.011 * (1 - t * t),
        H,
        rng.choice([hemp, ash, shadow, cloud]),
        15,
        6,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.356, 0.297, 0.904),
            (0.348, 0.291, 1.087),
            (0.311, 0.271, 1.279),
            (0.343, 0.281, 1.411),
            (0.347, 0.279, 1.519),
            (0.337, 0.212, 1.608),
            (0.261, 0.187, 1.683),
            (0.137, 0.126, 1.726),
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
        uv(245 + 18 * sin(tau * v), 279 - 62 * u),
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


boot = finish("Alum leather", (0.036, 0.019, 0.011))
frame = lead
nail = marrow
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
        [0.141, 0.139, 0.127, 0.119, 0.096, 0.092, 0.081, 0.061, 0.053],
        lambda t, v: uv(251 + 8 * sin(v * tau), 646 + 82 * t),
    )
    oval(b + 0.067 * F - 0.047 * Z, 0.108 * X, 0.186 * Y, 0.061 * Z, boot, shoe, 19, 13)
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
        [0.141, 0.174, 0.134, 0.127, 0.133, 0.132, 0.091, 0.081, 0.062],
        lambda t, v: uv(186 + 21 * sin(tau * v), 211 + 84 * t),
    )
    oval(
        a - 0.063 * s * X,
        0.188 * X,
        0.183 * Y,
        0.163 * Z,
        panel,
        group(f"Arm.{s}"),
        21,
        13,
        uv(218, 215),
    )

    def bell(t, v):
        u = 0.516 + 0.427 * t
        p = arm(u, v)
        q = path([a, k, b], u)
        return (
            p
            + (p - q).normalized()
            * (0.099 * t + 0.017 * sin(v * 42 * t) + 0.019 * sin(24 * t))
            - 0.193 * t * t * max(0, (q.z - p.z) * 9) * Z,
            aw(u),
            uv(118 + 47 * v, 329 - 45 * t),
        )

    grid(27, 44, bell, panel)
    for i in range(3):
        tube(
            lambda v: bell(1 - 0.027 * i, v)[0],
            0.007,
            aw(0.939),
            linen if i else damask,
            44,
        )

    def wool(t, v):
        a = s * (-0.084 + 3.298 * v)
        r = (
            0.346
            + 0.239 * t
            + 0.033 * sin(11 * a - 3 * t)
            + 0.021 * cos(27 * a + t * 3)
        )
        p = V(
            (
                r * sin(a),
                -0.022 + 0.074 * t - 0.849 * r * cos(a),
                1.199 - 0.874 * t + 0.053 * t * sin(6 * a) + 0.027 * t * cos(22 * a),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.162)),
            uv(
                166 + 119 * v + 22 * sin(13 * v + 2 * t),
                546 + 131 * t + 8 * sin(23 * v),
            ),
        )

    grid(37, 81, wool, panel, s > 0)
    tube(lambda v: wool(0.986, v)[0], 0.011, group(f"Tail.{s}"), damask, 89)
    for j in range(5):
        a = j * 0.176
        w = group(f"Wing.{s}")
        armature = group(f"Fan.{s}")

        def knuckle(t):
            return V(
                (
                    s * (0.117 + 0.384 * t + 0.061 * sin(pi * t)),
                    0.167 + 0.152 * t,
                    1.537 + 0.692 * t + 0.163 * sin(t * pi),
                )
            )

        def spur(t):
            return knuckle(1) + V(
                (
                    s * (0.501 - 0.164 * j) * sin(1.781 * t),
                    t * (0.131 + 0.057 * j),
                    -(1.632 - 0.08 * j) * t,
                )
            )

        if not j:
            tube(knuckle, 0.054, w, tar, 31, 9)
            q = knuckle(1)
            arc(
                [q, q - 0.069 * X * s + 0.036 * Z, q - 0.136 * s * X - 0.063 * Z],
                lambda t: 0.041 * (1 - t * t),
                w,
                tar,
                16,
            )
        tube(spur, lambda t: 0.048 * (1 - t * t) + 0.002, armature, tar, 39, 9)
        if j < 4:

            def membrane(t, v):
                p = spur(t)
                y = p + V(
                    (
                        -0.164 * s * sin(1.781 * t) * v,
                        0.057 * t * v + 0.019 * sin(v * 22) * t,
                        0.08 * t * v + 0.093 * t * t * sin(v * pi),
                    )
                )
                return y, armature, uv(66 + 57 * v, 257 + 249 * t)

            grid(29, 11, membrane, panel, s < 0)
            for i in range(13):
                q = membrane(rand(0.181, 0.946), rand(0.131, 0.89))[0]
                bead(q, 0.0037, armature, cloud)
    for j in range(3 if s == 1 else 0):
        ring(
            root + (0.091 + 0.031 * j) * Z, 0.376 * X, 0.341 * Y, 0.024, waist, boot, 41
        )
    for j in range(5):
        u = 0.387 + 0.109 * j
        p = jerkin(u, 0, 0.018)
        post(p, p + s * 0.043 * X, 0.011, torso, bone)
        oval(p + 0.051 * s * X, 0.016 * X, 0.017 * Y, 0.019 * Z, bone, torso, 9, 6)
        arc(
            [
                p + 0.061 * s * X,
                p + 0.091 * s * X + 0.021 * Y,
                p + 0.139 * s * X + 0.043 * Y,
            ],
            0.009,
            torso,
            lead,
        )
    for i in range(4):
        t = 0.286 + 0.155 * i
        p, w, _ = wool(t, 0.027)
        b, d, _ = wool(t, 0.064)
        arc([p, p + 0.016 * F, b + 0.016 * F, b], 0.009, w, bone, 13)
        oval(b + 0.007 * F, 0.014 * X, 0.018 * Y, 0.018 * Z, bone, w, 9, 6)


def witness(p, z, w, r=1):
    z.normalize()
    x = z.cross(F).normalized()
    y = z.cross(x)
    z *= r
    x *= r
    y *= r
    oval(p + 0.057 * z, 0.044 * x, 0.029 * y, 0.073 * z, bone, w, 11, 8)
    arc(
        [
            p + 0.021 * z,
            p - 0.047 * x + 0.043 * z,
            p - 0.071 * x + 0.084 * z,
            p - 0.048 * x + 0.112 * z,
        ],
        lambda t: 0.017 * r * (1 - 0.51 * t),
        w,
        bone,
    )
    for j in range(4):
        a = p + 0.097 * z + 0.022 * (j - 1.5) * x
        b = a + (0.061 - 0.006 * j) * z + 0.007 * (j - 1) * x
        c = b + (0.031 - 0.006 * j) * z + (0.019 + 0.012 * j) * y
        d = c + (0.018 - 0.014 * j) * z + 0.016 * y
        arc([a, b, c, d], lambda t: r * (0.013 - 0.006 * t), w, bone, 11)
        oval(d, 0.007 * x, 0.008 * y, 0.009 * z, bone, w, 7, 4)
    return d


for s in sides:
    for j in range(2):
        p = root + V((s * (0.071 + 0.101 * j), -0.311, 0.097 - 0.031 * j))
        w = group(f"Petition.{s}.{j}")
        arc([p + 0.051 * Z, p + 0.057 * F, p + 0.089 * F - 0.043 * Z], 0.011, w, boot)
        ring(p + 0.093 * F - 0.066 * Z, 0.026 * X, 0.031 * Z, 0.006, w, lead, 17)
        q = p + 0.096 * F - 0.114 * Z
        witness(q, 0.133 * s * X - 0.193 * F - Z, w, 1.071)
        post(q - 0.011 * Z, q + 0.029 * Z, 0.039, w, frame)
        block(q + 0.041 * F, 0.026 * X, 0.007 * Y, 0.034 * Z, w, wood)
        bead(q + 0.049 * F + 0.022 * Z, 0.007, w, brass)
w = group("Signer")
post(grip - 1.137 * Z, grip + 0.323 * Z, 0.031, w, wood)
for j in range(3):
    tube(
        lambda t: grip
        + (0.321 - 1.442 * t) * Z
        + 0.031 * (cos(j * 2.094 + 39 * t) * X + sin(j * 2.094 + 39 * t) * F),
        0.009,
        w,
        wood,
        83,
        5,
    )
for z in [0.217, 0.267, 0.293, -1.131]:
    ring(grip + z * Z, 0.041 * X, 0.041 * Y, 0.011, w, lead)
witness(grip + 0.291 * Z, Z.copy(), w, 1.224)
w = group("Moth")
q = grip + 0.541 * Z + 0.051 * F + 0.017 * X
oval(q, 0.023 * X, 0.014 * Y, 0.013 * Z, straw, w)
for s in sides:
    oval(
        q + 0.041 * s * X + 0.046 * Z,
        0.021 * X,
        0.008 * Y,
        0.049 * Z + 0.031 * s * X,
        cloud,
        w,
    )
    oval(q + 0.021 * s * X + 0.013 * Z, 0.019 * X, 0.021 * Y, 0.021 * Z, linen, w)
w = group("Casket")
q = book + 0.107 * Z
block(q, 0.169 * X, 0.114 * Y, 0.119 * Z, w, wood)
for s in sides:
    for k in sides:
        post(
            q + 0.154 * s * X + 0.107 * k * Y - 0.131 * Z,
            q + 0.154 * s * X + 0.107 * k * Y + 0.127 * Z,
            0.014,
            w,
            lead,
        )
for i in range(5):
    p = q + (i - 2) * 0.061 * X + 0.123 * F
    arc(
        [
            p - 0.029 * X - 0.086 * Z,
            p - 0.029 * X + 0.061 * Z,
            p + 0.084 * Z,
            p + 0.029 * X + 0.061 * Z,
            p + 0.029 * X - 0.086 * Z,
        ],
        0.006,
        w,
        lead,
    )
    bead(p + 0.047 * Z, 0.009, w, lead)
for i in range(7):
    q = book + 0.041 * (i - 3) * X + 0.061 * Y * (-1) ** i + 0.174 * Z
    d = V(((i - 3) * 0.284, rand(-0.386, 0.211), 1)).normalized()
    post(q, q + 0.116 * d, 0.028, w, bone)
    witness(q + 0.103 * d, d, w, rand(0.759, 1.215))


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
mesh.finish("Harra Twelve • Keeper of spare limbs")


counts = dict(Idle=181, Move=54, Attack=113, Hit=42, Victory=218, Yield=127)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 113, b / 113, c / 113, d / 113)

    step = float(name == "Move")
    turn = mark(0, 13, 15, 33)
    hush = mark(11, 27, 31, 49)
    lift = mark(24, 42, 46, 62)
    drive = mark(44, 62, 66, 83)
    swing = mark(49, 64, 67, 88)
    draw = mark(66, 82, 91, 112)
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
            - 0.464 * drive
            - 0.092 * draw
            + 0.104 * hit
            + 0.099 * bow,
            -0.024
            - 0.014 * w
            - 0.071 * step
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
        to = b + step * (0.207 * cos(phase) * F + 0.091 * max(0, sin(phase)) ** 2 * Z)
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
        + 0.478 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.597 * offer,
    ) @ Q(
        X,
        0.104
        + 0.034 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.189 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.121 * greet
        + 0.417 * lower
        + 0.371 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            -0.084
            - 0.163 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            - 0.671 * drive
            + 0.167 * draw
            + 0.471 * hit
            - 0.747 * greet
            + 0.719 * search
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
            - 0.198 * search
            + 0.147 * offer
            + 0.171 * lower
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Moth",
        Q(
            Y,
            0.291 * sin(13 * p)
            + 0.439 * turn
            - 0.573 * offer
            + 0.611 * shake
            + 0.731 * swing,
        )
        @ Q(X, 0.169 * cos(9 * p)),
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Y,
                s
                * (
                    0.157
                    + 0.086 * sin(p + s * 0.31)
                    + 0.204 * step
                    + 0.293 * hush
                    - 0.457 * lift
                    - 0.333 * drive
                    + 0.291 * draw
                    + 0.331 * hit
                    - 0.281 * greet
                    - 0.319 * offer
                    + 0.274 * bow
                ),
            )
            @ Q(Z, s * (0.069 + 0.317 * lift + 0.314 * drive + 0.411 * bow)),
        )
        key(
            f"Fan.{s}",
            Q(
                Y,
                -s
                * (
                    0.159
                    + 0.084 * cos(p)
                    + 0.197 * step
                    + 0.336 * hush
                    + 0.072 * lift
                    + 0.137 * drive
                    + 0.417 * shake
                    - 0.089 * greet
                    + 0.319 * bow
                ),
            )
            @ Q(X, 0.067 + 0.309 * step + 0.571 * drive + 0.091 * bow),
        )
        for i in range(3):
            key(
                f"Jaw.{s}.{i}",
                Q(
                    Y,
                    -s
                    * (
                        0.113
                        + 0.123 * sin(3 * p + s * i * 0.351)
                        + 0.397 * hush
                        + 0.179 * lift
                        + 0.497 * drive
                        + 0.273 * hit
                        + 0.416 * offer
                    ),
                )
                @ Q(X, -0.141 + 0.107 * cos(p + i) + 0.316 * shake - 0.348 * lower),
            )
        for i in range(2):
            key(
                f"Petition.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.086 * sin(2 * p + i)
                        + 0.307 * step * cos(p + s)
                        + 0.439 * lift
                        - 0.373 * drive
                        + 0.297 * shake
                    ),
                )
                @ Q(X, -0.231 + 0.066 * cos(p + i) - 0.491 * drive - 0.341 * bow),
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
                    + 0.179 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * greet
                    - 0.234 * offer
                    - 0.073 * bow,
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
                    - 0.104 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.039 * greet
                    + 0.213 * offer
                    - 0.163 * lower
                    - 0.214 * bow,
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
                - 0.329 * offer,
            )
        else:
            move = V(
                (
                    0.031 * w
                    - 0.116 * turn
                    + 0.061 * hush
                    - 0.079 * lift
                    + 0.412 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * greet
                    + 0.109 * lower
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * hush
                    + 0.033 * lift
                    - 0.584 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * greet
                    - 0.186 * lower
                    - 0.237 * bow,
                    0.048
                    + 0.039 * w
                    + 0.053 * turn
                    + 0.284 * hush
                    + 0.681 * lift
                    + 0.483 * drive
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
                    - 0.439 * draw
                    - 0.487 * hit
                    - 0.137 * greet
                    - 0.234 * offer
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w + 0.497 * lift - 0.032 * drive + 0.292 * draw)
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
    key("Signer", Q())
    key("Casket", Q())


bake(rig, tuple(counts.values()), pose)
