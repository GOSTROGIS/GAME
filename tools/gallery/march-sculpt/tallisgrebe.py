"""Tallis Grebe • Master of the long table. Blender 4.3 -- model.glb."""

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
    "Tallis Grebe", bpy.data.armatures.new("Graven March")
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
rng = random.Random(71884)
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
    shoulder = V((s * 0.226, 0, 1.656))
    elbow = V((s * 0.349, -0.096, 1.354))
    wrist = V((-0.481, -0.327, 1.647)) if s < 0 else V((0.368, -0.419, 1.657))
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
joint("Ruler", grip, grip - 0.214 * Z, "Hand.-1")
joint("House", book, book + 0.16 * Z, "Hand.1")
joint("Case", root + 0.211 * X + 0.077 * Z, root + 0.276 * X - 0.284 * Z, "Root")
for j in range(2):
    t = root - (0.151 + j * 0.063) * X + 0.178 * F + 0.088 * Z
    joint(f"Ink.{j}", t, t - 0.21 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Survey damask",
    Path(__file__).resolve().parents[3]
    / "site/factions/unwritten_roads/tallis_grebe.png",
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


skin = finish("Hands", (0.176, 0.089, 0.044))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.016, 0.012, 0.011))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000519


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 66, -136, 74),
    (-242, 112, -104, 112),
    (-207, 144, -77, 149),
    (-173, 149, -51, 175),
    (-121, 153, -21, 195),
    (-79, 169, -4, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the surveyor’s broad jaw and aquiline nose.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 18 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 61 * g(x, z + 38, 27, 52)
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
        f += 2.17 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.09 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 3.11 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Tallis. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.563, 0.364, 0.251]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 269 + 0.112 * x + 0.013 * z
py = 54 - 0.134 * z - 0.002 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.326 * (albedo - pix[:, :, :3])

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
oval(head - 0.198 * Z, 0.064 * X, 0.076 * Y, 0.169 * Z, skin, torso, 26, 17)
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
                        (0.091 + tint, 0.093 + tint, 0.082 + tint)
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
        z = 32 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 12.1 * abs(2 * u - 1) ** 2
        + 2.6 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((23 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.299, 0.104, 0.061]) + grad * np.array(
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
ash = finish("Smoked wool", (0.079, 0.055, 0.043))
hemp = finish("Waxed cotton", (0.187, 0.161, 0.159))
cloud = finish("Silver wave", (0.428, 0.417, 0.383))
shadow = finish("Natural umber", (0.029, 0.020, 0.019))
sleet = finish("Silvered roots", (0.124, 0.101, 0.091))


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


frame = finish("Tarnished brass", (0.321, 0.162, 0.053), 0.781, 0.327)
lens = finish("Ruler silver", (0.606, 0.564, 0.511), 0.767, 0.242)
glass = finish("Ink", (0.018, 0.009, 0.024), 0.379, 0.138)
nail = finish("Lampblack", (0.012, 0.008, 0.006), 0.146, 0.217)
boot = finish("Case hide", (0.063, 0.027, 0.014), 0.261, 0.416)
lining = finish("Aureolin", (0.376, 0.157, 0.021), 0.051, 0.716)
midnight = finish("Ink blue", (0.011, 0.012, 0.039), 0.116, 0.541)
# A knotted plait coils around the raised bun; its centre is deliberately
# off the part. The pins follow the skull while the loose locks lag behind.
center = head + V((-0.047, 0.139, 0.057))
oval(center, 0.134 * X, 0.118 * Y, 0.144 * Z, hair, H, 21, 15)
for i in range(8):

    def braid(t):
        a = tau * t
        b = 16 * a + tau * i / 8
        v = X * cos(a) + Z * sin(a)
        return (
            center
            + v * (0.123 + 0.014 * cos(b))
            + 0.021 * sin(b) * Y
            + 0.027 * cos(5 * a) * Y
        )

    tube(braid, 0.016, H, [hair, ash, shadow, hemp][i % 4], 103, 6)
for j in range(2):
    p = center + (0.121 - 0.063 * j) * Z + 0.028 * Y
    q = p - 0.178 * X + (0.054 - 0.052 * j) * Z
    post(q, p + 0.153 * X - 0.126 * Z, 0.006, H, frame, 12, 0.002)
    bead(q, 0.011, H, thread)
for s in sides:
    p = head + 0.094 * s * X - 0.024 * Z
    oval(p, 0.017 * X, 0.026 * Y, 0.034 * Z, skin, H, 13, 9)
    ring(p - 0.043 * Z, 0.013 * X, 0.024 * Z, 0.0026, H, frame, 14)
    bead(p - 0.067 * Z, 0.006, H, lens)
    for j in range(13):
        v = j / 13
        a = [
            head + V((s * x - 0.011, y + 0.031 * v, z + 0.023 * v))
            for x, y, z in [
                (0.011, -0.081, 0.121),
                (0.053, -0.113, 0.103),
                (0.082, -0.097, 0.089),
                (0.099, -0.091, 0.043),
                (0.111, -0.083, 0.018),
                (0.093, -0.076, -0.013),
                (0.113, -0.051, -0.034),
                (0.109, -0.036, -0.061),
                (0.131, -0.073, -0.093),
            ]
        ]
        lock(
            a,
            0.0049,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.437) * 1.811)),
            j % 3 == 1,
            15,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (17 + 8 * j + 4 * sin(11 * t)), 44 + t * 49, 1.3),
            lambda t: 0.00061 * sin(pi * t),
            H,
            fold,
            16,
            4,
        )
        tube(
            lambda t: facepos(s * (88 + t * 53), -5 - 10 * j + 3 * sin(9 * t), 1.7),
            lambda t: 0.00064 * sin(pi * t),
            H,
            blush,
            17,
            4,
        )
