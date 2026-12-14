"""Iven Coil • Confessor of the lower gallery. Blender 4.3 -- model.glb."""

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
    "Iven Coil", bpy.data.armatures.new("Mirror-Salt Waste")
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
rng = random.Random(893579)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.102))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.14, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.279, 0, 1.656))
    elbow = V((s * 0.387, -0.027, 1.347))
    wrist = V((-0.469, -0.341, 1.214)) if s < 0 else V((0.511, -0.384, 1.501))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.123 * X + 0.049 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

crook = arms[1][2] + 0.057 * F + 0.046 * X
seal = arms[-1][2] + 0.063 * F - 0.046 * Z
bowl = seal - 0.483 * Z
joint("Crozier", crook, crook + 0.139 * Z, "Hand.1")
p = crook + 0.146 * X + 0.412 * Z
joint("Bell", p, p - 0.119 * Z, "Crozier")
joint("Seal", seal, seal - 0.136 * Z, "Hand.-1")
joint("Chain", seal, bowl, "Seal")
joint("Censer", bowl, bowl - 0.194 * Z, "Chain")
throat = head + 0.166 * F - 0.091 * Z
joint("Choir", throat, throat - 0.226 * Z, "Head")
for s in sides:
    p = root + 0.219 * s * X + 0.166 * F
    joint(f"Phial.{s}", p, p - 0.206 * Z, "Root")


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

    grid(10, 16, edge, m, x.cross(y).dot(z) < 0)


mesh.sculpt()
panel = mesh.front = paint(
    "Signal damask",
    Path(__file__).resolve().parents[3] / "site/factions/black_signal/iven_coil.png",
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
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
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
    return (x / 574, 1 - y / 860)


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


skin = finish("Hands", (0.261, 0.109, 0.114))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.033, 0.023, 0.024))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000623


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 64, -117, 74),
    (-242, 119, -87, 112),
    (-207, 141, -57, 149),
    (-173, 162, -33, 175),
    (-121, 169, -19, 195),
    (-79, 184, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 158, 17, 199),
    (234, 119, 21, 149),
    (271, 61, 22, 77),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the confessor’s sallow cheeks and distended jaw.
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
    f = -24 * g(x - 113, z + 62, 56, 42) + 27 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 36 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x, z + 38, 27, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 6 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 2.71 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 4.147 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Iven. Fine pores and liver spots wrap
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
    - 0.57 * dapple(80, 2, 61, 39)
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
pix[:, :, :3] = tone[:, :, None] * [0.477, 0.323, 0.304]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 487 + 0.201 * x - 0.046 * z
py = 124 - 0.161 * z - 0.028 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.527 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Iven • weathered cheeks", width=W, height=D)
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


grid(99, 108, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.214 * Z, 0.119 * X, 0.126 * Y, 0.299 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-8.4 + 18 * v + 4 * v * (1 - u)),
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
                        (0.387 + tint, 0.179 + tint, 0.173 + tint)
                        if r <= 16
                        else (0.596, 0.434, 0.41)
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
        z = 27 + 24 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00162 * (1.1 - t),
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
    oval(facepos(s * 25, -97, 6), 0.0049 * X, 0.003 * F, 0.00265 * Z, sable, H)

