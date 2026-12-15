"""Junie Hasp • Graft gardener. Blender 4.3 -- model.glb."""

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
    "Junie Hasp", bpy.data.armatures.new("Salt Waste Frontier")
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
rng = random.Random(82342)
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
    shoulder = V((s * 0.218, 0, 1.656))
    elbow = V((s * 0.382, -0.109, 1.298))
    wrist = V((-0.497, -0.323, 1.683)) if s < 0 else V((0.287, -0.387, 1.244))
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
joint("Graft", grip, grip + 0.237 * Z, "Hand.-1")
joint("Fig", grip + 0.237 * Z, grip + 0.403 * Z, "Graft")
joint("Cistern", book, book + 0.179 * Z, "Hand.1")
for j in range(6):
    p = book + 0.193 * Z + 0.047 * (j - 2.5) * X + 0.039 * (-1) ** j * Y
    joint(f"Sapling.{j}", p, p + 0.173 * Z, "Cistern")
joint(
    "Twill",
    chest - 0.226 * X + 0.213 * Y + 0.401 * Z,
    root - 0.291 * X + 0.261 * Y + 0.083 * Z,
    "Chest",
)
joint(
    "Bob",
    root + 0.204 * X - 0.163 * Y + 0.116 * Z,
    root + 0.211 * X - 0.189 * Y - 0.209 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Graft linen",
    Path(__file__).resolve().parents[3] / "site/factions/white_wells/junie_hasp.png",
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


skin = finish("Hands", (0.194, 0.079, 0.037))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.021, 0.014, 0.011))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000574


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 69, -139, 74),
    (-242, 119, -96, 112),
    (-207, 141, -61, 149),
    (-173, 146, -39, 175),
    (-121, 164, -22, 195),
    (-79, 181, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the gardener’s crooked bridge and pronounced jaw.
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
    f = -26 * g(x - 113, z + 62, 56, 42) + 24 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x, z + 38, 27, 52)
        + 31 * g(x, z + 85, 35, 34)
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
        f += 4.01 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Add folds at the edges of the eyes, cheeks and mouth.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.47 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 3.31 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Junie. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.527, 0.316, 0.189]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 266 + 0.189 * x + 0.061 * z
py = 64 - 0.171 * z - 0.017 * x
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
im = bpy.data.images.new("Junie • weathered cheeks", width=W, height=D)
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
oval(head - 0.196 * Z, 0.076 * X, 0.081 * Y, 0.169 * Z, skin, torso, 26, 17)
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
            if r < 18 and s == 1:
                value = (0.596 + tint, 0.569 + tint, 0.542 + tint)
            if r < 16 and r > 8 and s == -1:
                value = (0.139 + tint, 0.196 + tint, 0.057 + tint)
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
        z = 35 + 17 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 6.1 * abs(2 * u - 1) ** 2
        + 1.6 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((22 if k else -19) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.429, 0.034, 0.011]) + grad * np.array(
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
ash = finish("Smoked wool", (0.087, 0.049, 0.031))
hemp = finish("Waxed cotton", (0.091, 0.076, 0.051))
cloud = finish("Silver wave", (0.441, 0.401, 0.371))
shadow = finish("Natural umber", (0.027, 0.014, 0.009))
sleet = finish("Silvered roots", (0.281, 0.233, 0.194))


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


glove = finish("Trellis", (0.014, 0.009, 0.011), 0.071, 0.281)
nail = finish("Cinch", (0.029, 0.019, 0.021), 0.113, 0.331)
frame = finish("Graft brass", (0.391, 0.187, 0.061), 0.743, 0.261)
clay = finish("Cistern clay", (0.379, 0.103, 0.036))
ochre = finish("Well turban", (0.484, 0.194, 0.031))
mango = finish("Well shadow", (0.227, 0.067, 0.009))
boot = finish("Slaked leather", (0.066, 0.028, 0.011))
henna = finish("Gum scarf", (0.189, 0.039, 0.011))
fig = finish("Fig shoots", (0.197, 0.243, 0.013))
sprout = finish("Fig leaf tips", (0.369, 0.387, 0.031))
tie = finish("Graft wax", (0.298, 0.019, 0.006))
for s in sides:
    for j in range(15):
        q = head + 0.113 * s * X + 0.091 * F + 0.061 * Z
        a = 0.189 * j
        r = 0.023 * cos(a * 3)

        def lockcurl(t):
            p = path(
                [
                    q - 0.081 * s * X + 0.061 * Z,
                    q + 0.014 * Z,
                    q + 0.016 * s * X - 0.014 * Z - 0.031 * F,
                    q - 0.097 * F - 0.069 * Z,
                    q - 0.113 * F - 0.179 * Z,
                ],
                t,
            )
            return (
                p
                + 0.016 * (s * X * sin(23 * t + 2 * a) + Y * cos(16 * t + a))
                + r * (X + Y)
            )

        tube(
            lockcurl,
            lambda t: 0.007 * (1 - t**4),
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.331) * 1.646)),
            rng.choice([ash, shadow, hair, hemp, sleet]),
            29,
            5,
        )
    ring(
        head + 0.096 * s * X + 0.016 * F - 0.073 * Z,
        0.021 * X,
        0.031 * Z,
        0.004,
        H,
        frame,
        19,
    )