for s in sides:
    for j in range(43):
        a = j / 42
        pts = []
        for i in range(24):
            t = i / 23
            angle = s * (
                0.037
                + 0.283 * a
                + (0.5 + 2.45 * a) * t
                + 0.043 * sin(13 * t + j * 0.17)
            )
            u = 0.187 + 0.747 * (1 - a) + 0.146 * sin(6 * t + 0.077 * j)
            u += 0.803 * t * t
            q = head + V(
                (
                    0.126 * sin(u) * sin(angle),
                    0.013 - 0.163 * sin(u) * cos(angle),
                    0.173 * cos(u) + 0.006 * sin(13 * t + j * 0.137),
                )
            )
            pts.append(q.lerp(center, ease((t - 0.771) * 4.373)))
        lock(
            pts,
            0.011,
            lambda t: mix("Head", f"Lock.{s}", 0.091 * ease((t - 0.641) * 3)),
            j % 8 == 1,
            16,
        )
    for j in range(23):
        a = 0.441 + 0.067 * j

        def wave(t):
            v = s * (a + 0.413 * t + 0.041 * sin(9 * t + 0.37 * j)) / tau
            p = base(t, v)
            return p + 0.006 * (p - head).normalized()

        tube(
            wave,
            lambda t: 0.006 * sin(pi * t),
            H,
            rng.choice([hair, hemp, shadow]),
            22,
            5,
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
        uv(252 + 18 * sin(tau * v), 251 - 83 * u),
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


# The cartographer's panel rolls apart below the belt, cutting back
# diagonally to clear her knees on the forward stride.
for i in range(6):
    p = root - 0.018 * Y + (0.086 + 0.013 * i) * Z
    ring(p, 0.204 * X - 0.031 * Z, 0.164 * Y, 0.013, waist, boot, 41)
p = root + 0.047 * X + 0.204 * F + 0.109 * Z
block(p, 0.047 * X, 0.009 * Y, 0.038 * Z, waist, boot)
ring(p + 0.012 * F, 0.047 * X, 0.037 * Z, 0.004, waist, frame, 17)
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
        [0.097, 0.109, 0.093, 0.082, 0.065, 0.064, 0.056, 0.047, 0.047],
        lambda t, v: uv(284 + 7 * sin(tau * v), 441 + 121 * t),
    )
    oval(b + 0.081 * F - 0.052 * Z, 0.069 * X, 0.167 * Y, 0.049 * Z, boot, shoe, 22, 14)
    oval(b + 0.082 * F - 0.089 * Z, 0.073 * X, 0.176 * Y, 0.014 * Z, dark, shoe, 22, 13)
    block(b - 0.036 * F - 0.089 * Z, 0.051 * X, 0.046 * Y, 0.022 * Z, shoe, boot)
    post(b - 0.045 * Z, k - 0.048 * Z, 0.069, shin, boot, 25, 0.096)
    for j in range(4):
        p = b.lerp(k, 0.834 + 0.029 * j)
        ring(p, 0.094 * X, 0.096 * Y + 0.027 * s * Z, 0.009, shin, boot, 24, 6)

    def coat(t, v, extra=0):
        a = s * (0.071 + 0.264 * t * t + (pi - 0.021) * v)
        r = (
            0.202
            + 0.196 * t
            + 0.018 * sin(13 * a + 8 * t)
            + 0.017 * sin(17 * a - 6 * t)
            + extra
        )
        z = (
            1.181
            - t * (0.862 + 0.093 * v - 0.264 * (1 - v) ** 9)
            + 0.036 * t * sin(17 * v)
        )
        p = V((r * sin(a), 0.113 * t - 0.023 - 0.897 * r * cos(a), z))
        return (
            p,
            mix("Root", f"Tail.{s}", ease(1.277 * t)),
            uv(248 - 63 * (1.1 * v) + 12 * sin(t * 3), 323 + 293 * t),
        )

    grid(32, 46, coat, panel, s > 0)
    grid(32, 46, lambda t, v: coat(t, v, -0.006), lining, s < 0)
    for k in (0, 0.031):
        tube(lambda t: coat(t, k, 0.005)[0], 0.003, lambda t: coat(t, k)[1], frame, 43)
    for i in range(3):
        t = 0.271 + 0.233 * i
        v = 0.133 + 0.039 * sin(i * 2)
        p, w, _ = coat(t, v, 0.009)

        def dial(a, r):
            return coat(t + 0.067 * r * sin(a), v + 0.061 * r * cos(a), 0.009)[0]

        tube(lambda a: dial(a * tau, 0.711), 0.002, w, thread, 32, 4)
        for j in range(8):
            tube(
                lambda u: dial(j * tau / 8, u * (0.996 - 0.421 * (j % 2))),
                0.002,
                w,
                thread,
                7,
                4,
            )
        bead(p, 0.006, w, thread)
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.083, 0.101, 0.081, 0.076, 0.067, 0.062, 0.076, 0.057, 0.063],
        lambda t, v: uv(182 + 8 * sin(v * tau), 142 + 63 * t),
    )
    for j in range(2):
        tube(
            lambda t: arm(0.194 + j * 0.017, t),
            0.006,
            aw(0.194),
            frame if j else midnight,
            21,
        )
        tube(lambda t: arm(0.731 + 0.183 * j, t), 0.005, aw(0.731), frame, 29)
    for j in range(12):
        tube(
            lambda t: arm(0.733 + 0.173 * t, j / 12 + 0.023 * sin(t * 6)),
            0.002,
            aw(0.761),
            thread,
            13,
            5,
        )

    def collar(t, v):
        a = s * (0.724 + 2.521 * v)
        r = 0.112 + 0.019 * t
        return (
            V(
                (
                    r * sin(a),
                    -0.033 - r * cos(a),
                    1.636 + 0.151 * t + 0.011 * t * sin(a * 4),
                )
            ),
            torso,
            uv(233 + 13 * v, 148 - 17 * t),
        )

    grid(15, 21, collar, panel, s < 0)
    tube(lambda t: collar(1, t)[0], 0.004, torso, thread, 26)
    tube(lambda t: collar(t, 0)[0], 0.004, torso, frame, 13)
    tube(
        lambda t: jerkin(0.237 + 0.577 * t, s * (0.101 + 0.321 * t**3), 0.009),
        0.003,
        torso,
        frame,
        19,
    )
    for i in range(6):
        u = 0.357 + i * 0.047
        p = jerkin(u, s * 0.106, 0.011)
        bead(p, 0.009, torso, frame)
        post(p, p - 0.019 * s * X, 0.003, torso, frame, 6)


