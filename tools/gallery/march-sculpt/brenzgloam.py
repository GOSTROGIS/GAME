"""Brenz Gloam • Late bell tuner. Blender 4.3 -- model.glb."""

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
    "Brenz Gloam", bpy.data.armatures.new("Mirror-Salt Waste")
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
rng = random.Random(77124)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.076))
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
    shoulder = V((s * 0.246, 0, 1.656))
    elbow = V((s * 0.467, -0.106, 1.437))
    wrist = V((-0.638, -0.336, 1.876)) if s < 0 else V((0.542, -0.287, 1.455))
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
        m = q - (0.052 - 0.006 * abs(j - 1)) * Z
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m - 0.052 * Z, f"Sign.{s}.{j}")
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


crescent = head + 0.137 * X + 0.071 * Y + 0.028 * Z
joint("Glass", crescent, crescent + 0.201 * Z, "Head")
grip = arms[-1][2] + 0.036 * Y - 0.151 * Z
joint("Ninth", grip, grip - 0.671 * Z, "Hand.-1")
hammer = grip - 0.459 * Z
joint("Hammer", hammer, hammer - 0.353 * Z, "Ninth")
joint("Delay", grip - 0.592 * Z, grip - 0.784 * Z, "Ninth")
fork = arms[1][2] + 0.046 * Y - 0.081 * Z
joint("Tines", fork, fork + 0.396 * Z, "Hand.1")
for j in range(8):
    p = root + (0.066 * (j - 3.5)) * X - 0.226 * Y + (0.046 - 0.014 * abs(j - 3.5)) * Z
    joint(f"Bell.{j}", p, p - 0.124 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Black canon",
    Path(__file__).resolve().parents[3] / "site/factions/black_signal/brenz_gloam.png",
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


skin = finish("Hands", (0.27, 0.166, 0.183))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.036, 0.017, 0.029))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000572


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 54, -127, 74),
    (-242, 102, -93, 112),
    (-207, 137, -61, 149),
    (-173, 146, -36, 175),
    (-121, 157, -17, 195),
    (-79, 174, -4, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the bell tuner’s narrow jaw and vaulted brow.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 10 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 42 * g(x, z + 38, 27, 52)
        + 37 * g(x, z + 85, 35, 34)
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
    f += 3.81 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.25 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Brenz. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.407, 0.289, 0.326]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 306 + 0.072 * x - 0.009 * z
py = 56 - 0.041 * z - 0.021 * x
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
im = bpy.data.images.new("Brenz • weathered cheeks", width=W, height=D)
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


