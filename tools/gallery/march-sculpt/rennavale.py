"""Renna Vale • Receiver of callers. Blender 4.3 -- model.glb."""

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
    "Renna Vale", bpy.data.armatures.new("Veil Coast")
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
rng = random.Random(327197)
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
    shoulder = V((s * 0.223, 0, 1.656))
    elbow = V((s * 0.371, -0.042, 1.326))
    wrist = V((-0.403, -0.123, 1.097)) if s < 0 else V((0.431, -0.329, 1.721))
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
        q = p + 0.021 * (j - 1.5) * s * X - 0.096 * Z
        m = q - (0.039 - 0.004 * abs(j - 1)) * Z
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m - 0.039 * Z, f"Sign.{s}.{j}")
    q = p - 0.044 * s * X - 0.042 * Z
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


grip = arms[-1][2] - 0.077 * Z + 0.021 * Y
joint("Ring", grip, grip - 0.131 * Z, "Hand.-1")


def tether(i):
    a = (i - 2.5) * 0.36
    return grip - 0.069 * Z + 0.069 * (sin(a) * X - cos(a) * Z)


for i in range(6):
    q = tether(i)
    joint(f"Tally.{i}", q, q - 0.094 * Z, "Ring")
knot = arms[1][2] + 0.053 * (arms[1][1] - arms[1][2]).normalized() + 0.047 * X
joint("Cord", knot, knot - 0.171 * Z, "Forearm.1")


mesh.sculpt()
panel = mesh.front = paint(
    "Scallop silk",
    Path(__file__).resolve().parents[3] / "site/factions/tide_mothers/renna_vale.png",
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


skin = finish("Hands", (0.226, 0.142, 0.099))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.032, 0.023, 0.019))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000497


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 57, -129, 74),
    (-242, 106, -98, 112),
    (-207, 126, -64, 149),
    (-173, 132, -41, 175),
    (-121, 141, -18, 195),
    (-79, 167, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the receiver’s pointed nose and hollow cheeks.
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
    f = -24 * g(x - 113, z + 62, 56, 42) + 18 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 49 * g(x, z + 38, 27, 52)
        + 44 * g(x, z + 85, 35, 34)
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
        f += 1.11 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 4.017 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 4.023 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ren. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.479, 0.363, 0.289]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 277 + 0.132 * x + 0.016 * z
py = 46 - 0.139 * z + 0.004 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.461 * (albedo - pix[:, :, :3])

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


