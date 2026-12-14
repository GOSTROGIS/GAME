"""Ulan Wroth • Court silversmith. Blender 4.3 -- model.glb."""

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
    "Ulan Wroth", bpy.data.armatures.new("Mirror-Salt Waste")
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
rng = random.Random(75139)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.997))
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
    shoulder = V((s * 0.253, 0, 1.722))
    elbow = V((s * 0.392, -0.079, 1.369))
    wrist = V((-0.414, -0.139, 1.049)) if s < 0 else V((0.386, -0.438, 1.742))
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
        q = p + 0.041 * s * X + 0.047 * F - (0.035 + 0.026 * j) * Z
        m = q + 0.064 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.061 * F, f"Sign.{s}.{j}")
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
joint("Scraper", grip, grip - 0.179 * Z, "Hand.-1")
joint("Pane", book, book + 0.189 * Z, "Hand.1")
joint(
    "Hanger",
    root + 0.226 * F + 0.183 * X + 0.061 * Z,
    root + 0.247 * F + 0.207 * X - 0.211 * Z,
    "Root",
)
for j in range(5):
    q = root + 0.221 * F + (0.06 * j - 0.128) * X + 0.046 * Z
    joint(f"Disc.{j}", q, q - 0.121 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Witness green",
    Path(__file__).resolve().parents[3]
    / "site/factions/glass_witnesses/ulan_wroth.png",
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


skin = finish("Hands", (0.096, 0.089, 0.087))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.012, 0.009, 0.011))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000512


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 77, -142, 74),
    (-242, 107, -124, 112),
    (-207, 146, -85, 149),
    (-173, 153, -61, 175),
    (-121, 161, -36, 195),
    (-79, 180, -7, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the silversmith’s high temples and wide lower jaw.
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
    f = -36 * g(x - 113, z + 62, 56, 42) + 16 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 37 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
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
        f += 0.61 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.47 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.16 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ulan. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.424, 0.268, 0.183]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 279 + 0.102 * x - 0.013 * z