grid(112, 126, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.264 * Z, 0.082 * X, 0.087 * Y, 0.265 * Z, skin, torso, 26, 17)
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
                if r < 5.06
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.777 + tint, 0.044 + tint, 0.119 + tint)
                        if r <= 16
                        else (0.41, 0.204, 0.22)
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
        z = 22 + 25 * sin(i * pi / 23) + s * 4 + i * 0.41 + rand(-3, 3)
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
    x = 153 * (u - 0.5)
    z = (
        -160
        - -12.6 * abs(2 * u - 1) ** 2
        + 21.7 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((5 if k else -5) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((20 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.301, 0.187, 0.211]) + grad * np.array(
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
ash = finish("Smoked wool", (0.022, 0.012, 0.019))
hemp = finish("Waxed cotton", (0.021, 0.012, 0.018))
cloud = finish("Silver wave", (0.097, 0.059, 0.077))
shadow = finish("Natural umber", (0.017, 0.009, 0.014))
sleet = finish("Silvered roots", (0.059, 0.033, 0.041))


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


frame = finish("Burnished orphrey", (0.213, 0.101, 0.051), 0.764, 0.316)
lens = finish("Canon gold", (0.527, 0.298, 0.119), 0.818, 0.261)
glass = finish("Blue time", (0.009, 0.651, 0.986), 0.213, 0.172, 2.619)
pink = finish("Ninth", (0.919, 0.006, 0.247), 0.213, 0.197, 1.841)
nail = finish("Horn", (0.017, 0.009, 0.017), 0.236, 0.229)
wine = finish("Ripe plum", (0.091, 0.017, 0.041), 0.163, 0.663)
boot = finish("Lead plate", (0.032, 0.022, 0.037), 0.644, 0.414)
smoke = finish("Tempered glass", (0.027, 0.039, 0.067), 0.619, 0.117)
chrome = finish("Pilgrim steel", (0.187, 0.134, 0.143), 0.739, 0.324)
# Back-swept black locks and two reduced sideburns expose the temple,
# the notched ear and the rim where smoked glass has taken root.
for s in sides:
    for j in range(32):
        a = 1.051 + j * 0.054
        pts = []
        for k in range(17):
            t = k / 16
            p = head + V(
                (
                    s * (0.097 + 0.013 * sin(j + t * 8)) * sin(a),
                    0.013 - 0.139 * cos(a),
                    0.057 + 0.019 * sin(a * 4),
                )
            )
            p += V(
                (
                    s * (0.017 * sin(t * 12 + j) + 0.063 * t),
                    0.26 * t + 0.031 * sin(t * 5 + j * 0.7),
                    0.039 * sin(t * 5 + j * 0.069) - 0.374 * t * t,
                )
            )
            pts.append(p)
        lock(
            pts,
            0.009,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.227) * 1.89)),
            j % 4 == 0,
            13,
        )
    for j in range(7):
        pts = [
            head + V((s * x, y + 0.006 * j, z - 0.004 * j))
            for x, y, z in [
                (0.006, -0.097, 0.092),
                (0.021, -0.096, 0.162),
                (0.066, -0.024, 0.178),
                (0.097, 0.061, 0.137),
                (0.111, 0.097, 0.048),
                (0.131, 0.132, -0.034),
                (0.121, 0.197, -0.119),
            ]
        ]
        lock(
            pts,
            0.007,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.617) * 2.031)),
            j % 3 == 0,
            12,
        )
    p = head + 0.084 * s * X - 0.041 * Z

    def tip(t, v):
        q = p + (0.132 * s * X + 0.034 * Y + 0.073 * Z) * t
        return (
            q
            + (0.023 * Y * cos(v * tau) + 0.041 * Z * sin(v * tau)) * (1 - t) ** 1.483,
            H,
            (t, v),
        )

    grid(18, 17, tip, skin, s < 0)
    arc(
        [
            p - 0.021 * Y + 0.024 * Z,
            p + 0.064 * s * X + 0.047 * Z,
            p + 0.127 * s * X + 0.076 * Z + 0.033 * Y,
        ],
        lambda t: 0.006 - 0.005 * t,
        H,
        blush,
        14,
    )
    p = facepos(s * 99, -137, 3)
    arc(
        [
            facepos(s * 61, -163, 3),
            p,
            p + 0.019 * s * X + 0.013 * Y,
            head + 0.109 * s * X + 0.003 * Y - 0.019 * Z,
        ],
        0.002,
        H,
        lens,
        17,
        5,
    )
    arc(
        [
            p,
            p + 0.003 * Y - 0.041 * Z,
            p - 0.021 * s * X + 0.061 * Y - 0.086 * Z,
            p - 0.056 * s * X + 0.049 * Y - 0.102 * Z,
        ],
        0.003,
        H,
        frame,
        12,
        5,
    )
    ring(p, 0.007 * X, 0.007 * Z, 0.002, H, lens, 11)
    bead(facepos(s * 51, -7, 7), 0.0024, H, pink)
    for i in range(9):
        t = i / 8
        q = head + 0.079 * s * X - 0.039 * Y - 0.117 * Z
        arc(
            [
                q - 0.089 * t * Y,
                q + 0.043 * t * s * X - 0.046 * Y - 0.11 * Z,
                q + 0.116 * t * s * X + 0.046 * t * Y - 0.253 * Z,
            ],
            0.006,
            lambda v: mix("Head", "Chest", v),
            chrome if i % 2 else boot,
            17,
            5,
        )
        bead(
            head + 0.093 * s * X + 0.031 * Y - (0.123 + 0.023 * i) * Z,
            0.011,
            torso,
            chrome,
        )
# Knife-thin crescent with a real concave inner edge. The glowing rim
# traces both tapered tips, and the magenta veins stop short of it.
W = group("Glass")


def moon(t, v):
    a = pi * (1.253 * t - 0.637)
    c = cos(a) * X + sin(a) * Z
    w = sin(pi * t) ** 0.844
    r = 0.152 + 0.011 * sin(a)
    return (
        crescent + c * (r + 0.048 * w * cos(v * tau)) + 0.016 * w * Y * sin(v * tau),
        W,
        (t, v),
    )


grid(51, 21, moon, smoke)
tube(lambda t: moon(t, 0.0)[0], lambda t: 0.003 * sin(pi * t), W, glass, 54, 5)
for v in [0.41, 0.78]:
    tube(lambda t: moon(t, v)[0], lambda t: 0.0016 * sin(pi * t), W, chrome, 49, 4)
