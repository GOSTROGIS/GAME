"""Sister Calve • Mistress of the Unlit Hospice. Blender 4.3 -- model.glb."""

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
    "Sister Calve", bpy.data.armatures.new("Hearthmere")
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
rng = random.Random(88391)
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
    shoulder = V((s * 0.219, 0, 1.656))
    elbow = V((s * 0.342, -0.013, 1.372))
    wrist = V((-0.431, -0.171, 1.096)) if s < 0 else V((0.439, -0.228, 1.143))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

pivot = arms[1][2] + 0.053 * F - 0.064 * Z
handle = arms[-1][2] + 0.044 * F - 0.059 * Z
joint("Pans", pivot, pivot - 0.251 * Z, "Hand.1")
joint("Case", handle, handle - 0.36 * Z, "Hand.-1")
joint("Tie", root + 0.177 * Y, root + 0.185 * Y - 0.228 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Hospice canvas",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/sister-calve-unlit-hospice-v1.png",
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
    return (x / 1024, 1 - y / 1536)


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


skin = finish("Hands", (0.331, 0.182, 0.124))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.021, 0.014, 0.012))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000513


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 59, -129, 74),
    (-242, 111, -96, 112),
    (-207, 141, -66, 149),
    (-173, 152, -39, 175),
    (-121, 159, -21, 195),
    (-79, 183, -4, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the physician’s high, weathered cheekbones and long jaw.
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
        + 35 * g(x, z + 38, 27, 52)
        + 36 * g(x, z + 85, 35, 34)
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


# Fit a separate complexion atlas to Calve. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.696, 0.521, 0.411]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 539 + 0.292 * x - 0.012 * z
py = 124 - 0.298 * z + 0.032 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.42 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Calve • weathered cheeks", width=W, height=D)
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
                        (0.241 + tint, 0.111 + tint, 0.041 + tint)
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
        z = 39 + 17 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    x = 161 * (u - 0.5)
    z = (
        -160
        - 2.9 * abs(2 * u - 1) ** 2
        + 2.8 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((5 if k else -5) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((18 if k else -23) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.493, 0.286, 0.217]) + grad * np.array(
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
cloud = finish("Silver wave", (0.111, 0.081, 0.049))
shadow = finish("Natural umber", (0.011, 0.007, 0.006))
sleet = finish("Silvered roots", (0.061, 0.043, 0.032))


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
    lambda t, v: (base(t, v), H, uv(473 + 7 * sin(tau * v), 69 + 12 * t)),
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


# Pull the crown towards an off-centre low knot. The temple sweeps
# over the top of the pinna and leaves the lower ear uncovered.
bun = head + V((-0.026, 0.148, -0.057))
oval(bun, 0.083 * X, 0.077 * Y, 0.067 * Z, hair, H, 21, 14)
for i in range(15):
    a = tau * i / 15
    d = X * cos(a) + Z * sin(a)
    pts = []
    for j in range(17):
        u = j / 16
        k = a + u * 2.453
        pts.append(
            bun
            + (0.069 + 0.006 * sin(17 * u)) * sin(pi * u) * (cos(k) * X + sin(k) * Z)
            + (0.092 * cos(pi * u) + 0.006) * Y
        )
    lock(pts, 0.014, H, i % 7 == 1, 7)
for s in sides:
    for i in range(17):
        f = i / 16
        pts = []
        for j in range(19):
            t = j / 18
            a = (
                (-0.112 + 0.116 * f)
                + t * (3.117 - 0.091 * f)
                + 0.071 * sin(13 * t + 1.5 * f + s)
            )
            b = 0.029 + 0.951 * (1 - f) + (0.36 + 0.981 * f) * t
            p = head + V(
                (
                    s * (0.117 + 0.012 * sin(19 * t + i * 0.711)) * sin(a) * sin(b)
                    - 0.007 * (1 - t),
                    0.017 - 0.148 * cos(a) * sin(b),
                    0.154 * cos(b) + 0.011 * cos(15 * t + 0.718 * i + 0.87 * s),
                )
            )
            pts.append(p.lerp(bun, ease((t - 0.701) / 0.299)))
        lock(pts, 0.012, H, i in [1, 13], 11.1)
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
        lock(pts, 0.006, H, False, 8.931)
# Flyaways hang off one side of the part. Fine folds beneath the eyes
# mark the patient's side lamp rather than a dark disc on the cheek.
for s in sides:
    for i in range(7):
        p = facepos(s * (36 + 12 * i), -23 - 7 * sin(i * 0.536), 0.81)
        arc(
            [p, p + 0.0025 * s * X - 0.001 * Z, p + 0.004 * s * X - 0.0014 * Z],
            0.00032,
            H,
            blush,
            4,
            4,
        )
    for i in range(5):
        pts = [
            head
            + V(
                (
                    s * x + 0.0035 * sin(j + i),
                    y + 0.0017 * i,
                    z + 0.0028 * cos(j + 0.984 * i),
                )
            )
            for j, (x, y, z) in enumerate(
                [
                    (-0.009, -0.063, 0.142),
                    (0.007, -0.099, 0.123),
                    (0.031, -0.118, 0.108),
                    (0.043, -0.121, 0.083),
                    (0.069, -0.109, 0.046),
                    (0.082, -0.08, 0.011),
                    (0.078, -0.084, -0.034),
                    (0.089, -0.061, -0.067),
                ]
            )
        ]
        lock(pts, 0.0027 if s < 0 else 0.0013, H, i == 2, 7.2)
for i in range(8):
    pts = [
        head + V((x - 0.009 * sin(i * 0.741), y + 0.003 * i, z + 0.003 * sin(i + j)))
        for j, (x, y, z) in enumerate(
            [
                (-0.089, 0.021, 0.072),
                (-0.068, 0.006, 0.119),
                (-0.031, -0.013, 0.157),
                (-0.017, -0.063, 0.142),
                (0.011, -0.107, 0.128),
                (0.026, -0.121, 0.101),
            ]
        )
    ]
    lock(pts, 0.0031, H, False, 6.316)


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
        uv(516 + 31 * sin(tau * v), 853 - 166 * u),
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
boot = finish("Plague boots", (0.039, 0.028, 0.022), 0.147, 0.614)
steel = finish("Worn pewter", (0.194, 0.166, 0.133), 0.762, 0.346)
blue = finish("Blued pans", (0.027, 0.036, 0.057), 0.661, 0.291)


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
        [0.103, 0.111, 0.101, 0.084, 0.072, 0.082, 0.078, 0.067, 0.059],
        lambda u, v: uv(591 + 18 * sin(v * tau), 939 + 419 * u),
    )
    oval(h - 0.066 * Y - 0.046 * Z, 0.076 * X, 0.158 * Y, 0.057 * Z, boot, shoe, 22, 13)
    oval(h - 0.072 * Y - 0.101 * Z, 0.083 * X, 0.17 * Y, 0.01 * Z, hide, shoe, 28, 14)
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
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.077, 0.089, 0.104, 0.091, 0.081, 0.077, 0.071, 0.057, 0.039],
        lambda u, v: uv(329 + 21 * sin(v * tau), 281 + 463 * u),
    )
    textile(
        a - 0.032 * s * X, 0.114 * X, 0.104 * Y, 0.088 * Z, group(upper), (399, 329)
    )
    for j in range(14):
        tube(
            lambda v: sleeve(0.612 + 0.027 * j + 0.012 * sin(v * tau + j), v),
            0.0097,
            sw(0.612 + 0.027 * j),
            linen if j % 3 else hemp,
            19,
            6,
        )
    for j in range(4):
        tube(
            lambda v: sleeve(0.344 + 0.051 * j + 0.01 * cos(v * tau * 6), v),
            0.009,
            sw(0.344 + 0.051 * j),
            ash,
            25,
            5,
        )
    stitch(lambda t: sleeve(0.069 + 0.469 * t, 0.622), group(upper), hemp, 25, 0.0023)

    # The duster opens down the thigh. Stitches follow its ragged edge.
    def tail(t, v):
        a = s * (0.463 + (pi - 0.458) * v)
        fade = t**3
        r = (
            0.221
            + 0.168 * t
            + 0.023 * sin(11 * a + 3 * t)
            + 0.011 * sin(19 * a - 2 * t)
        )
        p = V(
            (
                r * sin(a),
                0.014 - r * 0.832 * cos(a) + 0.116 * t,
                1.113
                - 0.728 * t
                + fade * (0.041 * sin(a * 21) + 0.039 * cos(a * 17) + 0.069 * v),
            )
        )
        return p, mix("Root", f"Tail.{s}", ease(2 * t)), uv(373 + v * 53, 639 + 478 * t)

    grid(31, 44, tail, panel, s < 0)
    tube(lambda t: tail(t, 0.011)[0], 0.008, lambda t: tail(t, 0.011)[1], ash, 27, 5)
    stitch(lambda t: tail(t, 0.026)[0], lambda t: tail(t, 0.026)[1], hemp, 41, 0.002)