# The confessor's final voice is the one inside his throat. Mouths
# and the acoustic grille flex together beneath a fixed nose and brow.
steel = finish("Wire cage", (0.183, 0.101, 0.072), 0.801, 0.32)
black = finish("Seal steel", (0.031, 0.019, 0.023), 0.587, 0.29)
hard = finish("Spall", (0.371, 0.211, 0.121), 0.759, 0.296)
pink = finish("Pink signal", (0.911, 0.006, 0.34), 0.177, 0.19, 2.16)
rose = finish("Lower gallery", (0.472, 0.011, 0.091), 0.239, 0.318, 0.374)
teal = finish("Last breath", (0.021, 0.671, 0.823), 0.311, 0.218, 1.371)
deep = finish("Inhalation", (0.021, 0.003, 0.008), 0.203, 0.387)
lip = finish("Mouths", (0.282, 0.039, 0.056), 0.044, 0.363)
pale = finish("Porcelain gorget", (0.869, 0.671, 0.599), 0.104, 0.348)
QW = group("Choir")
for s in sides:
    q = head + V((s * 0.106, 0.012, -0.037))
    oval(q, 0.023 * X, 0.027 * Y, 0.042 * Z, skin, H, 14, 8)
    arc(
        [
            q - 0.029 * Z,
            q + 0.019 * s * X + 0.017 * Y + 0.029 * Z,
            q + 0.016 * s * X + 0.041 * Z,
            q + 0.024 * s * X - 0.022 * Y + 0.018 * Z,
            q + 0.017 * s * X - 0.019 * Y - 0.012 * Z,
        ],
        0.005,
        H,
        blush,
        13,
        6,
    )
    w = group(f"Lock.{s}")
    for i in range(31):
        t = i / 31
        p = q + 0.058 * Z + 0.028 * Y + 0.067 * t * Y - 0.076 * t * Z
        arc(
            [
                p,
                p + 0.021 * Z + 0.013 * s * X + 0.019 * Y,
                p + 0.031 * s * X + 0.044 * Y,
                p + 0.026 * s * X + 0.046 * Y - 0.044 * Z,
                p + 0.019 * s * X + 0.029 * Y - 0.077 * Z + 0.013 * sin(19 * i) * X,
            ],
            lambda t: 0.0039 - 0.0037 * t,
            w,
            rng.choice([leather, hair, whisker]),
            13,
            4,
        )
    for j in range(3):
        p = head + 0.104 * s * X - 0.027 * Y + (0.037 - 0.059 * j) * Z
        post(p, p + 0.036 * s * X, 0.012, H, steel, 9)
        ring(p + 0.031 * s * X, 0.013 * Y, 0.013 * Z, 0.003, H, hard, 12, 4)
        pts = [
            p + 0.036 * s * X,
            p + 0.094 * s * X + 0.026 * Y + 0.019 * Z,
            p + 0.111 * s * X + (0.076 + 0.023 * j) * Y - 0.107 * Z,
            p + 0.123 * s * X + 0.163 * Y - 0.296 * Z,
            head + 0.289 * s * X + 0.142 * Y - 0.399 * Z,
        ]
        arc(
            pts,
            0.0048,
            lambda t: mix("Head", "Chest", ease((t - 0.226) * 1.721)),
            pink if j == 1 else steel,
            19,
            5,
        )
    for i in range(9):
        p = facepos(s * (94 + i * 6), -69 - 6 * i, 1.6)
        arc(
            [p, p + 0.006 * s * X + 0.004 * F, p + 0.008 * s * X - 0.014 * Z],
            0.0011,
            H,
            fold,
            4,
            4,
        )
ring(head + 0.086 * Z + 0.007 * Y, 0.108 * X, 0.129 * Y, 0.007, H, steel, 48)
for i in range(22):
    a = tau * i / 22
    bead(head + 0.086 * Z + 0.106 * X * sin(a) - 0.121 * Y * cos(a), 0.005, H, hard)


def throat_at(u):
    return throat + 0.021 * F - 0.247 * u * Z - 0.054 * Y * sin(pi * u)


oval(throat - 0.124 * Z, 0.101 * X, 0.074 * Y, 0.146 * Z, deep, QW, 24, 14)
for s in sides:
    arc(
        [
            facepos(s * 44, -118, 8),
            throat + 0.066 * s * X + 0.017 * F,
            throat + 0.101 * s * X - 0.134 * Z + 0.026 * F,
            throat + 0.061 * s * X - 0.247 * Z,
        ],
        0.011,
        QW,
        lip,
        23,
        8,
    )
for j in range(5):
    for i in range(3):
        if j == 0 and i != 1:
            continue
        a = (i - 1) * 0.062
        p = throat_at(0.021 + j * 0.184) + a * X - 0.013 * Y + 0.019 * Y * abs(i - 1)
        r = 0.021 + 0.003 * cos(7 * j + i)
        oval(p, 0.021 * X, 0.018 * Y, 0.022 * Z, lip, QW, 13, 7)
        oval(p + 0.015 * F, 0.017 * X, 0.008 * Y, 0.016 * Z, deep, QW, 13, 7)
        ring(p + 0.017 * F, r * X, 0.016 * Z, 0.004, QW, lip, 17, 5)
        for k in range(4):
            for s in sides:
                oval(
                    p + 0.021 * F + 0.0063 * (k - 1.5) * X + 0.011 * s * Z,
                    0.0031 * X,
                    0.003 * Y,
                    0.0043 * Z,
                    linen,
                    QW,
                    7,
                    4,
                )
        oval(p + 0.023 * F - 0.004 * Z, 0.009 * X, 0.004 * Y, 0.004 * Z, rose, QW, 8, 5)