for i in range(7):
    p = 0.156 + 0.121 * i
    arc(
        [
            moon(p + 0.014 * j + 0.026 * sin(j * 4 + i), 0.547 + 0.077 * j)[0]
            - 0.002 * Y
            for j in range(5)
        ],
        0.00091,
        W,
        glass,
        9,
        4,
    )
for s in sides:
    for j in range(21):
        t = j / 20
        pts = [
            head + V((s * x, y, z + 0.007 * sin(18 * t + i)))
            for i, (x, y, z) in enumerate(
                [
                    (
                        0.002 + 0.091 * t,
                        -0.114 + 0.057 * t,
                        0.081 + 0.056 * sin(pi * t) - 0.046 * t,
                    ),
                    (0.004 + 0.101 * t, -0.089 + 0.037 * t, 0.154 - 0.063 * t),
                    (0.016 + 0.102 * t, -0.021, 0.179 - 0.089 * t),
                    (0.017 + 0.117 * t, 0.059, 0.163 - 0.107 * t),
                    (0.027 + 0.112 * t, 0.141, 0.101 - 0.136 * t),
                    (0.041 + 0.079 * t, 0.193, 0.016 - 0.163 * t),
                ]
            )
        ]
        lock(pts, 0.008, lambda t: H, j % 5 == 0, 12)
    for i in range(5):
        p = head + 0.071 * s * X + 0.081 * F - 0.161 * Z
        end = head + s * (0.076 + 0.037 * i) * X + 0.119 * F - 0.306 * Z
        arc(
            [p, p + 0.031 * F - 0.062 * Z, end],
            0.009,
            lambda t: mix("Head", "Chest", t),
            chrome if i % 2 else boot,
            16,
            5,
        )
        arc(
            [p + 0.009 * F, p + 0.04 * F - 0.062 * Z, end + 0.009 * F],
            0.002,
            lambda t: mix("Head", "Chest", t),
            pink if s < 0 else glass,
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
            (0.236, 0.159, 1.608),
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
        uv(351 + 17 * sin(v * tau), 231 - 41 * u),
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


# Breastplate lames have a raised central keel. Spines from the gorget
# echo the fork, eight teeth down each side.
for i in range(8):

    def lam(t, v):
        u = 0.263 + 0.068 * i + 0.117 * t
        a = (v - 0.5) * 3.216
        p = jerkin(u, a, 0.026 - 0.017 * t + 0.028 * abs(cos(a)) ** 14)
        return (
            p - 0.041 * (1 - t) * cos(a) ** 10 * Z,
            jw(u),
            uv(315 + 49 * v, 248 - 11 * i - 8 * t),
        )

    grid(7, 31, lam, panel)
    tube(lambda v: lam(0.021, v)[0], 0.005, lam(0.021, 0.5)[1], frame, 27, 5)
    p, w, _ = lam(0.01, 0.5)
    bead(p + 0.009 * F, 0.008, w, lens)
for j in range(3):

    def collar(t, v):
        a = tau * v
        r = 0.124 + 0.057 * t + 0.011 * j
        return (
            head
            + V(
                (
                    r * sin(a),
                    -r * cos(a),
                    -0.283 - 0.097 * t - 0.036 * j - 0.088 * t * max(0, cos(a)) ** 7,
                )
            ),
            torso,
            (t, v),
        )

    grid(7, 33, collar, boot, True)
    tube(lambda v: collar(0.996, v)[0], 0.006, torso, lens, 31, 6)
for s in sides:
    for i in range(7):
        p = collar(0.311, s * (0.019 + 0.041 * i))[0]
        q = collar(0.991, s * (0.039 + 0.041 * i))[0]
        arc(
            [p, q + 0.014 * F, q + 0.031 * s * X - 0.061 * Z],
            lambda t: 0.016 * (1 - 0.974 * t),
            torso,
            frame,
            13,
            6,
        )
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.109, 0.126, 0.101, 0.094, 0.077, 0.086, 0.077, 0.056, 0.048],
        lambda t, v: uv(327 + 24 * sin(tau * v), 464 + 207 * t),
    )
    oval(b + 0.066 * F - 0.052 * Z, 0.076 * X, 0.164 * Y, 0.054 * Z, boot, shoe, 17, 11)
    oval(b + 0.083 * F - 0.098 * Z, 0.074 * X, 0.197 * Y, 0.013 * Z, nail, shoe, 21, 11)
    post(
        b + 0.101 * F - 0.036 * Z,
        b + 0.319 * F - 0.081 * Z,
        0.068,
        shoe,
        boot,
        13,
        0.003,
    )
    for i in range(5):
        p = b + (0.013 + 0.041 * i) * F - 0.011 * i * Z
        arc(
            [p - 0.063 * X - 0.023 * Z, p + 0.047 * Z, p + 0.063 * X - 0.023 * Z],
            0.007,
            shoe,
            frame,
            11,
            5,
        )
    for i in range(5):

        def greave(t, v):
            a = (v - 0.5) * pi * 1.391
            n = X * sin(a) + F * cos(a)
            p = b.lerp(k, 0.191 * i + 0.324 * t)
            return (
                p
                + n * (0.081 + 0.021 * t + 0.004 * i)
                - 0.052 * cos(a) ** 5 * (1 - t) * Z,
                shin,
                (v, t),
            )

        grid(6, 18, greave, boot)
        tube(lambda v: greave(0.017, v)[0], 0.005, shin, frame, 18, 4)
        post(
            greave(0.2, 0.5)[0],
            greave(0.999, 0.5)[0] + 0.039 * F + 0.017 * Z,
            0.009,
            shin,
            lens,
            6,
            0.002,
        )
    for i in range(2):

        def train(t, v):
            a = s * (0.451 + v * (pi - 0.386) + 0.239 * i + 0.096 * t)
            r = (
                0.284
                + 0.379 * t**1.334
                + 0.019 * sin(a * 17 + t * 4)
                + 0.017 * cos(a * 9 - t * 7)
                + 0.017 * i
            )
            p = V(
                (
                    r * sin(a),
                    0.207 * t - 0.747 * r * cos(a),
                    1.211
                    - t * (0.747 + 0.131 * v - 0.311 * i)
                    + 0.041 * sin(38 * v) * t**4,
                )
            )
            return (
                p,
                mix("Root", f"Tail.{s}", ease(t * 1.632)),
                uv(241 + 23 * v - 78 * t, 461 + 143 * t),
            )

        grid(27, 41, train, panel, s > 0)
        for v in [0.007, 0.968]:
            tube(lambda t: train(t, v)[0], 0.007, lambda t: train(t, v)[1], wine, 28, 5)
        for j in range(39):
            p, w, _ = train(1, j / 39)
            arc(
                [p, p + 0.016 * Y - 0.041 * Z, p + 0.041 * Y - rand(0.041, 0.093) * Z],
                rand(0.002, 0.009),
                w,
                wine if j % 4 else boot,
                5,
                4,
            )
    for j in range(4):
        p = V((0.211 * s, -0.138, 0.999 - j * 0.102))
        q = V(((0.337 + 0.046 * j) * s, 0.023, 0.931 - j * 0.112))
        arc(
            [p, p + 0.081 * s * X + 0.083 * F - 0.089 * Z, q - 0.083 * Z, q],
            0.003,
            group(f"Tail.{s}"),
            pink if j % 2 else frame,
            17,
            5,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.094, 0.107, 0.116, 0.092, 0.069, 0.092, 0.071, 0.053, 0.047],
        lambda t, v: uv(239 + 23 * sin(tau * v), 176 + 49 * t),
    )
    for i in range(3):

        def pauldron(t, v):
            u = tau * v
            span = sin(t * 1.754)
            r = 0.186 + 0.029 * i
            p = a + V(
                (
                    s * (0.043 + 0.043 * i) + r * sin(u) * span,
                    -0.029 - r * cos(u) * span,
                    0.117 - 0.079 * i - 0.176 * t * t + 0.037 * cos(8 * u) * t**5,
                )
            )
            return p, group(f"Arm.{s}"), uv(368 + 7 * cos(u), 198 + 18 * t)

        grid(13, 43, pauldron, boot, True)
        tube(lambda v: pauldron(0.987, v)[0], 0.006, aw(0.01), frame, 39)
        for j in range(5):
            p = pauldron(0.459, s * (0.053 + j * 0.097))[0]
            arc(
                [p, p + 0.049 * s * X + 0.069 * Z, p + 0.144 * s * X + 0.047 * Z],
                lambda t: 0.024 * (1 - 0.978 * t),
                aw(0.023),
                boot,
                9,
                6,
            )
        for j in range(4):
            p = pauldron(0.934, s * (0.02 + 0.161 * j))[0]
            q = pauldron(0.899, s * (0.179 + 0.161 * j))[0]
            arc(
                [
                    p,
                    p + 0.013 * s * X - 0.084 * Z,
                    q + 0.014 * F - (0.08 + 0.017 * i) * Z,
                    q,
                ],
                0.003,
                aw(0.037),
                pink if s < 0 or j % 3 else glass,
                13,
                4,
            )
    for i in range(4):
        t = 0.574 + 0.082 * i
        tube(lambda v: arm(t + 0.013 * sin(v * 12), v), 0.017, aw(t), boot, 24)
        tube(lambda v: arm(t + 0.021, v), 0.006, aw(t), frame, 24, 5)