# Centre tabard with one dropped corner.
def apron(t, v):
    p = V(
        (
            ((v - 0.5) * 0.399) + 0.017 * t,
            -0.194 - 0.101 * t - 0.012 * sin(v * 23 + t * 2),
            1.122 - 0.481 * t + t**5 * (0.041 * sin(22 * v) + 0.117 * (v < 0.23)),
        )
    )
    return p, group("Hem"), uv(474 + 98 * v, 617 + 412 * t)


grid(28, 36, apron, panel)
for v in [0.02, 0.974]:
    stitch(lambda t: apron(t, v)[0] + 0.006 * F, group("Hem"), hemp, 29, 0.0016)
for j in range(3):
    p = root + 0.021 * F + 0.033 * j * Z
    ring(p, 0.206 * X, 0.18 * Y, 0.022, waist, hide, 36, 7)
    ring(p + 0.181 * F, 0.043 * X, 0.023 * Z, 0.005, waist, steel, 17, 5)
w = group("Tie")
p = root + 0.167 * Y + 0.043 * Z
for s in sides:
    arc(
        [
            p,
            p + 0.046 * X * s + 0.032 * Y + 0.031 * Z,
            p + 0.071 * X * s + 0.038 * Y - 0.013 * Z,
            p,
        ],
        0.014,
        w,
        ash,
    )
    arc(
        [
            p,
            p + 0.019 * X * s + 0.067 * Y - 0.114 * Z,
            p + 0.053 * X * s + 0.097 * Y - 0.269 * Z,
        ],
        0.013,
        w,
        ash,
        17,
    )
