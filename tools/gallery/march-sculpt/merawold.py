"""Mera Wold • Keeper of Borrowed Sight. Blender 4.3 -- model.glb."""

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
    "Mera Wold", bpy.data.armatures.new("Warden Reed")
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
rng = random.Random(557149)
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
    elbow = V((s * 0.347, -0.024, 1.334))
    wrist = V((-0.408, -0.148, 1.075)) if s < 0 else V((0.398, -0.154, 1.062))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

lens = V((0.146, -0.239, 1.372))
joint("Lens", lens, lens - 0.537 * Z, "Root")
joint("Lamp", V((-0.217, -0.178, 1.367)), V((-0.229, -0.194, 1.001)), "Root")
joint(
    "Braid",
    head - 0.097 * X + 0.031 * F,
    head - 0.158 * X + 0.163 * F - 0.372 * Z,
    "Head",
)
reedbase = V((0.288, -0.017, 1.689))
joint("Screen", reedbase, reedbase - 0.531 * Z, "Chest")
for i in range(4):
    joint(f"Reed.{i}", reedbase - 0.136 * Z, reedbase - 0.393 * Z, "Screen")
# A reflection counted as a second borrower. Offset it by a timber
# spacing. Its head and arms follow with a separate delayed pose.
span = V((0.447, 0.556, -0.084))
joint("Borrower", chest + span, head + span, "Root")
joint("Echo", head + span, head + span + 0.138 * Z, "Borrower")
for s in sides:
    a, k, b = arms[s]
    joint(f"EchoArm.{s}", a + span, k + span, "Borrower")
    joint(f"EchoPalm.{s}", k + span, b + span, f"EchoArm.{s}")


mesh.sculpt()
panel = mesh.front = paint(
    "Peat raincloth",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-mera_wold_keeper_borrowed_sight.webp",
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
    return (x / 651, 1 - y / 1000)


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


skin = finish("Hands", (0.286, 0.164, 0.132))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.031, 0.026, 0.023))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.00047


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


# Adapt the Reed Sisters face loft to the keeper’s sharp cheekbones and short jaw.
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
        + 39 * g(x, z + 38, 27, 52)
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
        f += 1.11 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.39 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.25 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Mera. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.64, 0.499, 0.387]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 291 + 0.193 * x - 0.003 * z
py = 53 - 0.194 * z + 0.004 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.571 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Mera • weathered cheeks", width=W, height=D)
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


grid(126, 141, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.198 * Z, 0.059 * X, 0.073 * Y, 0.168 * Z, skin, torso, 26, 17)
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
                        (0.118 + tint, 0.138 + tint, 0.101 + tint)
                        if r <= 16
                        else (0.646, 0.532, 0.397)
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
        z = 37 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 2.9 * abs(2 * u - 1) ** 2
        + 2.4 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.446, 0.224, 0.196]) + grad * np.array(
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
ash = finish("Smoked wool", (0.041, 0.03, 0.024))
hemp = finish("Waxed cotton", (0.072, 0.05, 0.034))
cloud = finish("Silver wave", (0.212, 0.189, 0.166))
shadow = finish("Natural umber", (0.021, 0.015, 0.013))
sleet = finish("Silvered roots", (0.112, 0.091, 0.074))


# A swept crown with a part right of centre. Build each lock as an
# elliptic curl with secondary strands following its whorl.
def base(t, v):
    a = v * tau
    u = t * (1.021 + 1.398 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.117 * sin(a) * sin(u),
            0.017 - 0.14 * cos(a) * sin(u),
            0.152 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(244 + 8 * sin(tau * v), 54 + 12 * t)),
    panel,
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
    for k in range(3):
        ang = tau * k / 3
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            19,
            3,
        )