def blouse(t, v):
    return (
        jerkin(0.539 + 0.324 * t, (2 * v - 1) * (0.023 + 0.371 * t), 0.006),
        torso,
        uv(296 + 33 * (v - 0.5), 191 - 61 * t),
    )


grid(19, 17, blouse, panel)
for j in range(7):
    tube(lambda t: blouse(t, (j + 0.5) / 7)[0], 0.004, torso, linen, 17)
for s in sides:
    p = arms[s][0]
    w = group(f"Arm.{s}")
    oval(
        p - 0.016 * s * X,
        0.111 * X,
        0.116 * Y,
        0.099 * Z,
        panel,
        w,
        21,
        14,
        uv(207, 172),
    )
    for j in range(3):
        q = p + 0.029 * s * X
        arc(
            [q + 0.092 * Y, q + 0.088 * Z, q + 0.102 * F],
            0.004,
            w,
            frame if j == 1 else midnight,
            17,
        )
        p = p - 0.026 * s * X

    def compass(a, r):
        return jerkin(
            0.561 + 0.064 * r * sin(a), s * (0.714 + 0.271 * r * cos(a)), 0.007
        )

    tube(lambda t: compass(t * tau, 0.81), 0.002, torso, thread, 32, 5)
    for j in range(8):
        tube(lambda t: compass(j * pi / 4, t), 0.0014, torso, thread, 7, 4)


