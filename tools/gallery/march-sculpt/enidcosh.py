"""Enid Cosh • Parcel wrapper. Blender 4.3 -- model.glb."""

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
    "Enid Cosh", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(80692)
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
    elbow = V((s * 0.379, -0.047, 1.269))
    wrist = V((-0.182, -0.371, 1.362)) if s < 0 else V((0.477, -0.283, 1.544))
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
joint("Spool", book, book + 0.171 * Z, "Hand.1")
joint("Parcel", grip, grip + 0.184 * Z, "Hand.-1")
joint("Braid", head + 0.136 * X, head + 0.191 * X - 0.301 * Z, "Head")
joint("Knot", head + 0.191 * X - 0.301 * Z, head + 0.223 * X - 0.761 * Z, "Braid")
joint(
    "Keys",
    root + 0.151 * X + 0.173 * F,
    root + 0.173 * X + 0.197 * F - 0.171 * Z,
    "Root",
)
joint(
    "Satchel",
    root - 0.211 * X + 0.116 * F,
    root - 0.329 * X + 0.076 * F - 0.257 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Parcel linen",
    Path(__file__).resolve().parents[3]
    / "site/factions/order_of_the_last_bed/enid_cosh.png",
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


skin = finish("Hands", (0.276, 0.161, 0.094))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.057, 0.037, 0.041))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000573


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 59, -132, 74),
    (-242, 101, -99, 112),
    (-207, 137, -59, 149),
    (-173, 153, -29, 175),
    (-121, 155, -16, 195),
    (-79, 161, -2, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the widow’s prominent cheekbones and peaked lip.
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
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 32 * g(x, z + 38, 27, 52)
        + 43 * g(x, z + 85, 35, 34)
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
        f += 3.42 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.49 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.03 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Enid. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.527, 0.348, 0.249]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 278 + 0.171 * x