# Rain-tossed temple waves. A single braid falls across the left
# side of the scarf, bound midway by the silver tally rings.
for s in sides:
    for i in range(17):
        f = i / 16
        pts = []
        for j in range(19):
            t = j / 18
            a = 0.273 + f * 2.671 + 0.724 * t + 0.171 * sin(15 * t + f * 9 + s)
            b = 0.126 + 2.27 * t
            pts.append(
                head
                + V(
                    (
                        s * (0.119 + 0.012 * sin(23 * t + i)) * sin(a) * sin(b)
                        + 0.012 * (1 - t)
                        + 0.011 * sin(13 * t + i),
                        0.018
                        - (0.128 + 0.012 * sin(i * 7)) * cos(a) * sin(b)
                        + 0.036 * t,
                        0.147 * cos(b) - 0.059 * t + 0.009 * sin(i * 2 + 9 * t),
                    )
                )
            )
        lock(
            pts,
            0.013,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.597) * 2.34)),
            i % 7 == 2,
            14.21,
        )
    q = head + V((s * 0.098, -0.015, -0.026))
    oval(q, 0.021 * X, 0.021 * Y, 0.041 * Z, skin, H, 17, 11)
    oval(q + s * 0.017 * X, 0.006 * X, 0.012 * Y, 0.026 * Z, blush, H, 13, 9)
    arc(
        [
            q - 0.024 * Z - 0.006 * Y,
            q + 0.017 * s * X + 0.018 * Y + 0.016 * Z,
            q + 0.016 * s * X + 0.032 * Z,
            q + 0.018 * s * X - 0.017 * Y + 0.018 * Z,
            q + 0.012 * s * X - 0.017 * Y - 0.006 * Z,
        ],
        0.004,
        H,
        skin,
        18,
        6,
    )
    for j in range(4):
        pts = [
            head
            + V((s * x + 0.002 * sin(j + i), y + 0.002 * j, z + 0.005 * cos(j + i)))
            for i, (x, y, z) in enumerate(
                [
                    (0.021, -0.093, 0.113),
                    (0.044, -0.112, 0.104),
                    (0.071, -0.101, 0.078),
                    (0.089, -0.081, 0.047),
                    (0.091, -0.07, 0.013),
                    (0.097, -0.067, -0.016),
                    (0.09, -0.072, -0.061),
                    (0.096, -0.064, -0.094),
                    (0.087, -0.059, -0.164),
                ]
            )
        ]
        lock(
            pts,
            0.0046,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.411) * 2)),
            j == 3,
            5.351,
        )
    for j in range(2):
        pts = [
            head + V((s * x, y + 0.003 * j, z))
            for x, y, z in [
                (0.044, -0.107, 0.111),
                (0.089, -0.09, 0.047),
                (0.104, -0.052, 0.02),
                (0.108, -0.018, 0.023),
                (0.114, 0.026, -0.008),
                (0.101, 0.051, -0.067),
                (0.11, 0.026, -0.116),
            ]
        ]
        lock(pts, 0.005, H, False, 9.41)
for i in range(8):
    pts = [
        head + V((x - 0.007 * sin(i * 0.742), y + 0.002 * i, z + 0.004 * sin(i + j)))
        for j, (x, y, z) in enumerate(
            [
                (-0.081, 0.016, 0.069),
                (-0.059, -0.015, 0.102),
                (-0.021, -0.019, 0.147),
                (0.017, -0.067, 0.137),
                (0.024, -0.121, 0.108),
                (0.032, -0.123, 0.098),
            ]
        )
    ]
    lock(pts, 0.0045, H, i == 3, 6.316)
w = group("Braid")
strands = [
    head + V(x)
    for x in [
        (-0.093, -0.009, -0.044),
        (-0.123, -0.072, -0.148),
        (-0.142, -0.162, -0.234),
        (-0.116, -0.209, -0.339),
        (-0.156, -0.233, -0.477),
    ]
]
for i in range(3):
    pts = [
        path(strands, t)
        + 0.011 * (cos(45 * t + i * tau / 3) * X + sin(45 * t + i * tau / 3) * Y)
        for t in [j / 52 for j in range(53)]
    ]
    lock(pts, 0.011, w, i == 1, 44)
