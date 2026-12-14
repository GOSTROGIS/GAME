"""Ada Quill • Register of the Procession. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Ada Quill", bpy.data.armatures.new("Procession"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(13173)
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
    shoulder = V((s * 0.211, 0, 1.656))
    elbow = V((s * 0.334, -0.09, 1.327))
    wrist = V((-0.349, -0.354, 1.534)) if s < 0 else V((0.327, -0.381, 1.262))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

quill = arms[-1][2] + V((-0.021, -0.097, 0.081))
axis = V((-0.712, 0.049, 0.711)).normalized()
book = arms[1][2] + V((0.013, -0.097, 0.037))
up = V((0.152, 0.212, 0.965)).normalized()
joint("Quill", quill, quill + 0.243 * axis, "Hand.-1")
joint("Book", book, book + 0.353 * up, "Hand.1")
joint("Leaf", book, book + 0.124 * up, "Book")
joint("Glory", head, head + 0.251 * Z, "Head")
joint("Ink", quill, quill + 0.198 * Z, "Root")
for s in sides:
    p = V((0.148 * s, 0.117, 1.578))
    q = V((0.586 * s, 0.238, 1.743))
    joint(f"Pinion.{s}", p, q, "Chest")
    joint(f"Flight.{s}", q, q + V((0.173 * s, 0.133, -0.429)), f"Pinion.{s}")


mesh.sculpt()
panel = mesh.front = paint(
    "Procession",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/ada_quill.webp",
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
    return (x / 887, 1 - y / 887)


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


skin = finish("Hands", (0.391, 0.218, 0.149))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.058, 0.026, 0.013))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000467


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 58, -118, 74),
    (-242, 105, -81, 112),
    (-207, 131, -57, 149),
    (-173, 147, -38, 175),
    (-121, 168, -24, 195),
    (-79, 185, -8, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the scribe’s round chin and high sloping cheekbones.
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
    f = -12 * g(x - 113, z + 62, 56, 42) + -6 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 18 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 24 * g(x, z + 38, 27, 52)
        + 27 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 5 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.31 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 1.4 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.46 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.44 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ada. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.711, 0.537, 0.458]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 469 + 0.153 * x + 0.032 * z
py = 57 - 0.131 * z - 0.041 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.68 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ada • weathered cheeks", width=W, height=D)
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


grid(122, 137, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.202 * Z, 0.061 * X, 0.071 * Y, 0.164 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -6 + 8 * u + f * (-11.5 + 22 * v + 4 * v * (1 - u)),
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
                        (0.237 + tint, 0.107 + tint, 0.071 + tint)
                        if r <= 16
                        else (0.677, 0.558, 0.461)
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
    bead(aperture(0.483 - 0.047 * s, 0.703) + F * 0.00047, 0.00123, H, pearl)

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
        z = 41 + 22 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)


def mouth(u, v, k):
    x = 148 * (u - 0.5)
    z = (
        -160
        - 5.9 * abs(2 * u - 1) ** 2
        + 1.6 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((2 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((22 if k else -27) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.596, 0.317, 0.295]) + grad * np.array(
    [-0.147, -0.193, -0.171]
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
ash = finish("Smoked wool", (0.064, 0.056, 0.049))
hemp = finish("Waxed cotton", (0.139, 0.105, 0.078))
cloud = finish("Silver wave", (0.334, 0.279, 0.245))
shadow = finish("Natural umber", (0.024, 0.018, 0.017))
sleet = finish("Silvered roots", (0.127, 0.103, 0.092))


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
    lambda t, v: (base(t, v), H, uv(434 + 3 * sin(tau * v), 60 + 24 * t)),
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


gilt = finish("Processional gold", (0.684, 0.382, 0.127), 0.661, 0.311)
opal = finish("Opal", (0.754, 0.609, 0.559), 0.498, 0.182, 0.048)
rose = finish("Tears", (0.413, 0.097, 0.061), 0.329, 0.276)
for s in sides:
    cheek = facepos(s * 98, -42, 4)
    bead(cheek, 0.0037, H, rose)
    bead(cheek - 0.007 * Z, 0.0018, H, gilt)

    # Pointed ear with a recessed pink concha and a spiralling helix.
    def auricle(t, v):
        return ear + V(
            (
                s * (0.123 * t - 0.011),
                -0.027 - 0.013 * sin(pi * v) + 0.039 * t,
                0.076 * t + 0.041 * (2 * v - 1) * (1 - t) ** 0.754 + 0.008 * sin(6 * t),
            )
        )

    grid(17, 13, lambda t, v: (auricle(t, v), H, (v, t)), blush, s < 0)
    for j in [0, 1, 0.717]:
        tube(lambda t: auricle(t, j), lambda t: 0.0058 * (1 - 0.912 * t), H, skin, 21)
    q = auricle(0.164, 0.23)
    ring(q, 0.008 * X, 0.013 * Z, 0.002, H, gilt)
    for j in range(7):
        bead(q - 0.012 * (j + 1) * Z, 0.0036, H, opal)
    oval(q - 0.102 * Z, 0.006 * X, 0.006 * Y, 0.019 * Z, opal, H)
    # Shoulder-length waves. Keep the rim in front of the curls.
    for i in range(17):
        pts = []
        for j in range(21):
            t = j / 20
            a = 0.54 + 0.167 * i + 0.24 * sin(t * 4 + i * 0.37)
            r = 0.128 * sin(min(1.7, t * 4 + 0.25)) + 0.041 * t
            p = head + V(
                (
                    s * r * sin(a),
                    0.03 - (r + 0.034) * cos(a),
                    0.154 - 0.534 * t**1.39 + sin(i) * 0.067 * t,
                )
            )
            pts.append(
                p
                + V(
                    (
                        0.019 * sin(i + 25 * t),
                        0.013 * cos(i * 0.8 + 23 * t),
                        0.016 * cos(i + 21 * t),
                    )
                )
            )
        lock(
            pts,
            0.016,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.44) * 2)),
            False,
            9.416,
        )
    for i in range(5):
        pts = [
            head
            + V((s * x + 0.008 * cos(i + j), y + 0.005 * i, z + 0.007 * sin(i + j)))
            for j, (x, y, z) in enumerate(
                [
                    (-0.031, -0.066, 0.128),
                    (-0.012, -0.108, 0.146),
                    (0.028, -0.123, 0.119),
                    (0.048, -0.115, 0.087),
                    (0.089, -0.096, 0.079),
                    (0.096, -0.087, 0.033),
                    (0.084, -0.072, -0.016),
                    (0.104, -0.042, -0.042),
                ]
            )
        ]
        lock(pts, 0.009, H, False, 7)
# The one broken horn follows the ear up to the halo.
p = head + V((0.112, -0.018, -0.006))


def horn(t):
    return p + V((0.046 * t + 0.012 * sin(t * 16), 0.024 * sin(t * 9), 0.216 * t))


tube(horn, lambda t: 0.032 * (1 - t) ** 0.827, H, panel, 34, 11, sampled(523, 8, 7, 62))
tube(
    lambda t: horn(t) + 0.032 * (1 - t) ** 0.827 * (cos(63 * t) * X + sin(63 * t) * Y),
    0.0021,
    H,
    gilt,
    113,
)
w = group("Glory")
c = head + 0.179 * Y
ring(c, 0.282 * X, 0.222 * Z, 0.004, w, gilt, 78)
for i in range(32):
    a = tau * i / 32
    p = c + 0.282 * sin(a) * X + 0.222 * cos(a) * Z
    d = X * sin(a) + Z * cos(a)
    arc(
        [p - 0.014 * d, p + (0.058 if i % 4 == 0 else 0.017) * d],
        lambda t: 0.005 * (1 - t),
        w,
        gilt,
        4,
    )
    bead(p, 0.007, w, gilt)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.214, 0.18, 0.904),
            (0.212, 0.159, 1.087),
            (0.148, 0.118, 1.279),
            (0.163, 0.127, 1.411),
            (0.199, 0.169, 1.519),
            (0.217, 0.123, 1.608),
            (0.161, 0.092, 1.683),
            (0.075, 0.067, 1.726),
        ],
        u,
    )
    fold = 0.0035 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(494 + 17 * sin(tau * v), 339 - 133 * u),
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
            + 0.002 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def gem(p, r, w):
    oval(p, X * r * 0.739, Y * r * 0.687, Z * r, opal, w, 12, 9)
    ring(p, X * r * 0.81, Z * r * 1.04, r * 0.127, w, gilt, 18, 5)


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.098, 0.113, 0.101, 0.079, 0.063, 0.074, 0.081, 0.053, 0.041],
        lambda u, v: uv(408 - 74 * u + 18 * sin(v * tau), 528 + 243 * u),
    )
    for j in sides:
        tube(
            lambda u: leg(0.532 + 0.458 * u, j * 1.76 * u),
            0.006,
            group(f"Shin.{s}"),
            linen,
            63,
        )
        tube(
            lambda u: leg(0.532 + 0.458 * u, 0.019 + j * 1.76 * u),
            0.002,
            group(f"Shin.{s}"),
            gilt,
            62,
        )
    oval(h - 0.054 * Y - 0.047 * Z, 0.064 * X, 0.143 * Y, 0.058 * Z, skin, shoe, 23, 11)
    textile(
        h - 0.048 * Y - 0.103 * Z, 0.068 * X, 0.146 * Y, 0.0078 * Z, shoe, (364, 851)
    )
    for j in range(4):
        ring(
            h - (0.043 + 0.033 * j) * Y - 0.051 * Z,
            X * (0.067 - 0.003 * j),
            Z * 0.052,
            0.004,
            shoe,
            gilt,
        )
    textile(
        h - 0.147 * Y - 0.055 * Z, 0.061 * X, 0.067 * Y, 0.044 * Z, shoe, (349, 844)
    )
    for j in sides:
        arc(
            [
                h + 0.056 * j * X - 0.132 * Y - 0.05 * Z,
                h - 0.146 * Y - 0.009 * Z,
                h - 0.199 * Y - 0.023 * Z,
                h - 0.21 * Y - 0.069 * Z,
            ],
            0.004,
            shoe,
            gilt,
            11,
        )
    gem(h - 0.206 * Y - 0.024 * Z, 0.012, shoe)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.068, 0.076, 0.078, 0.092, 0.084, 0.063, 0.046, 0.038, 0.032],
        lambda u, v: uv(418 - 42 * u + 9 * sin(v * tau), 173 + 116 * u),
    )
    oval(a, 0.078 * X, 0.081 * Y, 0.073 * Z, skin, group(upper))
    for j in [0.081, 0.169, 0.214, 0.714, 0.788, 0.835, 0.946, 0.962]:
        tube(lambda v: sleeve(j, v), 0.004, sw(j), gilt, 23)

    # Handkerchief points trail below the gathered upper sleeve.
    def fall(t, v):
        a = 3.946 * v - 0.606
        return k + V(
            (
                s * (0.063 * sin(a) + 0.076 * t + 0.032 * sin(17 * v + t * 5)),
                0.094 * cos(a) + 0.031 * t + 0.066 * t * sin(4 * a),
                -0.789 * t + 0.136 * t * cos(a * 3) + 0.207 * t * sin(a) + 0.077,
            )
        )

    grid(
        26,
        27,
        lambda t, v: (fall(t, v), group(upper), uv(331 + 37 * v, 289 + 201 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: fall(t, 1), 0.004, group(upper), gilt, 29)
    gem(fall(1, 1) - 0.011 * Z, 0.021, group(upper))
    arc(
        [
            V((0.148 * s, -0.073, 1.712)),
            V((0.089 * s, -0.178, 1.604)),
            V((0, -0.213, 1.532)),
            V((0.083 * s, -0.171, 1.411)),
            V((0.048 * s, -0.163, 1.301)),
        ],
        0.008,
        torso,
        gilt,
        27,
    )
    gem(V((0.085 * s, -0.181, 1.601)), 0.039, torso)
gem(V((0, -0.212, 1.534)), 0.043, torso)
for i in range(4):
    ring(
        V((0, -0.034, 1.293 + i * 0.013)),
        0.174 * X,
        0.144 * Y,
        0.009,
        waist,
        gilt if i % 3 == 0 else copper,
        44,
    )


# A divided silk train drawn clear of the lead leg, gem panels at the open edge.
def dress(t, v, d=0):
    a = 0.115 + v * (tau - 0.23) + 0.312 * t - 0.532
    r = 0.173 + 0.241 * t + 0.032 * sin(21 * a + 5 * t) * (0.366 + t) + d
    z = (
        1.321
        - 1.056 * t
        + 0.023 * t * sin(9 * a)
        + 0.021 * t * sin(15 * a)
        + 0.202 * t**2 * abs(2 * v - 1) ** 14
    )
    return V((r * sin(a), -(r + 0.041 * t) * cos(a) + 0.221 * t * t - 0.04, z))


def drape(t, v):
    if v < 0.179 or v > 0.859:
        return mix("Root", "Hem", ease(t * 2))
    return mix("Root", f"Tail.{1 if v<.496 else -1}", ease(t * 2))


grid(
    42,
    101,
    lambda t, v: (
        dress(t, v),
        drape(t, v),
        uv(527 + 38 * sin(v * tau * 8), 305 + 521 * t),
    ),
    panel,
    True,
)
for v in [0, 0.059, 0.294, 0.502, 0.739, 0.926, 1]:
    tube(lambda t: dress(t, v, 0.007), 0.0041, lambda t: drape(t, v), gilt, 42)
for i in range(7):
    v0 = 0.129 * i + 0.068

    def veil(t, v):
        u = v0 + 0.139 * v
        return (
            dress(t, u, 0.017 + 0.038 * sin(v * pi))
            + 0.152 * t**3 * sin(5 * v + i) * Z
            + 0.058 * Z * t**3
        )

    grid(
        26,
        13,
        lambda t, v: (
            veil(t, v),
            drape(t, v0 + 0.139 * v),
            uv(503 + 39 * v, 328 + 395 * t),
        ),
        panel,
        True,
    )
    tube(lambda t: veil(t, 0), 0.003, lambda t: drape(t, v0), linen, 25)
    gem(veil(1, 0), 0.018, drape(1, v0))
# Satchel of two ink bottles.
p = V((-0.222, -0.212, 1.033))
textile(p, 0.129 * X, 0.062 * Y, 0.125 * Z, waist, (419, 416))
for j in sides:
    q = p + j * 0.049 * X
    ring(q - 0.048 * Y, 0.018 * X, 0.113 * Z, 0.008, waist, gilt)
    oval(q + 0.077 * Z, 0.029 * X, 0.031 * Y, 0.109 * Z, amber, waist)
    gem(q + 0.196 * Z, 0.022, waist)
    arc([q, q + 0.219 * Z + 0.043 * Y], 0.009, waist, copper)
gem(p + 0.069 * F, 0.032, waist)


def feather(c, d, r, w, x, y, length, lit=False):
    across = Y.cross(d).normalized()

    def vane(t, v):
        return (
            c
            + t * d
            + across
            * r
            * (
                0.43 * sin(pi * t)
                + (2 * v - 1) * sin(pi * t) ** 0.61 * (1 + 0.081 * cos(63 * t + v * 2))
            )
            + Y * (0.013 * (2 * v - 1) ** 2 + 0.063 * sin(t * pi))
        )

    grid(
        14,
        6,
        lambda t, v: (vane(t, v), w, uv(x + 24 * (v - 0.5), y + length * t)),
        panel,
    )
    tube(
        lambda t: vane(t, 0.5) - 0.004 * Y,
        lambda t: 0.0052 * (1 - t * 0.937),
        w,
        gilt if lit else linen,
        17,
        4,
    )
    for u in [0.329, 0.616, 0.731]:
        for j in [0, 1]:
            arc(
                [vane(u, 0.5), vane(u + 0.06, j)],
                0.0015,
                w,
                gilt if lit else linen,
                3,
                4,
            )


for s in sides:
    w = group(f"Pinion.{s}")
    v = group(f"Flight.{s}")
    p = V((0.148 * s, 0.117, 1.578))
    q = V((0.586 * s, 0.238, 1.743))
    r = q + V((0.171 * s, 0.09, -0.359))
    arc([p, p + 0.172 * s * X + 0.226 * Z, q], 0.031, w, linen, 17)
    arc([q, r], 0.037, v, linen, 12)
    for i in range(14):
        t = i / 13
        c = p.lerp(q, t) + 0.107 * sin(t * pi) * Z
        c += 0.036 * Z
        feather(
            c + 0.019 * Z + 0.041 * F,
            V((s * 0.104, -0.046, -0.208)),
            0.069,
            w,
            315,
            222,
            86,
            i % 4 == 0,
        )
        feather(
            c,
            V((s * (0.024 + 0.109 * t), 0.117, -0.521 - 0.107 * t)),
            0.088,
            w,
            287,
            193,
            193,
        )
        feather(
            c + 0.047 * F,
            V((s * (0.016 + 0.117 * t), 0.011, -0.29)),
            0.067,
            w,
            308,
            187,
            146,
            True,
        )
    for i in range(11):
        t = i / 10
        c = q.lerp(r, t)
        d = V(
            (
                s * (0.126 + 0.19 * sin(t * pi)),
                0.15,
                -0.46 - 0.313 * t - 0.181 * (s > 0) * t,
            )
        )
        feather(c, d, 0.089, v, 777 if s > 0 else 281, 326, 212, i % 3 == 2)
        feather(
            c + 0.041 * F,
            0.538 * d + 0.044 * s * X,
            0.081,
            v,
            720,
            289,
            132,
            i % 3 == 0,
        )
        gem(c + 0.056 * F, 0.013, v)


# A forked nib pinched between thumb and index.
w = group("Hand.-1")
h = arms[-1][2]
oval(h + 0.041 * F + 0.023 * Z, 0.041 * X, 0.059 * Y, 0.042 * Z, skin, w)
for i in range(4):
    p = h + 0.065 * F + 0.018 * Z + X * (i - 1.5) * 0.019
    q = quill + V((0.004 + i * 0.013, -0.011, 0.007 - 0.022 * i))
    arc(
        [p, p + 0.026 * F + 0.051 * Z, q + 0.023 * X + 0.016 * Z, q],
        lambda t: 0.011 - 0.0039 * t,
        w,
        skin,
        13,
        7,
    )
    bead(q, 0.008, w, skin)
    oval(q + 0.006 * F, 0.005 * X, 0.0028 * Y, 0.007 * Z, opal, w, 9, 6)
arc(
    [
        h + 0.015 * F - 0.027 * X,
        h + 0.062 * F - 0.049 * X + 0.04 * Z,
        quill + 0.009 * Y,
    ],
    0.014,
    w,
    skin,
    11,
)
w = group("Quill")
arc([quill - 0.124 * axis, quill + 0.129 * axis], 0.006, w, gilt)
arc([quill - 0.114 * axis, quill - 0.183 * axis], lambda t: 0.011 * (1 - t), w, wood)
feather(
    quill + 0.066 * axis,
    axis * 0.287 - 0.171 * X - 0.086 * Z,
    0.057,
    w,
    311,
    99,
    21,
    True,
)
for i in range(4):
    ring(quill + (0.026 + 0.017 * i) * axis, Y * 0.022, 0.015 * (X + Z), 0.003, w, gilt)
# A real valley down the opened binding. Each page block has two edges
# and a separate cover, with an animated flyleaf on the facing side.
w = group("Book")
across = up.cross(F).normalized()
normal = across.cross(up).normalized()


def page(t, v, s, d=0):
    return (
        book
        + up * (0.391 * t + 0.014 * v)
        + s * 0.206 * v * across
        + normal * (0.043 * sin(v * pi * 0.914) + 0.024 * v + d)
    )


for s in sides:
    for d in [-0.072, 0]:
        grid(
            19,
            21,
            lambda t, v: (
                page(t, v, s, d),
                w,
                uv((627 if s < 0 else 621) + s * v * 46 - 31 * (1 - t), 291 - 98 * t),
            ),
            panel if not d else wood,
            s < 0,
        )
    for j in [0, 1]:
        grid(12, 21, lambda t, v: (page(j, v, s, -0.071 * t), w, (t, v)), linen)
        tube(lambda v: page(j, v, s, -0.071), 0.005, w, leather, 19)
    grid(12, 18, lambda t, v: (page(v, 1, s, -0.071 * t), w, (t, v)), linen)
    for j in range(6):
        tube(
            lambda v: page(v, 1, s, -0.013 * j),
            0.002,
            w,
            copper if j == 5 else straw,
            15,
        )
        tube(
            lambda v: page(0, v, s, -0.013 * j),
            0.0019,
            w,
            copper if j == 5 else straw,
            16,
        )
    if s < 0:
        for j in range(4):
            p = page(0.201 + j * 0.197, 0.5, s, 0.005)
            arc([p - 0.026 * up, p + 0.026 * up], 0.002, w, rose, 4)
            arc([p - 0.035 * X, p + 0.035 * X], 0.002, w, rose, 4)
            ring(p, up * 0.017, X * 0.017, 0.002, w, rose, 11)
    else:
        gem(page(0.49, 1, s), 0.04, w)


def leaf(t, v):
    return page(t, v, 1, 0.003) + normal * (0.017 * t * v + 0.009 * sin(7 * t) * v)


w = group("Leaf")
grid(
    18,
    17,
    lambda t, v: (leaf(t, v), w, uv(624 + 46 * v - 27 * (1 - t), 274 - 84 * t)),
    panel,
)
for i in range(8):
    tube(
        lambda v: leaf(0.152 + i * 0.093, 0.129 + 0.701 * v) + 0.002 * normal,
        0.0016,
        w,
        wood,
        12,
        4,
    )
w = group("Hand.1")
h = arms[1][2]
oval(h + 0.057 * F, 0.062 * X, 0.059 * Y, 0.034 * Z, skin, w)
for i in range(4):
    p = h + 0.069 * F + X * (i - 1.5) * 0.026
    q = book + (i - 1.5) * 0.026 * X + 0.049 * Z + 0.039 * F
    arc(
        [p, p + 0.069 * F, q + 0.018 * F - 0.023 * Z, q],
        lambda t: 0.012 - 0.0039 * t,
        w,
        skin,
        16,
        8,
    )
    oval(q + 0.006 * F, 0.005 * X, 0.003 * F, 0.009 * Z, opal, w)
arc(
    [
        h + 0.032 * F - 0.041 * X,
        h + 0.104 * F - 0.079 * X,
        book - 0.077 * X + 0.049 * Z + 0.057 * F,
    ],
    0.014,
    w,
    skin,
    12,
)
# The loose page casts a red eight-spoke seal in the same hand as the text.
w = group("Ink")
fire = finish("Judgement ink", (0.903, 0.173, 0.041), 0.27, 0.218, 1.712)
for r in [0.212, 0.279, 0.327]:
    ring(quill, X * r, Z * r, 0.005, w, fire, 39)
for i in range(8):
    a = i * tau / 8
    d = X * sin(a) + Z * cos(a)
    arc([quill + d * 0.061, quill + d * 0.357], 0.007, w, fire, 3)
    ring(quill + d * 0.218, 0.061 * d, 0.039 * d.cross(F), 0.006, w, fire, 9)
mesh.finish("Ada Quill • Judgement ink")


counts = dict(Idle=114, Move=44, Attack=94, Hit=27, Victory=109, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    brace = cue(1, 14, 18, 34)
    lift = cue(9, 27, 29, 45)
    show = cue(29, 42, 49, 77)
    settle = cue(44, 61, 66, 87)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.155 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.097 * kneel,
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
        0.088 * breath
        + 0.126 * step * sin(p)
        + -0.163 * brace
        + 0.094 * show
        + 0.16 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.208 * show
        - 0.334 * hit
        + 0.166 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.061
            - 0.15 * breath
            + 0.126 * brace
            - 0.178 * show
            - 0.16 * lift
            - 0.628 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.136
            + 0.042 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.036 * sin(p + s)
                    + 0.113 * step
                    + 0.087 * kneel
                    + 0.044 * hit
                ),
            )
            @ Q(
                X,
                -0.021
                + 0.023 * cos(p + s)
                + 0.098 * step
                + 0.161 * show
                + 0.086 * kneel,
            ),
        )
        key(
            f"Lock.{s}",
            Q(X, 0.057 * sin(2 * p + s) - 0.211 * hit + 0.184 * show + 0.089 * step)
            @ Q(Y, 0.067 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        vane = (
            0.156 * breath
            + 0.344 * step * sin(2 * p)
            + 0.623 * lift
            + 0.272 * brace
            - 0.398 * show
            + 0.513 * salute
            - 0.162 * bow
            - 0.133 * hit
        )
        key(
            f"Pinion.{s}",
            Q(Y, -s * vane * 0.68)
            @ Q(Z, s * (0.127 + 0.067 * sin(p) + 0.212 * show + 0.147 * salute)),
        )
        key(
            f"Flight.{s}",
            Q(
                Y,
                -s
                * (vane * 0.76 + 0.256 * show + 0.179 * settle + 0.078 * sin(p - 0.28)),
            ),
        )
        if s < 0:
            move = V(
                (
                    0.117 * brace
                    - 0.126 * lift
                    + 0.381 * show
                    + 0.246 * settle
                    + 0.112 * hit
                    + 0.271 * bow,
                    -0.036 * breath
                    - 0.207 * show
                    - 0.072 * lift
                    - 0.064 * settle
                    + 0.097 * hit,
                    0.019 * sin(2 * p)
                    + 0.041 * step
                    - 0.263 * brace
                    + 0.267 * lift
                    + 0.018 * show
                    - 0.264 * settle
                    + 0.181 * salute
                    - 0.273 * bow,
                )
            )
            rotation = Q(
                Y,
                0.208 * breath
                - 0.539 * brace
                + 0.406 * lift
                - 0.708 * show
                - 0.518 * settle,
            ) @ Q(X, -0.192 * show + 0.084 * step - 0.649 * bow)
            origin = h + move + rotation @ (quill - h - 0.181 * axis) + offset
        else:
            move = V(
                (
                    0.101 * lift
                    + 0.069 * show
                    - 0.101 * settle
                    - 0.099 * salute
                    - 0.121 * bow,
                    0.023 * breath + 0.064 * lift + 0.128 * show + 0.121 * bow,
                    0.019 * breath
                    + 0.124 * brace
                    - 0.11 * lift
                    + 0.044 * settle
                    + 0.243 * salute
                    - 0.091 * bow
                    + 0.063 * hit,
                )
            )
            rotation = Q(Z, 0.033 * breath + 0.567 * show + 0.19 * step) @ Q(
                X, -0.108 + 0.081 * breath - 0.323 * brace + 0.208 * lift - 0.411 * bow
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.736 + Y * 0.114 - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            origin += target - h - move
    key("Quill")
    key("Book")
    key(
        "Leaf",
        Q(
            up,
            -0.119 * (1 + sin(p * 2))
            - 0.413 * step
            - 0.87 * hit
            - 2.339 * show
            - 1.17 * salute,
        ),
    )
    key("Glory", Q(Y, 0.164 * breath + 0.932 * show + 0.621 * salute))
    flight = cue(38, 54, 67, 89)
    size = cue(34, 49, 57, 69)
    point = origin.lerp(V((0, -2.401, 1.357)), flight) + 0.182 * sin(pi * flight) * Z
    key("Ink", Q(Y, 3 * p), point - quill - offset)
    b = rig.pose.bones["Ink"]
    b.scale = (size + 0.0001,) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