py = 72 - 0.167 * z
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
im = bpy.data.images.new("Enid • weathered cheeks", width=W, height=D)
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
oval(head - 0.181 * Z, 0.073 * X, 0.071 * Y, 0.166 * Z, skin, torso, 26, 17)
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
        z = 34 + 21 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 9.3 * abs(2 * u - 1) ** 2
        + 2.1 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((23 if k else -19) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.367, 0.113, 0.067]) + grad * np.array(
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
ash = finish("Smoked wool", (0.071, 0.054, 0.049))
hemp = finish("Waxed cotton", (0.109, 0.084, 0.068))
cloud = finish("Silver wave", (0.441, 0.399, 0.341))
shadow = finish("Natural umber", (0.029, 0.018, 0.017))
sleet = finish("Silvered roots", (0.241, 0.182, 0.162))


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


gold = finish("Bell gold", (0.571, 0.329, 0.129), 0.741, 0.367)
jet = finish("Widow satin", (0.017, 0.014, 0.019), 0.021, 0.417)
plum = finish("Stained knuckles", (0.136, 0.037, 0.111))
cord = finish("Silk cord", (0.207, 0.019, 0.011))
velvet = finish("Last bed velvet", (0.077, 0.011, 0.009))
boot = wood
frame = gold
nail = finish("Lilac", (0.287, 0.107, 0.211))
for s in sides:
    for j in range(13):
        a = j * 0.119 + 0.159
        q = head + V((s * 0.108 * sin(a), -0.126 * cos(a), 0.092 - 0.053 * a))
        p = head + V((s * 0.113, 0.011, 0.021))
        lock(
            [
                q,
                p + 0.076 * F + 0.071 * Z,
                p + 0.026 * F,
                p + 0.009 * Y - 0.081 * Z,
                p + 0.031 * Y - 0.166 * Z,
            ],
            0.008,
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            j % 3 == 0,
        )
    ring(
        head + 0.107 * s * X + 0.011 * F - 0.067 * Z,
        0.016 * X,
        0.021 * Z,
        0.004,
        H,
        gold,
        18,
    )

    def hood(t, v):
        a = (0.169 + 2.921 * v) * s
        p = head + V(
            (
                (0.129 + 0.071 * t) * sin(a),
                -0.031 + 0.076 * t - (0.154 + 0.093 * t) * cos(a),
                0.097 - 0.661 * t + 0.027 * sin(14 * v + 3 * t),
            )
        )
        return p, mix("Head", "Chest", ease(1.419 * t)), uv(220 + 9 * v, 68 + 54 * t)

    def band(t, v):
        a = 3.171 * s * v
        r = 1 - t**3
        q = head + V(
            (
                0.139 * r * sin(a),
                -0.159 * r * cos(a) + 0.046 * t,
                (0.023 + 0.071 * min(1, abs(a) * 2) - 0.031 * sin(a) ** 2) * (1 - t)
                + 0.211 * t,
            )
        )
        return q, H, uv(246 + 15 * v, 34 + 8 * t)

    grid(13, 27, band, jet, s < 0)
    tube(lambda v: band(0, v)[0], 0.007, H, tar, 37)
    for j in range(4):

        def seam(t):
            return band(t, (0.211 + 0.087 * j) * (1 - t) + 0.111 * t)[0]

        tube(seam, 0.003, H, tar, 19, 5)

    def veil(t, v):
        return hood(t, 0.278 + 0.724 * v)

    grid(27, 34, veil, jet, s > 0)
ring(head + 0.116 * Y + 0.031 * Z, 0.211 * X, 0.211 * Z, 0.004, H, gold, 56)
for i in range(47):
    a = i * tau / 47
    p = head + 0.116 * Y + 0.031 * Z + 0.211 * (X * cos(a) + Z * sin(a))
    oval(p, 0.012 * X, 0.011 * Y, 0.012 * Z, pearl, H, 9, 5)
for i in range(7):

    def plait(t):
        q = path(
            [
                head + 0.081 * X + 0.039 * Y,
                head + 0.131 * X - 0.034 * Y - 0.143 * Z,
                V((0.158, -0.236, 1.631)),
                V((0.188, -0.279, 1.396)),
                V((0.241, -0.231, 1.079)),
            ],
            t,
        )
        a = t * 51 + i * tau / 7
        return q + 0.019 * cos(a) * X + 0.029 * sin(a) * F

    tube(
        plait,
        lambda t: 0.016 - 0.007 * t,
        lambda t: (
            mix("Head", "Braid", ease(3 * t))
            if t < 0.5
            else mix("Braid", "Knot", ease(2 * t - 1))
        ),
        rng.choice([ash, hair, hemp, sleet]),
        106,
        5,
    )
q = V((0.241, -0.231, 1.079))
for i in range(3):
    ring(q + 0.011 * i * Z, 0.029 * X, 0.036 * Y, 0.006, group("Knot"), linen, 19)
for i in range(9):
    x = rand(-0.043, 0.043)
    arc(
        [
            q,
            q + 0.731 * x * X - 0.091 * Z,
            q + 0.031 * Y + x * X - rand(0.117, 0.179) * Z,
        ],
        lambda t: 0.007 * (1 - t * t),
        group("Knot"),
        rng.choice([hair, hemp, sleet]),
        19,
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
        uv(282 + 15 * sin(tau * v), 181 + 37 * u),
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
        [0.141, 0.139, 0.127, 0.119, 0.096, 0.092, 0.081, 0.061, 0.053],
        lambda t, v: uv(251 + 8 * sin(v * tau), 646 + 82 * t),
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
        [0.124, 0.126, 0.109, 0.086, 0.093, 0.089, 0.081, 0.066, 0.059],
        lambda t, v: uv(171 + 12 * sin(tau * v), 233 + 43 * t),
    )
    # Velvet shoulder gussets bridge the sleeve opening through rotation.
    oval(
        a - 0.047 * s * X,
        0.151 * X,
        0.136 * Y,
        0.136 * Z,
        velvet,
        group(f"Arm.{s}"),
        21,
        13,
    )
    oval(
        a - 0.087 * s * X,
        0.137 * X,
        0.139 * Y,
        0.131 * Z,
        panel,
        torso,
        21,
        13,
        uv(191, 186),
    )
    for j in range(3):
        ring(
            a - 0.019 * s * X + 0.023 * j * s * X,
            0.141 * Y,
            0.139 * Z,
            0.006,
            group(f"Arm.{s}"),
            velvet if j else boot,
            23,
        )

    def sleeve(t, v):
        u = 0.034 + 0.497 * t
        q = path([a, k, b], u)
        p = arm(u, v)
        return (
            p
            + (0.009 + 0.078 * t + 0.019 * sin(t * 24 + v * 16)) * (p - q).normalized()
            - 0.137 * t**3 * max(0, (q.z - p.z) * 9) * Z,
            aw(u),
            uv(178 + 23 * v, 182 + 63 * t),
        )

    grid(21, 32, sleeve, panel)
    for i in range(2):
        tube(lambda v: sleeve(0.994 - 0.046 * i, v)[0], 0.008, aw(0.531), velvet, 34)

    def skirt(t, v):
        a = s * (0.177 + 3.041 * v)
        r = (
            0.239
            + 0.196 * t
            + 0.021 * sin(14 * a + 3 * t)
            + 0.014 * cos(31 * a + t * 7)
        )
        p = V(
            (
                r * sin(a),
                0.037 * t - 0.919 * r * cos(a),
                1.162 - 0.901 * t + 0.024 * t * cos(33 * v) + 0.019 * t * sin(13 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.121)),
            uv(162 + 41 * v, 524 + 237 * t),
        )

    grid(32, 63, skirt, panel, s > 0)
    tube(lambda v: skirt(1, v)[0], 0.006, group(f"Tail.{s}"), velvet, 69)
    for j in range(29):
        p, w, _ = skirt(1, j / 29)
        arc(
            [p, p + 0.009 * X - 0.011 * Z, p + 0.016 * Y - rand(0.017, 0.047) * Z],
            0.0023,
            w,
            straw,
            6,
        )
    p = V((s * 0.141, -0.191, 1.617))
    arc(
        [
            p + 0.021 * F - 0.083 * Z,
            p,
            p + 0.141 * Y + 0.077 * Z,
            p + 0.337 * Y + 0.031 * Z,
            V((s * 0.137, 0.183, 1.111)),
        ],
        0.021,
        torso,
        linen,
        27,
    )


def apron(t, v):
    x = (v - 0.5) * (0.253 + 0.234 * t)
    p = V(
        (
            x,
            -0.263 - 0.169 * t + 0.897 * x * x + 0.011 * cos(38 * v - 4 * t),
            1.13 - 0.741 * t + 0.016 * t * sin(17 * v),
        )
    )
    return p, mix("Root", "Hem", ease(t * 1.241)), uv(242 + 91 * v, 359 + 332 * t)


grid(37, 43, apron, panel, True)
for h in [0.573, 0.896]:
    tube(lambda v: apron(h, v)[0], 0.003, apron(h, 0.5)[1], cord, 61)
    for i in range(23):
        p, w, _ = apron(h, i / 23)
        post(p + 0.007 * Y - 0.007 * Z, p + 0.011 * F + 0.009 * Z, 0.002, w, wood, 5)
for j in range(41):
    p, w, _ = apron(1, j / 41)
    arc([p, p - 0.008 * Z, p - rand(0.012, 0.047) * Z], 0.003, w, linen, 6)
for j in range(2):
    ring(
        root + (0.071 + 0.076 * j) * Z + 0.031 * F,
        0.252 * X,
        0.233 * Y,
        0.029,
        waist,
        boot,
        33,
    )
    ring(
        root + 0.277 * F + (0.069 + 0.076 * j) * Z,
        0.041 * X,
        0.036 * Z,
        0.007,
        waist,
        gold,
        13,
    )
for j in range(3):
    p = root + V((0.121 + 0.039 * j, -0.234, 0.076 - 0.031 * j))
    w = group("Keys")
    ring(p, 0.036 * X, 0.049 * Z, 0.006, w, gold, 15)
    q = p - (0.239 - 0.031 * j) * Z
    post(p - 0.043 * Z, q, 0.009, w, gold)
    block(q - 0.018 * X, 0.019 * X, 0.008 * Y, 0.016 * Z, w, gold)


def packet(q, w, r):
    def at(t, v):
        h, d = profile(
            [
                (-1, 0.001),
                (-1, 0.907),
                (-0.917, 1),
                (-0.446, 0.971),
                (-0.031, 0.929),
                (0.294, 0.981),
                (0.911, 1),
                (1, 0.911),
                (1, 0.001),
            ],
            t,
        )
        a = tau * v
        sq = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.196
        p = q + r * V((0.142 * d * sq(sin(a)), 0.103 * d * sq(-cos(a)), 0.138 * h))
        return p, w, uv(212 + 17 * sin(a), 284 - 9 * h)

    grid(19, 32, at, panel)
    tube(lambda t: at(0.513, t)[0], 0.006 * r, w, cord, 29)
    tube(
        lambda t: q + r * V((0, 0.107 * sq(sin(t * tau)), 0.141 * sq(cos(t * tau)))),
        0.006 * r,
        w,
        cord,
        27,
    )


sq = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.196
w = group("Satchel")
p = root + V((-0.317, -0.149, -0.242))
for s in sides:
    a = V((s * 0.101, 0, 0))
    arc(
        [p + a, p + a + 0.076 * X + 0.239 * Z, p + 0.099 * X + 0.311 * Z],
        0.021,
        w,
        wood,
        16,
    )
for i in range(3):
    packet(p + V((0.091 * (i - 1), -0.013, 0.112 + 0.021 * (-1) ** i)), w, 0.389)
block(p, 0.154 * X, 0.091 * Y, 0.094 * Z, w, wood)
block(p + 0.093 * F, 0.043 * X, 0.009 * Y, 0.107 * Z, w, leather)
ring(p + 0.101 * F, 0.031 * X, 0.041 * Z, 0.006, w, gold, 15)
w = group("Parcel")
q = grip + 0.161 * Z
packet(q, w, 1)
post(grip, grip + 0.061 * Z, 0.031, w, leather)


def stamp(t, v):
    a = tau * v
    r = t * (0.083 + 0.004 * sin(11 * a))
    return (
        q + 0.118 * F + r * (cos(a) * X + sin(a) * Z),
        w,
        uv(248 + 322 * r * cos(a), 248 - 327 * r * sin(a)),
    )


grid(18, 38, stamp, panel)
tube(lambda t: stamp(1, t)[0], 0.007, w, cord, 41)
post(q + 0.091 * F, q + 0.116 * F, 0.081, w, cord, 33)
w = group("Spool")
post(book - 0.417 * Z, book + 0.259 * Z, 0.031, w, wood)
for h in [-0.394, -0.087, 0.087, 0.241]:
    ring(book + h * Z, 0.047 * X, 0.047 * Y, 0.014, w, gold, 29)
for h in [-0.447, 0.293]:
    oval(book + h * Z, 0.034 * X, 0.034 * Y, 0.043 * Z, gold, w)
tube(
    lambda t: book
    + (-0.384 + 0.289 * t) * Z
    + 0.043 * (X * cos(t * 179) + F * sin(t * 179)),
    0.009,
    w,
    cord,
    351,
    4,
)
tube(
    lambda t: book
    + (0.103 + 0.121 * t) * Z
    + 0.041 * (X * cos(t * 81) + F * sin(t * 81)),
    0.008,
    w,
    cord,
    149,
    4,
)
# A tie between bones keeps the thread attached through the spool strike.
tube(
    lambda t: q.lerp(book + 0.143 * Z, t)
    + (0.118 - 0.076 * t) * F
    - 0.061 * sin(pi * t) * Z,
    0.006,
    lambda t: mix("Parcel", "Spool", t),
    cord,
    39,
    6,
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
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, plum, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            plum,
            9,
            7,
        )
        bead(m, 0.014, tip, plum)
        bead(n, 0.011, tip, plum)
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
        plum,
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
mesh.finish("Enid Cosh • Parcel wrapper")


counts = dict(Idle=156, Move=52, Attack=98, Hit=34, Victory=177, Yield=116)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    step = float(name == "Move")
    turn = mark(0, 9, 11, 26)
    hush = mark(9, 19, 22, 39)
    lift = mark(17, 33, 39, 51)
    drive = mark(35, 50, 54, 72)
    swing = mark(39, 52, 55, 74)
    draw = mark(54, 71, 78, 97)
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
            - 0.411 * drive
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
        + 0.299 * turn
        + 0.149 * hush
        + 0.363 * lift
        + -0.577 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.359 * offer,
    ) @ Q(
        X,
        0.041
        + 0.027 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.221 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * greet
        + 0.217 * lower
        + 0.416 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.091
            - 0.193 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            + 0.519 * drive
            + 0.167 * draw
            + 0.471 * hit
            - 0.031 * greet
            - 0.134 * search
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
            + 0.491 * search
            + 0.147 * offer
            + 0.461 * lower
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Braid",
        Q(
            X,
            -0.083
            + 0.041 * w
            - 0.114 * turn
            - 0.131 * lift
            + 0.067 * drive
            - 0.164 * hit
            - 0.241 * lower
            - 0.327 * bow,
        )
        @ Q(Y, 0.071 - 0.096 * drive + 0.157 * draw + 0.041 * search),
    )
    key(
        "Knot",
        Q(
            Y,
            0.137 * sin(p + 0.471)
            + 0.237 * lift
            - 0.286 * drive
            + 0.181 * offer
            + 0.297 * shake,
        )
        @ Q(
            X,
            0.035 * cos(p * 2)
            - 0.058 * turn
            - 0.163 * lift
            + 0.111 * drive
            - 0.157 * hit
            - 0.131 * bow,
        ),
    )
    key(
        "Keys",
        Q(
            Y,
            0.073 * sin(p)
            + 0.317 * step
            - 0.276 * drive
            + 0.167 * shake
            + 0.193 * search,
        )
        @ Q(X, -0.196 + 0.071 * w - 0.241 * step - 0.217 * drive - 0.327 * bow),
    )
    key(
        "Satchel",
        Q(
            Y,
            0.171
            + 0.114 * sin(p)
            + 0.207 * step
            + 0.193 * turn
            - 0.141 * drive
            + 0.136 * shake
            + 0.171 * lower,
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
        if s < 0:
            move = V(
                (
                    0.019 * w
                    + 0.074 * turn
                    - 0.129 * hush
                    - 0.034 * lift
                    - 0.156 * drive
                    - 0.083 * draw
                    + 0.086 * hit
                    + 0.036 * greet
                    - 0.121 * offer
                    + 0.107 * bow,
                    -0.034
                    + 0.034 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * hush
                    + 0.047 * drive
                    - 0.071 * draw
                    - 0.063 * hit
                    - 0.071 * greet
                    - 0.164 * offer
                    - 0.046 * bow,
                    0.018
                    + 0.023 * w
                    + 0.049 * turn
                    + 0.013 * hush
                    + 0.049 * lift
                    + 0.033 * drive
                    + 0.067 * draw
                    + 0.039 * hit
                    + 0.083 * greet
                    + 0.107 * offer
                    - 0.071 * lower
                    - 0.116 * bow,
                )
            )
            rot = Q(
                Z,
                0.063
                + 0.056 * w
                - 0.089 * turn
                + 0.137 * hush
                - 0.217 * drive
                + 0.111 * hit
                - 0.193 * offer,
            ) @ Q(X, 0.048 * w - 0.111 * lift + 0.131 * hit + 0.079 * lower)
        else:
            move = V(
                (
                    0.017 * w
                    - 0.174 * turn
                    + 0.127 * hush
                    + 0.171 * lift
                    - 0.317 * drive
                    + 0.073 * draw
                    - 0.166 * hit
                    - 0.417 * greet
                    + 0.368 * offer
                    - 0.231 * lower
                    - 0.283 * bow,
                    -0.079
                    - 0.057 * step * cos(p)
                    - 0.087 * turn
                    - 0.146 * hush
                    + 0.074 * lift
                    - 0.616 * drive
                    - 0.161 * draw
                    - 0.119 * hit
                    - 0.106 * greet
                    - 0.271 * lower
                    - 0.137 * bow,
                    0.043
                    + 0.037 * w
                    + 0.189 * turn
                    - 0.019 * hush
                    + 0.393 * lift
                    + 0.212 * drive
                    + 0.013 * draw
                    + 0.095 * hit
                    + 0.071 * greet
                    + 0.247 * offer
                    - 0.046 * lower
                    - 0.183 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    -0.041 * w
                    + 0.193 * turn
                    + 0.127 * lift
                    - 0.121 * drive
                    + 0.238 * draw
                    + 0.247 * hit
                    - 0.094 * greet,
                )
                @ Q(
                    X,
                    -0.051
                    + 0.071 * w
                    + 0.333 * turn
                    - 0.281 * hush
                    + 0.338 * lift
                    - 1.501 * swing
                    - 0.431 * draw
                    - 0.473 * hit
                    - 0.414 * greet
                    + 0.291 * offer
                    - 0.391 * bow,
                )
                @ Q(
                    Y,
                    0.046 * w
                    - 0.417 * lift
                    + 0.137 * drive
                    - 0.093 * draw
                    - 0.719 * search
                    + 0.441 * offer,
                )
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
                + 0.069 * hit
                - 0.081 * greet
                + 0.127 * search
                + 0.051 * offer
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * greet + 0.157 * lower)),
        )
    key("Parcel", Q())
    key("Spool", Q())


bake(rig, tuple(counts.values()), pose)
