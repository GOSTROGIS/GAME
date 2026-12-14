"""Osa Kemp • Leech tender. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Osa Kemp", bpy.data.armatures.new("Dunmire"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(78465)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.051, 1.876))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.181, 0, 1.05))
    knee = V((s * 0.214, -0.051, 0.578))
    ankle = V((s * 0.229, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.304, 0, 1.656))
    elbow = V((s * 0.498, -0.091, 1.346))
    wrist = V((-0.482, -0.373, 1.617)) if s < 0 else V((0.431, -0.414, 1.621))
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
        q = (
            p + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * j) * Z
            if s < 0
            else p + (0.029 * j - 0.043) * X + 0.111 * F
        )
        m = q + (0.052 if s < 0 else 0.051) * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.044 * F, f"Sign.{s}.{j}")
    q = p - 0.039 * s * X - 0.025 * Z if s < 0 else p - 0.046 * X + 0.034 * F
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
joint("Willow", grip, grip + 0.251 * Z, "Hand.-1")
joint("Rush", grip + 0.197 * Z, grip + 0.016 * Z - 0.149 * X, "Willow")
cupped = arms[1][2] + 0.109 * F + 0.011 * Z
joint("Leech", cupped, cupped + 0.069 * Z + 0.051 * X, "Hand.1")
joint("Tooth", cupped + 0.053 * X + 0.077 * Z, cupped + 0.116 * X + 0.061 * Z, "Leech")
joint(
    "Tailfin", cupped - 0.047 * X + 0.036 * Z, cupped - 0.121 * X - 0.076 * Z, "Leech"
)
for j in range(2):
    q = root - (0.131 + 0.132 * j) * X + (0.293 - 0.024 * j) * F + 0.104 * Z
    joint(f"Jar.{j}", q, q - 0.173 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Drowned wool",
    Path(__file__).resolve().parents[3] / "site/factions/reed_sisters/osa_kemp.png",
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


skin = finish("Hands", (0.324, 0.166, 0.097))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.126, 0.034, 0.009))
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
    (-270, 78, -116, 74),
    (-242, 131, -93, 112),
    (-207, 157, -57, 149),
    (-173, 181, -36, 175),
    (-121, 188, -17, 195),
    (-79, 192, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the leech tender’s high cheeks and broad chin.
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
    f = -31 * g(x - 113, z + 62, 56, 42) + 5 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 34 * g(x, z + 38, 27, 52)
        + 41 * g(x, z + 85, 35, 34)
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
        f += 1.02 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 2.06 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.11 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Osa. Fine pores and liver spots wrap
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
    0.173 * dapple(114, -70, 48, 45)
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
pix[:, :, :3] = tone[:, :, None] * [0.621, 0.397, 0.269]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 282 + 0.151 * x + 0.017 * z
py = 74 - 0.157 * z - 0.024 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.338 * (albedo - pix[:, :, :3])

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
oval(head - 0.183 * Z, 0.097 * X, 0.091 * Y, 0.158 * Z, skin, torso, 26, 17)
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
        z = 36 + 11 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - -7.2 * abs(2 * u - 1) ** 2
        + 7.3 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -22) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.368, 0.129, 0.082]) + grad * np.array(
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
ash = finish("Smoked wool", (0.139, 0.047, 0.012))
hemp = finish("Waxed cotton", (0.204, 0.059, 0.013))
cloud = finish("Silver wave", (0.316, 0.114, 0.041))
shadow = finish("Natural umber", (0.089, 0.021, 0.007))
sleet = finish("Silvered roots", (0.231, 0.058, 0.014))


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


frame = finish("Fish pewter", (0.286, 0.236, 0.169), 0.647, 0.236)
lens = finish("Marsh glass", (0.026, 0.134, 0.139), 0.364, 0.137)
wet = finish("Estuary", (0.017, 0.008, 0.006), 0.116, 0.093)
scar = finish("Old scars", (0.463, 0.164, 0.131), 0.069, 0.471)
reed = finish("Reed", (0.194, 0.139, 0.039), 0.046, 0.733)
nail = finish("Fingernail", (0.417, 0.182, 0.106), 0.067, 0.317)
boot = finish("Wet calf", (0.049, 0.027, 0.014), 0.218, 0.234)
blue = finish("Fen twill", (0.029, 0.048, 0.046), 0.041, 0.671)
tooth = finish("Drowned ivory", (0.647, 0.531, 0.356), 0.027, 0.317)
# The seam of the wet hood runs behind the hair, and falls away from
# the shoulder, weighted between the temple, chest and coat tail.
for s in sides:
    q = head + s * 0.109 * X - 0.021 * Z
    oval(q, 0.021 * X, 0.014 * Y, 0.037 * Z, skin, H, 16, 11)

    def veil(t, v):
        r = 0.159 + 0.391 * t * t
        a = s * (0.714 + 2.601 * v)
        c = 0.093 + 0.907 * ease(t * 2.811)
        p = head + V(
            (
                r * sin(a) * c + 0.009 * cos(31 * v + 7 * t),
                -0.171 * c * cos(a)
                + t * t * (0.336 - 0.511 * cos(a))
                + 0.013 * cos(24 * v + 9 * t),
                0.203 - 1.203 * t * t + 0.009 * sin(28 * v),
            )
        )
        w = mix("Head", "Chest", ease((t - 0.369) * 3.439))
        return p, w, uv(187 + 19 * v, 173 + 176 * t)

    grid(37, 44, veil, panel, s > 0)
    tube(lambda t: veil(t, 0)[0], 0.007, lambda t: veil(t, 0)[1], blue, 43)
    stitch(lambda t: veil(t, 0.013)[0], lambda t: veil(t, 0.013)[1], thread, 37, 0.0017)
    for j in range(29):
        x = rand(0.094, 0.151)
        a = rand(-0.096, -0.024)
        h = rand(0.198, 0.331)

        def curl(t):
            b = 19 * t + j * 0.739
            return head + V(
                (
                    s * (x + 0.014 * cos(b) + 0.047 * t * t),
                    a + 0.011 * sin(b) - 0.103 * t * t,
                    0.074 - h * t + 0.021 * cos(j * 0.14),
                )
            )

        tube(
            curl,
            lambda t: 0.008 * (1 - 0.974 * t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            rng.choice([hair, hemp, sleet, ash]),
            29,
            5,
        )
    for j in range(19):
        v = j / 19
        p = head + V((s * 0.041, -0.061, 0.122))
        arc(
            [
                p,
                p + 0.016 * Z + 0.059 * F,
                head + s * (0.057 + 0.033 * v) * X + 0.118 * F + 0.106 * Z,
                head + 0.107 * s * X + (0.079 + 0.047 * v) * F + 0.082 * Z,
                head + 0.143 * s * X + 0.081 * F + 0.021 * Z,
            ],
            lambda t: 0.011 * (1 - 0.941 * t * t),
            H,
            rng.choice([ash, sleet, hair]),
            19,
            6,
        )
    for j in range(26):
        p = facepos(s * rand(56, 134), rand(-87, -38), 1.3)
        bead(p, rand(0.0004, 0.0014), H, blush)
p = head + V((-0.121, -0.137, 0.043))
oval(p, 0.047 * X + 0.017 * Z, 0.011 * Y, 0.017 * Z, frame, H, 17, 9)
bead(p + 0.023 * X + 0.013 * F + 0.009 * Z, 0.005, H, tear)
for s in sides:
    arc(
        [
            p - 0.041 * X - 0.014 * Z,
            p - 0.056 * X - 0.011 * Z,
            p - 0.063 * X + 0.019 * s * Z,
        ],
        0.008,
        H,
        frame,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.349, 0.294, 0.904),
            (0.327, 0.282, 1.087),
            (0.291, 0.259, 1.279),
            (0.331, 0.273, 1.411),
            (0.347, 0.267, 1.519),
            (0.317, 0.214, 1.608),
            (0.263, 0.181, 1.683),
            (0.156, 0.119, 1.726),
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
        uv(261 + 31 * sin(tau * v), 272 - 63 * u),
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
        lambda t, v: uv(183 + 9 * sin(v * tau), 646 + 82 * t),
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
        [0.119, 0.146, 0.134, 0.127, 0.133, 0.132, 0.091, 0.081, 0.062],
        lambda t, v: uv(206 + 16 * sin(tau * v), 193 + 46 * t),
    )
    oval(
        a - 0.027 * s * X,
        0.149 * X,
        0.151 * Y,
        0.132 * Z,
        panel,
        group(f"Arm.{s}"),
        21,
        13,
        uv(199, 196),
    )
    grid(
        19,
        25,
        lambda t, v: (
            arm(0.563 + 0.437 * t, v)
            + 0.007
            * (
                arm(0.563 + 0.437 * t, v) - path([a, k, b], 0.563 + 0.437 * t)
            ).normalized(),
            aw(0.563 + 0.437 * t),
            (t, v),
        ),
        skin,
    )
    for i in range(3):

        def cuff(t, v):
            u = 0.391 + 0.046 * i + 0.106 * t
            p = arm(u, v)
            q = path([a, k, b], u)
            return (
                p + (p - q).normalized() * (0.073 * t + 0.016 * sin(v * 34)),
                aw(u),
                uv(184 + 22 * v, 209 + 43 * t),
            )

        grid(9, 31, cuff, panel)
        tube(lambda t: cuff(1, t)[0], 0.011, aw(0.571), linen, 31)
    if s > 0:
        # Two incomplete rows of overlapping scars cross the tendon.
        for j in range(2):
            for i in range(13):

                def cut(t):
                    u = 0.809 + 0.026 * j + 0.021 * sin(t * pi) * (-1 if j else 1)
                    p = arm(u, (t + i) / 13)
                    return p + 0.011 * (p - path([a, k, b], u)).normalized()

                tube(cut, 0.0047, group("Forearm.1"), scar, 9, 5)

    def wool(t, v):
        a = s * (0.183 + 3.137 * v)
        r = (
            0.326
            + 0.161 * t
            + 0.031 * sin(11 * a - 6 * t)
            + 0.016 * cos(27 * a + t * 3)
        )
        p = V(
            (
                r * sin(a),
                -0.021 + 0.041 * t - 0.918 * r * cos(a),
                1.167 - 0.869 * t + 0.018 * t * sin(13 * a) + 0.016 * t * cos(39 * a),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.149)),
            uv(159 + 21 * v, 393 + 271 * t),
        )

    grid(29, 52, wool, panel, s > 0)
    for j in range(43):
        p, w, _ = wool(0.998, j / 43)
        arc(
            [p, p - 0.014 * Y - 0.016 * Z, p - 0.042 * Z + 0.009 * X],
            0.0029,
            w,
            blue,
            6,
        )
    a = head + 0.089 * s * X - 0.137 * Z
    arc(
        [
            a,
            V((0.121 * s, -0.119, 1.727)),
            V((0.089 * s, -0.237, 1.611)),
            V((0, -0.319, 1.504)),
        ],
        0.007,
        torso,
        reed,
        27,
    )
    for j in range(7):
        x = j * 0.017
        q = V((s * x, -0.314 + 0.381 * x, 1.491 + 0.041 * sqrt(x * 7)))
        oval(q, 0.009 * X, 0.011 * Y, 0.013 * Z, tooth, torso, 11, 7)
        for h in sides:
            arc(
                [q, q + 0.006 * h * X - 0.009 * Z, q + 0.009 * h * X - 0.022 * Z],
                0.003,
                torso,
                tooth,
                7,
            )


def apron(t, v):
    x = (v - 0.5) * (0.517 + 0.303 * t)
    z = 1.169 - 0.697 * t + 0.039 * t * cos(19 * v) + 0.027 * t * cos(41 * v)
    p = V((x, -0.341 - 0.141 * t + 0.879 * x * x + 0.018 * sin(v * 28 + 6 * t), z))
    return p, mix("Root", "Hem", ease(1.237 * t)), uv(233 + 107 * v, 351 + 231 * t)


grid(33, 47, apron, panel, True)
for j in range(56):
    p, w, _ = apron(1, j / 56)
    arc(
        [p, p - 0.021 * Z, p - 0.021 * Y - rand(0.031, 0.089) * Z],
        0.0023,
        w,
        rng.choice([straw, reed, hemp]),
        6,
    )
for j in range(4):
    ring(
        root + 0.034 * F + (0.091 + 0.021 * j) * Z,
        0.341 * X,
        0.314 * Y - 0.014 * X,
        0.017,
        waist,
        boot,
        43,
    )
ring(root + 0.376 * F + 0.116 * Z, 0.049 * X, 0.043 * Z, 0.006, waist, frame, 16)
# Convex jars use a curved patch of the painted jar water behind
# separate necks and corks to retain the shadows of both leeches.
for j in range(2):
    w = group(f"Jar.{j}")
    q = (
        root
        - (0.131 + 0.138 * j) * X
        + (0.418 - 0.021 * j) * F
        + (0.061 - 0.043 * j) * Z
    )
    arc([q + 0.076 * Y + 0.069 * Z, q + 0.046 * Z, q], 0.017, w, boot)
    post(q, q - 0.049 * Z, 0.039, w, wood, 13)
    p = q - 0.121 * Z

    def water(t, v):
        r, h = profile(
            [
                (0.001, -0.091),
                (0.061, -0.081),
                (0.064, -0.069),
                (0.068, 0.016),
                (0.059, 0.051),
                (0.046, 0.066),
                (0.044, 0.084),
                (0.001, 0.086),
            ],
            t,
        )
        a = tau * v
        return (
            p + r * (X * sin(a) + Y * cos(a)) + h * Z,
            w,
            uv(
                (214 if j == 0 else 161) + 21 * sin(a),
                (409 if j == 0 else 424) - 319 * h,
            ),
        )

    grid(21, 31, water, panel, True)
    for h, r in [(0.089, 0.046), (0.063, 0.052), (-0.079, 0.059)]:
        ring(p + h * Z, r * X, r * Y, 0.006, w, lens, 24)
    arc(
        [
            p - 0.039 * X + 0.054 * F - 0.071 * Z,
            p - 0.047 * X + 0.052 * F + 0.017 * Z,
            p - 0.031 * X + 0.039 * F + 0.058 * Z,
        ],
        0.002,
        w,
        pearl,
    )


w = group("Willow")
tube(
    lambda t: grip
    + (0.323 - 1.664 * t) * Z
    + 0.014 * sin(13 * t) * X
    + 0.008 * cos(17 * t) * F,
    lambda t: 0.022 + 0.009 * t + 0.003 * cos(47 * t),
    w,
    wood,
    57,
    13,
)
arc(
    [
        grip + 0.311 * Z,
        grip + 0.36 * Z - 0.091 * X,
        grip + 0.477 * Z - 0.117 * X,
        grip + 0.561 * Z - 0.037 * X,
        grip + 0.569 * Z + 0.063 * X,
        grip + 0.493 * Z + 0.119 * X,
        grip + 0.423 * Z + 0.106 * X,
    ],
    lambda t: 0.029 - 0.014 * t,
    w,
    wood,
    39,
    13,
)
for i in range(3):
    tube(
        lambda t: grip
        + (0.321 - 1.617 * t) * Z
        + (0.017 * sin(13 * t) + 0.023 * cos(i * 2.1 + 21 * t)) * X
        + 0.019 * sin(i * 2.1 + 21 * t) * F,
        0.004,
        w,
        reed,
        63,
        4,
    )
for i in range(23):
    q = grip + 0.231 * Z
    p = q - 0.081 * X + 0.161 * Z + 0.019 * cos(2 * i) * F
    d = rand(0.073, 0.261)
    arc(
        [
            p,
            q,
            q - d * 0.731 * X - 0.107 * Z,
            q - d * X - rand(0.191, 0.398) * Z + 0.057 * cos(i) * Y,
        ],
        lambda t: 0.007 * (1 - 0.969 * t**3),
        group("Rush"),
        rng.choice([reed, hemp, straw, blue]),
        17,
        4,
    )
for i in range(5):
    ring(grip + (0.201 + 0.014 * i) * Z, 0.037 * X, 0.041 * Y, 0.009, w, straw, 14)


# The old leech contracts in two halves over the palm, each end
# following a different joint, and keeps the tooth in its sucker.
def worm(t):
    return cupped + path(
        [
            V(v)
            for v in [
                (-0.159, -0.013, -0.081),
                (-0.116, -0.009, -0.016),
                (-0.103, -0.012, 0.027),
                (-0.029, 0, 0.043),
                (0.013, 0.004, 0.069),
                (0.047, 0.011, 0.091),
                (0.087, 0, 0.093),
                (0.119, 0, 0.064),
            ]
        ],
        t,
    )


def muscle(t):
    return (
        mix("Tailfin", "Leech", ease((t - 0.193) * 7))
        if t < 0.5
        else mix("Leech", "Tooth", ease((t - 0.616) * 4))
    )


def width(t):
    return 0.009 + 0.033 * sin(t * pi) ** 0.61 + 0.003 * cos(244 * t)


tube(worm, width, muscle, wet, 117, 13)
for i in range(33):
    t = (i + 0.2) / 34
    axis = (worm(t + 0.002) - worm(t)).normalized()
    a = axis.cross(Y).normalized()
    r = width(t) + 0.001
    ring(worm(t), r * a, r * axis.cross(a), 0.0017, muscle(t), boot, 14, 4)
p = worm(1)
w = group("Tooth")
bead(p, 0.014, w, blush)
oval(p - 0.012 * Z, 0.01 * X, 0.008 * Y, 0.012 * Z, tooth, w, 12, 7)
for s in sides:
    arc(
        [p - 0.011 * Z, p - 0.021 * Z + 0.006 * s * X, p - 0.032 * Z + 0.007 * s * X],
        0.003,
        w,
        tooth,
    )


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in (-1,):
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
q = arms[1][2]
w = group("Hand.1")
oval(q, 0.071 * X, 0.066 * Y, 0.061 * Z, skin, group("Forearm.1"), 17, 11)
oval(q + 0.067 * F, 0.067 * X, 0.094 * Y, 0.029 * Z, skin, w, 18, 11)
for j in range(4):
    p = q + (0.029 * j - 0.043) * X + 0.111 * F
    m = p + 0.051 * F
    n = m + 0.036 * F
    sign = group(f"Sign.1.{j}")
    tip = group(f"Tip.1.{j}")
    arc([p, p + 0.026 * F - 0.007 * Z, m], 0.0147, sign, skin, 9, 7)
    arc([m, m + 0.018 * F - 0.006 * Z, n], 0.0131, tip, skin, 9, 7)
    bead(n, 0.013, tip, skin)
    bead(m, 0.015, tip, skin)
    oval(n - 0.009 * F - 0.012 * Z, 0.007 * X, 0.009 * Y, 0.0026 * Z, nail, tip, 9, 5)
p = q - 0.046 * X + 0.034 * F
arc(
    [p, p + 0.051 * F - 0.026 * X, p + 0.089 * F - 0.024 * X + 0.026 * Z],
    0.019,
    group("Thumb.1"),
    skin,
    17,
)
bead(p + 0.089 * F - 0.024 * X + 0.026 * Z, 0.019, group("Thumb.1"), skin)
axis = (arms[1][1] - q).normalized()
u = axis.cross(X).normalized()
ring(
    q + 0.023 * axis, 0.069 * u, 0.069 * axis.cross(u), 0.003, group("Cuff.1"), scar, 26
)


painting.scale(456, 684)
painting.pack()
mesh.finish("Osa Kemp • Leech tender")


counts = dict(Idle=189, Move=57, Attack=128, Hit=36, Victory=223, Yield=125)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 128, b / 128, c / 128, d / 128)

    step = float(name == "Move")
    turn = mark(0, 15, 19, 31)
    display = mark(11, 29, 38, 56)
    lift = mark(29, 54, 57, 74)
    drive = mark(51, 71, 75, 101)
    swing = mark(58, 72, 77, 105)
    draw = mark(81, 103, 107, 127)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    appease = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    beckon = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    spit = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    release = beat("Victory", 0.566, 0.776, 0.856, 0.993)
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
            + 0.079 * spit,
            -0.019 * w
            + 0.083 * lift
            - 0.369 * drive
            - 0.092 * draw
            + 0.104 * hit
            + 0.099 * bow,
            -0.024
            - 0.014 * w
            - 0.071 * step
            - 0.034 * step * cos(2 * p)
            - 0.027 * lift
            - 0.071 * drive
            - 0.089 * hit
            - 0.121 * bow
            - 0.052 * release,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.196 * cos(phase) * F + 0.112 * max(0, sin(phase)) ** 2 * Z)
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
        - 0.297 * display
        - 0.324 * lift
        + 0.617 * drive
        - 0.069 * draw
        - 0.216 * hit
        - 0.261 * appease
        + 0.226 * spit,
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
        - 0.187 * appease
        + 0.241 * release
        + 0.391 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.261
            + 0.146 * cos(p)
            + 0.531 * turn
            + 0.247 * display
            + 0.311 * lift
            - 0.671 * drive
            + 0.167 * draw
            + 0.471 * hit
            + 0.214 * appease
            - 0.294 * beckon
            - 0.234 * release,
        )
        @ Q(
            X,
            -0.011
            + 0.093 * sin(2 * p)
            + 0.114 * turn
            + 0.144 * display
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            - 0.198 * beckon
            + 0.147 * spit
            + 0.281 * release
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * spit + 0.246 * hit),
    )
    key(
        "Jar.0",
        Q(
            X,
            -0.081
            + 0.084 * w
            + 0.161 * turn
            - 0.171 * lift
            + 0.214 * drive
            + 0.198 * shake
            + 0.211 * release
            + 0.248 * wait,
        ),
    )
    key(
        "Jar.1",
        Q(
            Y,
            0.113 * sin(3 * p)
            + 0.143 * turn
            - 0.191 * lift
            + 0.381 * drive
            - 0.141 * draw
            + 0.323 * hit
            - 0.268 * beckon
            + 0.189 * spit,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.081 * sin(2 * p + s))
            @ Q(
                X,
                0.067 * cos(p + s)
                + 0.161 * turn
                - 0.121 * drive
                - 0.191 * hit
                + 0.117 * spit,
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
                    - 0.223 * turn
                    + 0.133 * display
                    + 0.056 * lift
                    + 0.192 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * appease
                    - 0.167 * spit
                    - 0.073 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * display
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * appease
                    - 0.257 * spit
                    - 0.131 * bow,
                    0.027
                    + 0.021 * w
                    + 0.047 * turn
                    + 0.188 * display
                    + 0.041 * lift
                    - 0.104 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.136 * appease
                    + 0.047 * spit
                    - 0.124 * release
                    - 0.214 * bow,
                )
            )
            rot = Q(
                Z,
                0.097
                + 0.171 * w
                + 0.391 * turn
                + 0.331 * display
                - 0.097 * drive
                + 0.214 * hit
                - 0.329 * spit,
            )
        else:
            move = V(
                (
                    0.031 * w
                    - 0.103 * turn
                    + 0.061 * display
                    - 0.079 * lift
                    + 0.357 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * appease
                    - 0.092 * release
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * display
                    + 0.033 * lift
                    - 0.496 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * appease
                    - 0.186 * release
                    - 0.193 * bow,
                    0.048
                    + 0.043 * w
                    + 0.053 * turn
                    + 0.163 * display
                    + 0.282 * lift
                    - 0.173 * drive
                    + 0.124 * draw
                    + 0.127 * hit
                    + 0.114 * appease
                    + 0.111 * release
                    + 0.121 * bow,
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
                    + 0.136 * appease,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.064 * w
                    - 0.092 * turn
                    - 0.314 * display
                    + 0.259 * lift
                    - 1.437 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.136 * appease
                    - 0.167 * spit
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w - 0.323 * lift - 0.128 * drive + 0.292 * draw)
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
                - 0.112 * appease
                + 0.127 * beckon
                + 0.051 * spit
            )
            key(
                f"Sign.{s}.{i}",
                (
                    Q(Z, grip)
                    if s < 0
                    else Q(X, -0.331 - 0.117 * turn - 0.209 * drive - 0.183 * hit)
                ),
            )
            key(
                f"Tip.{s}.{i}",
                (
                    Q(Z, 1.743 * grip)
                    if s < 0
                    else Q(X, -0.276 - 0.128 * turn - 0.241 * drive - 0.213 * hit)
                ),
            )
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * appease + 0.157 * release)),
        )
    key("Willow", Q())
    key(
        "Leech",
        Q(
            Z,
            0.137 * w
            + 0.276 * turn
            - 0.297 * display
            + 0.294 * beckon
            - 0.294 * spit
            + 0.261 * release,
        ),
    )
    key(
        "Tooth",
        Q(
            Y,
            0.167
            + 0.276 * sin(4 * p)
            + 0.144 * turn
            - 0.311 * display
            - 0.239 * hit
            - 0.369 * beckon
            + 0.454 * spit
            + 0.361 * wait,
        ),
    )
    key(
        "Tailfin",
        Q(X, 0.237 * cos(3 * p) + 0.261 * turn - 0.386 * drive + 0.274 * spit)
        @ Q(Y, 0.251 * sin(4 * p) - 0.349 * drive - 0.291 * beckon),
    )
    key(
        "Rush",
        Q(
            Y,
            0.179 * w
            + 0.117 * turn
            - 0.613 * lift
            + 0.477 * drive
            - 0.139 * draw
            + 0.207 * hit
            - 0.391 * spit,
        ),
    )


bake(rig, tuple(counts.values()), pose)