# Cowl with descending folds, and a diagonal medical satchel strap.
for i in range(5):

    def foldline(t):
        a = t * tau + pi
        return V(
            (
                (0.158 - 0.012 * i) * sin(a),
                -(0.164 - 0.009 * i) * cos(a) + 0.019,
                1.662 + 0.028 * i - 0.083 * cos(a) + 0.028 * sin(a * 2 + 0.513 * i),
            )
        )

    tube(foldline, 0.031, torso, panel, 52, 9, sampled(446, 291, 43, 96))
strap = [
    V(x)
    for x in [
        (-0.214, 0.053, 1.699),
        (-0.224, -0.089, 1.671),
        (-0.079, -0.206, 1.513),
        (0.083, -0.183, 1.338),
        (0.181, -0.137, 1.198),
        (0.259, -0.012, 1.062),
        (0.169, 0.152, 1.173),
        (-0.013, 0.191, 1.374),
        (-0.167, 0.143, 1.587),
        (-0.214, 0.053, 1.699),
    ]
]
arc(strap, 0.023, torso, hide, 56, 7)
stitch(lambda t: path(strap, t) + 0.021 * F, torso, hemp, 83, 0.0014)
ring(
    V((0.014, -0.211, 1.411)),
    0.032 * X - 0.023 * Z,
    0.022 * Z + 0.017 * X,
    0.006,
    torso,
    steel,
)
for s in sides:
    p = V((s * 0.205, -0.104, 1.644))
    arc(
        [
            p,
            V((s * 0.238, -0.093, 1.537)),
            V((s * 0.252, -0.069, 1.414)),
            V((s * 0.164, -0.119, 1.255)),
        ],
        0.013,
        torso,
        hide,
        21,
        6,
    )
    ring(p - 0.047 * Z, 0.024 * X, 0.018 * Z, 0.004, torso, steel, 15)
    p = V((s * 0.117, -0.167, 1.172))
    arc(
        [
            p,
            p + 0.02 * s * X + 0.016 * Y + 0.141 * Z,
            p + 0.03 * s * X + 0.024 * Y + 0.309 * Z,
            p - 0.013 * s * X + 0.017 * Y + 0.417 * Z,
        ],
        0.009,
        torso,
        ash,
        25,
        6,
    )


# Brass medical roll, leather hinges and stamped end caps.
w = group("Case")
p = handle
q = p - 0.41 * Z - 0.042 * X
d = (q - p).normalized()
post(p, q, 0.061, w, brass, 28)
for j in [0, 0.231, 0.793, 0.962]:
    a = p.lerp(q, j)
    post(a, a + 0.016 * d, 0.065, w, copper, 21)
    for side in sides:
        bead(a + side * 0.057 * X + 0.026 * F, 0.005, w, steel)
