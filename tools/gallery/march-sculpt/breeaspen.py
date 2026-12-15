"""Bree Aspen • Widow at the first bend. Blender 4.3 -- model.glb."""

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
    "Bree Aspen", bpy.data.armatures.new("White Meridian")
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
rng = random.Random(84319)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.016))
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
    shoulder = V((s * 0.218, 0, 1.719))
    elbow = V((s * 0.365, -0.081, 1.289))
    wrist = V((-0.411, -0.384, 1.558)) if s < 0 else V((0.238, -0.396, 1.319))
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
top = grip + 1.281 * Z
joint("Shade", grip, top, "Hand.-1")
joint("Linen", book, book + 0.181 * Z, "Hand.1")
joint("Vanes", top, top + 0.097 * Z, "Shade")
for j in range(12):
    a = tau * j / 12
    d = X * cos(a) + Y * sin(a)
    joint(f"Rib.{j}", top, top + 0.741 * d - 0.303 * Z, "Vanes")
joint(
    "Keys",
    root + 0.151 * X + 0.207 * F,
    root + 0.173 * X + 0.216 * F - 0.171 * Z,
    "Root",
)
joint(
    "Silk",
    root - 0.111 * X + 0.226 * F,
    root - 0.173 * X + 0.316 * F - 0.523 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Noon damask",
    Path(__file__).resolve().parents[3] / "site/factions/noon_exiles/bree_aspen.png",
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


skin = finish("Hands", (0.413, 0.276, 0.216))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.019, 0.011, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000554


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 49, -124, 74),
    (-242, 94, -91, 112),
    (-207, 133, -59, 149),
    (-173, 149, -41, 175),
    (-121, 158, -22, 195),
    (-79, 171, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the widow’s cut cheeks and narrow chin.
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
    f = -24 * g(x - 113, z + 62, 56, 42) + 12 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 43 * g(x, z + 38, 27, 52)
        + 31 * g(x, z + 85, 35, 34)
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
        f += 1.93 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Add folds at the edges of the eyes, cheeks and mouth.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.79 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.47 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Bree. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.694, 0.549, 0.464]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 262 + 0.137 * x - 0.011 * z
py = 99 - 0.137 * z + 0.004 * x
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
pix[:, :, :3] += gate[:, :, None] * 0.273 * (albedo - pix[:, :, :3])

complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.102
tree = complexion.node_tree
im = bpy.data.images.new("Bree • weathered cheeks", width=W, height=D)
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
oval(head - 0.196 * Z, 0.069 * X, 0.066 * Y, 0.179 * Z, skin, torso, 26, 17)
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
        z = 29 + 13 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 2.1 * abs(2 * u - 1) ** 2
        + 2.9 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((27 if k else -26) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.017, 0.011, 0.014]) + grad * np.array(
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
ash = finish("Smoked wool", (0.041, 0.029, 0.031))
hemp = finish("Waxed cotton", (0.328, 0.279, 0.251))
cloud = finish("Silver wave", (0.428, 0.394, 0.371))
shadow = finish("Natural umber", (0.017, 0.009, 0.012))
sleet = finish("Silvered roots", (0.479, 0.417, 0.368))


# Close the skull beneath the hair and headdress.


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


black = finish("Widow jet", (0.009, 0.006, 0.011), 0.124, 0.374)
wine = finish("Noon red", (0.103, 0.016, 0.011))
shade = finish("Eclipse", (0.011, 0.008, 0.011), 0.019, 0.287)
nail = finish("Milk nail", (0.419, 0.289, 0.229))
frame = finish("House brass", (0.417, 0.198, 0.047), 0.681, 0.314)
boot = finish("Salt shoe", (0.041, 0.026, 0.021))
lace = finish("Veil", (0.006, 0.004, 0.006), 0.019, 0.631)
for s in sides:
    for j in range(7):

        def hood(t):
            a = t * pi
            return head + V(
                (
                    s * (0.073 + 0.009 * j) * sin(a),
                    0.036 - (0.124 + 0.008 * j) * cos(a),
                    0.067 + 0.093 * sin(a) + 0.009 * cos(j + 5 * a),
                )
            )

        tube(hood, 0.021, H, shade if j == 1 else black, 31)

    def cap(t, v):
        a = v * pi * s
        r = 0.017 + 0.133 * (1 - t**3)
        return (
            head
            + V(
                (
                    r * sin(a),
                    0.016 - r * cos(a),
                    0.093 * cos(a) + 0.213 * t - 0.041 * t * t,
                )
            ),
            H,
            uv(239 + 13 * v, 71 + 8 * t),
        )

    grid(14, 32, cap, black, s < 0)
    tube(lambda v: cap(0, v)[0], 0.006, H, linen, 29)

    def veil(t, v):
        x = s * (
            0.096 + 0.041 * v + 0.081 * t + 0.279 * v * t + 0.021 * sin(v * 17 + 11 * t)
        )
        y = -0.112 + 0.281 * v + 0.471 * t + 0.071 * t * sin(v * 23 + 3 * t)
        z = (
            0.089
            + 0.091 * sin(pi * v)
            - 0.861 * t
            + 0.174 * v * t
            + 0.047 * t * sin(27 * v)
            + 0.061 * sin(t * 11 + 3 * v)
        )
        return (
            head + V((x, y, z)),
            mix("Head", f"Lock.{s}", ease(t * 1.42)),
            uv(321 + 17 * v, 143 + 169 * t),
        )

    for i in range(26):
        v = i / 26

        def threadline(t):
            return veil(t, v)[0]

        tube(threadline, 0.0037, lambda t: veil(t, v)[1], lace, 39, 4)
    for i in range(27):
        t = i / 27
        tube(lambda v: veil(t, v)[0], 0.0041, veil(t, 0.5)[1], black, 41, 4)
    tube(lambda t: veil(t, 0)[0], 0.009, lambda t: veil(t, 0)[1], black, 34)
    tube(lambda v: veil(1, v)[0], 0.009, veil(1, 0)[1], black, 51)

    def pos(a, r):
        return facepos(s * (107 + r * cos(a)), -61 + r * sin(a), 5)

    for i in range(12):
        a = tau * i / 12
        arc(
            [
                pos(a, 11),
                pos(a - 0.196, 31),
                pos(a, 44),
                pos(a + 0.196, 31),
                pos(a, 11),
            ],
            0.002,
            H,
            lace,
            17,
        )
        bead(pos(a, 44), 0.0029, H, black)
    for r in (11, 23, 39):
        tube(lambda t: pos(t * tau, r), 0.0017, H, black, 29, 4)
    bead(pos(0, 0), 0.006, H, lace)
oval(head + 0.029 * Y + 0.109 * Z, 0.137 * X, 0.129 * Y, 0.106 * Z, black, H, 29, 17)
for j in range(11):
    q = head - (0.159 + 0.013 * j) * Z
    r = 0.081 + 0.004 * cos(j * 2)
    ring(q, r * X, 0.097 * Y + 0.013 * cos(j) * Z, 0.014, torso, linen, 23)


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
        uv(255 + 13 * sin(tau * v), 211 + 39 * u),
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
        lambda t, v: uv(251 + 8 * sin(v * tau), 646 + 82 * t),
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
        [0.124, 0.126, 0.109, 0.086, 0.093, 0.089, 0.081, 0.066, 0.059],
        lambda t, v: uv(159 + 17 * sin(tau * v), 337 + 19 * t),
    )
    oval(
        a - 0.021 * s * X,
        0.131 * X,
        0.141 * Y,
        0.121 * Z,
        shade,
        group(f"Arm.{s}"),
        21,
        11,
    )

    def sleeve(t, v):
        u = 0.171 + 0.679 * t
        q = path([a, k, b], u)
        p = arm(u, v)
        r = (p - q).normalized()
        return (
            p
            + (0.034 + 0.073 * t + 0.017 * sin(t * 17 + v * 23)) * r
            - 0.371 * t * t * max(0, -r.z) * Z,
            aw(u),
            uv(143 + 19 * v, 309 + 107 * t),
        )

    grid(26, 38, sleeve, panel)
    grid(
        7,
        38,
        lambda t, v: (
            sleeve(0.911 + 0.091 * t, v)[0]
            + 0.007
            * (sleeve(0.911 + 0.091 * t, v)[0] - path([a, k, b], 0.816)).normalized(),
            aw(0.841),
            uv(171 + 16 * t, 297 + 136 * v),
        ),
        panel,
    )
    tube(lambda t: sleeve(1, t)[0], 0.009, aw(0.85), linen, 41)

    def skirt(t, v):
        a = s * (0.097 + 3.146 * v)
        r = (
            0.261
            + 0.281 * t
            + 0.029 * sin(17 * a - 3 * t)
            + 0.016 * sin(41 * a + 6 * t)
        )
        p = V(
            (
                r * sin(a),
                -0.043 + 0.061 * t - 0.891 * r * cos(a),
                1.219 - 0.944 * t + 0.031 * t * sin(33 * v) + 0.027 * t * cos(13 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(1.167 * t)),
            uv(147 + 94 * v, 416 + 287 * t),
        )

    grid(39, 83, skirt, panel, s > 0)
    tube(lambda v: skirt(0.977, v)[0], 0.011, group(f"Tail.{s}"), shade, 96)

    def goldbrocade(t, v):
        p, w, _ = skirt(t, 0.056 * v)
        return p + 0.009 * F, w, uv(289 + 31 * v, 411 + 279 * t)

    grid(41, 13, goldbrocade, panel, s > 0)
    for i in range(7):
        p = jerkin(0.381 + 0.061 * i, s * 0.169, 0.009)
        oval(p, 0.013 * X, 0.009 * Y, 0.019 * Z, linen, torso, 11, 7)

    def train(t, v):
        x = (v - 0.5) * 0.129 + 0.069 * s - 0.099
        return (
            V(
                (
                    x,
                    -0.319 - 0.199 * t + 0.031 * sin(11 * v) + 0.019 * cos(t * 17),
                    1.193 - (0.627 + 0.134 * s) * t,
                )
            ),
            mix("Root", "Silk", ease(t * 1.631)),
            uv(231 + 17 * v, 354 + 77 * t),
        )

    grid(36, 14, train, panel, True)
for i in range(6):
    ring(
        root + 0.019 * F + (0.071 + 0.031 * i) * Z,
        0.243 * X,
        0.229 * Y + 0.039 * sin(i * 2) * Z,
        0.029,
        waist,
        wine,
        41,
        8,
    )
w = group("Keys")
for i in range(4):
    p = root + V((0.093 + 0.041 * i, -0.269 + 0.029 * i, 0.056 - 0.023 * i))
    ring(p, 0.037 * X, 0.046 * Z, 0.006, w, frame, 19)
    q = p - (0.213 - 0.026 * i) * Z
    post(p - 0.046 * Z, q, 0.009, w, frame)
    block(q - 0.019 * X, 0.024 * X, 0.009 * Y, 0.013 * Z, w, frame)


w = group("Shade")
post(grip - 0.184 * Z, top + 0.067 * Z, 0.019, w, frame)
arc(
    [
        grip - 0.116 * Z,
        grip - 0.199 * Z,
        grip - 0.071 * X - 0.241 * Z,
        grip - 0.137 * X - 0.199 * Z,
        grip - 0.124 * X - 0.161 * Z,
    ],
    0.021,
    w,
    frame,
    24,
    9,
)
bead(grip - 0.124 * X - 0.161 * Z, 0.024, w, brass)
for h in [-0.159, -0.086, 0.083, 0.167, 0.873, 1.061]:
    ring(grip + h * Z, 0.024 * X, 0.024 * Y, 0.007, w, brass, 16)
w = group("Vanes")
post(top - 0.129 * Z, top + 0.079 * Z, 0.038, w, frame, 14, 0.021)
oval(top + 0.087 * Z, 0.021 * X, 0.021 * Y, 0.029 * Z, brass, w)
# Successive ribs share each side of the canopy. Their weighted
# membrane follows the spokes when the shade closes on the lunge.
for i in range(12):
    a = tau * i / 12
    w = group(f"Rib.{i}")

    def rib(t, v):
        b = a + tau * v / 12
        r = 0.741 * t + 0.013 * sin(pi * t)
        p = (
            top
            + r * (cos(b) * X + sin(b) * Y)
            - (0.301 * t * t + 0.033 * sin(t * pi) - 0.069 * t**4 * sin(pi * v)) * Z
        )
        return p, mix(f"Rib.{i}", f"Rib.{(i+1)%12}", v), uv(109 + 43 * v, 87 + 43 * t)

    grid(21, 17, rib, panel, True)
    tube(lambda t: rib(t, 0)[0], 0.008, w, frame, 23)
    tube(lambda v: rib(1, v)[0], 0.008, lambda v: rib(1, v)[1], frame, 19)
    for u, v in [(0.601, 0.471), (0.791, 0.263), (0.869, 0.702)]:

        def star(t):
            q = t * tau
            r = 0.031 + 0.023 * cos(q * 6)
            return rib(u + r * cos(q), v + 2 * r * sin(q))[0] - 0.006 * Z

        tube(star, 0.003, rib(u, v)[1], brass, 29, 4)
    q = rib(1, 0)[0]
    post(q, q - 0.041 * Z, 0.004, w, frame, 7)
    oval(q - 0.061 * Z, 0.011 * X, 0.011 * Y, 0.023 * Z, brass, w, 9, 7)
w = group("Linen")
q = book + 0.144 * Z
for i in range(3):
    p = q + (0.077 * i - 0.083) * Z
    block(p, 0.154 * X, 0.082 * Y, 0.053 * Z, w, linen)
    arc(
        [
            p - 0.141 * X,
            p - 0.153 * X + 0.061 * F,
            p + 0.091 * F - 0.031 * Z,
            p + 0.153 * X + 0.061 * F,
            p + 0.141 * X,
        ],
        0.011,
        w,
        pearl,
        24,
    )
for s in sides:
    a = q + 0.096 * s * X + 0.143 * Z
    arc(
        [
            q + 0.069 * Y + 0.129 * Z,
            a,
            a + 0.079 * F,
            q + 0.031 * s * X + 0.113 * F + 0.056 * Z,
        ],
        0.031,
        w,
        pearl,
        21,
    )
for i in range(3):
    bead(q + 0.117 * F + (0.061 - 0.049 * i) * Z, 0.007, w, wood)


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
mesh.finish("Bree Aspen • Widow at the first bend")


counts = dict(Idle=193, Move=62, Attack=122, Hit=39, Victory=223, Yield=142)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 122, b / 122, c / 122, d / 122)

    step = float(name == "Move")
    turn = mark(0, 13, 16, 32)
    hush = mark(9, 24, 32, 53)
    lift = mark(27, 44, 48, 65)
    drive = mark(49, 66, 70, 91)
    swing = mark(54, 68, 71, 99)
    draw = mark(69, 92, 97, 121)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    greet = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    search = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    offer = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    lower = beat("Victory", 0.566, 0.776, 0.856, 0.993)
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
            + 0.079 * offer,
            -0.019 * w
            + 0.083 * lift
            - 0.371 * drive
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
            - 0.052 * lower,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.199 * cos(phase) * F + 0.091 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.291 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.077 - 0.051 * w - 0.147 * step - 0.107 * drive - 0.121 * bow))
    body = Q(
        Z,
        0.073 * w
        + 0.104 * step * sin(p)
        - 0.344 * turn
        - 0.297 * hush
        - 0.271 * lift
        + 0.491 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.147 * offer,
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
        - 0.187 * greet
        + 0.214 * lower
        + 0.369 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            -0.071
            - 0.147 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            - 0.381 * drive
            + 0.167 * draw
            + 0.471 * hit
            + 0.334 * greet
            + 0.203 * search
            - 0.234 * lower,
        )
        @ Q(
            X,
            -0.092
            + 0.045 * sin(2 * p)
            - 0.161 * turn
            + 0.144 * hush
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            + 0.341 * search
            + 0.147 * offer
            + 0.397 * lower
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Keys",
        Q(
            X,
            -0.254
            + 0.067 * w
            - 0.193 * step
            - 0.341 * drive
            - 0.136 * shake
            - 0.417 * bow,
        )
        @ Q(Y, 0.117 * sin(p) + 0.213 * lift - 0.349 * drive - 0.199 * lower),
    )
    key(
        "Silk",
        Q(X, -0.087 - 0.193 * step - 0.177 * drive - 0.173 * bow)
        @ Q(
            Y,
            0.096 * sin(p)
            + 0.139 * turn
            - 0.271 * drive
            + 0.114 * draw
            - 0.169 * hit
            - 0.157 * offer,
        ),
    )
    key(
        "Vanes",
        Q(
            Z,
            0.271 * w
            + 0.193 * hush
            - 0.231 * lift
            + 1.647 * drive
            + 0.311 * draw
            - 0.231 * shake
            + 0.571 * greet
            + 0.883 * search
            + 1.647 * offer
            + 0.771 * lower,
        ),
    )
    close = (
        mark(7, 29, 78, 112)
        + 0.651 * beat("Hit", 0, 0.316, 0.517, 0.939)
        + 0.317 * wait
    )
    for i in range(12):
        a = i * tau / 12
        key(
            f"Rib.{i}",
            Q(Y * cos(a) - X * sin(a), 0.019 + 0.011 * sin(2 * p + a) + 1.102 * close),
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
                + 0.117 * offer,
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
                    0.023 * w
                    + 0.094 * turn
                    + 0.119 * hush
                    + 0.114 * lift
                    + 0.226 * drive
                    + 0.109 * draw
                    + 0.071 * hit
                    - 0.123 * greet
                    + 0.161 * offer
                    - 0.039 * bow,
                    -0.071
                    + 0.041 * step * cos(p)
                    - 0.057 * turn
                    + 0.049 * hush
                    + 0.083 * drive
                    - 0.034 * draw
                    - 0.081 * hit
                    - 0.096 * greet
                    - 0.237 * offer
                    - 0.071 * bow,
                    0.021
                    + 0.021 * w
                    + 0.036 * turn
                    + 0.061 * hush
                    + 0.111 * lift
                    + 0.061 * drive
                    + 0.033 * draw
                    + 0.109 * hit
                    + 0.119 * greet
                    + 0.114 * offer
                    - 0.093 * lower
                    - 0.124 * bow,
                )
            )
            rot = Q(
                Z,
                0.107
                + 0.063 * w
                - 0.171 * turn
                + 0.197 * hush
                - 0.196 * drive
                + 0.219 * hit
                - 0.449 * offer,
            )
        else:
            move = V(
                (
                    0.021 * w
                    - 0.097 * turn
                    - 0.217 * hush
                    - 0.237 * lift
                    + 0.263 * drive
                    - 0.161 * draw
                    - 0.217 * hit
                    - 0.153 * shake
                    + 0.043 * greet
                    - 0.081 * lower
                    + 0.039 * bow,
                    -0.097
                    - 0.041 * step * cos(p)
                    - 0.131 * turn
                    - 0.123 * hush
                    - 0.119 * lift
                    - 0.579 * drive
                    - 0.121 * draw
                    - 0.081 * hit
                    - 0.099 * greet
                    - 0.114 * lower
                    - 0.273 * bow,
                    0.006
                    + 0.041 * w
                    + 0.019 * turn
                    + 0.117 * hush
                    + 0.291 * lift
                    + 0.173 * drive
                    + 0.061 * draw
                    + 0.179 * hit
                    + 0.129 * shake
                    + 0.097 * greet
                    + 0.089 * lower
                    + 0.157 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    0.073 * w
                    - 0.116 * turn
                    - 0.191 * lift
                    + 0.133 * drive
                    - 0.119 * draw
                    - 0.126 * hit
                    + 0.103 * greet,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.039 * w
                    - 0.071 * turn
                    + 0.157 * hush
                    + 0.519 * lift
                    + 1.711 * swing
                    + 0.571 * draw
                    + 0.241 * hit
                    + 0.419 * shake
                    - 0.096 * greet
                    + 0.147 * offer
                    + 0.116 * bow,
                )
                @ Q(
                    Y,
                    0.061
                    - 0.046 * w
                    - 0.379 * hush
                    - 0.331 * lift
                    - 0.167 * drive
                    - 0.289 * draw
                    - 0.434 * hit
                    + 0.071 * shake
                    + 0.091 * offer,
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
                + 0.119 * turn
                + 0.107 * lift
                + 0.136 * drive
                + 0.081 * hit
                - 0.049 * greet
                + 0.127 * search
                + 0.051 * offer
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * greet + 0.157 * lower)),
        )
    key("Shade", Q())
    key("Linen", Q())


bake(rig, tuple(counts.values()), pose)