py = 69 - 0.112 * z + 0.009 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.217 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Ren • weathered cheeks", width=W, height=D)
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
oval(
    head - 0.206 * Z,
    0.073 * X,
    0.072 * Y,
    0.166 * Z,
    finish("Neck tone", (0.097, 0.046, 0.026)),
    torso,
    26,
    17,
)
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
                        else (0.491, 0.386, 0.294)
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
        z = 31 + 21 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 18.9 * abs(2 * u - 1) ** 2
        + 7.7 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((28 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.252, 0.103, 0.071]) + grad * np.array(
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
ash = finish("Smoked wool", (0.016, 0.012, 0.011))
hemp = finish("Waxed cotton", (0.027, 0.019, 0.013))
cloud = finish("Silver wave", (0.041, 0.027, 0.016))
shadow = finish("Natural umber", (0.008, 0.006, 0.009))
sleet = finish("Silvered roots", (0.021, 0.018, 0.026))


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


frame = finish("Burnished silver", (0.494, 0.493, 0.461), 0.731, 0.261)
lens = finish("Quartz", (0.339, 0.533, 0.599), 0.394, 0.149)
nail = finish("Grey stain", (0.071, 0.066, 0.079), 0.214, 0.326)
boot = finish("Stripped hide", (0.053, 0.021, 0.012), 0.156, 0.463)
salt = finish("Mirror salt", (0.368, 0.446, 0.487), 0.324, 0.076)
jade = finish("Witness jade", (0.013, 0.046, 0.028), 0.061, 0.614)
grey = finish("Pewter", (0.161, 0.153, 0.139), 0.644, 0.256)
earskin = finish("Cut copper", (0.146, 0.071, 0.037), 0.061, 0.479)
# Tight curls float back through the filigree pin. Shorn temples
# leave just a pair of loose, articulated locks.
p = head + V((-0.039, 0.083, 0.139))
oval(p, 0.106 * X, 0.113 * Y, 0.097 * Z, hair, H, 21, 16)
post(p - 0.169 * X + 0.043 * Z, p + 0.121 * X - 0.027 * Z, 0.004, H, frame, 9)
ring(p - 0.179 * X + 0.046 * Z, 0.019 * X, 0.021 * Z, 0.003, H, frame, 17)
for j in range(7):
    a = tau * j / 7
    q = p - 0.179 * X + 0.046 * Z + 0.016 * (X * cos(a) + Z * sin(a))
    bead(q, 0.006, H, frame)
for j in range(84):
    a = j * 2.4
    u = rand(0.161, 2.216)
    n = (X * cos(a) + Y * sin(a)) * sin(u) + Z * cos(u)
    v = n.cross(Y).normalized()
    d = n.cross(v)

    def coil(t):
        b = t * 12 + j * 0.613
        return p + (0.094 + 0.026 * t) * n + 0.021 * (cos(b) * v + sin(b) * d)

    tube(
        coil,
        lambda t: 0.012 * (1 - 0.913 * t**3),
        H,
        rng.choice([ash, hair, hemp, shadow]),
        18,
        5,
    )
for s in sides:
    q = head + 0.092 * s * X - 0.026 * Z
    oval(q, 0.021 * X, 0.021 * Y, 0.033 * Z, earskin, H, 18, 13)
    oval(q + 0.012 * s * X + 0.007 * F, 0.016 * X, 0.012 * Y, 0.023 * Z, fold, H, 12, 9)
    ring(q - 0.031 * Z, 0.009 * X, 0.011 * Z, 0.0024, H, frame, 13, 5)
    for j in range(26):
        a = rand(0.109, 1.537)
        v = X * sin(a) * s + F * cos(a)
        q = head + 0.103 * v + rand(0.066, 0.119) * Z

        def curl(t):
            b = t * 12 + j
            return (
                q
                + 0.019 * sin(b) * Z
                + 0.031 * cos(b) * v.cross(Z)
                + 0.029 * t * v
                + 0.039 * (1 - t) * Z
            )

        tube(
            curl,
            lambda t: 0.011 * (1 - 0.93 * t * t),
            H,
            rng.choice([hair, ash, shadow, hemp]),
            19,
            6,
        )
    for j in range(9):

        def tendril(t):
            a = t * 18 + j * 0.11
            return head + V(
                (
                    s * (0.089 + 0.017 * cos(a) + 0.019 * t),
                    -0.081 + 0.013 * sin(a) + 0.003 * j,
                    0.122 - 0.199 * t - 0.019 * t * cos(j),
                )
            )

        tube(
            tendril,
            lambda t: 0.0043 * (1 - 0.979 * t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([hair, ash, hemp]),
            37,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (44 + 86 * t), -52 - 9 * j + 24 * t, 2.1),
            lambda t: 0.00091 * sin(pi * t),
            H,
            whisker,
            13,
            4,
        )
    for j in range(4):
        tube(
            lambda t: facepos(
                s * (26 + 107 * t), 38 + 4 * j + 19 * t + 12 * sin(pi * t), 2.9
            ),
            lambda t: 0.0028 * sin(pi * t),
            H,
            hair,
            16,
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
            (0.214, 0.133, 1.661),
            (0.172, 0.101, 1.735),
            (0.071, 0.068, 1.782),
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
        uv(244 + 7 * sin(tau * v), 186 - 28 * u),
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


# Gathered paned sleeves with raised strips over a narrow inner arm.
for s in sides:
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.137, 0.143, 0.136, 0.108, 0.091, 0.106, 0.113, 0.091, 0.061],
        lambda t, v: uv(207 + 9 * cos(v * tau), 441 + 249 * t),
    )
    for i in range(3):
        tube(
            lambda t: leg(0.873 + 0.028 * i + 0.036 * sin(12 * t + i), t),
            0.014,
            lw(0.926),
            jade,
            24,
        )
    oval(b + 0.071 * F - 0.049 * Z, 0.078 * X, 0.174 * Y, 0.061 * Z, dark, shoe, 19, 14)
    oval(b + 0.081 * F - 0.094 * Z, 0.081 * X, 0.179 * Y, 0.017 * Z, boot, shoe, 22, 13)
    ring(
        b + 0.146 * F - 0.003 * Z,
        0.041 * X,
        0.023 * Z - 0.026 * F,
        0.005,
        shoe,
        frame,
        13,
    )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.107, 0.131, 0.144, 0.159, 0.079, 0.122, 0.129, 0.066, 0.051],
        lambda t, v: uv(245 + 6 * sin(v * tau), 164 + 61 * t),
    )
    oval(
        a - 0.016 * s * X,
        0.116 * X,
        0.127 * Y,
        0.109 * Z,
        panel,
        group(f"Arm.{s}"),
        21,
        13,
        uv(237, 133),
    )
    for i in range(11):

        def ribbon(t, v):
            u = 0.121 + 0.714 * t
            f = (i + 0.297 * v + 0.249 * sin(13 * t)) / 11
            q = arm(u, f)
            c = path([a, k, b], u)
            return q + 0.005 * (q - c).normalized(), aw(u), (t, v)

        grid(24, 4, ribbon, grey)
        tube(
            lambda t: ribbon(t, 0.027)[0],
            0.0027,
            lambda t: ribbon(t, 0)[1],
            frame,
            23,
            4,
        )
    for i in range(4):
        tube(lambda v: arm(0.801 + i * 0.036, v), 0.006, aw(0.899), jade, 27)
        bead(arm(0.807 + i * 0.033, 0.52), 0.007, aw(0.914), thread)

    def collar(t, v):
        a = s * (0.411 + 2.801 * v)
        r = 0.111 + 0.014 * t
        return (
            V(
                (
                    r * sin(a),
                    -0.029 - r * cos(a),
                    1.698 + 0.144 * t + 0.009 * t * sin(a * 7),
                )
            ),
            torso,
            uv(267 + 12 * v, 132 - 11 * t),
        )

    grid(16, 37, collar, panel, s < 0)
    tube(lambda t: collar(1, t)[0], 0.003, torso, thread, 28, 4)
    tube(lambda t: collar(t, 0)[0], 0.004, torso, jade, 17)
    for j in range(17):
        tube(
            lambda t: collar(0.437 + 0.158 * sin(t * tau), (j + t * 0.883) / 17)[0],
            0.0014,
            torso,
            frame,
            9,
            4,
        )
    belt = [
        V((s * 0.131, -0.187, 1.492)),
        V((s * 0.138, -0.164, 1.611)),
        V((s * 0.162, -0.103, 1.769)),
        V((s * 0.163, -0.023, 1.811)),
        V((s * 0.158, 0.094, 1.736)),
        V((s * 0.124, 0.143, 1.579)),
        V((0, 0.169, 1.421)),
        V((-s * 0.179, 0.144, 1.187)),
    ]
    arc(belt, 0.018, torso, boot, 34, 7)
    ring(belt[1] - 0.017 * Y, 0.022 * X, 0.031 * Z, 0.004, torso, frame, 14)