grid(103, 106, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.198 * Z, 0.068 * X, 0.074 * Y, 0.171 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-13 + 25 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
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
                        (0.084 + tint, 0.091 + tint, 0.062 + tint)
                        if r <= 16
                        else (0.497, 0.418, 0.351)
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
        z = 33 + 9 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 139 * (u - 0.5)
    z = (
        -160
        - 13.7 * abs(2 * u - 1) ** 2
        + 6.7 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((16 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.311, 0.132, 0.115]) + grad * np.array(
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
ash = finish("Smoked wool", (0.047, 0.037, 0.034))
hemp = finish("Waxed cotton", (0.081, 0.075, 0.069))
cloud = finish("Silver wave", (0.229, 0.232, 0.234))
shadow = finish("Natural umber", (0.016, 0.012, 0.011))
sleet = finish("Silvered roots", (0.148, 0.153, 0.158))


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


frame = finish("Low brass", (0.241, 0.157, 0.086), 0.781, 0.311)
lens = finish("Tarnished gilt", (0.384, 0.271, 0.133), 0.853, 0.273)
glass = finish("Glass pearl", (0.621, 0.697, 0.657), 0.361, 0.218, 0.113)
nail = finish("Fingernail", (0.341, 0.199, 0.157), 0.166, 0.378)
wine = finish("Birth cord", (0.184, 0.028, 0.015), 0.041, 0.694)
boot = finish("Coopers hide", (0.037, 0.023, 0.018), 0.287, 0.517)
net = finish("Ebb lace", (0.157, 0.166, 0.124), 0.019, 0.841)
lace = finish("Born lace", (0.411, 0.346, 0.261), 0.018, 0.817)
deep = finish("Returned lace", (0.046, 0.037, 0.031), 0.025, 0.863)
# A dark low chignon below either ear. Silver only near the centre part.
for s in sides:
    q = head + V((s * 0.094, -0.017, -0.033))
    oval(q, 0.021 * X, 0.026 * Y, 0.034 * Z, skin, H, 14, 9)
    p = head + V((s * 0.103, 0.041, -0.073))
    oval(p, 0.061 * X, 0.057 * Y, 0.051 * Z, shadow, H, 17, 12)
    for j in range(8):

        def coil(t):
            a = t * tau + j * 0.21
            return p + V(
                (
                    s * 0.003 * (j - 3) + s * 0.009 * sin(4 * a),
                    (0.033 + 0.003 * j) * sin(a),
                    (0.034 + 0.002 * j) * cos(a),
                )
            )

        tube(coil, 0.007, H, hair if j % 3 else ash, 34, 6)
    for i in range(24):
        a = 0.913 + i * 0.096
        pts = []
        for j in range(23):
            t = j / 22
            c = t * (2.33 + 0.211 * sin(a)) + 0.036
            v = a + 0.094 * sin(9 * t + i * 0.12) + 0.069 * sin(17 * t + i)
            r = 0.112 + 0.011 * sin(9 * t + i * 0.39)
            b = head + V(
                (
                    s * r * sin(v) * sin(c),
                    0.014 - 0.139 * cos(v) * sin(c) + 0.012 * sin(14 * t + i),
                    0.151 * cos(c) - 0.019 * t + 0.009 * sin(8 * t + i),
                )
            )
            pts.append(b.lerp(p, ease((t - 0.673) * 3.19)))
        lock(
            pts,
            0.013,
            lambda t: mix("Head", f"Lock.{s}", 0.31 * ease((t - 0.444) * 1.89)),
            i % 11 == 1,
            12,
        )
    for j in range(9):
        v = j / 9
        pts = [
            head + V((s * x, y + 0.024 * v, z + 0.022 * v))
            for x, y, z in [
                (0.004, -0.061, 0.131),
                (0.034, -0.081, 0.133),
                (0.068, -0.087, 0.089),
                (0.093, -0.092, 0.077),
                (0.119, -0.058, 0.042),
                (0.099, -0.067, 0.029),
                (0.091, -0.071, 0.006),
                (0.136, -0.069, -0.037),
                (0.129, -0.044, -0.066),
                (0.169, -0.034, -0.089),
            ]
        ]
        lock(
            pts,
            0.0052,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.314) * 1.49)),
            j % 4 == 1,
            17,
        )
    for j in range(12):
        a = head + s * rand(0.096, 0.123) * X + 0.031 * Y - 0.071 * Z
        arc(
            [
                a,
                a + 0.011 * F + 0.029 * s * X,
                a - 0.049 * Z + rand(0.033, 0.058) * s * X,
                a - 0.083 * Z + 0.053 * s * X,
                a - rand(0.084, 0.143) * Z + 0.024 * s * X,
            ],
            0.00071,
            group(f"Lock.{s}"),
            ash,
            19,
            4,
        )
    # Vertical glabellar furrows, tired lower eyelids and crow's feet.
    for j in range(3):
        tube(
            lambda t: facepos(s * (14 + 10 * j + 6 * sin(7 * t)), 49 + t * 61, 1),
            lambda t: 0.00061 * sin(pi * t),
            H,
            fold,
            17,
            5,
        )
        tube(
            lambda t: facepos(s * (98 + t * 47), -9 - 11 * j + 3 * sin(11 * t), 1.6),
            lambda t: 0.00057 * sin(pi * t),
            H,
            fold,
            17,
            4,
        )
        tube(
            lambda t: facepos(s * (42 + t * 69), -22 - 7 * j - 9 * sin(4 * t), 1.3),
            lambda t: 0.00061 * sin(pi * t),
            H,
            blush,
            17,
            5,
        )
    for j in range(2):
        tube(
            lambda t: facepos(
                s * (46 + 55 * t + 6 * j), -79 - 103 * t + 13 * cos(4 * t), 1.3
            ),
            lambda t: 0.00046 * sin(pi * t),
            H,
            blush,
            21,
            4,
        )