oval(head + 0.117 * Y + 0.061 * Z, 0.164 * X, 0.129 * Y, 0.119 * Z, mango, H, 21, 15)
for i in range(9):

    def wrap(t):
        a = t * tau
        r = 0.141 - 0.026 * (i / 9) ** 2 + 0.008 * sin(13 * a + i)
        return head + V(
            (
                r * sin(a),
                0.036 - (0.179 - 0.003 * i) * cos(a),
                0.053
                + 0.012 * i
                + 0.031 * cos(a)
                + 0.011 * cos(4 * a + i * 0.571)
                + (0.031 - 0.008 * i) * sin(a),
            )
        )

    tube(wrap, 0.024, H, [mango, ochre, floss][i % 3], 81, 7)
    tube(lambda t: wrap(t) + 0.016 * Z + 0.012 * F, 0.004, H, thread, 81, 4)
oval(head + 0.029 * Y + 0.146 * Z, 0.119 * X, 0.131 * Y, 0.056 * Z, ochre, H, 21, 11)
q = head - 0.116 * X + 0.129 * F + 0.106 * Z
ring(q, 0.043 * X, 0.037 * Z, 0.009, H, frame, 23)
ring(q, 0.021 * X, 0.031 * Z, 0.006, H, copper, 21)
for i in range(16):
    q = head + 0.099 * X + 0.082 * F + 0.077 * Z
    t = rand(0.041, 0.109)
    arc(
        [
            q,
            q + 0.049 * X,
            q + 0.089 * X + 0.029 * F - 0.081 * Z,
            q + 0.126 * X - 0.067 * Z,
            q + 0.154 * X - 0.119 * Z + t * F,
        ],
        lambda x: 0.0021 * (1 - x * x),
        lambda x: mix("Head", "Lock.1", ease(x)),
        rng.choice([shadow, hair, ash]),
        23,
        4,
    )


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
        uv(197 + 11 * sin(tau * v), 202 + 39 * u),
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
        [0.114, 0.111, 0.104, 0.093, 0.086, 0.082, 0.073, 0.057, 0.053],
        lambda t, v: uv(238 + 9 * sin(v * tau), 646 + 82 * t),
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
        [0.106, 0.129, 0.121, 0.107, 0.094, 0.086, 0.073, 0.063, 0.059],
        lambda t, v: uv(153 + 29 * sin(tau * v), 213 + 18 * t),
    )
    oval(
        a - 0.021 * s * X,
        0.146 * X,
        0.131 * Y,
        0.139 * Z,
        panel,
        group(f"Arm.{s}"),
        21,
        13,
        uv(196, 186),
    )
    for j in range(3):
        c = legs[s][2].lerp(legs[s][1], 0.171 + 0.187 * j)
        block(
            c + 0.096 * F + 0.021 * s * X, 0.029 * X, 0.011 * Y, 0.021 * Z, shin, frame
        )
    # Open bias-cut trellis with skin between the strips.
    grid(
        26,
        37,
        lambda t, v: (
            arm(0.516 + 0.484 * t, v)
            + 0.006
            * (
                arm(0.516 + 0.484 * t, v) - path([a, k, b], 0.516 + 0.484 * t)
            ).normalized(),
            aw(0.516 + 0.484 * t),
            (t, v),
        ),
        skin,
    )
    for d in sides:
        for j in range(5):

            def strap(t):
                u = 0.519 + 0.474 * t
                p = arm(u, d * 0.597 * t + j * 0.2)
                return p + 0.013 * (p - path([a, k, b], u)).normalized()

            tube(strap, 0.011, lambda t: aw(0.519 + 0.474 * t), glove, 34, 6)
    for j in range(3):
        u = 0.453 + 0.041 * j

        def roll(t):
            p = arm(u, t)
            return p + 0.017 * (p - path([a, k, b], u)).normalized()

        tube(roll, 0.019, aw(u), linen if j < 2 else glove, 24)

    def skirt(t, v):
        a = s * (0.249 + 3.053 * v)
        r = (
            0.247
            + 0.234 * t
            + 0.023 * sin(13 * a + 4 * t)
            + 0.011 * cos(31 * a - t * 7)
        )
        p = V(
            (
                r * sin(a),
                0.061 * t - 0.931 * r * cos(a),
                1.187 - 0.827 * t + 0.036 * t * cos(31 * v) + 0.049 * t * sin(11 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.223)),
            uv(161 + 51 * v, 477 + 144 * t),
        )

    grid(34, 79, skirt, panel, s > 0)
    for j in range(35):
        p, w, _ = skirt(1, j / 35)
        arc(
            [p, p + 0.006 * Y - 0.013 * Z, p + 0.013 * Y - rand(0.019, 0.061) * Z],
            0.002,
            w,
            straw,
            7,
        )
    p = V((s * 0.119, -0.186, 1.609))
    arc(
        [
            p - 0.101 * Z + 0.051 * F,
            p,
            p + 0.137 * Y + 0.109 * Z,
            p + 0.326 * Y + 0.026 * Z,
            V((s * 0.119, 0.163, 1.161)),
        ],
        0.017,
        torso,
        leather,
        19,
    )
    ring(p, 0.024 * X, 0.037 * Z, 0.005, torso, frame, 13)