# Measure incised on two faces, down to subdivisions of the half-inch.
w = group("Ruler")
q = grip - 0.509 * Z
block(q, 0.028 * X, 0.008 * Y, 0.893 * Z, w, lens)
for j in range(136):
    a = q + (0.874 - 0.0129 * j) * Z
    for s in sides:
        p = a + 0.027 * s * X + 0.009 * s * F
        post(
            p,
            p - (0.009 + 0.013 * (j % 4 == 0) + 0.015 * (j % 8 == 0)) * s * X,
            0.0012,
            w,
            fold,
            4,
        )
for j in sides:
    block(q + 0.887 * j * Z, 0.029 * X, 0.009 * Y, 0.008 * Z, w, frame)
# A model house grown out of a block of boxwood, complete with its
# own chimney and tiny pitched roof.
w = group("House")
q = book + 0.036 * F + 0.072 * Z
block(q, 0.049 * X, 0.037 * Y, 0.033 * Z, w, floss)
for s in sides:
    block(
        q + 0.027 * s * X + 0.047 * Z,
        0.032 * X - 0.021 * s * Z,
        0.043 * Y,
        0.003 * Z,
        w,
        leather,
    )
    block(
        q + 0.032 * s * X + 0.038 * F + 0.003 * Z,
        0.008 * X,
        0.003 * Y,
        0.011 * Z,
        w,
        dark,
    )
    block(q + 0.049 * s * X, 0.003 * X, 0.009 * Y, 0.011 * Z, w, dark)
block(q + 0.038 * F - 0.016 * Z, 0.011 * X, 0.003 * Y, 0.018 * Z, w, leather)
block(q + 0.031 * X + 0.011 * Y + 0.061 * Z, 0.009 * X, 0.011 * Y, 0.026 * Z, w, floss)
block(
    q + 0.031 * X + 0.011 * Y + 0.083 * Z, 0.011 * X, 0.013 * Y, 0.004 * Z, w, leather
)
for j in range(2):
    p = root - (0.151 + j * 0.063) * X + 0.178 * F + 0.088 * Z
    w = group(f"Ink.{j}")
    ring(p, 0.026 * X, 0.032 * Z, 0.005, w, frame, 14)
    post(p, p - (0.112 + 0.021 * j) * Z, 0.013, w, boot, 9)
    p -= (0.112 + 0.021 * j) * Z
    post(p, p - 0.084 * Z, 0.029, w, glass, 15, 0.036)
    for i in range(2):
        ring(p - i * 0.081 * Z, 0.032 * X, 0.032 * Y, 0.004, w, frame)
w = group("Case")
q = root + 0.219 * X + 0.054 * Z
v = 0.226 * X + 0.081 * F - Z
post(q, q + 0.413 * v, 0.057, w, boot, 23)
for j in [0, 0.013, 0.119, 0.317, 0.396]:
    ring(q + j * v, 0.059 * X + 0.013 * Z, 0.061 * Y, 0.007, w, frame, 21)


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
mesh.finish("Tallis Grebe • Master of the long table")