for i in [-3, -1, 1, 3]:
    a = 0.034 * i
    arc(
        [
            throat_at(0) + a * 0.52 * X,
            throat_at(0.191) + a * 0.934 * X + 0.044 * F,
            throat_at(0.49) + a * X + 0.041 * F,
            throat_at(0.81) + a * 0.87 * X + 0.026 * F,
            throat_at(1) + a * 0.421 * X + 0.019 * F,
        ],
        0.0047,
        QW,
        steel,
        25,
        6,
    )
p = throat_at(0.948) + 0.043 * F
post(p - 0.036 * F, p, 0.052, QW, black, 21)
ring(p, 0.049 * X, 0.049 * Z, 0.006, QW, hard, 24)
for i in range(-3, 4):
    r = 0.045 * sqrt(1 - (i * 0.261) ** 2)
    q = p + 0.011 * i * X
    post(q - r * Z, q + r * Z, 0.003, QW, steel, 6)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.317, 0.267, 0.904),
            (0.321, 0.251, 1.087),
            (0.314, 0.243, 1.279),
            (0.312, 0.247, 1.411),
            (0.324, 0.261, 1.519),
            (0.311, 0.239, 1.608),
            (0.241, 0.219, 1.683),
            (0.195, 0.164, 1.726),
        ],
        u,
    )
    fold = 0.009 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(305 + 16 * sin(tau * v), 271 - 45 * u),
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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(24, 19, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def drum(p, w, r, h, m):
    post(p - h * Z, p + h * Z, r, w, m, 22)


def cinch(p, w, r, m):
    ring(p, r * X, r * Y, 0.008, w, m, 29)


for s in sides:
    a, k, b = legs[s]
    foot = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.131, 0.143, 0.122, 0.118, 0.099, 0.087, 0.077, 0.071, 0.074],
        lambda u, v: uv(177 + 31 * v, 535 + 157 * u),
    )
    oval(
        b - 0.062 * Y - 0.046 * Z, 0.093 * X, 0.161 * Y, 0.062 * Z, black, foot, 21, 12
    )
    oval(
        b - 0.063 * Y - 0.088 * Z, 0.096 * X, 0.172 * Y, 0.023 * Z, steel, foot, 23, 12
    )
    for i in range(4):
        p = b + (0.044 + 0.042 * i) * Z + 0.012 * F
        cinch(p, group(f"Shin.{s}"), 0.087, black if i % 2 else steel)
    for i in range(3):
        p = b + 0.079 * F + 0.031 * i * F
        arc(
            [
                p + 0.081 * X - 0.062 * Z,
                p + 0.059 * X + 0.009 * Z,
                p + 0.013 * Z,
                p - 0.059 * X + 0.009 * Z,
                p - 0.081 * X - 0.062 * Z,
            ],
            0.009,
            foot,
            black,
            16,
        )

    # The split coat bell hangs behind both heels. The central front
    # stole moves clear of the leading leg and its gilt tassels follow.
    def robe(t, v):
        a = s * (0.071 + (pi - 0.064) * v)
        r = (
            0.302
            + 0.339 * t**1.331
            + 0.031 * sin(17 * a + 3 * t)
            + 0.013 * sin(37 * a - t * 6)
        )
        p = V(
            (
                r * sin(a),
                -0.014 - r * 0.883 * cos(a),
                1.273 - 1.012 * t + 0.044 * sin(3 * a) * t**4 + 0.017 * cos(a * 16) * t,
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.782)),
            uv(149 + 131 * v, 527 + 188 * t),
        )

    grid(35, 61, robe, panel, s > 0)
    for t in [0.973, 0.997]:
        tube(lambda v: robe(t, v)[0], 0.006, robe(t, 0)[1], steel, 48, 5)
    for v in [0.017, 0.324, 0.634, 0.954]:
        tube(lambda t: robe(t, v)[0], 0.004, lambda t: robe(t, v)[1], black, 26, 5)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.139, 0.158, 0.123, 0.116, 0.113, 0.143, 0.156, 0.131, 0.059],
        lambda t, v: uv(164 + 27 * sin(tau * v), 227 + 94 * t),
    )
    for i in range(3):
        p = a + 0.047 * i * s * X - 0.042 * i * Z

        def shroud(t, v):
            u = t * 1.424
            r = (0.161 + 0.028 * i) * sin(u)
            a = tau * v
            return (
                p
                + r * (s * X * cos(a) + Y * sin(a))
                + Z * (0.176 * cos(u) - 0.036 * t * cos(a * 8)),
                upper,
                (v, t),
            )

        grid(12, 29, shroud, black, s > 0)
        tube(lambda v: shroud(1, v)[0], 0.01, upper, steel, 36, 6)
        for j in range(8):
            q = shroud(0.889, j / 8)[0]
            bead(q, 0.009, upper, hard)
            if not i:
                arc(
                    [q, q + 0.047 * Z, q + 0.058 * Z + 0.024 * s * X],
                    lambda t: 0.014 - 0.013 * t,
                    upper,
                    steel,
                    7,
                )
    p = a + 0.086 * F + 0.041 * Z
    ring(p, 0.047 * X, 0.057 * Z, 0.013, upper, hard, 21)
    for j in range(2):
        arc(
            [
                a + 0.066 * s * X + 0.117 * F,
                a + 0.193 * s * X + 0.133 * F - 0.06 * Z,
                k + 0.081 * s * X + 0.107 * F + 0.039 * Z,
                k + 0.076 * s * X + 0.097 * F - 0.046 * Z,
            ],
            0.005 + j * 0.003,
            upper,
            pink if not j else black,
            19,
            5,
        )

    # Long free sleeve edges and ivory lining.
    def cuff(t, v):
        p = arm(0.733 + 0.211 * t, v)
        return (
            p + Z * (0.214 * t * (sin(v * tau) * 0.5 - 0.5)),
            lower,
            uv(168 + 14 * sin(v * tau), 255 + 53 * t),
        )

    grid(16, 29, cuff, panel)
    for u in [0.77, 1]:
        tube(lambda v: cuff(u, v)[0], 0.009, lower, steel, 34)
    for i in range(4):
        tube(
            lambda v: arm(0.912 + i * 0.02, v),
            0.014,
            lower,
            pale if i % 2 else steel,
            21,
            5,
        )