for i in range(3):
    p = root + (0.071 + 0.024 * i) * Z
    ring(p, 0.261 * X, 0.224 * Y, 0.016, waist, boot if i % 2 else frame, 29)
post(
    root + 0.239 * F + 0.113 * Z,
    root + 0.227 * F - 0.317 * Z,
    0.036,
    waist,
    boot,
    11,
    0.009,
)
for s in sides:
    a = arms[s][0]
    w = group(f"Arm.{s}")
    for j in range(3):
        p = a + V((s * (0.043 + 0.043 * j), -0.016, 0.117 - 0.079 * j))
        for i in range(5):
            u = s * (i * 0.659 + 0.174)
            n = sin(u) * X + cos(u) * F
            q = p + (0.199 + 0.031 * j) * n - 0.139 * Z
            arc(
                [p, p + n * 0.124 + 0.042 * Z, q, q + 0.031 * n - 0.062 * Z],
                lambda t: 0.009 * (1 - 0.764 * t),
                w,
                frame,
                15,
                5,
            )
            bead(q, 0.008, w, lens)
    for j in range(3):
        p = head - (0.227 + 0.021 * j) * Z
        ring(p, 0.094 * X, 0.093 * Y, 0.011, torso, chrome if j % 2 else boot, 23, 5)


def bell(q, r, h, w, main=False):
    def bowl(t, v):
        a = tau * v
        b, z = profile(
            [
                (0.001, 0.051),
                (0.479, 0.014),
                (0.602, -0.122),
                (0.656, -0.337),
                (0.808, -0.737),
                (1, -0.981),
                (0.94, -1),
                (0.737, -0.793),
                (0.462, -0.176),
                (0.001, -0.031),
            ],
            t,
        )
        return q + r * b * (X * sin(a) + F * cos(a)) + h * z * Z, w, (t, v)

    grid(21 if main else 12, 48 if main else 14, bowl, frame, True)
    for t in (
        [0.152, 0.201, 0.239, 0.413, 0.457, 0.511, 0.562] if main else [0.168, 0.477]
    ):
        tube(
            lambda v: bowl(t, v)[0],
            0.032 * r,
            w,
            lens,
            34 if main else 13,
            5 if main else 4,
        )
    if main:
        for i in range(13):
            a = i / 13
            # Raised arches cradle a pair of hot seams; the inner face
            # of the bell remains hollow, with a free clapper.
            p = bowl(0.294, a)[0]
            n = sin(a * tau) * X + cos(a * tau) * F
            x = Z.cross(n)
            q0 = p + 0.013 * n
            oval(q0, 0.016 * x, 0.017 * n, 0.097 * Z, pink, w, 13, 8)
            arc(
                [
                    q0 - 0.033 * x - 0.117 * Z,
                    q0 - 0.033 * x + 0.069 * Z,
                    q0 + 0.119 * Z,
                    q0 + 0.033 * x + 0.069 * Z,
                    q0 + 0.033 * x - 0.117 * Z,
                ],
                0.006,
                w,
                lens,
                16,
                5,
            )
            bead(q0 + 0.133 * Z, 0.011, w, chrome)