for j in range(4):
    tube(
        lambda t: facepos(
            199 * t - 99, 107 + 22 * j + 13 * (2 * t - 1) ** 2 + 4 * cos(11 * t), 1.4
        ),
        lambda t: 0.00062 * sin(pi * t),
        H,
        fold,
        27,
        5,
    )
# Fine flyaways soften the two coils and bring the part into the hairline.
for s in sides:
    for j in range(11):
        t = j / 11
        q = head + 0.121 * Y - 0.036 * Z
        pts = [
            head + V((s * x, y, z))
            for x, y, z in [
                (0.006, -0.103, 0.108 + 0.013 * t),
                (0.039, -0.106, 0.1),
                (0.069, -0.087, 0.076 - 0.027 * t),
                (0.083, -0.053, 0.037 - 0.021 * t),
                (0.101, -0.047, 0.011),
                (0.115, -0.038, -0.029),
                (0.131, -0.019, -0.058),
                (0.137, 0.013, -0.073),
                (0.159, 0.062, -0.069),
                (0.141, 0.103, -0.063),
                (0.118, 0.127, -0.076),
            ]
        ]
        arc(pts, lambda t: 0.0021 * (1 - 0.94 * t), H, ash if j % 5 else sleet, 27, 4)

        def coilside(v):
            a = tau * v
            return head + V(
                (
                    s * (0.103 + 0.044 * sin(a)),
                    0.037 + 0.051 * cos(a),
                    -0.069 - 0.021 * t + 0.023 * sin(a),
                )
            )

        tube(coilside, 0.004, H, hair if j % 3 else ash, 24, 5)
    for i in range(11):
        a = head + 0.022 * s * i / 11 * X - 0.016 * Y + 0.147 * Z
        b = (
            head
            + s * (0.011 + 0.083 * i / 11) * X
            - 0.102 * Y
            + (0.101 - 0.021 * i / 11) * Z
        )
        arc(
            [
                a,
                a + 0.032 * F + 0.009 * Z,
                b + 0.011 * Z - 0.021 * F,
                b - 0.008 * F,
                b - 0.014 * Z + 0.021 * X * s - 0.021 * F,
            ],
            lambda t: 0.0067 * (1 - 0.946 * t),
            H,
            hair if i % 5 else ash,
            17,
            6,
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
        uv(293 + 6 * sin(tau * v), 271 - 44 * u),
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


for i in range(5):
    p = root + (0.064 + 0.022 * i) * Z
    ring(
        p, 0.211 * X, 0.189 * Y - 0.038 * X, 0.017, waist, boot if i < 4 else frame, 36
    )
p = V((0.084, -0.199, 1.147))
block(p, 0.047 * X, 0.012 * Y, 0.033 * Z, waist, boot)
ring(p + 0.014 * F, 0.044 * X, 0.032 * Z, 0.004, waist, lens, 15)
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
        [0.105, 0.111, 0.103, 0.096, 0.079, 0.078, 0.067, 0.053, 0.049],
        lambda t, v: uv(193 + 9 * sin(v * tau), 738 + 67 * t),
    )
    oval(b + 0.064 * F - 0.055 * Z, 0.073 * X, 0.162 * Y, 0.054 * Z, boot, shoe, 18, 12)
    oval(b + 0.073 * F - 0.098 * Z, 0.076 * X, 0.177 * Y, 0.013 * Z, deep, shoe, 22, 12)
    post(
        b + 0.076 * Y - 0.064 * Z,
        b + 0.077 * Y - 0.108 * Z,
        0.046,
        shoe,
        boot,
        13,
        0.039,
    )
    for j in range(5):
        p = b.lerp(k, 0.179 + 0.161 * j)
        ring(
            p,
            (0.064 + 0.004 * j) * X,
            (0.067 + 0.004 * j) * Y + 0.014 * s * Z,
            0.011,
            shin,
            boot,
            19,
            5,
        )
    for i in range(2):

        def coat(t, v):
            a = s * (0.144 + 0.239 * i + 0.081 * sin(t * 4) + (pi - 0.059 * i) * v)
            r = (
                0.191
                + 0.186 * t
                + 0.043 * i
                + 0.014 * sin(16 * a + 7 * t)
                + 0.016 * sin(23 * a - 8 * t)
            )
            z = (
                1.131
                - t * (0.761 + 0.111 * v - 0.139 * i)
                + 0.049 * t * cos(14 * v + i)
                + 0.029 * t * sin(46 * v)
            )
            p = V((r * sin(a), 0.106 * t - 0.878 * r * cos(a), z))
            return (
                p,
                mix("Root", f"Tail.{s}", ease(1.326 * t)),
                uv((267 if i == 0 else 266) + 29 * v, 367 + 267 * t),
            )

        grid(27, 38, coat, panel, s > 0)
        for j in range(19):
            p, w, _ = coat(0.987, (j + 0.5) / 19)
            arc(
                [p, p - 0.017 * Y - 0.031 * Z, p + 0.029 * Y - rand(0.039, 0.076) * Z],
                0.0027,
                w,
                deep if i == 0 else net,
                7,
                4,
            )
        stitch(
            lambda t: coat(0.887 * t, 0.043)[0],
            lambda t: coat(0.887 * t, 0.043)[1],
            lace,
            24,
            0.0018,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.074, 0.083, 0.076, 0.063, 0.059, 0.074, 0.051, 0.045, 0.037],
        lambda t, v: uv(171 + 8 * cos(tau * v), 321 + 41 * t),
    )
    for j in range(2):

        def fan(t, v):
            u = 0.741 + 0.061 * j + 0.091 * t + 0.037 * cos(43 * v) * t
            center = path([a, k, b], u)
            p = arm(u, v)
            p = center + (p - center) * (1 + 0.561 * t)
            return p, aw(0.828), uv(159 + 13 * v, 352 + 28 * t)

        grid(9, 34, fan, panel)
        tube(lambda v: fan(0.87, v)[0], 0.003, aw(0.831), lace, 34, 4)
        for i in range(9):
            tube(
                lambda t: fan(
                    0.759 + 0.117 * cos(t * tau), (i + 0.479 + 0.249 * sin(t * tau)) / 9
                )[0],
                0.0029,
                aw(0.839),
                lace,
                13,
                4,
            )
    if s > 0:
        grid(
            9,
            23,
            lambda t, v: (
                arm(0.857 + 0.143 * t, v)
                + 0.004
                * (
                    arm(0.857 + 0.143 * t, v) - path([a, k, b], 0.857 + 0.143 * t)
                ).normalized(),
                aw(0.877),
                (t, v),
            ),
            skin,
        )