for t in [0.156, 0.231, 0.641, 0.864]:
    ring(path(strands, t), 0.022 * X, 0.022 * Y, 0.005, w, brass, 18)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.226, 0.17, 0.904),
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
        uv(278 + 16 * sin(tau * v), 392 - 137 * u),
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


hide = finish("Waxed leather", (0.053, 0.029, 0.018), 0.124, 0.632)
boot = finish("Peat boots", (0.039, 0.028, 0.022), 0.147, 0.614)
steel = finish("Worn pewter", (0.194, 0.166, 0.133), 0.762, 0.346)
blue = finish("Water mirrors", (0.027, 0.036, 0.057), 0.661, 0.291)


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


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.126, 0.143, 0.128, 0.126, 0.095, 0.082, 0.078, 0.067, 0.059],
        lambda u, v: uv(392 + 16 * sin(v * tau), 739 + 192 * u),
    )
    oval(h - 0.066 * Y - 0.046 * Z, 0.078 * X, 0.159 * Y, 0.063 * Z, boot, shoe, 22, 13)
    oval(h - 0.072 * Y - 0.097 * Z, 0.082 * X, 0.169 * Y, 0.014 * Z, hide, shoe, 28, 14)
    oval(h - 0.169 * Y - 0.053 * Z, 0.078 * X, 0.08 * Y, 0.046 * Z, hide, shoe, 19, 11)
    for j in range(3):
        ring(
            h - (0.038 + 0.036 * j) * Y - 0.046 * Z,
            X * 0.076,
            Z * 0.054,
            0.009,
            shoe,
            hide,
        )
    stitch(
        lambda t: h
        - 0.154 * Y
        + 0.073 * X * cos(pi * t)
        - 0.086 * Y * sin(pi * t)
        - 0.043 * Z,
        shoe,
        linen,
        13,
        0.0015,
    )
    for j in range(4):
        p = h.lerp(k, 0.067 + j * 0.117)
        ring(
            p,
            X * (0.069 + j * 0.006),
            Y * (0.071 + j * 0.006),
            0.012,
            shin,
            hide,
            21,
            6,
        )
        ring(p + 0.077 * s * X, 0.019 * Y, 0.016 * Z, 0.004, shin, brass, 12, 5)
        bead(p + 0.083 * s * X, 0.005, shin, steel)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    arm, aw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.088, 0.112, 0.126, 0.118, 0.089, 0.079, 0.061, 0.042, 0.036],
        lambda t, v: uv(179 - 74 * t + 8 * sin(v * tau), 274 + 216 * t),
    )
    for i in range(5):
        u = 0.491 + i * 0.083
        tube(
            lambda v: arm(u + 0.026 * sin(v * tau * 3), v),
            0.011,
            aw(u),
            panel,
            19,
            6,
            sampled(116, 384, 11, 19),
        )
    textile(a, 0.104 * X, 0.107 * Y, 0.083 * Z, group(upper), (218, 206))
    # Three separate mantle leaves. The right shoulder is gathered
    # into the reed pack, leaving the lower hinge free.
    for j in range(3):

        def mantle(t, v):
            a = s * (0.233 + 2.931 * v)
            r = (
                0.124
                + t * (0.347 - 0.066 * j)
                + 0.019 * sin(a * 15 + 3 * t)
                + 0.009 * cos(29 * a - 4 * t)
            )
            w = mix("Chest", upper, (0.974 - 0.156 * j) * ease(t) * sin(a) ** 4)
            p = V(
                (
                    r * sin(a),
                    -0.011 - (0.141 + 0.157 * t - 0.027 * j * t) * cos(a),
                    1.816
                    - (0.694 - 0.216 * j) * t
                    + 0.057 * sin(a * 7) * t**4
                    + 0.016 * sin(a * 11) * t**7
                    + 0.015 * j * t,
                )
            )
            return p, w, uv(220 - 58 * t + 16 * sin(7 * v), 201 + 74 * t + 16 * v)

        grid(18, 42, mantle, panel, s > 0)
        tube(lambda t: mantle(1, t)[0], 0.004, lambda t: mantle(1, t)[1], ash, 38, 5)
    for j in range(2):

        def tail(t, v):
            a = s * (
                (0.516 if j == 1 else 0.164) + v * (pi - (0.513 if j == 1 else 0.161))
            )
            r = (
                0.244
                + (0.161 + 0.073 * j) * t
                + 0.025 * sin(13 * a + 2 * t)
                + 0.011 * sin(27 * a - t)
            )
            p = V(
                (
                    r * sin(a),
                    0.015 - r * (0.818 - 0.091 * j) * cos(a) + 0.127 * t,
                    1.371
                    - (1.057 + 0.041 * j) * t
                    + t**4
                    * (
                        0.063 * sin(a * 14)
                        + 0.031 * sin(a * 31)
                        + 0.094 * j
                        + 0.131 * sin(a) ** 2
                    ),
                )
            )
            return (
                p,
                mix("Root", f"Tail.{s}", ease(2 * t)),
                uv(166 + 21 * sin(a), 581 + 177 * t),
            )

        grid(27, 44, tail, panel, s < 0)
        for i in range(9):
            q, w, u = tail(0.967, 0.061 + i * 0.024)
            arc(
                [
                    q,
                    q + 0.024 * s * X - 0.06 * Z,
                    q + 0.033 * s * X - rand(0.083, 0.156) * Z,
                ],
                0.003,
                w,
                straw,
                8,
                4,
            )