counts = dict(Idle=177, Move=46, Attack=126, Hit=37, Victory=221, Yield=119)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 126, b / 126, c / 126, d / 126)

    step = float(name == "Move")
    read = mark(1, 18, 21, 37)
    signal = mark(16, 32, 38, 54)
    lift = mark(31, 51, 54, 71)
    strike = mark(47, 71, 75, 97)
    swing = mark(59, 74, 78, 99)
    draw = mark(75, 99, 106, 125)
    hit = beat("Hit", 0, 0.218, 0.259, 0.708)
    shake = beat("Hit", 0.221, 0.511, 0.616, 0.979)
    replot = beat("Victory", 0.041, 0.183, 0.792, 0.954)
    advance = beat("Victory", 0.134, 0.303, 0.336, 0.427)
    retreat = beat("Victory", 0.393, 0.531, 0.553, 0.684)
    restore = beat("Victory", 0.566, 0.723, 0.801, 0.964)
    kneel = beat("Yield", 0.071, 0.816)
    replotlow = beat("Yield", 0.291, 0.963)
    w = sin(p)
    offset = V(
        (
            0.031 * w
            + 0.037 * step * cos(p)
            + 0.067 * read
            - 0.061 * lift
            + 0.084 * strike
            - 0.142 * hit
            - 0.056 * replot,
            -0.023 * w
            + 0.097 * lift
            - 0.493 * strike
            - 0.104 * draw
            + 0.139 * hit
            + 0.121 * kneel,
            -0.024
            - 0.013 * w
            - 0.074 * step
            - 0.036 * step * cos(2 * p)
            - 0.043 * lift
            - 0.144 * strike
            - 0.069 * hit
            - 0.162 * kneel
            - 0.021 * restore,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.229 * cos(phase) * F + 0.081 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.247 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.091 - 0.043 * w - 0.243 * step - 0.137 * strike - 0.147 * kneel))
    body = Q(
        Z,
        0.054 * w
        + 0.132 * step * sin(p)
        - 0.283 * read
        + 0.144 * signal
        - 0.531 * lift
        + 0.719 * strike
        - 0.177 * draw
        - 0.276 * hit
        - 0.211 * replot
        + 0.167 * restore,
    ) @ Q(
        X,
        0.046
        + 0.031 * w
        + 0.053 * step
        + 0.113 * read
        - 0.193 * lift
        + 0.217 * strike
        - 0.223 * hit
        + 0.147 * shake
        + 0.092 * replot
        - 0.221 * restore
        + 0.577 * kneel,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            -0.116
            - 0.117 * cos(p)
            + 0.516 * read
            - 0.218 * signal
            + 0.257 * lift
            - 0.627 * strike
            + 0.174 * draw
            + 0.399 * hit
            + 0.273 * replot
            - 0.312 * restore,
        )
        @ Q(
            X,
            -0.103
            + 0.051 * sin(2 * p)
            + 0.137 * read
            - 0.287 * lift
            - 0.139 * strike
            - 0.223 * hit
            + 0.132 * shake
            + 0.223 * replot
            - 0.237 * restore
            + 0.213 * replotlow,
        )
        @ Q(Y, 0.069 + 0.031 * cos(p) + -0.073 * read - 0.137 * retreat + 0.223 * hit),
    )
    key(
        "Ink.0",
        Q(
            Y,
            0.084 * w
            + 0.171 * read
            - 0.237 * lift
            + 0.316 * strike
            + 0.231 * hit
            - 0.331 * replot
            + 0.417 * restore,
        ),
    )
    key(
        "Ink.1",
        Q(
            Y,
            0.153 * w
            + 0.237 * signal
            - 0.191 * lift
            + 0.316 * strike
            - 0.213 * draw
            + 0.263 * hit
            - 0.174 * replot
            + 0.231 * restore,
        ),
    )
    key(
        "Case",
        Q(
            X,
            0.136 * cos(2 * p)
            + 0.231 * step
            + 0.373 * lift
            - 0.461 * strike
            + 0.294 * draw
            - 0.224 * hit
            + 0.238 * advance
            - 0.161 * retreat,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.063 * sin(2 * p + s))
            @ Q(
                X,
                0.047 * cos(p + s)
                + 0.172 * read
                - 0.136 * strike
                - 0.166 * hit
                + 0.113 * restore,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.014 * sin(p + s)
                    + 0.091 * step
                    + 0.153 * strike
                    + 0.116 * kneel
                ),
            )
            @ Q(X, 0.057 * cos(p + s) + 0.194 * step + 0.193 * strike + 0.193 * kneel),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.031 * w
                    - 0.269 * read
                    + 0.096 * signal
                    + 0.131 * lift
                    + 0.102 * strike
                    + 0.117 * draw
                    - 0.163 * hit
                    - 0.187 * replot
                    + 0.129 * advance
                    + -0.109 * restore
                    - 0.153 * kneel,
                    -0.073
                    + 0.083 * step * cos(p)
                    - 0.089 * read
                    - 0.224 * signal
                    - 0.191 * lift
                    + 0.218 * strike
                    - 0.137 * draw
                    - 0.168 * hit
                    - 0.157 * replot
                    - 0.067 * retreat
                    - 0.091 * kneel,
                    0.039
                    + 0.034 * w
                    + 0.091 * read
                    + 0.176 * signal
                    + 0.169 * lift
                    - 0.124 * strike
                    + 0.084 * draw
                    + 0.066 * hit
                    + -0.019 * replot
                    + -0.112 * retreat
                    + 0.286 * restore
                    - 0.264 * kneel,
                )
            )
            rot = Q(
                Z,
                -0.086
                + 0.033 * w
                + 0.431 * read
                - 0.373 * signal
                - 0.221 * strike
                + 0.391 * hit
                + 0.133 * replot
                - 0.377 * restore,
            ) @ Q(
                X,
                -0.146
                - 0.069 * w
                - 0.013 * read
                + 0.118 * signal
                + 0.349 * strike
                - 0.296 * hit
                + 0.181 * replot
                + 0.296 * advance
                - 0.231 * retreat
                + 0.147 * restore
                - 0.521 * kneel,
            )
        else:
            move = V(
                (
                    0.047 * w
                    - 0.059 * read
                    + 0.194 * signal
                    - 0.197 * lift
                    + 0.337 * strike
                    - 0.057 * draw
                    + 0.093 * hit
                    - 0.083 * replot
                    + 0.117 * restore
                    + 0.081 * kneel,
                    -0.068
                    - 0.077 * step * cos(p)
                    - 0.094 * read
                    - 0.164 * signal
                    + 0.188 * lift
                    - 0.541 * strike
                    - 0.087 * draw
                    - 0.116 * hit
                    - 0.119 * replot
                    - 0.079 * restore
                    - 0.094 * kneel,
                    0.046
                    + 0.041 * w
                    + 0.081 * read
                    + 0.124 * signal
                    + 0.179 * lift
                    - 0.074 * strike
                    + 0.227 * draw
                    + 0.129 * hit
                    + 0.079 * replot
                    + 0.181 * restore
                    + 0.143 * kneel,
                )
            )
            rot = (
                Q(
                    Z,
                    0.067 * w
                    - 0.121 * read
                    - 0.319 * lift
                    + 0.171 * strike
                    - 0.209 * draw
                    - 0.141 * hit
                    + 0.273 * replot,
                )
                @ Q(
                    X,
                    -0.096
                    + 0.049 * w
                    - 0.073 * read
                    - 0.157 * signal
                    + 0.374 * lift
                    - 1.429 * swing
                    - 0.273 * draw
                    - 0.421 * hit
                    + -0.127 * replot
                    - 0.233 * restore
                    - 0.281 * kneel,
                )
                @ Q(
                    Y,
                    -0.097
                    + 0.778 * signal
                    - 0.341 * lift
                    + 0.087 * strike
                    + 0.311 * draw
                    + 0.653 * advance
                    - 0.371 * retreat
                    + 0.188 * restore,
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
                + 0.119 * read
                + 0.107 * lift
                + 0.136 * strike
                + 0.091 * hit
                - 0.112 * replot
                + 0.127 * advance
                + 0.051 * restore
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * strike - 0.093 * replot + 0.157 * retreat)),
        )
    key("Ruler", Q())
    key("House", Q())


bake(rig, tuple(counts.values()), pose)