def slit(t, v):
    return (
        V(
            (
                0.065 * sin(5 * t) + 0.232 * (v - 0.5),
                -0.209 - 0.198 * t + 0.019 * sin(14 * v + 4 * t),
                1.131 - 0.824 * t + 0.045 * t * sin(v * 8),
            )
        ),
        group("Hem"),
        uv(289 + 26 * v, 381 + 261 * t),
    )


grid(26, 16, slit, panel, True)
# Three collars follow the shoulder arch, each with its own network
# of freestanding lace petals beneath the edge of the fabric.
for i, m in enumerate([deep, net, lace]):

    def wave(t, v):
        a = tau * v
        center = (cos(a) + 1) * 0.5
        r = 0.124 + 0.034 * i + 0.279 * t
        z = (
            1.703
            - t * (0.481 - 0.123 * i + 0.057 * cos(3 * a) - 0.032 * sin(a))
            - 0.083 * t * (1 - center)
        )
        z += 0.023 * sin(14 * a) * t + 0.121 * sin(t * pi)
        p = V(
            (
                (r + 0.023 * sin(12 * a + t * 3)) * sin(a),
                -0.021
                - (r * 0.578 + 0.029 * cos(17 * a)) * cos(a)
                + 0.081 * t * (1 - center),
                z,
            )
        )
        return p

    grid(
        18,
        79,
        lambda t, v: (
            wave(t * 0.78, v),
            torso,
            uv(243 + 25 * sin(v * tau), 201 + 38 * t - 31 * i),
        ),
        panel,
        True,
    )
    for j in range(3):
        tube(lambda v: wave(0.762 + 0.123 * j, v), 0.005, torso, m, 129, 5)
    for j in range(19):
        a = (j + 0.5) / 19
        tube(lambda t: wave(0.759 + 0.249 * t, a - 0.0263), 0.003, torso, m, 9, 4)

        def flower(t):
            u = t * tau
            r = 0.761 + 0.209 * cos(5 * u)
            return wave(0.877 + 0.119 * r * cos(u), a + 0.025 * r * sin(u))

        tube(flower, 0.0036, torso, m, 27, 4)
        bead(wave(0.877, a), 0.007, torso, net if i == 2 else lace)
        if i == 0:
            q = wave(1, a)
            arc([q, q - 0.025 * Z, q - 0.066 * Z + 0.013 * X], 0.002, torso, deep, 7, 4)