def stole(t, v):
    x = (v - 0.5) * (0.169 + 0.042 * t)
    return (
        V(
            (
                x + 0.019 * sin(11 * t),
                -0.332 - 0.246 * t - 0.018 * sin(11 * v + 4 * t),
                1.311 - 0.773 * t + 0.054 * t**4 * abs(v - 0.5),
            )
        ),
        group("Hem"),
        uv(307 + 53 * v, 329 + 268 * t),
    )


grid(24, 19, stole, panel)
for v in [0.027, 0.973]:
    tube(lambda t: stole(t, v)[0], 0.005, group("Hem"), hard, 19)
for i in range(17):
    p = stole(1, i / 17)[0]
    arc(
        [p, p + 0.019 * F - 0.041 * Z, p + 0.007 * sin(i) * X - 0.082 * Z],
        0.006,
        group("Hem"),
        lip,
        7,
    )
for i in range(8):
    p = stole(0.101 * i + 0.121, 0.5)[0]
    ring(p, 0.022 * X, 0.031 * Z, 0.004, group("Hem"), hard, 12, 4)
    bead(p, 0.011, group("Hem"), steel)
for i in range(6):
    p = root + (0.113 + 0.021 * i) * Z
    ring(p, 0.339 * X, 0.281 * Y, 0.022, waist, steel if i in [0, 5] else black, 38)
p = root + 0.169 * Z + 0.323 * F
post(p - 0.076 * F, p, 0.076, waist, black, 26)
ring(p, 0.079 * X, 0.079 * Z, 0.009, waist, hard, 21)
for i in range(-4, 5):
    q = p + 0.015 * i * X
    r = 0.074 * sqrt(1 - (i * 0.21) ** 2)
    post(q - r * Z, q + r * Z, 0.0038, waist, steel, 7)