for i in range(8):
    p = root + (0.066 * (i - 3.5)) * X - 0.226 * Y + (0.046 - 0.014 * abs(i - 3.5)) * Z
    w = group(f"Bell.{i}")
    ring(p + 0.027 * Z, 0.023 * X, 0.041 * Z, 0.005, waist, lens, 13, 4)
    ring(p - 0.019 * Z, 0.014 * Y, 0.024 * Z, 0.003, w, frame, 10, 4)
    bell(p - 0.033 * Z, 0.032, 0.073, w)
    bead(p - 0.109 * Z, 0.007, w, chrome)
w = group("Ninth")
ring(grip, 0.048 * X, 0.047 * Z, 0.01, w, lens, 21)
post(grip - 0.034 * Z, grip - 0.113 * Z, 0.019, w, frame, 12, 0.041)
bell(grip - 0.117 * Z, 0.256, 0.504, w, True)
w = group("Hammer")
post(grip - 0.183 * Z, grip - 0.798 * Z, 0.013, w, chrome, 13)
oval(grip - 0.774 * Z, 0.037 * X, 0.037 * Y, 0.063 * Z, lens, w, 17, 9)
post(grip - 0.789 * Z, grip - 0.879 * Z, 0.023, w, boot, 11, 0.001)
w = group("Delay")