for i in range(4):
    pts = [
        V((-0.23, -0.014, 1.67 + 0.027 * i)),
        V((-0.147, -0.169, 1.512 + 0.056 * i)),
        V((-0.066, -0.216, 1.467 + 0.077 * i)),
        V((0.116, -0.192, 1.587 + 0.037 * i)),
        V((0.184, -0.097, 1.716 + 0.029 * i)),
        V((0.187, 0.084, 1.754 + 0.016 * i)),
        V((0.06, 0.158, 1.721 + 0.024 * i)),
        V((-0.193, 0.101, 1.71 + 0.023 * i)),
        V((-0.231, -0.019, 1.676 + 0.021 * i)),
    ]
    arc(pts, 0.052 - 0.004 * i, torso, panel, 39, 8, sampled(251, 163 + 8 * i, 22, 18))
p = V((0.154, -0.209, 1.681))
ring(p, 0.037 * X, 0.037 * Z, 0.007, torso, brass, 19)
post(p + 0.027 * X + 0.044 * Z, p - 0.026 * X - 0.108 * Z, 0.006, torso, gold, 8)


def tabard(t, v):
    return (
        V(
            (
                (v - 0.5) * (0.397 + 0.114 * t),
                -0.207 - 0.108 * t - 0.016 * sin(24 * v + t * 3),
                1.236
                - 0.778 * t
                + 0.034 * sin(v * 16) * t**4
                - 0.092 * sin(v * 11) ** 2 * t**5,
            )
        ),
        group("Hem"),
        uv(217 + 123 * v, 424 + 303 * t),
    )


grid(38, 42, tabard, panel)
for v in [0.119, 0.488]:
    tube(lambda t: tabard(t, v)[0] + 0.009 * F, 0.004, group("Hem"), linen, 29, 5)
for j in range(4):
    p = root + 0.023 * F + (0.148 + 0.038 * j) * Z
    tube(
        lambda t: p
        + 0.231 * X * sin(t * tau)
        + 0.19 * Y * cos(t * tau)
        + 0.021 * Z * sin(t * tau * 2 + j),
        0.023,
        waist,
        panel,
        41,
        6,
        sampled(242, 323, 28, 23),
    )