for j in range(5):
    p = head - (0.179 + 0.022 * j) * Z
    ring(p, 0.089 * X, 0.093 * Y, 0.024, torso, dark, 29)
    if j == 0:
        tube(
            lambda t: p
            + 0.099 * (cos(t * tau) * X + sin(t * tau) * Y)
            + 0.022 * Z
            + 0.004 * cos(t * 119) * Z,
            0.008,
            torso,
            lace,
            94,
        )
p = V((0.001, -0.293, 1.692))
for j in range(11):
    a = (j - 5) * 0.183
    arc(
        [p, p + 0.009 * F - 0.023 * Z, p + 0.083 * (sin(a) * X - cos(a) * Z)],
        0.005,
        torso,
        lens if j % 2 else frame,
        12,
        5,
    )
oval(p - 0.106 * Z, 0.014 * X, 0.014 * Y, 0.017 * Z, glass, torso)
arc(
    [head - 0.228 * Z + 0.101 * F, p + 0.031 * Y + 0.031 * Z, p],
    0.013,
    torso,
    frame,
    17,
)


w = group("Ring")
ring(grip - 0.069 * Z, 0.069 * X, 0.069 * Z, 0.009, w, frame, 31, 7)
for i in range(6):
    q = tether(i)
    w = group(f"Tally.{i}")
    ring(q - 0.016 * Z, 0.015 * Y, 0.021 * Z, 0.004, w, lens, 14, 5)
    p = q - 0.049 * Z
    ring(p, 0.019 * X, 0.019 * Z, 0.004, w, frame, 16, 5)
    h = 0.109 + 0.013 * (i % 3)
    post(p - 0.019 * Z, p - h * Z, 0.006, w, frame, 11)
    for j in range(2):
        ring(p - (0.024 + 0.025 * j) * Z, 0.009 * X, 0.009 * Y, 0.003, w, lens, 11, 4)
    for j in range(2 + i % 2):
        block(
            p - (h - 0.009 - 0.013 * j) * Z + 0.011 * (1 if i % 2 else -1) * X,
            0.012 * X,
            0.005 * Y,
            0.004 * Z,
            w,
            lens,
        )
w = group("Cord")
for j in range(2):
    p = knot - (0.017 + 0.063 * j) * Z
    for i in range(4):
        ring(p + 0.003 * i * Z, 0.014 * X, 0.013 * Y, 0.005, w, wine, 14)