# Salt shards project along the dominant shoulder.
for j in range(23):
    d = V((-rand(0.391, 1.261), rand(-0.81, 0.81), rand(0.173, 1.63))).normalized()
    q = arms[-1][0] + 0.073 * d
    u = d.orthogonal().normalized()
    v = d.cross(u)
    w = group("Arm.-1")
    length = rand(0.069, 0.164)

    def crystal(t, a):
        r, h = profile([(0.023, 0), (0.031, 0.413), (0.021, 0.773), (0.0001, 1)], t)
        return q + h * length * d + r * (u * sin(a * tau) + v * cos(a * tau)), w, (a, t)

    grid(3, 5, crystal, lens if j % 3 else salt, True)
    arc([crystal(i / 3, 0)[0] for i in range(4)], 0.0011, w, frame, 5, 4)


def apron(t, v):
    x = (v - 0.5) * (0.281 + 0.367 * t)
    z = 1.591 - 1.233 * t + 0.026 * sin(v * 23) * t + 0.038 * sin(43 * v) * t**9
    y = -(0.209 + 0.093 * t + 0.016 * cos(4 * t)) + x * x + 0.009 * sin(v * 29 + t * 3)
    return (
        V((x, y, z)),
        mix("Chest", "Hem", ease((t - 0.246) * 2.937)),
        uv(253 + 127 * v, 191 + 489 * t),
    )