for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2] - 0.04 * Z
    oval(p, 0.041 * X, 0.034 * Y, 0.073 * Z, skin, w, 18, 11)
    for i in range(4):
        q = p - 0.048 * Z + 0.017 * s * (i - 1.5) * X
        r = q + (0.071 - 0.008 * abs(i - 1.5)) * (-Z - 0.283 * s * X)
        arc(
            [q, q - 0.032 * Z + 0.009 * F, r, r - 0.012 * Y - 0.016 * s * X],
            lambda t: 0.012 - 0.004 * t,
            w,
            skin,
            14,
            8,
        )
        oval(r + 0.008 * F, 0.006 * X, 0.004 * Y, 0.011 * Z, blush, w, 8, 5)
    arc(
        [
            p - 0.022 * s * X,
            p - 0.036 * s * X + 0.017 * F - 0.013 * Z,
            p - 0.061 * s * X + 0.014 * F - 0.039 * Z,
            p - 0.058 * s * X - 0.062 * Z,
        ],
        0.014,
        w,
        skin,
        13,
    )
# Water mirrors. Each disk is a separate convex shell, painted with
# its own original reflection. Four little brass claws pin the rim.
w = group("Lens")
p = lens
arc(
    [
        V((0.031, -0.226, 1.401)),
        p,
        p + 0.031 * X - 0.389 * Z,
        p + 0.094 * X - 0.588 * Z,
    ],
    0.008,
    w,
    brass,
    31,
)
for j, (dx, dz, r, tx, ty) in enumerate(
    [
        (-0.01, -0.091, 0.074, 353, 389),
        (-0.032, -0.286, 0.101, 343, 465),
        (0.061, -0.453, 0.072, 393, 536),
    ]
):
    q = lens + V((dx, -0.056 - 0.067 * j, dz))
    arc(
        [q + 0.82 * r * Z, q + r * Z + 0.013 * Y, q + 0.087 * Y + r * Z],
        0.009,
        w,
        brass,
        9,
    )
    ring(q + 1.179 * r * Z, 0.016 * X, 0.023 * Z, 0.005, w, gold, 13, 5)
    post(q + 0.019 * Y, q, r, w, steel, 29)
    ring(q, r * X, r * Z, 0.009, w, brass, 27, 5)

    def mirror(u, v):
        t = tau * v
        span = sin(u * pi / 2)
        return (
            q + r * span * (X * cos(t) + Z * sin(t)) + 0.021 * cos(u * pi / 2) * F,
            w,
            uv(tx + span * r * 309 * cos(t), ty - span * r * 309 * sin(t)),
        )

    grid(11, 31, mirror, panel, True)
    ring(q + 0.008 * F, 0.922 * r * X, 0.922 * r * Z, 0.003, w, pearl, 31, 4)
    for k in range(4):
        a = tau * k / 4 + 0.12
        d = cos(a) * X + sin(a) * Z
        post(
            q + 0.877 * r * d + 0.011 * F,
            q + 1.143 * r * d + 0.011 * F,
            0.009,
            w,
            brass,
            6,
        )
        bead(q + r * d + 0.021 * F, 0.007, w, gold)
w = group("Lamp")
p = V((-0.224, -0.229, 1.189))
for i in range(7):
    ring(
        p - 0.03 * i * Z, 0.013 * (X if i % 2 else Y), 0.021 * Z, 0.003, w, brass, 12, 4
    )
p -= 0.252 * Z
post(p + 0.081 * Z, p - 0.056 * Z, 0.027, w, brass, 17, 0.053)
for i in [0, 1, 2]:
    ring(
        p + (0.024 - 0.037 * i) * Z,
        (0.043 + 0.006 * i) * X,
        (0.043 + 0.006 * i) * Y,
        0.005,
        w,
        gold,
        17,
    )
    for j in range(7):
        a = j * 0.449
        bead(
            p + 0.042 * X * cos(a) + 0.042 * F * sin(a) + (0.033 - i * 0.034) * Z,
            0.004,
            w,
            jet,
        )