def wait(t):
    return (
        grip - 0.611 * Z + 0.238 * X * cos(pi * t) - 0.217 * Z * sin(pi * t) - 0.014 * F
    )


tube(wait, 0.0037, w, glass, 36, 5)
for j in range(29):
    bead(
        wait(rand(0.091, 0.94)) + rand(-0.021, 0.021) * Z + rand(-0.028, 0.028) * Y,
        rand(0.001, 0.005),
        w,
        glass,
    )
# A two-pronged time fork, its luminous lines turning back at the tips.
w = group("Tines")
post(fork - 1.041 * Z, fork + 0.176 * Z, 0.016, w, boot, 13, 0.019)
for t in [-1.013, -0.899, -0.551, -0.149, 0.084, 0.139]:
    p = fork + t * Z
    ring(p, 0.019 * X, 0.019 * Y, 0.007, w, lens, 13)
    post(p - 0.049 * Z, p, 0.009, w, frame, 11, 0.023)
for s in sides:
    p = fork + 0.117 * Z
    q = p + 0.051 * s * X + 0.074 * Z
    arc([p, q, q + 0.377 * Z, q + 0.533 * Z], 0.013, w, smoke, 18, 7)
    post(q + 0.518 * Z, q + 0.588 * Z, 0.013, w, chrome, 7, 0.001)
    arc(
        [
            p + 0.048 * Z,
            q - 0.011 * s * X,
            q - 0.011 * s * X + 0.311 * Z,
            q - 0.011 * s * X + 0.523 * Z,
        ],
        0.0047,
        w,
        glass,
        21,
        5,
    )
    arc([p - 0.036 * Z, p + 0.047 * s * X + 0.014 * Z, q], 0.005, w, lens, 11)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.051 * Z, 0.051 * X, 0.031 * Y, 0.061 * Z, skin, w, 17, 11)
    for i in range(4):
        p = q + 0.021 * (i - 1.5) * s * X - 0.096 * Z
        m = p - (0.052 - 0.006 * abs(i - 1)) * Z
        n = m - (0.056 - 0.008 * abs(i - 1)) * Z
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
    one = axis.cross(X).normalized()
    two = axis.cross(one)
    for j in range(3):
        ring(
            q + (0.024 + 0.019 * j) * axis,
            0.067 * one,
            0.068 * two,
            0.009,
            group(f"Cuff.{s}"),
            frame if j % 2 else boot,
            17,
        )
    for i in range(4):
        p = q + 0.021 * (i - 1.5) * s * X - 0.096 * Z
        m = p - (0.052 - 0.006 * abs(i - 1)) * Z
        n = m - (0.056 - 0.008 * abs(i - 1)) * Z
        arc(
            [n + 0.007 * F, n + 0.004 * F - 0.013 * Z, n - 0.004 * F - 0.026 * Z],
            lambda t: 0.006 * (1 - 0.981 * t),
            group(f"Tip.{s}.{i}"),
            nail,
            7,
            5,
        )


painting.scale(456, 684)
painting.pack()
mesh.finish("Brenz Gloam • Late bell tuner")