def hide(t, v):
    x = (v - 0.5) * (0.297 + 0.074 * t)
    y, z = profile(
        [
            (-0.231, 1.541),
            (-0.213, 1.292),
            (-0.263, 1.129),
            (-0.347, 0.919),
            (-0.394, 0.753),
        ],
        t,
    )
    return (
        V(
            (
                x,
                y + 0.414 * x * x + 0.009 * sin(31 * v + 3 * t),
                z + 0.013 * sin(7 * v + 3 * t),
            )
        ),
        mix("Chest", "Hem", ease((t - 0.197) * 1.891)),
        uv(232 + 89 * v, 319 + 139 * t),
    )


grid(36, 29, hide, panel, True)
for j in range(3):
    tube(
        lambda v: hide(0.629 + 0.106 * j, v)[0] + 0.007 * F,
        0.007,
        group("Hem"),
        leather,
        33,
    )
ring(root + 0.066 * Z + 0.031 * F, 0.251 * X, 0.249 * Y, 0.036, waist, boot, 39)
ring(root + 0.066 * Z + 0.316 * F, 0.058 * X, 0.039 * Z, 0.009, waist, frame, 19)
p = root - 0.176 * X + 0.267 * F + 0.037 * Z
ring(p, 0.029 * X, 0.037 * Z, 0.007, waist, frame, 19)
for s in sides:
    arc(
        [
            p - 0.036 * Z,
            p + 0.041 * s * X - 0.081 * Z,
            p - 0.131 * Z,
            p + 0.036 * s * X - 0.187 * Z,
            p + 0.029 * s * X - 0.239 * Z,
        ],
        lambda t: 0.011 * (1 - t**3),
        waist,
        frame,
        14,
    )