# The folded reed screen has four leaves, each three rods wide.
# A cross-body strap passes under both brass hinges.
p = reedbase
w = group("Screen")
arc(
    [
        V((-0.139, -0.203, 1.254)),
        V((0.035, -0.216, 1.382)),
        V((0.178, -0.237, 1.623)),
        p + 0.026 * Z,
        V((0.147, 0.186, 1.638)),
        V((-0.193, 0.168, 1.304)),
    ],
    0.019,
    torso,
    hide,
    31,
    7,
)
for i in range(4):
    w = group(f"Reed.{i}")
    for j in range(3):
        u = i * 3 + j
        x = 0.033 * i + 0.011 * j
        q = p + V((x, 0.011 * sin(7 * u), 0.131 + rand(-0.013, 0.022)))
        post(
            q, q + 0.054 * X - 0.651 * Z, 0.0078, w, rng.choice([wood, floss, brass]), 8
        )
        for z in [0.061, 0.313, 0.578]:
            ring(
                q + 0.079 * X * z - z * Z, 0.009 * X, 0.009 * Y, 0.002, w, copper, 8, 4
            )
w = group("Screen")
for z in [0.117, 0.394]:
    q = p + 0.083 * X - 0.037 * Y - z * Z
    post(q - 0.059 * X, q + 0.062 * X, 0.021, w, hide, 11)
    post(q, q + 0.024 * F, 0.027, w, brass, 9)
    bead(q + 0.029 * F, 0.009, w, steel)
# A pale second figure, with its own hood, hands and silhouette.
fog = finish("Borrowed outline", (0.028, 0.062, 0.077), 0.016, 0.831, 0.036)
fog.use_nodes = True
fog.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.332
fog.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.028,
    0.062,
    0.077,
    1,
)
fog.surface_render_method = "BLENDED"
w = group("Borrower")


def drape(t, v):
    r, z = profile(
        [
            (0.029, 1.817),
            (0.208, 1.706),
            (0.288, 1.587),
            (0.231, 1.347),
            (0.219, 1.225),
            (0.314, 0.927),
            (0.387, 0.462),
            (0.411, 0.431),
        ],
        t,
    )
    a = v * tau
    r += 0.021 * sin(13 * a + 0.38 * t)
    return (
        span
        + V(
            (r * sin(a), -0.74 * r * cos(a) + 0.137 * t, z + 0.091 * sin(a * 11) * t**6)
        ),
        w,
        (t, v),
    )


grid(32, 37, drape, fog)
q = head + span
oval(q, 0.119 * X, 0.127 * Y, 0.157 * Z, fog, group("Echo"), 21, 14)
oval(
    q + 0.063 * Y + 0.024 * Z,
    0.139 * X,
    0.129 * Y,
    0.164 * Z,
    fog,
    group("Echo"),
    17,
    11,
)
for s in sides:
    a, k, b = arms[s]
    arc(
        [a + span, k + span, b + span, b + span - 0.121 * Z + 0.023 * s * X],
        lambda t: 0.11 - 0.067 * t,
        lambda t: mix(f"EchoArm.{s}", f"EchoPalm.{s}", ease((t - 0.163) * 2.61)),
        fog,
        21,
        10,
    )
    q = reedbase + span + 0.017 * s * X
    post(q, q - 0.558 * Z, 0.021, w, fog, 8)
mesh.finish("Mera Wold • Keeper of Borrowed Sight")