# Rose-lit inner rim and eight hinged porcelain plates.
for j in range(8):

    def collar(t, v):
        a = 0.428 + (j + 0.016 + 0.958 * v) * (tau - 0.856) / 8
        r = 0.189 + 0.094 * t
        return (
            V(
                (
                    r * sin(a),
                    -0.026 - 0.89 * r * cos(a),
                    1.724 + t * (0.184 - 0.109 * cos(a)),
                )
            ),
            torso,
            (t, v),
        )

    grid(9, 10, collar, pale)
    for t in [0, 1]:
        tube(lambda v: collar(t, v)[0], 0.006, torso, steel, 12)
    tube(lambda t: collar(t, 0.013)[0], 0.003, torso, black, 12)
ring(head - 0.344 * Z, 0.204 * X, 0.173 * Y, 0.022, torso, pink, 32)
ring(head - 0.316 * Z, 0.186 * X, 0.159 * Y, 0.013, torso, rose, 32)
# A double choir stole and engraved rosette. Each raised chain link
# casts its own shadow onto the dark damask across the chest.
for s in sides:

    def edge(t, v):
        a = s * (0.071 + 0.763 * t + 0.393 * v)
        u = 0.31 + 0.567 * t
        return jerkin(u, a, 0.024), jw(u), uv(201 + 54 * v, 478 - 121 * t)

    grid(29, 14, edge, panel, s < 0)
    for v in [0, 1]:
        tube(lambda t: edge(t, v)[0], 0.012, lambda t: edge(t, v)[1], black, 31, 6)
        tube(
            lambda t: edge(t, v)[0] + 0.007 * F,
            0.005,
            lambda t: edge(t, v)[1],
            hard,
            31,
            5,
        )
    for j in range(9):
        t = 0.049 + 0.109 * j
        q, w, _ = edge(t, 0.5)
        q += 0.011 * F + 0.007 * s * X
        ring(q, 0.03 * X + 0.018 * s * Y, 0.035 * Z, 0.004, w, steel, 12, 4)
        bead(q, 0.013, w, hard if j % 2 else black)
    for i in range(2):
        tube(
            lambda t: jerkin(0.488 + 0.097 * i + 0.327 * t * t, s * (1.021 * t), 0.016),
            0.007,
            torso,
            steel,
            27,
            6,
        )
p = jerkin(0.586, 0, 0.039)
ring(p, 0.071 * X, 0.071 * Z, 0.011, torso, black, 26)
ring(p, 0.051 * X, 0.051 * Z, 0.006, torso, hard, 24)
for i in range(8):
    a = tau * i / 8
    q = p + 0.074 * (X * cos(a) + Z * sin(a))
    bead(q, 0.013, torso, hard)
    arc([p, q, q + 0.027 * Z], 0.004, torso, steel, 7, 5)
bead(p, 0.023, torso, rose)


# Reliquaries of last words, individually stoppered.
for s in sides:
    w = group(f"Phial.{s}")
    for i in range(4):
        a = s * (0.32 + 0.251 * i)
        p = root + 0.411 * sin(a) * X + 0.381 * cos(a) * F - 0.092 * sin(i * 7) * Z
        q = root + 0.36 * sin(a) * X + 0.312 * cos(a) * F + 0.186 * Z
        arc([q, q + 0.039 * F - 0.047 * Z, p + 0.056 * Z], 0.005, w, steel, 12)
        ring(q, 0.019 * X, 0.021 * Z, 0.004, w, hard, 12, 4)
        m = [teal, amber, pink, rose][i]
        oval(p, 0.033 * X, 0.034 * Y, 0.071 * Z, m, w, 13, 9)
        for j in sides:
            cinch(p + j * 0.051 * Z, w, 0.029, steel)
            post(
                p + 0.028 * j * X - 0.053 * Z,
                p + 0.028 * j * X + 0.056 * Z,
                0.003,
                w,
                hard,
                6,
            )
        post(p + 0.047 * Z, p + 0.083 * Z, 0.019, w, steel, 9)
        if i == 1:
            for j in range(2):
                y = p - 0.181 * Z - 0.121 * j * Z + 0.041 * F
                arc([p - 0.054 * Z, y, y - 0.073 * Z + 0.026 * F], 0.009, w, thread, 9)
                post(y, y + 0.019 * F, 0.029, w, lip, 14)
                ring(y + 0.017 * F, 0.023 * X, 0.021 * Z, 0.003, w, rose, 13, 4)
    hand = group(f"Hand.{s}")
    p = crook if s > 0 else seal
    oval(arms[s][2] + 0.029 * F, 0.054 * X, 0.058 * Y, 0.065 * Z, skin, hand, 17, 10)
    for j in range(4):
        q = p + 0.024 * (j - 1.5) * Z
        a = q - 0.041 * X + 0.012 * Y
        arc(
            [
                a,
                a + 0.043 * F,
                q + 0.045 * F,
                q + 0.032 * X + 0.032 * F,
                q + 0.038 * X - 0.011 * F,
            ],
            lambda t: 0.016 - 0.004 * t,
            hand,
            skin,
            11,
            6,
        )
        oval(
            q + 0.039 * X + 0.026 * F,
            0.004 * X,
            0.011 * Y,
            0.009 * Z,
            blush,
            hand,
            9,
            5,
        )
        if j == 2:
            ring(q + 0.044 * F, 0.018 * Y, 0.019 * Z, 0.005, hand, hard, 13, 5)
            oval(
                q + 0.063 * F,
                0.014 * X,
                0.009 * Y,
                0.014 * Z,
                teal if s < 0 else pink,
                hand,
                12,
                7,
            )
    arc(
        [
            p - 0.052 * X,
            p + 0.014 * X + 0.043 * Y + 0.017 * Z,
            p + 0.045 * X + 0.009 * Y + 0.023 * Z,
            p + 0.038 * X + 0.029 * F + 0.035 * Z,
        ],
        0.017,
        hand,
        skin,
        14,
    )