arc(
    [p - 0.06 * X, p + 0.058 * Z - 0.053 * X, p + 0.071 * Z + 0.014 * X, p + 0.054 * X],
    0.009,
    w,
    copper,
    16,
)
for j in range(3):
    a = p.lerp(q, 0.156 + j * 0.331) + 0.057 * F
    ring(a, 0.025 * X, 0.017 * Z, 0.004, w, brass, 13, 4)
    bead(a + 0.007 * F, 0.006, w, steel)
post(q, q + 0.017 * d, 0.056, w, brass, 21, 0.042)
# The long iron measure has six nested dishes with turned lips and
# separate bands. The little yellow buttons run down the outside.
w = group("Pans")
for i in range(6):
    p = pivot - (0.018 + 0.039 * i) * Z + 0.026 * X

    def dish(t, v):
        z, r = profile(
            [
                (-0.081, 0.003),
                (-0.081, 0.065),
                (-0.066, 0.083),
                (-0.035, 0.089),
                (-0.008, 0.101),
                (0, 0.099),
                (-0.006, 0.093),
                (-0.039, 0.079),
                (-0.067, 0.063),
                (-0.074, 0.006),
            ],
            t,
        )
        return p + z * Z + r * (X * cos(v * tau) + Y * sin(v * tau)), w, (t, v)

    grid(11, 29, dish, blue)
    ring(p, 0.102 * X, 0.102 * Y, 0.004, w, steel, 27, 5)
    for j in [-1, 1]:
        a = p + 0.103 * j * X - 0.014 * Z
        post(a, a + 0.017 * j * X, 0.009, w, brass, 10)
        bead(a + 0.018 * j * X, 0.006, w, copper)
for j in sides:
    p = pivot + j * 0.105 * X + 0.026 * X
    post(p + 0.012 * Z, p - 0.249 * Z, 0.008, w, steel, 9)
arc(
    [
        pivot - 0.076 * X,
        pivot - 0.051 * X + 0.046 * Z,
        pivot + 0.021 * X + 0.059 * Z,
        pivot + 0.106 * X + 0.041 * Z,
        pivot + 0.126 * X,
    ],
    0.008,
    w,
    steel,
    21,
)
for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2]
    oval(p + 0.021 * F - 0.022 * Z, 0.042 * X, 0.034 * Y, 0.057 * Z, skin, w, 19, 12)
    for i in range(4):
        q = p + F * 0.029 - Z * 0.031 + s * X * 0.019 * (i - 1.5)
        r = q + 0.035 * F - 0.041 * Z
        arc(
            [q, q + 0.031 * F - 0.008 * Z, r, r - 0.027 * F - 0.008 * Z],
            lambda u: 0.012 - 0.004 * u,
            w,
            skin,
            12,
            7,
        )
        oval(r - 0.009 * F, 0.008 * X, 0.011 * Y, 0.006 * Z, blush, w, 8, 6)
    arc(
        [
            p - 0.028 * s * X,
            p - 0.033 * s * X + 0.039 * F,
            p - 0.026 * s * X + 0.073 * F - 0.021 * Z,
            p + 0.068 * F - 0.046 * Z,
        ],
        0.013,
        w,
        skin,
        14,
        7,
    )
# The scissors, rolled dressings and dark flask ride on the apron belt.
for i in range(3):
    p = V((-0.117 + i * 0.113, -0.232, 0.832 + 0.019 * i))
    w = group("Hem")
    post(p, p + 0.132 * Z, 0.051, w, hide, 14, 0.056)
    ring(p + 0.129 * Z, 0.056 * X, 0.056 * Y, 0.007, w, ash, 18, 5)
    if i == 0:
        for s in sides:
            a = p + 0.018 * s * X + 0.211 * Z
            ring(a, 0.016 * X, 0.023 * Z, 0.004, w, steel, 13, 6)
            post(a - 0.021 * Z, p + 0.071 * Z - 0.021 * s * X, 0.006, w, steel)
    elif i == 1:
        post(p + 0.072 * Z, p + 0.18 * Z, 0.023, w, brass, 14)
        post(p + 0.18 * Z, p + 0.207 * Z, 0.016, w, steel)
    else:
        post(p + 0.073 * Z, p + 0.169 * Z, 0.033, w, tar, 17)
        post(p + 0.169 * Z, p + 0.183 * Z, 0.017, w, leather)
p = V((0.207, -0.117, 1.02))
oval(p, 0.083 * X, 0.061 * Y, 0.122 * Z, hide, waist)
arc(
    [p - 0.071 * X + 0.041 * Z, p - 0.066 * Y, p + 0.067 * X + 0.041 * Z],
    0.007,
    waist,
    hemp,
)
bead(p - 0.066 * Y, 0.016, waist, brass)
mesh.finish("Sister Calve • The Unlit Hospice")