counts = dict(Idle=125, Move=44, Attack=108, Hit=33, Victory=126, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 108, b / 108, c / 108, d / 108)

    step = float(name == "Move")
    brace = cue(1, 21, 27, 43)
    lift = cue(17, 34, 44, 59)
    show = cue(44, 61, 63, 84)
    settle = cue(62, 76, 83, 99)
    hit = beat("Hit", 0, 0.228, 0.287, 0.782)
    back = beat("Hit", 0.253, 0.591, 0.621, 0.978)
    salute = beat("Victory", 0.035, 0.339, 0.572, 0.924)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.088 * lift
            - 0.061 * show
            - 0.083 * hit,
            -0.012 * breath
            + 0.053 * brace
            - 0.421 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.061 * show
            - 0.081 * hit
            - 0.105 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.201 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.296)))
    key(
        "Lens",
        Q(
            Y,
            -0.074 * breath
            + 0.129 * step * sin(p)
            - 0.146 * lift
            + 0.246 * show
            - 0.141 * settle
            + 0.287 * hit,
        )
        @ Q(
            X,
            -0.081
            - 0.081 * breath
            - 0.177 * step
            + 0.271 * lift
            - 1.469 * show
            + 0.209 * settle
            - 0.46 * hit
            - 0.629 * salute,
        ),
    )
    key(
        "Lamp",
        Q(
            Y,
            0.143 * sin(2 * p)
            - 0.217 * step * cos(p)
            + 0.178 * brace
            - 0.398 * lift
            + 0.511 * show
            - 0.413 * hit
            + 0.241 * search,
        ),
    )
    key(
        "Braid",
        Q(Y, -0.143 * breath - 0.181 * step - 0.316 * lift + 0.321 * show + 0.416 * hit)
        @ Q(X, 0.039 * breath + 0.067 * step - 0.188 * show - 0.269 * salute),
    )
    key(
        "Screen",
        Q(
            Y,
            -0.026 * breath
            - 0.069 * step
            + 0.042 * lift
            - 0.173 * show
            - 0.161 * hit
            - 0.271 * salute,
        ),
    )
    for j in range(4):
        key(
            f"Reed.{j}",
            Q(
                Y,
                j
                * (
                    -0.009
                    - 0.009 * breath
                    - 0.011 * step
                    - 0.123 * lift
                    - 0.031 * show
                    - 0.112 * salute
                    - 0.034 * hit
                ),
            ),
        )
    for s in sides:
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.051
                    + 0.028 * sin(p + s)
                    + 0.067 * step
                    + 0.141 * show
                    + 0.093 * kneel
                    + 0.058 * hit
                ),
            )
            @ Q(X, 0.041 * cos(p + s) + 0.117 * step + 0.169 * show + 0.111 * kneel),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.099 * sin(2 * p + s) - 0.099 * hit + 0.196 * show + 0.089 * step)
            @ Q(Y, 0.069 * cos(p + s)),
        )
    # The silhouette owes the same gestures as the keeper, paid
    # eight frames later. Sample the continuous clip with a delay so
    # the gait stays periodic at the seam.
    for ghost in (False, True):
        if ghost:
            delay = 8 / counts[name]
            now = (
                (t - delay) % 1
                if name in ("Idle", "Move", "Attack", "Hit")
                else max(0, t - delay)
            )
            if name == "Yield":
                now = min(1, now / (1 - delay))
            p = tau * now
            breath = sin(p)

            def later(start, end):
                return ease((now - start) / (end - start))

            def paid(action, a, b, c=1, d=2):
                return (later(a, b) - later(c, d)) if name == action else 0

            def late(a, b, c, d):
                return paid("Attack", a / 108, b / 108, c / 108, d / 108)

            brace = late(1, 21, 27, 43)
            lift = late(17, 34, 44, 59)
            show = late(44, 61, 63, 84)
            settle = late(62, 76, 83, 99)
            hit = paid("Hit", 0, 0.228, 0.287, 0.718)
            back = paid("Hit", 0.253, 0.591, 0.621, 0.753)
            salute = paid("Victory", 0.035, 0.339, 0.572, 0.924)
            search = paid("Victory", 0.303, 0.523, 0.725, 0.935)
        turn = Q(
            Z,
            -0.081 * breath
            + 0.204 * step * sin(p)
            + 0.364 * brace
            - 0.644 * lift
            + 0.51 * show
            - 0.239 * settle
            - 0.276 * hit
            - 0.291 * salute,
        ) @ Q(
            X,
            0.033 * breath
            + 0.156 * step
            - 0.136 * lift
            + 0.278 * show
            - 0.263 * hit
            + 0.085 * back
            + 0.346 * kneel,
        )
        shift = (
            0.091 * X * breath
            + 0.056 * Y * step * cos(p)
            + 0.571 * Y * lift
            - 0.327 * Y * show
            + 0.131 * Z * show
            if ghost
            else V((0, 0, 0))
        )
        key("Borrower" if ghost else "Chest", turn, shift)
        gaze = Q(
            Z,
            0.037
            + 0.167 * breath
            - 0.471 * brace
            + 0.763 * lift
            - 0.437 * show
            + 0.217 * settle
            + 0.477 * search
            + 0.364 * hit,
        ) @ Q(
            X,
            -0.187
            + 0.063 * sin(2 * p)
            + 0.247 * brace
            + 0.121 * lift
            - 0.097 * show
            - 0.171 * hit
            + 0.193 * back
            - 0.211 * salute
            + 0.423 * bow,
        )
        key("Echo" if ghost else "Head", gaze)
        for s, (a, k, h) in arms.items():
            start = chest + turn @ (a - chest)
            if s > 0:
                move = V(
                    (
                        0.021 * breath
                        + 0.111 * brace
                        + 0.101 * lift
                        - 0.249 * show
                        + 0.098 * settle
                        - 0.123 * hit
                        - 0.112 * bow,
                        0.166 * step * cos(p)
                        - 0.041 * breath
                        - 0.427 * show
                        + 0.161 * lift
                        - 0.145 * brace
                        + 0.093 * hit,
                        0.024 * sin(p)
                        + 0.026 * step
                        + 0.179 * brace
                        + 0.367 * lift
                        + 0.418 * show
                        + 0.144 * settle
                        + 0.542 * salute
                        - 0.031 * bow,
                    )
                )
                rot = Q(
                    X,
                    -0.129 * breath
                    - 0.261 * brace
                    - 0.429 * lift
                    - 1.911 * show
                    + 0.161 * hit
                    - 1.719 * salute,
                )
            else:
                move = V(
                    (
                        0.316 * brace
                        + 0.171 * lift
                        - 0.217 * show
                        + 0.066 * settle
                        + 0.074 * bow,
                        -0.175 * step * cos(p)
                        + 0.067 * breath
                        + 0.198 * show
                        - 0.174 * lift
                        - 0.168 * brace
                        - 0.171 * bow
                        - 0.213 * salute,
                        0.018 * breath
                        + 0.517 * brace
                        + 0.211 * lift
                        + 0.196 * show
                        + 0.121 * settle
                        + 0.616 * salute
                        + 0.051 * bow
                        + 0.282 * hit,
                    )
                )
                rot = Q(
                    Y,
                    0.141 * breath
                    - 0.239 * step
                    - 0.357 * lift
                    + 0.337 * show
                    + 0.116 * hit,
                ) @ Q(
                    X,
                    -0.107
                    - 2.127 * brace
                    - 0.931 * lift
                    - 0.483 * hit
                    - 1.648 * salute,
                )
            target = h + move
            delta = target - start
            target -= delta.normalized() * max(
                0, delta.length - (a - k).length - (h - k).length + 0.002
            )
            top, bottom, slide = solve(
                a, k, h, start, target, s * 0.627 * X + 0.267 * Y - 0.254 * Z
            )
            key(("EchoArm." if ghost else "Arm.") + str(s), turn.inverted() @ top)
            key(
                ("EchoPalm." if ghost else "Forearm.") + str(s), top.inverted() @ bottom
            )
            if not ghost:
                key(f"Hand.{s}", rot, target - h)


bake(rig, tuple(counts.values()), pose)