# Crozier and clapper.
w = group("Crozier")
p = crook - 1.19 * Z
q = crook + 0.327 * Z
post(p, q, 0.027, w, black, 17)
for j in range(11):
    y = p + 0.144 * j * Z
    post(y, y + 0.024 * Z, 0.036, w, steel, 11)
tube(
    lambda t: p.lerp(q, t) + 0.032 * (X * cos(t * 39) + F * sin(t * 39)),
    0.004,
    w,
    pink,
    96,
    5,
)


def curl(t):
    a = -pi * 0.82 + t * pi * 2.726
    r = 0.248 - 0.219 * t
    return crook + 0.127 * X + 0.532 * Z + r * (cos(a) * X + sin(a) * Z)


arc([q, q + 0.077 * Z, curl(0)], 0.026, w, steel, 12)
tube(curl, lambda t: 0.033 - 0.024 * t, w, black, 57, 8)
tube(lambda t: curl(t) + (0.035 - 0.025 * t) * F, 0.006, w, pink, 49, 5)
for i in range(14):
    t = i / 23
    p = curl(t)
    n = (p - (crook + 0.127 * X + 0.532 * Z)).normalized()
    arc(
        [p, p + 0.037 * n, p + 0.068 * n + 0.017 * F],
        lambda t: 0.014 - 0.013 * t,
        w,
        steel,
        6,
        6,
    )
    ring(p, 0.034 * F, 0.032 * n, 0.004, w, steel, 11, 4)
p = crook + 0.146 * X + 0.412 * Z
arc([curl(1), p + 0.042 * Z, p], 0.008, w, hard, 11)
w = group("Bell")
post(p, p - 0.093 * Z, 0.014, w, steel, 19, 0.046)
ring(p - 0.093 * Z, 0.047 * X, 0.047 * Y, 0.005, w, hard)
bead(p - 0.11 * Z, 0.013, w, hard)
# Suspended censer. The chain has a distinct hinge from the bowl,
# so the metalwork can lag behind his hand on the backswing.
w = group("Seal")
ring(seal, 0.029 * X, 0.026 * Z, 0.008, w, steel, 17, 6)
post(seal - 0.043 * Z, seal + 0.051 * Z, 0.021, w, black, 12)
w = group("Chain")
for j in range(3):
    a = j * tau / 3
    n = X * cos(a) + Y * sin(a)
    p = seal - 0.036 * Z
    q = bowl + 0.163 * n + 0.022 * Z
    d = (q - p).normalized()
    v = n.cross(d).normalized()
    for i in range(14):
        r = p.lerp(q, (i + 0.5) / 14)
        ring(
            r,
            0.027 * d,
            0.014 * (v if i % 2 else d.cross(v)),
            0.004,
            w,
            steel if i % 4 else teal,
            11,
            4,
        )