grid(43, 59, apron, panel, True)
for j in range(34):
    v = j / 34
    p, w, _ = apron(1, v)
    arc(
        [p, p - 0.023 * Z, p - rand(0.036, 0.106) * Z + 0.007 * X], 0.002, w, boot, 6, 4
    )
for i in range(3):
    q = root + 0.023 * F + (0.048 + 0.043 * i) * Z
    for j in range(4):
        ring(q + j * 0.009 * Z, 0.233 * X, 0.226 * Y, 0.009, waist, boot, 41)
    for j in range(15):
        a = j * tau / 15
        tangent = X * cos(a) + Y * sin(a)
        p = q + 0.013 * Z + 0.239 * (X * sin(a) + F * cos(a))
        ring(p, 0.009 * tangent, 0.009 * Z, 0.003, waist, frame, 11, 4)
for j in range(5):
    q = root + 0.249 * F + (0.06 * j - 0.128) * X + 0.046 * Z
    w = group(f"Disc.{j}")
    p = q - (0.069 + 0.017 * sin(4 * j)) * Z
    post(q, p, 0.003, w, frame, 6)
    oval(p, 0.026 * X, 0.009 * Y, 0.026 * Z, lens, w, 11, 7)
    ring(p, 0.026 * X, 0.026 * Z, 0.004, w, frame, 15, 5)
for i in range(2):
    q = V((0.009, -0.283 + 0.042 * i, 0.796 + 0.617 * i))
    w = group("Hem") if i == 0 else torso
    block(q, 0.113 * X, 0.022 * Y, 0.087 * Z, w, boot)
    for j in range(5):
        p = q + (j - 2) * 0.041 * X + 0.073 * Z
        post(p, p + (0.111 + 0.032 * sin(j * 4)) * Z, 0.009, w, frame, 10, 0.006)
        if j % 3 == 0:
            t = p + (0.111 + 0.032 * sin(j * 4)) * Z
            post(t - 0.034 * X, t + 0.034 * X, 0.011, w, grey, 11)
p = root + 0.291 * F + 0.131 * X - 0.131 * Z
for j in range(9):
    arc(
        [
            p + 0.009 * j * X,
            p + 0.009 * j * X + 0.028 * F - 0.017 * Z,
            p + 0.012 * j * X + 0.033 * F - 0.141 * Z,
        ],
        0.011,
        group("Hanger"),
        linen,
        12,
    )


# The crack is a branching silver inlay. A small bell is drawn from
# the actual witness plate in the painting, beneath the broken surface.
q = book + 0.071 * F
w = group("Pane")
post(q - 0.127 * Z, q + 0.148 * Z, 0.017, w, frame, 13)
for j in range(6):
    ring(q + (0.047 * j - 0.117) * Z, 0.019 * X, 0.019 * Y, 0.004, w, grey, 15)
q += 0.292 * Z


def pane(a):
    return q + 0.117 * X * sin(a) + 0.174 * Z * cos(a)


def plate(t, v):
    p = q.lerp(pane(v * tau), t)
    x, y, z = p - q
    return p, w, uv(419 + 224 * x, 74 - 263 * z)