arc(
    [
        knot,
        knot + 0.027 * X - 0.041 * Z,
        knot - 0.169 * Z,
        knot + 0.033 * X - 0.214 * Z,
    ],
    0.006,
    w,
    wine,
    14,
)
for j in range(7):
    q = knot + 0.033 * X - 0.212 * Z
    arc(
        [
            q,
            q - 0.011 * X - 0.036 * Z,
            q + rand(-0.019, 0.027) * X - rand(0.059, 0.081) * Z,
        ],
        0.002,
        w,
        wine,
        7,
        4,
    )


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    oval(q, 0.042 * X, 0.041 * Y, 0.039 * Z, skin, group(f"Forearm.{s}"), 15, 11)
    w = group(f"Hand.{s}")
    oval(q - 0.051 * Z, 0.046 * X, 0.024 * Y, 0.057 * Z, skin, w, 17, 11)
    for i in range(4):
        p = q + 0.021 * (i - 1.5) * s * X - 0.096 * Z
        m = p - (0.039 - 0.004 * abs(i - 1)) * Z
        n = m - (0.044 - 0.007 * abs(i - 1)) * Z
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        bead(p, 0.012, w, skin)
        arc(
            [p, p.lerp(m, 0.46) + 0.002 * Y, m],
            lambda t: 0.0116 - 0.0019 * t,
            sign,
            skin,
            8,
            7,
        )
        bead(m, 0.011, tip, skin)
        arc([m, m.lerp(n, 0.46), n], lambda t: 0.0098 - 0.0026 * t, tip, skin, 8, 7)
        oval(n, 0.0077 * X, 0.0074 * Y, 0.0087 * Z, skin, tip, 10, 6)
        oval(
            n + 0.006 * Z + 0.007 * F, 0.006 * X, 0.0021 * Y, 0.009 * Z, nail, tip, 9, 5
        )
        arc(
            [p + 0.011 * F, p + 0.021 * F + 0.029 * Z, q + 0.009 * F - 0.009 * Z],
            0.0029,
            w,
            skin,
            7,
            5,
        )
    thumb = group(f"Thumb.{s}")
    p = q - 0.044 * s * X - 0.042 * Z
    arc(
        [
            p,
            p - 0.011 * s * X - 0.018 * Z + 0.013 * Y,
            p - 0.019 * s * X - 0.049 * Z + 0.028 * Y,
            p - 0.009 * s * X - 0.067 * Z + 0.039 * Y,
        ],
        lambda t: 0.016 - 0.004 * t,
        thumb,
        skin,
        11,
        7,
    )
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.031 + j * 0.009) * axis
        ring(
            u,
            0.048 * normal,
            0.048 * side,
            0.006,
            group(f"Cuff.{s}"),
            wine if s > 0 else lace,
            23,
            5,
        )


painting.scale(456, 684)
painting.pack()
mesh.finish("Renna Vale • Receiver of callers")