bead(p - 0.131 * Z, 0.016, waist, brass)
p = root + 0.196 * X + 0.237 * F + 0.039 * Z
w = group("Bob")
post(p, p - 0.197 * Z, 0.006, w, leather)
post(p - 0.181 * Z, p - 0.289 * Z, 0.036, w, frame, 7, 0.001)
post(p + 0.059 * X - 0.093 * Z, p + 0.059 * X - 0.224 * Z, 0.026, w, tie)
for j in range(3):

    def cowl(t, v):
        a = v * tau
        r = 0.091 + 0.037 * j + 0.129 * t + 0.013 * sin(7 * a)
        return (
            V(
                (
                    r * sin(a),
                    -0.061 - r * cos(a),
                    1.781 - 0.091 * t - 0.054 * j + 0.053 * sin(a + 1.14 * j + t * 3),
                )
            ),
            torso,
            uv(194 + 62 * sin(a), 137 + 41 * t),
        )

    grid(13, 53, cowl, panel)
    tube(lambda v: cowl(0.989, v)[0], 0.007, torso, henna, 59)


def scarf(t, v):
    x = -0.231 + 0.267 * (v - 0.5) - 0.143 * t + 0.016 * sin(t * 11 + v * 7)
    return (
        V(
            (
                x,
                0.191 + 0.137 * t + 0.027 * cos(v * 17 + 6 * t),
                1.741 - 0.873 * t + 0.044 * sin(11 * v),
            )
        ),
        mix("Chest", "Twill", ease(t * 2)),
        uv(139 + 31 * v, 279 + 166 * t),
    )


grid(31, 26, scarf, panel)
for j in range(18):
    p, w, _ = scarf(1, j / 18)
    arc([p, p + 0.011 * Y - 0.047 * Z, p + 0.019 * Y - 0.066 * Z], 0.004, w, henna)
    bead(p + 0.019 * Y - 0.066 * Z, 0.007, w, linen)


def leaf(q, d, w):
    u = d.cross(Y).normalized()

    def at(t, v):
        a = 0.5 - v
        return (
            q
            + t * d
            + u * a * (0.041 + 0.013 * cos(19 * t)) * sin(pi * t) ** 0.631
            + Y * 0.009 * abs(a) * sin(pi * t),
            w,
            (t, v),
        )

    grid(11, 4, at, fig if d.z < 0.043 else sprout)
    arc([q, q + 0.631 * d, q + d], lambda t: 0.003 * (1 - t * t), w, sprout, 7, 4)


def graft(q, h, w):
    p = q + h
    arc([q, q + 0.471 * h + 0.009 * X, p], lambda t: 0.009 - 0.005 * t, w, wood, 14)
    for i in range(3):
        ring(q + 0.561 * h + 0.007 * i * Z, 0.011 * X, 0.011 * Y, 0.003, w, tie, 9, 4)
    for i in range(3):
        a = 0.719 + i * 2.069
        d = 0.063 * (X * cos(a) + Z * sin(a)) + 0.017 * Y
        leaf(p, d, w)


w = group("Graft")
p = grip - 1.364 * Z - 0.061 * X
arc(
    [
        p,
        p + 0.171 * Z,
        grip - 0.057 * X - 0.827 * Z,
        grip + 0.049 * X - 0.687 * Z,
        grip - 0.063 * X - 0.391 * Z,
        grip,
        grip + 0.204 * Z,
    ],
    lambda t: 0.027 + 0.005 * cos(51 * t),
    w,
    linen,
    67,
    13,
)
for i in range(9):
    q = p + 0.139 * i * Z
    if i in (0, 1):
        oval(q, 0.021 * X, 0.029 * Y, 0.026 * Z, straw, w)
arc(
    [grip + 0.116 * Z, grip + 0.196 * Z, grip + 0.063 * X + 0.263 * Z],
    lambda t: 0.019 - 0.013 * t,
    w,
    linen,
    16,
)
graft(grip + 0.161 * Z, 0.141 * Z - 0.011 * X, group("Fig"))
w = group("Cistern")


def vessel(t, v):
    a = v * tau
    z, r = profile(
        [
            (0.017, 0.001),
            (0.017, 0.086),
            (0.031, 0.094),
            (0.157, 0.173),
            (0.181, 0.178),
            (0.184, 0.191),
            (0.196, 0.191),
            (0.201, 0.176),
            (0.196, 0.171),
            (0.191, 0.001),
        ],
        t,
    )
    return (
        book + z * Z + r * (X * sin(a) + F * cos(a)),
        w,
        uv(352 + 11 * sin(a), 291 - 114 * z),
    )