grid(9, 6, plate, panel)
grid(2, 6, lambda t, v: (plate(t, v)[0] + 0.003 * Y, w, (t, v)), grey, True)
for j in range(6):
    a = pane(j * tau / 6)
    b = pane((j + 1) * tau / 6)
    post(a, b, 0.008, w, frame, 9)
    post(q.lerp(a, 0.921), q.lerp(b, 0.921), 0.003, w, grey, 7)
    ring(a, 0.013 * X, 0.017 * Z, 0.003, w, frame, 13)
    bead(a, 0.008, w, lens)
    for k in range(5):
        v = a.lerp(b, 0.084 + k * 0.209)
        bead(v, 0.004, w, frame)

for pts in [
    [
        (-0.089, 0.107),
        (-0.059, 0.058),
        (-0.022, -0.013),
        (0.006, -0.049),
        (0.041, -0.126),
    ],
    [(-0.087, -0.068), (-0.022, -0.013), (0.017, 0.004), (0.089, 0.071)],
    [(-0.059, 0.058), (-0.086, 0.036), (-0.098, 0.031)],
]:
    for a, b in zip(pts, pts[1:]):
        post(
            q + 0.002 * F + a[0] * X + a[1] * Z,
            q + 0.002 * F + b[0] * X + b[1] * Z,
            0.0016,
            w,
            pearl,
            5,
        )
w = group("Scraper")
q = grip + 0.043 * F
post(q + 0.126 * Z, q - 0.183 * Z, 0.024, w, leather, 13, 0.017)
post(q - 0.155 * Z, q - 0.217 * Z, 0.022, w, frame, 13, 0.019)
block(q - 0.386 * Z, 0.049 * X, 0.006 * Y, 0.186 * Z, w, grey)
block(q - 0.567 * Z, 0.048 * X, 0.007 * Y, 0.011 * Z, w, frame)
for j in range(14):
    p = q + 0.017 * j * Z - 0.139 * Z
    ring(p, 0.022 * X, 0.022 * Y, 0.003, w, boot, 14, 4)
# A court eye worked into the backplate. Set it in low relief so the
# raised mirror is still legible while he checks the bare silver.
q = book + 0.071 * F + 0.292 * Z + 0.006 * Y
w = group("Pane")
for j in sides:
    tube(
        lambda t: q + 0.092 * (2 * t - 1) * X + j * 0.037 * sin(t * pi) * Z,
        0.003,
        w,
        frame,
        19,
        5,
    )
