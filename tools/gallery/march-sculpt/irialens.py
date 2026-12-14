"""Iria Lens • Tender of the Last Light. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Iria Lens", bpy.data.armatures.new("Procession"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(6401)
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
    elbow = V((s * 0.308, -0.196, 1.372))
    wrist = V((0.038, -0.451, 1.218)) if s < 0 else V((0.331, -0.322, 1.698))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

focus = arms[1][2] + V((0.031, -0.079, 0.031))
second = arms[-1][2] + V((0.069, -0.096, 0.079))
mirror = focus + 0.236 * Z
joint("Lens", focus, mirror, "Hand.1")
joint("Cloth", second, second - 0.165 * Z, "Hand.-1")
joint("Glory", head, head + 0.251 * Z, "Head")
joint("Ray", mirror, mirror + 0.198 * Z, "Root")
anchor = V((0.113, -0.167, 1.319))
hinge = V((-0.116, -0.38, 0.843))
joint("Chain", anchor, hinge, "Root")
joint("Pendants", hinge, hinge - 0.554 * Z, "Chain")
for s in sides:
    p = V((0.148 * s, 0.117, 1.578))
    q = V((0.639 * s, 0.297, 2.091))
    joint(f"Pinion.{s}", p, q, "Chest")
    joint(f"Flight.{s}", q, q + V((0.173 * s, 0.133, -0.429)), f"Pinion.{s}")


mesh.sculpt()
panel = mesh.front = paint(
    "Procession",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/iria_lens.webp",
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


skin = finish("Hands", (0.423, 0.264, 0.189))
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
mm = 0.000481


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 49, -117, 74),
    (-242, 93, -84, 112),
    (-207, 127, -57, 149),
    (-173, 151, -28, 175),
    (-121, 159, -17, 195),
    (-79, 172, -4, 213),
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 11 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 18 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 24 * g(x, z + 38, 27, 52)
        + 36 * g(x, z + 85, 35, 34)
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


# Fit a separate complexion atlas to Iria. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.719, 0.594, 0.483]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 463 + 0.132 * x - 0.013 * z
py = 87 - 0.152 * z - 0.025 * x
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
im = bpy.data.images.new("Iria • weathered cheeks", width=W, height=D)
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
            -6 + 8 * u + f * (-14 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Moonstone " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Clouded iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.483 - 0.075 * s) * 86
            dz = (v - 0.615) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.483 - 0.075 * s)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.204, 0.232, 0.257)
                if r < 7.65
                else (
                    (0.307, 0.331, 0.42)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.558 + tint, 0.641 + tint, 0.764 + tint)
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
    bead(aperture(0.483 + 0.027 * s, 0.703) + F * 0.00047, 0.00123, H, pearl)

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
    x = 151 * (u - 0.5)
    z = (
        -160
        - 5.9 * abs(2 * u - 1) ** 2
        + 1.6 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((6 if k else -7) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((19 if k else -26) * v + 2.3 * cos(5 * pi * u) * v)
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
    lambda t, v: (base(t, v), H, uv(425 + 4 * sin(tau * v), 78 + 9 * t)),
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


gilt = finish("Mirror gilt", (0.577, 0.298, 0.102), 0.729, 0.247)
opal = finish("Blown sugar", (0.678, 0.588, 0.492), 0.523, 0.187, 0.046)
rose = finish("Rose gold", (0.329, 0.146, 0.101), 0.231, 0.459)
# The hair parts at the temple growth and falls in a mass over her left wing.
for s in sides:
    for i in range(15):
        pts = []
        for k in range(24):
            t = k / 23
            a = 0.253 + i * 0.172 + 0.743 * t
            r = (0.128 + 0.073 * t) * sin(0.165 + min(1.3, 3.647 * t))
            pts.append(
                head
                + V(
                    (
                        s * r * sin(a) - 0.106 * t + 0.017 * cos(24 * t + i),
                        0.021
                        - (r + 0.021) * cos(a)
                        + 0.181 * t
                        + 0.017 * sin(26 * t + i),
                        0.152
                        - 0.806 * t**1.562
                        + 0.015 * sin(23 * t + i)
                        + 0.07 * sin(i) * t,
                    )
                )
            )
        lock(
            pts,
            0.019,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.31) * 2.931)),
            False,
            13.27,
        )
    p = head + V((0.093 * s, -0.043, -0.042))
    for j in range(3):
        ring(p - 0.036 * j * Z, 0.011 * X, 0.021 * Z, 0.0023, H, gilt)
        bead(p - 0.036 * j * Z, 0.008, H, opal)
    for j in range(6):
        pts = [
            head
            + V((s * x + 0.006 * cos(i + j), y + 0.009 * j, z + 0.008 * sin(i + j)))
            for i, (x, y, z) in enumerate(
                [
                    (0.021, -0.073, 0.107),
                    (0.013, -0.092, 0.129),
                    (0.047, -0.109, 0.108),
                    (0.075, -0.086, 0.103),
                    (0.094, -0.057, 0.076),
                    (0.095, -0.056, 0.047),
                    (0.093, -0.019, 0.039),
                    (0.122, 0.013, 0.061),
                ]
            )
        ]
        lock(pts, 0.009, H, False, 7.6)
# Tissue around a dark inner eye and a torn web of skin under three curling spurs.
p = head + V((-0.097, -0.058, -0.008))
oval(p, 0.053 * X, 0.042 * Y, 0.048 * Z, rose, H)
for j in range(3):
    q = p + V((-0.031 + j * 0.021, -0.031, 0.008 * cos(j * 3)))
    ring(q, X * 0.012, Z * 0.009, 0.004, H, blush)
    oval(q, 0.012 * X, 0.01 * Y, 0.008 * Z, tear, H)
    bead(q + 0.008 * F, 0.002, H, opal)


def spur(t, j):
    return p + V(
        (
            -(0.191 - 0.026 * abs(j - 2)) * t,
            0.064 * t + 0.014 * sin(t * 7 + j),
            (0.104 - 0.052 * j) * t
            + 0.016 * sin(6 * t + j * 0.86)
            + 0.142 * t**4 * (j == 0),
        )
    )


for j in range(6):
    tube(
        lambda t: spur(t, j),
        lambda t: (0.021 if j < 3 else 0.009) * (1 - 0.984 * t),
        H,
        panel,
        18,
        7,
        sampled(397, 99, 11, 32),
    )
    if j in (3, 4):
        grid(
            14,
            9,
            lambda t, v: (
                spur(t * (1 - 0.29 * sin(v * pi)), j).lerp(
                    spur(t * (1 - 0.29 * sin(v * pi)), j + 1), v
                ),
                H,
                uv(400 - 24 * t, 116 + 13 * v),
            ),
            panel,
        )
w = group("Glory")
c = head + 0.183 * Y
ring(c, 0.261 * X, 0.251 * Z, 0.0034, w, gilt, 79)
for i in range(18):
    a = tau * i / 18
    d = X * sin(a) + Z * cos(a)
    q = c + 0.258 * d
    arc([q - 0.031 * d, q + 0.098 * d], lambda t: 0.005 * (1 - 0.991 * t), w, gilt, 6)
    bead(q, 0.014, w, opal)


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
        uv(476 + 15 * sin(tau * v), 339 - 133 * u),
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
            h - (0.043 + 0.027 * j) * Y - 0.051 * Z,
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
        lambda u, v: uv(402 + 96 * u + 11 * sin(v * tau), 223 + 65 * u),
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
                -0.643 * t + 0.136 * t * cos(a * 3) + 0.089 * t * sin(a) + 0.077,
            )
        )

    grid(
        26,
        27,
        lambda t, v: (fall(t, v), group(upper), uv(393 + 37 * v, 288 + 142 * t)),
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
    a = 0.039 + v * (tau - 0.078) + 0.042 * t + 2.814
    r = 0.173 + 0.315 * t + 0.032 * sin(21 * a + 5 * t) * (0.366 + t) + d
    z = (
        1.321
        - 1.041 * t
        + 0.021 * t * sin(9 * a)
        + 0.021 * t * sin(15 * a)
        + 0.202 * t**2 * abs(2 * v - 1) ** 14
    )
    return V((r * sin(a), -(r + 0.041 * t) * cos(a) + 0.179 * t * t - 0.04, z))


def drape(t, v):
    if 0.364 < v < 0.691:
        return mix("Root", "Hem", ease(t * 2))
    return mix("Root", f"Tail.{-1 if v<.496 else -1}", ease(t * 2))


grid(
    42,
    101,
    lambda t, v: (
        dress(t, v),
        drape(t, v),
        uv(496 + 26 * sin(v * tau * 8), 407 + 386 * t),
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
            + 0.067 * t**3 * sin(5 * v + i) * Z
            + 0.018 * Z * t**3
        )

    grid(
        26,
        13,
        lambda t, v: (
            veil(t, v),
            drape(t, v0 + 0.139 * v),
            uv(448 + 48 * v, 389 + 377 * t),
        ),
        panel,
        True,
    )
    tube(lambda t: veil(t, 0), 0.003, lambda t: drape(t, v0), linen, 25)
    gem(veil(1, 0), 0.018, drape(1, v0))
# Burnished chains sit atop the sheer neckline.
for s in sides:
    for j in range(4):
        arc(
            [
                V((0.08 * s, 0.063, 1.682)),
                V((0.144 * s, -0.062, 1.659)),
                V((0.131 * s, -0.133, 1.611 - 0.024 * j)),
                V((0.057 * s, -0.192, 1.548 - 0.019 * j)),
                V((0, -0.219, 1.534 - 0.017 * j)),
            ],
            0.004,
            torso,
            gilt,
            19,
        )
    for j in range(5):
        c = V((s * (0.102 + 0.017 * j), -0.137, 1.643 - 0.016 * j))
        ring(c, 0.012 * X, 0.014 * Z, 0.002, torso, gilt)


# Long iridescent overskirt trails over the left slipper.
def paneltrain(t, v):
    return V(
        (
            -0.07 - 0.492 * t * t + 0.169 * (v - 0.5),
            -0.189 - 0.242 * t - 0.032 * sin(v * 12 + 4 * t),
            1.279 - 1.076 * t + 0.037 * sin(v * 4) * t,
        )
    )


def tw(t):
    return mix("Root", "Hem", ease(t * 2))


grid(
    36,
    19,
    lambda t, v: (paneltrain(t, v), tw(t), uv(262 + 35 * v, 532 + 293 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: paneltrain(t, v), 0.0041, tw, gilt, 37)
for j in range(6):
    tube(
        lambda u: paneltrain((j + 0.291 * u) / 6, u if j % 2 == 0 else 1 - u),
        0.0027,
        tw(j / 6),
        gilt,
        17,
    )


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


# The left fan survives intact. The other only has scraps of skin
# and gold wire stretched between the remnants of four fingers.
for s in sides:
    w = group(f"Pinion.{s}")
    v = group(f"Flight.{s}")
    p = V((0.148 * s, 0.117, 1.578))
    q = V((0.639 * s, 0.297, 2.091))

    def crest(t):
        return p.lerp(q, t) - 0.204 * sin(t * pi) * Z

    tube(crest, 0.046, w, panel, 24, 9, sampled(201 if s < 0 else 662, 223, 21, 50))
    if s < 0:
        for i in range(17):
            t = i / 16
            c = crest(t) + 0.025 * Z
            d = V((-0.171 - 0.2 * t, -0.008, -0.542 - 0.296 * t))
            feather(c, d, 0.103, w, 156, 201, 247)
            feather(c + 0.027 * F, 0.623 * d, 0.078, w, 231, 208, 129, True)
            feather(c + 0.043 * F, 0.386 * d, 0.076, w, 217, 208, 63)
        for i in range(16):
            t = i / 15
            c = q + V((-0.277 * t, 0.089 * t, -0.546 * t**1.535))
            d = V((-0.362 + 0.387 * t, 0.056, -0.528 - 0.664 * t))
            feather(c, d, 0.113, v, 126, 267, 306, i % 3 == 0)
            feather(c + 0.022 * F, 0.592 * d, 0.081, v, 165, 209, 197)
            gem(c + 0.045 * F, 0.011, v)
    else:

        def tatter(t, d):
            return crest(t) + d * V(
                (0.023 + 0.137 * t, 0.093, -0.231 - 0.164 * t - 0.139 * cos(t * 19))
            )

        for i in range(7):
            grid(
                18,
                9,
                lambda t, u: (
                    tatter((i + u) / 7, t * (1 - 0.214 * sin(u * pi))),
                    w,
                    uv(581 + 48 * u, 236 + 67 * t),
                ),
                panel,
            )
            tube(lambda t: tatter(i / 7, t), 0.003, w, gilt, 19)

        def rib(u, t):
            return q + V(
                (
                    0.168 * sin(t * pi) + 0.112 * t + u * 0.174 * t,
                    0.029 * t - 0.108 * sin(t * pi),
                    -t * (0.411 + 0.861 * u) + 0.13 * sin(8 * t + u * 5) * t,
                )
            )

        for j in range(6):
            u = j / 5
            tube(
                lambda t: rib(u, t),
                lambda t: 0.026 * (1 - 0.946 * t),
                v,
                panel,
                29,
                8,
                sampled(709, 166, 13, 203),
            )
            tube(lambda t: rib(u, t) + 0.012 * F, 0.003, v, gilt, 28)
            if j == 5:
                continue

            def web(t, a):
                k = t * (1 - 0.371 * sin(a * pi))
                return rib(u, k).lerp(rib(u + 0.2, k), a) + Y * 0.027 * sin(
                    a * pi
                ) * sin(7 * k)

            grid(
                25,
                15,
                lambda t, a: (web(t, a), v, uv(678 + j * 12 + 11 * a, 199 + 168 * t)),
                panel,
            )
            tube(lambda a: web(1, a), 0.0029, v, rose, 21)
        arc(
            [q, q + 0.117 * X + 0.063 * Z, q + 0.231 * X + 0.009 * Z],
            lambda t: 0.046 * (1 - t),
            v,
            panel,
            19,
            9,
            sampled(734, 44, 32, 52),
        )


glass = finish("Smoky aquamarine", (0.113, 0.231, 0.287), 0.254, 0.109)
glass.use_nodes = True
glass.surface_render_method = "BLENDED"
bs = glass.node_tree.nodes["Principled BSDF"]
bs.inputs["Alpha"].default_value = 0.165
bs.inputs["Metallic"].default_value = 0.212
bs.inputs["Roughness"].default_value = 0.101
glint = finish("Lens glint", (0.884, 0.888, 0.932), 0.291, 0.231, 0.37)


def lens(c, r, w, x=X, y=Z, facets=False):
    f = x.cross(y).normalized()
    oval(c, x * r, y * r, f * r * 0.354, glass, w, 32, 14)
    ring(c, r * x, r * y, r * 0.083, w, gilt, 34, 7)
    ring(c + 0.069 * r * f, 0.934 * r * x, 0.934 * r * y, 0.023 * r, w, copper, 27, 5)

    # Fit a crescent of reflected sky to the actual convexity.
    def mark(t):
        a = -0.079 + t * 0.821
        return c + r * (0.797 * (-x * cos(a) + y * sin(a)) + 0.221 * f)

    tube(mark, lambda t: r * 0.037 * sin(pi * t), w, glint, 12, 4)
    bead(c + r * (0.468 * x - 0.561 * y + 0.243 * f), 0.049 * r, w, glint)
    if facets:
        for j in range(11):
            a = tau * j / 11
            d = x * sin(a) + y * cos(a)
            u = c + r * d
            arc(
                [u - 0.013 * d, u + d * (0.049 if not j % 2 else 0.027)],
                lambda t: 0.0059 * (1 - t),
                w,
                gilt,
                5,
            )
            bead(u, 0.008, w, opal)
        ring(c, r * 1.197 * x, r * 1.197 * y, 0.003, w, gilt, 41)
        for i in range(3):
            q = c + r * 0.354 * f + 0.011 * i * x - 0.019 * y
            arc(
                [
                    q,
                    c - 0.017 * x + r * 0.329 * f,
                    c + r * (0.212 * x + 0.329 * f + 0.142 * i * y),
                    c + r * (0.852 * x + 0.127 * f + 0.189 * i * y),
                ],
                0.00074,
                w,
                linen,
                15,
                4,
            )


w = group("Lens")
lens(mirror, 0.132, w, X * 0.959 + Y * 0.283, Z, True)
arc([focus - 0.202 * Z, focus + 0.108 * Z], 0.013, w, wood)
for i in range(6):
    ring(focus + Z * (-0.168 + 0.054 * i), 0.016 * X, 0.016 * Y, 0.0034, w, gilt)
gem(mirror - 0.139 * Z, 0.028, w)
gem(mirror + 0.139 * Z, 0.02, w)
for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h + 0.041 * F + 0.019 * Z, 0.042 * X, 0.063 * F, 0.053 * Z, skin, w)
    if s > 0:
        for i in range(4):
            p = focus + Z * (0.028 - 0.021 * i)
            arc(
                [
                    p + 0.039 * X + 0.033 * Y,
                    p + 0.029 * X,
                    p + 0.014 * X + 0.021 * F,
                    p - 0.015 * X + 0.019 * F,
                ],
                0.0103,
                w,
                skin,
                16,
                8,
            )
            oval(
                p - 0.01 * X + 0.029 * F, 0.009 * X, 0.003 * Y, 0.006 * Z, opal, w, 9, 5
            )
        arc(
            [
                h,
                h + 0.041 * F - 0.029 * X + 0.036 * Z,
                focus - 0.023 * X,
                focus + 0.024 * Z,
            ],
            0.014,
            w,
            skin,
            12,
        )
    else:
        lens(second, 0.068, w)
        for i in range(4):
            p = h + 0.074 * F + 0.021 * (i - 1.5) * Z
            arc(
                [
                    p,
                    p + 0.029 * F,
                    second + 0.021 * F - 0.06 * X + Z * (i - 3) * 0.017,
                    second + 0.028 * F - 0.022 * X + (i - 3) * 0.018 * Z,
                ],
                lambda t: 0.012 - 0.0059 * t,
                w,
                skin,
                15,
                8,
            )
        arc(
            [
                h + 0.019 * Z,
                h - 0.023 * X + 0.061 * F + 0.058 * Z,
                second - 0.071 * X + 0.016 * Z,
            ],
            0.013,
            w,
            skin,
            14,
        )
w = group("Cloth")


def wipe(t, v):
    return second + V(
        (
            (v - 0.5) * (0.081 + 0.073 * t),
            -0.037 + 0.022 * sin(15 * v + t * 5),
            -0.037 - 0.22 * t + 0.039 * sin(v * 9) * t,
        )
    )


grid(22, 21, lambda t, v: (wipe(t, v), w, uv(574 + 11 * v, 336 + 48 * t)), panel)
for v in [0.069, 0.446, 0.697]:
    p = wipe(1, v)
    arc([p, p - 0.049 * Z], 0.0013, w, glint, 6)
    oval(p - 0.061 * Z, 0.005 * X, 0.005 * Y, 0.013 * Z, glass, w)
for j in [0, 1]:
    w = group("Chain" if not j else "Pendants")
    a, b = (anchor, hinge) if not j else (hinge, V((-0.232, -0.532, 0.272)))
    for k in range(27):
        p = a.lerp(b, k / 26)
        ring(p, 0.018 * Z, 0.011 * (X if k % 2 else Y), 0.0029, w, gilt, 13, 4)
    for t, r in [(0.114, 0.033), (0.324, 0.056), (0.588, 0.079), (0.846, 0.039)]:
        c = a.lerp(b, t) + 0.047 * F
        lens(c, r, w)
        # The chain runs behind each convex lens. Attach both bezel lugs to its links.
        for sign in (-1, 1):
            q = c + sign * r * Z
            pin = a.lerp(b, round((t - sign * r / (a.z - b.z)) * 26) / 26)
            arc([q, q + 0.009 * sign * Z + 0.011 * Y, pin], 0.004, w, gilt, 5, 4)
w = group("Ray")
fire = finish("Sun dog", (0.551, 0.846, 0.915), 0.21, 0.294, 1.492)
for j in range(6):
    a = tau * j / 6
    d = 0.172 * (X * sin(a) + Z * cos(a))
    ring(mirror + d, 0.139 * X, 0.139 * Z, 0.005, w, fire, 22, 4)
    arc(
        [mirror + d * 1.62, mirror + d * 2.38],
        lambda t: 0.009 * (1 - 0.991 * t),
        w,
        fire,
        4,
    )
bead(mirror, 0.027, w, fire)
mesh.finish("Iria Lens • Last light")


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
            0.678
            + 0.036 * breath
            + 0.113 * brace
            - 0.601 * show
            - 0.32 * lift
            + 0.263 * search
            - 0.46 * hit,
        )
        @ Q(
            X,
            0.043
            + 0.022 * sin(p * 2)
            + 0.281 * brace
            - 0.116 * show
            + 0.123 * settle
            + 0.17 * back
            - 0.207 * salute
            + 0.416 * bow,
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
                    + 0.061 * step
                    + 0.063 * kneel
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
            Q(X, 0.057 * sin(2 * p + s) - 0.051 * hit + 0.184 * show + 0.089 * step)
            @ Q(Y, 0.067 * cos(p + s)),
        )
        start = chest + turn @ (a - chest)
        vane = (
            0.156 * breath
            + 0.196 * step * sin(2 * p)
            + 0.423 * lift
            + 0.272 * brace
            - 0.216 * show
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
        if s > 0:
            move = V(
                (
                    -0.128 * brace
                    + 0.081 * lift
                    - 0.316 * show
                    - 0.101 * settle
                    + 0.066 * hit
                    - 0.167 * bow,
                    -0.024 * breath
                    - 0.298 * show
                    - 0.052 * lift
                    - 0.029 * settle
                    + 0.114 * hit,
                    0.027 * sin(p * 2)
                    + 0.031 * step
                    - 0.218 * brace
                    + 0.192 * lift
                    - 0.219 * show
                    - 0.307 * settle
                    + 0.138 * salute
                    - 0.329 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.119 * breath
                + 0.193 * brace
                + 0.401 * lift
                - 0.122 * show
                - 0.528 * settle,
            ) @ Q(X, 0.132 * show + 0.039 * step - 0.641 * bow)
            origin = h + move + rotation @ (mirror - h) + offset
        else:
            move = V(
                (
                    0.121 * brace
                    - 0.256 * lift
                    - 0.396 * show
                    - 0.099 * settle
                    + 0.023 * bow,
                    0.021 * breath + 0.066 * lift + 0.076 * show + 0.109 * bow,
                    0.026 * breath
                    + 0.039 * brace
                    + 0.108 * lift
                    + 0.147 * show
                    + 0.118 * settle
                    + 0.213 * salute
                    - 0.116 * bow
                    + 0.221 * hit,
                )
            )
            rotation = Q(Z, 0.041 * breath - 0.521 * show + 0.136 * step) @ Q(
                X, -0.041 + 0.071 * breath - 0.184 * brace + 0.092 * lift - 0.221 * bow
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
        if s > 0:
            origin += target - h - move
    key("Lens")
    key("Cloth", Q(X, 0.14 * breath - 0.296 * show + 0.261 * step - 0.482 * hit))
    key(
        "Chain",
        Q(X, -0.023 - 0.029 * breath - 0.236 * step - 0.127 * show - 0.182 * kneel)
        @ Q(Y, -0.136 * breath + 0.104 * hit - 0.14 * salute),
    )
    key(
        "Pendants",
        Q(X, -0.107 * sin(p - 0.441) - 0.203 * brace - 0.173 * step - 0.138 * salute)
        @ Q(Y, -0.119 * cos(p) + 0.164 * show + 0.194 * bow),
    )
    key("Glory", Q(Y, 0.164 * breath + 0.932 * show + 0.621 * salute))
    flight = cue(38, 54, 67, 89)
    size = cue(34, 49, 57, 69)
    point = origin.lerp(V((0, -2.604, 1.492)), flight) + 0.182 * sin(pi * flight) * Z
    key("Ray", Q(Y, 3 * p), point - mirror - offset)
    b = rig.pose.bones["Ray"]
    b.scale = (size + 0.0001,) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