w = group("Censer")
oval(bowl, 0.139 * X, 0.139 * Y, 0.102 * Z, teal, w, 19, 11)
for i in range(14):
    n = X * cos(tau * i / 14) + Y * sin(tau * i / 14)
    arc(
        [
            bowl + 0.191 * Z,
            bowl + 0.123 * n + 0.127 * Z,
            bowl + 0.169 * n + 0.037 * Z,
            bowl + 0.149 * n - 0.091 * Z,
            bowl - 0.157 * Z,
        ],
        0.009,
        w,
        black,
        19,
        6,
    )
    for j in sides:
        p = bowl + 0.154 * n + 0.062 * j * Z
        ring(p, 0.031 * n.cross(Z), 0.026 * Z, 0.006, w, steel, 13, 5)
for z, r in [
    (-0.147, 0.041),
    (-0.103, 0.147),
    (-0.016, 0.164),
    (0.017, 0.169),
    (0.114, 0.139),
    (0.168, 0.064),
]:
    ring(bowl + z * Z, r * X, r * Y, 0.011, w, steel, 32, 6)
post(bowl - 0.123 * Z, bowl - 0.247 * Z, 0.043, w, steel, 13, 0.003)
post(bowl + 0.136 * Z, bowl + 0.214 * Z, 0.079, w, black, 16, 0.013)
painting.scale(480, 720)
painting.pack()
mesh.finish("Iven Coil • Confessor of the lower gallery")