ring(q, 0.029 * X, 0.031 * Z, 0.003, w, frame, 23, 5)
oval(q, 0.014 * X, 0.007 * Y, 0.017 * Z, lens, w, 13, 8)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, skin, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.041 * s * X + 0.047 * F - (0.035 + 0.026 * i) * Z
        m = p + 0.064 * F
        n = m + 0.061 * F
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
            p + 0.097 * F - 0.034 * Z,
            p + 0.112 * F - 0.042 * Z + 0.019 * s * X,
        ],
        lambda t: 0.019 - 0.006 * t,
        thumb,
        skin,
        14,
        8,
    )
    oval(
        p + 0.101 * F - 0.041 * Z + 0.007 * s * X,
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
mesh.finish("Ulan Wroth • Court silversmith")


counts = dict(Idle=174, Move=48, Attack=122, Hit=38, Victory=209, Yield=117)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 122, b / 122, c / 122, d / 122)

    step = float(name == "Move")
    turn = mark(0, 17, 21, 34)
    flash = mark(13, 31, 39, 52)
    lift = mark(26, 48, 51, 66)
    drive = mark(47, 69, 72, 96)
    swing = mark(52, 70, 73, 91)
    draw = mark(71, 93, 103, 121)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    inspect = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    compare = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    strip = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    returning = beat("Victory", 0.566, 0.776, 0.856, 0.993)
    bow = beat("Yield", 0.017, 0.719)
    dim = beat("Yield", 0.364, 0.949)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.047 * step * cos(p)
            + 0.059 * turn
            - 0.097 * lift
            + 0.104 * drive
            - 0.091 * hit
            + 0.079 * strip,
            -0.019 * w
            + 0.083 * lift
            - 0.516 * drive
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
            - 0.052 * returning,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.241 * cos(phase) * F + 0.091 * max(0, sin(phase)) ** 2 * Z)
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
        - 0.297 * flash
        - 0.324 * lift
        + 0.617 * drive
        - 0.069 * draw
        - 0.216 * hit
        + -0.239 * inspect
        + 0.498 * strip,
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
        - 0.187 * inspect
        + 0.417 * returning
        + 0.418 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.179
            - 0.179 * cos(p)
            + 0.484 * turn
            + 0.247 * flash
            + 0.311 * lift
            - 0.671 * drive
            + 0.167 * draw
            + 0.471 * hit
            + 0.601 * inspect
            - 0.769 * compare
            - 0.234 * returning,
        )
        @ Q(
            X,
            -0.092
            + 0.045 * sin(2 * p)
            + 0.199 * turn
            + 0.144 * flash
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            - 0.198 * compare
            + 0.147 * strip
            + 0.171 * returning
            + 0.233 * dim,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * strip + 0.246 * hit),
    )
    key(
        "Hanger",
        Q(
            X,
            -0.081
            + 0.084 * w
            + 0.121 * turn
            - 0.171 * lift
            + 0.214 * drive
            + 0.198 * shake
            + 0.211 * returning
            + 0.248 * dim,
        ),
    )
    for j in range(5):
        key(
            f"Disc.{j}",
            Q(
                X,
                -0.174
                + 0.097 * sin(2 * p + j * 0.71)
                + 0.296 * drive
                - 0.246 * draw
                + 0.151 * turn
                + 0.183 * step
                + 0.234 * returning,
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
                + 0.117 * strip,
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
                    + 0.124 * flash
                    + 0.109 * lift
                    + 0.059 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * inspect
                    - 0.264 * strip
                    - 0.073 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * flash
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * inspect
                    - 0.257 * strip
                    - 0.131 * bow,
                    0.027
                    + 0.021 * w
                    + 0.047 * turn
                    + 0.237 * flash
                    + 0.041 * lift
                    - 0.104 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.071 * inspect
                    + 0.047 * strip
                    - 0.079 * returning
                    - 0.214 * bow,
                )
            )
            rot = Q(
                Z,
                0.097
                + 0.081 * w
                + 0.491 * turn
                + 0.331 * flash
                - 0.097 * drive
                + 0.214 * hit
                - 0.329 * strip,
            ) @ Q(
                Y,
                -0.071
                + 0.076 * w
                - 0.159 * turn
                + 0.274 * flash
                + 0.477 * drive
                - 0.287 * strip
                + 0.411 * returning,
            )
        else:
            move = V(
                (
                    0.031 * w
                    - 0.116 * turn
                    + 0.061 * flash
                    - 0.079 * lift
                    + 0.264 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * inspect
                    + 0.109 * returning
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * flash
                    + 0.033 * lift
                    - 0.496 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * inspect
                    - 0.186 * returning
                    - 0.237 * bow,
                    0.048
                    + 0.039 * w
                    + 0.053 * turn
                    + 0.284 * flash
                    + 0.757 * lift
                    + 0.294 * drive
                    + 0.331 * draw
                    + 0.127 * hit
                    + 0.154 * inspect
                    + 0.111 * returning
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
                    + 0.136 * inspect,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.046 * w
                    - 0.092 * turn
                    - 0.314 * flash
                    - 0.384 * lift
                    - 1.612 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.071 * inspect
                    - 0.264 * strip
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w - 0.417 * lift - 0.116 * drive + 0.292 * draw)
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
                0.583
                + 0.021 * cos(p + i)
                + 0.022 * i
                + 0.119 * turn
                + 0.107 * lift
                + 0.136 * drive
                + 0.091 * hit
                - 0.112 * inspect
                + 0.127 * compare
                + 0.051 * strip
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.639 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * inspect + 0.157 * returning)),
        )
    key("Scraper", Q())
    key("Pane", Q())


bake(rig, tuple(counts.values()), pose)