counts = dict(Idle=168, Move=48, Attack=124, Hit=33, Victory=181, Yield=106)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 124, b / 124, c / 124, d / 124)

    step = float(name == "Move")
    warn = cue(1, 18, 28, 42)
    knock = cue(23, 37, 40, 55)
    hide = cue(36, 53, 56, 73)
    turn = cue(51, 72, 75, 102)
    recover = cue(74, 96, 102, 123)
    hit = beat("Hit", 0, 0.267, 0.294, 0.739)
    rise = beat("Hit", 0.217, 0.566, 0.651, 0.963)
    hear = beat("Victory", 0.017, 0.153, 0.663, 0.944)
    deny = beat("Victory", 0.608, 0.763, 0.862, 0.983)
    count = [
        beat(
            "Victory",
            (24 + 13 * j) / 181,
            (29 + 13 * j) / 181,
            (32 + 13 * j) / 181,
            (39 + 13 * j) / 181,
        )
        for j in range(6)
    ]
    hush = beat("Yield", 0.046, 0.872)
    lower = beat("Yield", 0.239, 0.928)
    w = sin(p)
    offset = V(
        (
            0.021 * w
            + 0.061 * step * cos(p)
            + 0.063 * warn
            - 0.071 * hide
            + 0.117 * turn
            - 0.129 * hit
            + 0.051 * hear,
            -0.014 * w
            + 0.091 * hide
            - 0.461 * turn
            - 0.17 * recover
            + 0.117 * hit
            + 0.133 * hush,
            -0.023
            - 0.014 * w
            - 0.063 * step
            - 0.026 * step * cos(2 * p)
            - 0.084 * hide
            - 0.121 * turn
            - 0.067 * hit
            - 0.128 * hush,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.204 * cos(phase) * F + 0.091 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.246 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.087 - 0.066 * w - 0.223 * step - 0.171 * turn - 0.198 * hush))
    body = Q(
        Z,
        0.041 * w
        + 0.141 * step * sin(p)
        - 0.264 * warn
        + 0.192 * knock
        - 0.473 * hide
        + 0.578 * turn
        - 0.146 * recover
        - 0.269 * hit
        + 0.241 * hear
        - 0.231 * deny,
    ) @ Q(
        X,
        0.029 * w
        + 0.067 * step
        + 0.098 * warn
        - 0.129 * hide
        + 0.249 * turn
        - 0.214 * hit
        + 0.166 * rise
        - 0.047 * hear
        + 0.217 * deny
        + 0.428 * hush,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.043
            - 0.169 * cos(p)
            + 0.197 * warn
            - 0.212 * knock
            + 0.394 * hide
            - 0.443 * turn
            + 0.183 * recover
            + 0.429 * hit
            - 0.649 * hear
            + 0.743 * deny,
        )
        @ Q(
            X,
            0.024
            + 0.046 * sin(2 * p)
            + 0.128 * warn
            - 0.137 * hide
            - 0.061 * turn
            - 0.264 * hit
            + 0.169 * rise
            + 0.141 * hear
            - 0.189 * deny
            + 0.191 * lower,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.071 * sin(2 * p + s))
            @ Q(
                X,
                0.057 * cos(p + s)
                + 0.231 * warn
                - 0.141 * turn
                - 0.167 * hit
                + 0.147 * hear,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.014
                    + 0.017 * sin(p + s)
                    + 0.068 * step
                    + 0.144 * turn
                    + 0.083 * hush
                ),
            )
            @ Q(X, 0.054 * cos(p + s) + 0.231 * step + 0.207 * turn + 0.093 * hush),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.039 * w
                    - 0.188 * warn
                    + 0.163 * knock
                    - 0.138 * hide
                    + 0.197 * turn
                    + 0.033 * recover
                    - 0.114 * hit
                    - 0.232 * hear
                    - 0.117 * deny
                    - 0.163 * hush,
                    -0.034
                    + 0.119 * step * cos(p)
                    - 0.373 * warn
                    - 0.126 * knock
                    - 0.208 * hide
                    + 0.274 * turn
                    - 0.187 * recover
                    - 0.174 * hit
                    - 0.249 * hear
                    - 0.327 * deny
                    - 0.071 * hush,
                    0.043
                    + 0.044 * w
                    + 0.041 * warn
                    + 0.163 * knock
                    + 0.141 * hide
                    - 0.172 * turn
                    + 0.107 * recover
                    + 0.041 * hit
                    - 0.073 * hear
                    + 0.057 * deny
                    - 0.441 * lower,
                )
            )
            rot = Q(
                Y,
                0.131
                + 0.044 * w
                - 0.178 * warn
                + 0.159 * knock
                - 0.323 * hide
                + 0.761 * turn
                - 0.138 * recover
                + 0.397 * hit
                - 0.638 * hear
                + 0.171 * deny,
            ) @ Q(
                X,
                -3.116
                + 0.123 * w
                + 0.107 * warn
                + 0.413 * knock
                + 0.371 * hide
                + 1.011 * turn
                + 0.339 * recover
                + 0.307 * hit
                + 0.396 * hear
                - 0.112 * deny
                + 2.571 * lower,
            )
        else:
            move = V(
                (
                    0.041 * w
                    - 0.133 * warn
                    + 0.169 * knock
                    - 0.163 * hide
                    + 0.412 * turn
                    - 0.151 * recover
                    + 0.074 * hit
                    + 0.193 * hear
                    - 0.089 * deny
                    + 0.127 * hush,
                    -0.092
                    - 0.124 * step * cos(p)
                    - 0.127 * warn
                    - 0.263 * knock
                    + 0.278 * hide
                    - 0.827 * turn
                    - 0.159 * recover
                    - 0.113 * hit
                    - 0.361 * hear
                    - 0.166 * deny
                    - 0.182 * hush,
                    0.057
                    + 0.053 * w
                    + 0.148 * warn
                    + 0.424 * knock
                    + 0.279 * hide
                    + 0.384 * turn
                    + 0.276 * recover
                    + 0.209 * hit
                    + 0.518 * hear
                    + 0.079 * deny
                    - 0.063 * hush,
                )
            )
            rot = Q(
                Z,
                0.059 * w
                + 0.169 * warn
                - 0.117 * knock
                - 0.192 * hide
                + 0.377 * turn
                - 0.177 * recover
                + 0.253 * hit
                + 0.118 * hear,
            ) @ Q(
                X,
                0.031 * w
                - 0.201 * warn
                - 0.077 * knock
                + 0.319 * hide
                - 0.712 * turn
                - 0.027 * recover
                + 0.221 * hit
                - 0.163 * hear,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.572 * X + 0.179 * Y - 0.509 * Z
        )
        key(f"Arm.{s}", body.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            knuckle = (
                0.107
                + 0.057 * sin(p + i)
                + 0.723 * knock
                + 0.391 * hide
                + 0.779 * turn
                + 0.467 * hit
                + 0.914 * count[i]
                + 0.619 * lower
                if s > 0
                else 1.163
                + 0.058 * sin(p + i)
                + 0.097 * turn
                - 0.143 * hear
                + 0.129 * count[(i + 1) % 6]
            )
            key(
                f"Sign.{s}.{i}",
                Q(X, knuckle)
                @ Q(
                    Y,
                    (
                        -(i - 1.5)
                        * (0.293 + 0.083 * warn + 0.064 * deny - 0.114 * lower)
                        if s > 0
                        else 0.011
                    ),
                ),
            )
            key(f"Tip.{s}.{i}", Q(X, 1.197 * knuckle))
        key(
            f"Thumb.{s}",
            Q(
                Y,
                (
                    (
                        0.711
                        + 0.075 * w
                        + 0.201 * warn
                        - 0.619 * knock
                        - 0.179 * turn
                        + 0.159 * deny
                        - 0.619 * lower
                    )
                    if s > 0
                    else 0.527 + 0.097 * w + 0.127 * turn
                ),
            ),
        )
    key(
        "Cord",
        Q(
            Z,
            0.131 * w
            + 0.323 * warn
            - 0.173 * hide
            + 0.649 * turn
            - 0.489 * recover
            + 0.274 * hit
            + 0.246 * hear
            + 0.179 * deny,
        )
        @ Q(
            X,
            0.149 * w
            + 0.271 * warn
            - 0.416 * turn
            + 0.112 * recover
            - 0.312 * hit
            + 0.287 * deny,
        ),
    )
    key(
        "Ring",
        Q(
            Y,
            0.043 * w
            + 0.087 * warn
            - 0.164 * knock
            + 0.123 * hide
            - 0.135 * turn
            - 0.071 * recover
            + 0.141 * hit
            - 0.148 * hear,
        )
        @ Q(
            X,
            0.123 * w
            + 0.166 * warn
            - 0.411 * knock
            + 0.211 * hide
            - 0.647 * turn
            + 0.317 * recover
            - 0.314 * hit
            + 0.227 * hear,
        ),
    )
    for i in range(6):
        phase = cue(55 + i, 69 + i, 73 + i, 96 + i)
        key(
            f"Tally.{i}",
            Q(Y, (2.5 - i) * (0.049 + 0.109 * turn + 0.072 * hit) + 0.189 * count[i])
            @ Q(
                X,
                0.117 * sin(2 * p + i * 0.41)
                + 0.219 * knock
                - 0.256 * hide
                - 0.389 * phase
                + 0.381 * recover
                - 0.291 * hit
                - 0.717 * count[i],
            ),
        )


bake(rig, tuple(counts.values()), pose)