counts = dict(Idle=117, Move=41, Attack=87, Hit=26, Victory=107, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 87, b / 87, c / 87, d / 87)

    step = float(name == "Move")
    brace = cue(0, 14, 17, 29)
    lift = cue(9, 27, 29, 44)
    show = cue(31, 45, 47, 69)
    settle = cue(46, 59, 61, 81)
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
            - 0.112 * show
            - 0.083 * hit,
            -0.012 * breath
            + 0.053 * brace
            - 0.301 * show
            + 0.121 * hit
            + 0.073 * kneel,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.112 * show
            - 0.081 * hit
            - 0.162 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.173 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.296)))
    turn = Q(
        Z,
        0.061 * breath
        + 0.163 * step * sin(p)
        + 0.137 * brace
        - 0.497 * lift
        + 0.53 * show
        - 0.124 * settle
        + 0.23 * hit
        - 0.182 * search,
    ) @ Q(
        X,
        0.021 * breath
        + 0.099 * step
        - 0.066 * lift
        + 0.189 * show
        - 0.267 * hit
        + 0.165 * back
        + 0.284 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.117
            + 0.096 * breath
            - 0.221 * brace
            + 0.41 * lift
            - 0.531 * show
            + 0.136 * settle
            - 0.34 * search
            - 0.48 * hit,
        )
        @ Q(
            X,
            -0.056
            + 0.031 * sin(p * 2)
            + 0.267 * brace
            - 0.126 * show
            + 0.109 * settle
            + 0.14 * back
            - 0.161 * salute
            + 0.379 * bow,
        ),
    )
    key(
        "Tie",
        Q(
            X,
            0.065 * breath
            + 0.18 * step * cos(p)
            + 0.146 * show
            - 0.216 * hit
            + 0.164 * kneel,
        )
        @ Q(Z, 0.121 * breath + 0.376 * lift - 0.487 * show),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.069
                    + 0.051 * sin(p + s)
                    + 0.073 * step
                    + 0.099 * kneel
                    + 0.077 * hit
                ),
            )
            @ Q(
                X,
                -0.021
                + 0.023 * cos(p + s)
                + 0.129 * step
                + 0.149 * show
                + 0.079 * kneel,
            ),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.097 * sin(2 * p + s) - 0.121 * hit + 0.236 * show + 0.091 * step)
            @ Q(Y, 0.062 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.033 * breath
                    - 0.064 * brace
                    - 0.213 * lift
                    + 0.211 * show
                    - 0.061 * settle
                    - 0.136 * hit
                    - 0.062 * bow,
                    -0.144 * step * cos(p)
                    - 0.035 * breath
                    + 0.367 * show
                    - 0.226 * lift
                    - 0.117 * settle
                    + 0.112 * hit,
                    0.03 * sin(2 * p)
                    + 0.024 * step
                    + 0.179 * brace
                    + 0.343 * lift
                    + 0.046 * show
                    + 0.106 * settle
                    + 0.323 * salute
                    - 0.061 * bow,
                )
            )
            rotation = Q(Y, 0.238 - 0.119 * breath + 0.217 * show - 0.384 * lift) @ Q(
                X,
                -0.151
                - 0.383 * brace
                - 0.711 * lift
                + 0.312 * show
                - 0.321 * hit
                - 0.74 * salute,
            )
        else:
            move = V(
                (
                    0.086 * brace
                    - 0.119 * lift
                    + 0.451 * show
                    + 0.071 * settle
                    + 0.077 * bow,
                    0.127 * step * cos(p)
                    + 0.028 * breath
                    - 0.593 * show
                    + 0.15 * lift
                    - 0.194 * bow,
                    0.044 * breath
                    + 0.071 * brace
                    + 0.317 * lift
                    + 0.518 * show
                    + 0.082 * settle
                    + 0.342 * salute
                    + 0.119 * bow
                    + 0.229 * hit,
                )
            )
            rotation = Q(
                Y,
                0.042 * breath
                + 0.046 * step
                - 0.311 * lift
                - 0.061 * show
                + 0.127 * hit,
            ) @ Q(
                X,
                -0.048
                - 1.529 * show
                + 0.436 * lift
                - 0.149 * brace
                - 0.271 * hit
                - 0.331 * salute,
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.813 + Y * 0.193 - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Case")
    key("Pans")


bake(rig, tuple(counts.values()), pose)