grid(27, 39, vessel, panel)
ring(book + 0.193 * Z, 0.186 * X, 0.186 * Y, 0.011, w, clay, 37)
post(book + 0.193 * Z, book + 0.199 * Z, 0.171, w, wood, 34)
post(book - 0.011 * Z, book + 0.034 * Z, 0.026, w, clay)
for j in range(6):
    p = book + 0.193 * Z + 0.047 * (j - 2.5) * X + 0.039 * (-1) ** j * Y
    graft(
        p,
        (0.129 + 0.053 * (j % 2) + 0.034 * cos(j * 1.9)) * Z + 0.017 * (j - 2.5) * X,
        group(f"Sapling.{j}"),
    )


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, glove, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, glove, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, glove, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            glove,
            9,
            7,
        )
        bead(m, 0.014, tip, glove)
        bead(n, 0.011, tip, glove)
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
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, glove)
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
        glove,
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
        ring(
            u,
            0.067 * normal,
            0.067 * side,
            0.009,
            cuff,
            frame if j == 1 else glove,
            25,
            6,
        )
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting.scale(456, 684)
painting.pack()
mesh.finish("Junie Hasp • Graft gardener")


counts = dict(Idle=166, Move=49, Attack=106, Hit=38, Victory=194, Yield=119)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    step = float(name == "Move")
    turn = mark(0, 11, 13, 29)
    hush = mark(8, 23, 26, 43)
    lift = mark(21, 38, 41, 57)
    drive = mark(39, 56, 60, 79)
    swing = mark(47, 58, 61, 81)
    draw = mark(59, 78, 85, 105)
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
            - 0.391 * drive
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
        + 0.411 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.093 * offer,
    ) @ Q(
        X,
        0.041
        + 0.027 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.189 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * greet
        + 0.417 * lower
        + 0.319 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.147
            - 0.131 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            - 0.386 * drive
            + 0.167 * draw
            + 0.269 * hit
            + 0.281 * greet
            + 0.319 * search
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
            + 0.316 * search
            + 0.147 * offer
            + 0.171 * lower
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Fig",
        Q(
            Y,
            0.167 * sin(3 * p)
            + 0.297 * lift
            - 0.383 * drive
            + 0.291 * draw
            + 0.271 * hit
            - 0.341 * offer,
        ),
    )
    key(
        "Twill",
        Q(
            X,
            0.117
            + 0.071 * sin(p + 0.097)
            + 0.234 * step
            + 0.146 * hush
            + 0.247 * drive
            - 0.163 * draw
            + 0.213 * hit
            + 0.157 * offer
            + 0.437 * bow,
        )
        @ Q(Y, 0.161 * sin(p) + 0.214 * drive - 0.236 * search),
    )
    key(
        "Bob",
        Q(
            Y,
            -0.093
            + 0.134 * sin(p)
            - 0.276 * step
            - 0.317 * drive
            + 0.214 * shake
            - 0.191 * offer,
        )
        @ Q(X, -0.309 - 0.164 * step - 0.281 * drive - 0.139 * bow),
    )
    for j in range(6):
        key(
            f"Sapling.{j}",
            Q(
                Y,
                0.138 * sin(2 * p + j * 0.781)
                - 0.243 * step * cos(p)
                + 0.271 * turn
                - 0.273 * drive
                + 0.267 * draw
                - 0.291 * hit
                + 0.277 * offer,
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
                    + 0.201 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * greet
                    - 0.229 * offer
                    - 0.109 * bow,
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
                    + 0.177 * greet
                    + 0.127 * offer
                    - 0.127 * lower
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
                    + 0.361 * drive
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
                    - 0.553 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * greet
                    - 0.186 * lower
                    - 0.237 * bow,
                    0.048
                    + 0.039 * w
                    + 0.053 * turn
                    + 0.284 * hush
                    + 0.571 * lift
                    + 0.271 * drive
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
                    - 0.229 * offer
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w + 0.497 * lift - 0.073 * drive - 0.237 * draw)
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
    key("Graft", Q())
    key("Cistern", Q())


bake(rig, tuple(counts.values()), pose)