counts = dict(Idle=186, Move=47, Attack=154, Hit=35, Victory=216, Yield=107)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 154, b / 154, c / 154, d / 154)

    step = float(name == "Move")
    listen = cue(0, 23, 29, 44)
    raiseup = cue(21, 42, 77, 91)
    suspend = cue(38, 61, 79, 89)
    ringout = cue(79, 92, 95, 126)
    answer = cue(94, 114, 129, 151)
    hit = beat("Hit", 0, 0.214, 0.277, 0.643)
    recover = beat("Hit", 0.247, 0.524, 0.583, 0.917)
    pray = beat("Victory", 0.033, 0.21, 0.677, 0.966)
    count = beat("Victory", 0.071, 0.317, 0.433, 0.562)
    sister = beat("Victory", 0.439, 0.673, 0.794, 0.961)
    bend = beat("Yield", 0.093, 0.849)
    dim = beat("Yield", 0.247, 0.941)
    w = sin(p)
    offset = V(
        (
            0.019 * w
            + 0.047 * step * cos(p)
            + 0.113 * listen
            - 0.153 * raiseup
            + 0.126 * ringout
            - 0.139 * hit,
            -0.017 * w
            + 0.081 * raiseup
            - 0.471 * ringout
            - 0.094 * answer
            + 0.154 * hit
            + 0.136 * bend,
            -0.014
            - 0.012 * w
            - 0.069 * step
            - 0.036 * step * cos(2 * p)
            - 0.019 * raiseup
            - 0.127 * ringout
            - 0.078 * hit
            - 0.014 * pray
            - 0.164 * bend,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.216 * cos(phase) * F + 0.084 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.184 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.021 - 0.023 * w - 0.169 * step - 0.144 * ringout - 0.094 * bend))
    turn = Q(
        Z,
        0.076 * w
        + 0.144 * step * sin(p)
        + 0.238 * listen
        - 0.493 * raiseup
        + 0.493 * ringout
        - 0.164 * answer
        - 0.306 * hit
        + 0.237 * pray
        - 0.217 * sister,
    ) @ Q(
        X,
        0.023 * w
        + 0.036 * step
        - 0.137 * raiseup
        + 0.267 * ringout
        - 0.241 * hit
        + 0.132 * recover
        + 0.083 * pray
        - 0.164 * sister
        + 0.417 * bend,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.137
            + 0.169 * cos(p)
            - 0.331 * listen
            + 0.497 * raiseup
            - 0.397 * ringout
            + 0.194 * answer
            + 0.364 * hit
            - 0.417 * pray
            + 0.767 * sister,
        )
        @ Q(
            X,
            -0.069
            + 0.076 * sin(2 * p)
            + 0.248 * listen
            - 0.151 * raiseup
            + 0.226 * suspend
            - 0.079 * ringout
            - 0.252 * hit
            + 0.171 * recover
            + 0.289 * pray
            - 0.419 * sister
            + 0.427 * dim,
        )
        @ Q(Y, 0.069 * w + 0.219 * listen - 0.213 * suspend + 0.214 * sister),
    )
    key(
        "Glass",
        Q(
            Y,
            0.047 * w
            + 0.21 * listen
            - 0.147 * raiseup
            + 0.174 * suspend
            - 0.206 * ringout
            + 0.083 * hit
            + 0.169 * pray
            - 0.247 * sister,
        )
        @ Q(
            Z,
            0.167 * cos(p)
            + 0.374 * listen
            - 0.177 * ringout
            - 0.257 * pray
            + 0.378 * sister,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.049 * sin(2 * p + s))
            @ Q(
                X,
                0.077 * cos(p + s)
                - 0.167 * raiseup
                + 0.197 * ringout
                + 0.139 * hit
                - 0.213 * sister,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.047
                    + 0.031 * sin(p + s)
                    + 0.059 * step
                    + 0.114 * ringout
                    + 0.137 * bend
                ),
            )
            @ Q(X, 0.071 * cos(p + s) + 0.143 * step + 0.117 * ringout + 0.113 * bend),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.037 * w
                    - 0.126 * listen
                    + 0.121 * raiseup
                    - 0.237 * suspend
                    + 0.227 * ringout
                    - 0.171 * answer
                    + 0.133 * hit
                    - 0.286 * pray
                    + 0.086 * sister,
                    -0.039 * w
                    + 0.127 * step * cos(p)
                    - 0.174 * listen
                    + 0.117 * raiseup
                    - 0.149 * suspend
                    + 0.247 * ringout
                    - 0.251 * answer
                    - 0.161 * hit
                    - 0.174 * pray
                    + 0.048 * sister,
                    0.019
                    + 0.055 * w
                    + 0.087 * listen
                    + 0.244 * raiseup
                    - 0.067 * suspend
                    + 0.013 * ringout
                    + 0.127 * answer
                    + 0.139 * hit
                    + 0.138 * pray
                    + 0.134 * sister
                    + 0.117 * bend,
                )
            )
            rot = Q(
                Y,
                0.074 * w
                - 0.086 * listen
                + 0.27 * raiseup
                - 0.624 * suspend
                + 0.461 * ringout
                - 0.351 * answer
                + 0.207 * hit
                - 0.214 * pray
                + 0.261 * sister
                + 0.613 * bend,
            ) @ Q(
                X,
                0.071 * w
                - 0.087 * step
                + 0.097 * listen
                - 0.191 * raiseup
                + 0.061 * suspend
                + 0.339 * ringout
                - 0.171 * answer
                + 0.227 * hit
                + 0.131 * pray
                - 0.209 * sister
                - 0.311 * bend,
            )
        else:
            move = V(
                (
                    0.034 * w
                    + 0.199 * listen
                    + 0.081 * raiseup
                    + 0.283 * suspend
                    + 0.538 * ringout
                    - 0.073 * answer
                    + 0.139 * hit
                    + 0.267 * pray
                    + 0.091 * count
                    - 0.173 * sister
                    + 0.098 * bend,
                    -0.026 * w
                    - 0.167 * step * cos(p)
                    - 0.21 * listen
                    + 0.319 * raiseup
                    - 0.276 * suspend
                    - 0.383 * ringout
                    - 0.143 * answer
                    + 0.198 * hit
                    - 0.123 * pray
                    + 0.051 * count
                    - 0.167 * sister
                    - 0.134 * bend,
                    -0.087
                    + 0.029 * w
                    - 0.191 * step
                    - 0.148 * listen
                    + 0.167 * raiseup
                    - 0.244 * ringout
                    - 0.291 * answer
                    - 0.159 * hit
                    - 0.217 * pray
                    + 0.133 * count
                    - 0.236 * sister
                    - 0.512 * bend,
                )
            )
            rot = Q(
                X,
                0.063 * w
                - 0.093 * step
                + 0.207 * listen
                + 0.316 * raiseup
                - 0.271 * suspend
                - 0.457 * ringout
                + 0.237 * answer
                - 0.307 * hit
                + 0.144 * pray
                - 0.267 * sister
                + 0.317 * bend,
            ) @ Q(Y, -0.049 * w + 0.219 * raiseup - 0.144 * ringout - 0.147 * hit)
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.668 * X + 0.283 * Y - 0.441 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            g = (
                0.911 + 0.031 * i + 0.061 * w + 0.167 * ringout + 0.093 * pray
                if s > 0
                else 0.523
                - 0.108 * i
                + 0.038 * sin(2 * p + i)
                + 0.153 * listen
                + 0.119 * suspend
                + 0.143 * hit
                + 0.09 * count
            )
            key(f"Sign.{s}.{i}", Q(X, g) @ Q(Y, -0.156 * i if s < 0 else 0.013 * i))
            key(f"Tip.{s}.{i}", Q(X, 1.221 * g + 0.41 * (s < 0)))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.364 + 0.067 * w + 0.211 * ringout + 0.093 * pray)),
        )
    key("Tines", Q())
    # Eight small bells move individually. The ninth clapper waits
    # through a held rest before sounding far beyond the initial beat.
    for i in range(8):
        a = 3 + 8 * i
        b = 0.057 + 0.061 * i
        swing = cue(a, a + 4, a + 6, a + 17) + beat(
            "Victory", b, b + 0.029, b + 0.047, b + 0.133
        )
        key(
            f"Bell.{i}",
            Q(
                X,
                -0.168
                + 0.107 * sin(p + i)
                + 0.216 * step * cos(p + i)
                - 0.494 * swing
                - 0.216 * ringout
                - 0.137 * bend,
            ),
        )
    key(
        "Ninth",
        Q(
            X,
            0.061 * cos(p)
            + 0.114 * step * sin(p)
            + 0.263 * raiseup
            - 0.311 * suspend
            - 0.791 * ringout
            + 0.376 * answer
            - 0.184 * hit
            + 0.193 * count
            - 0.376 * sister,
        )
        @ Q(Y, 0.068 * w + 0.171 * raiseup - 0.147 * ringout + 0.213 * hit),
    )
    strike = cue(82, 92, 94, 104)
    key(
        "Hammer",
        Q(
            X,
            0.033 * w
            + 0.153 * step
            + 0.141 * listen
            - 0.341 * raiseup
            + 0.312 * suspend
            - 0.594 * strike
            + 0.213 * answer
            + 0.297 * hit
            + 0.033 * count
            - 0.286 * sister,
        ),
    )
    key(
        "Delay",
        Q(
            Z,
            0.161 * w
            + 0.249 * step
            + 0.327 * raiseup
            - 0.841 * strike
            + 0.276 * hit
            + 0.381 * pray
            - 0.413 * sister,
        ),
    )


bake(rig, tuple(counts.values()), pose)