counts = dict(Idle=143, Move=48, Attack=114, Hit=29, Victory=163, Yield=99)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    step = float(name == "Move")
    call = cue(1, 19, 26, 44)
    back = cue(15, 38, 44, 61)
    swing = cue(38, 59, 64, 89)
    strike = cue(47, 63, 68, 81)
    draw = cue(68, 84, 92, 112)
    hit = beat("Hit", 0, 0.184, 0.284, 0.713)
    check = beat("Hit", 0.21, 0.551, 0.607, 0.984)
    chant = beat("Victory", 0.031, 0.297, 0.663, 0.961)
    answer = beat("Victory", 0.371, 0.588, 0.776, 0.978)
    kneel = beat("Yield", 0.039, 0.82)
    bow = beat("Yield", 0.279, 0.931)
    w = sin(p)
    offset = V(
        (
            0.016 * w
            + 0.047 * step * cos(p)
            + 0.128 * back
            - 0.103 * swing
            + 0.074 * hit,
            -0.017 * w + 0.036 * back - 0.376 * swing + 0.103 * hit + 0.118 * kneel,
            -0.019
            - 0.017 * w
            - 0.051 * step
            - 0.033 * step * cos(2 * p)
            - 0.053 * call
            - 0.086 * swing
            - 0.074 * hit
            - 0.163 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.197 * cos(phase) * F + 0.094 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.196 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.057 - 0.034 * w - 0.178 * step - 0.194 * swing - 0.092 * kneel))
    turn = Q(
        Z,
        0.083 * w
        + 0.144 * step * sin(p)
        + 0.264 * call
        - 0.592 * back
        + 0.526 * swing
        - 0.209 * draw
        + 0.331 * hit
        - 0.112 * answer,
    ) @ Q(
        X,
        0.047 * w
        + 0.061 * step
        - 0.11 * back
        + 0.211 * swing
        - 0.17 * hit
        + 0.091 * check
        - 0.133 * chant
        + 0.331 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.104
            + 0.126 * cos(p)
            - 0.313 * call
            + 0.386 * back
            - 0.381 * swing
            + 0.213 * draw
            - 0.364 * hit
            - 0.351 * answer,
        )
        @ Q(
            X,
            -0.13
            + 0.056 * sin(2 * p)
            - 0.286 * call
            + 0.117 * back
            + 0.112 * swing
            - 0.214 * hit
            + 0.194 * check
            - 0.236 * chant
            + 0.238 * answer
            + 0.366 * bow,
        ),
    )
    key(
        "Choir",
        Q(
            X,
            0.053 * sin(3 * p)
            - 0.173 * call
            + 0.079 * back
            - 0.113 * swing
            + 0.116 * hit
            - 0.162 * chant
            + 0.089 * answer
            + 0.141 * bow,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(
                Y,
                0.163 * sin(2 * p + s)
                - 0.237 * call
                + 0.191 * swing
                - 0.291 * hit
                + 0.171 * chant,
            ),
        )
        key(
            f"Phial.{s}",
            Q(
                X,
                0.134 * cos(2 * p + s)
                + 0.21 * step * sin(p + s)
                - 0.313 * back
                + 0.337 * swing
                - 0.27 * draw
                + 0.313 * hit
                - 0.133 * chant
                + 0.24 * bow,
            )
            @ Q(Y, s * (0.067 * w + 0.219 * call - 0.149 * swing + 0.23 * hit)),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.034
                    + 0.014 * sin(p + s)
                    + 0.041 * step
                    + 0.083 * swing
                    + 0.087 * kneel
                ),
            )
            @ Q(X, 0.019 * cos(p + s) + 0.046 * step + 0.059 * swing - 0.016 * bow),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.034 * w
                    + 0.086 * call
                    + 0.06 * back
                    + 0.213 * swing
                    + 0.064 * draw
                    - 0.081 * hit
                    - 0.074 * chant,
                    -0.043 * w
                    + 0.159 * step * cos(p)
                    - 0.118 * call
                    - 0.096 * back
                    + 0.239 * swing
                    - 0.167 * chant
                    + 0.064 * bow,
                    0.053 * w
                    + 0.109 * step * max(0, cos(p))
                    + 0.196 * call
                    + 0.086 * back
                    + 0.137 * swing
                    + 0.166 * hit
                    + 0.267 * chant
                    - 0.026 * kneel,
                )
            )
            rot = Q(
                Y,
                0.037 * w
                + 0.13 * call
                - 0.29 * back
                + 0.284 * swing
                - 0.169 * draw
                + 0.204 * hit
                + 0.134 * chant
                - 0.199 * bow,
            ) @ Q(
                X,
                -0.051 * w
                - 0.187 * step
                - 0.184 * call
                + 0.221 * back
                - 0.231 * swing
                + 0.145 * hit
                + 0.157 * chant
                - 0.263 * bow,
            )
        else:
            move = V(
                (
                    0.053 * w
                    + 0.23 * call
                    - 0.264 * back
                    + 0.511 * swing
                    - 0.144 * draw
                    + 0.103 * hit
                    - 0.17 * chant
                    + 0.119 * bow,
                    0.036 * w
                    - 0.119 * step * cos(p)
                    - 0.127 * call
                    + 0.391 * back
                    - 0.587 * swing
                    - 0.071 * draw
                    + 0.123 * hit
                    - 0.217 * chant
                    - 0.17 * bow,
                    0.027 * w
                    + 0.413 * call
                    + 0.231 * back
                    + 0.324 * swing
                    + 0.131 * draw
                    + 0.31 * hit
                    + 0.567 * chant
                    + 0.129 * bow,
                )
            )
            rot = Q(
                X,
                0.06 * w
                - 0.153 * back
                - 0.219 * swing
                + 0.031 * draw
                - 0.136 * hit
                + 0.172 * bow,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.629 * X + 0.237 * Y - 0.338 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
    key("Crozier", Q())
    key(
        "Bell",
        Q(
            X,
            0.224 * w
            + 0.419 * step * cos(p)
            + 0.611 * call
            - 0.587 * back
            + 0.378 * swing
            - 0.411 * draw
            + 0.523 * hit
            + 0.324 * answer
            + 0.301 * bow,
        ),
    )
    key("Seal", Q())
    key(
        "Chain",
        Q(
            X,
            0.091 * cos(p)
            + 0.247 * step * sin(p)
            + 0.203 * call
            + 0.91 * back
            - 1.341 * strike
            + 0.519 * draw
            + 0.493 * hit
            - 0.354 * chant
            + 0.278 * answer
            - 0.311 * bow,
        )
        @ Q(
            Y,
            0.085 * w
            + 0.186 * call
            + 0.485 * back
            - 0.236 * strike
            - 0.364 * draw
            + 0.331 * hit
            + 0.173 * chant,
        ),
    )
    key(
        "Censer",
        Q(
            X,
            0.093 * sin(2 * p)
            + 0.161 * step
            - 0.14 * call
            - 0.237 * back
            - 0.199 * strike
            + 0.313 * draw
            - 0.234 * hit
            + 0.267 * chant
            - 0.281 * answer
            + 0.161 * bow,
        ),
    )


bake(rig, tuple(counts.values()), pose)
