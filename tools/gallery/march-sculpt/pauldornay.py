"""Paul Dornay • Keeper of the low tide bell. Blender 4.3 -- model.glb."""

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
    "Paul Dornay", bpy.data.armatures.new("Gloamharbor")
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
rng = random.Random(85961)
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
    hip = V((s * 0.164, 0, 1.05))
    knee = V((s * 0.197, -0.051, 0.578))
    ankle = V((s * 0.236, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.324, 0, 1.656))
    elbow = V((s * 0.491, -0.097, 1.303))
    wrist = V((-0.506, -0.378, 1.697)) if s < 0 else V((0.533, -0.256, 1.199))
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
joint("Clapper", grip, grip - 0.341 * Z, "Hand.-1")
joint("Tie", grip + 0.209 * Z, grip + 0.049 * Z - 0.124 * X, "Clapper")
joint("Bell", book, book - 0.336 * Z, "Hand.1")
joint("Tongue", book - 0.221 * Z, book - 0.559 * Z, "Bell")
for s in sides:
    q = head + 0.066 * s * X + 0.106 * F - 0.081 * Z
    joint(f"Beard.{s}", q, q + 0.079 * F - 0.209 * Z, "Head")
for i in range(3):
    q = root - 0.176 * X + 0.254 * F + 0.061 * Z
    joint(f"Float.{i}", q, q + 0.046 * F - 0.291 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Gloam tarcloth",
    Path(__file__).resolve().parents[3]
    / "site/factions/drowned_pilots/paul_dornay.png",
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


skin = finish("Hands", (0.284, 0.129, 0.074))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.189, 0.073, 0.026))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000637


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 74, -137, 74),
    (-242, 124, -101, 112),
    (-207, 153, -68, 149),
    (-173, 164, -47, 175),
    (-121, 172, -17, 195),
    (-79, 177, -4, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the pilot’s heavy brow and broad bridge.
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
    f = -26 * g(x - 113, z + 62, 56, 42) + 22 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 15 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 57 * g(x, z + 38, 27, 52)
        + 29 * g(x, z + 85, 35, 34)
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
        f += 6.47 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Add folds at the edges of the eyes, cheeks and mouth.
    f += 2.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.91 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 4.17 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Paul. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.491, 0.316, 0.224]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 274 + 0.181 * x - 0.017 * z
py = 59 - 0.174 * z - 0.021 * x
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
im = bpy.data.images.new("Paul • weathered cheeks", width=W, height=D)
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
oval(head - 0.191 * Z, 0.099 * X, 0.101 * Y, 0.157 * Z, skin, torso, 26, 17)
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
        z = 24 + 21 * sin(i * pi / 23) + s * 4 + rand(-5, 5)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0025 * (1.21 - t),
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
        - 24.3 * abs(2 * u - 1) ** 2
        + 1.3 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((4 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((19 if k else -17) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.307, 0.134, 0.081]) + grad * np.array(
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
ash = finish("Smoked wool", (0.137, 0.076, 0.044))
hemp = finish("Waxed cotton", (0.271, 0.221, 0.191))
cloud = finish("Silver wave", (0.547, 0.469, 0.381))
shadow = finish("Natural umber", (0.084, 0.031, 0.017))
sleet = finish("Silvered roots", (0.327, 0.159, 0.071))


# Close the skull beneath the hair and headdress.


def base(t, v):
    a = v * tau
    u = t * (0.787 + 1.546 * ease((0.959 - cos(a)) / 0.998))
    return head + V(
        (
            0.123 * sin(a) * sin(u),
            0.032 - 0.152 * cos(a) * sin(u),
            0.173 * cos(u) + 0.019,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, uv(244 + 8 * sin(tau * v), 54 + 12 * t)),
    shadow,
    True,
)


sea = finish("Tide bronze", (0.071, 0.129, 0.107), 0.637, 0.417)
frame = finish("Ship brass", (0.366, 0.157, 0.047), 0.761, 0.297)
twill = finish("Knit rust", (0.119, 0.019, 0.007), 0.041, 0.739)
boot = finish("Tarred sole", (0.026, 0.019, 0.017))
nail = finish("Shell pink", (0.286, 0.173, 0.111))
plate = finish("Eel black", (0.019, 0.021, 0.026), 0.417, 0.293)
fibre = finish("Rope tan", (0.229, 0.126, 0.064))
cream = finish("Shell lime", (0.527, 0.451, 0.347))
umber = finish("Waterlogged", (0.079, 0.039, 0.023))
for s in sides:
    for i in range(27):
        a = 0.124 * i
        r = rand(0.014, 0.047)
        q = head + V(
            (
                0.121 * s * sin(a),
                -0.097 * cos(a),
                0.044 + 0.075 * cos(a) + 0.011 * sin(11 * a + s),
            )
        )
        d = (
            (0.026 + 0.017 * sin(i * 7)) * s * X
            + (0.097 + 0.019 * sin(5 * i)) * Y
            + 0.017 * cos(7 * a) * Z
        )
        arc(
            [
                q,
                q + (0.039 + 0.022 * sin(17 * a + s)) * Z + 0.011 * s * X,
                q + 0.076 * Y + (0.047 + 0.011 * cos(17 * a)) * Z,
                q + d + 0.024 * Z,
                q + d + 0.054 * Y - 0.077 * Z,
                q + d + 0.083 * Y - (0.198 + 0.032 * sin(i * 3)) * Z + 0.041 * s * X,
            ],
            lambda t: 0.013 * (1 - t**3),
            lambda t: mix("Head", f"Lock.{s}", ease(1.971 * t - 0.853)),
            rng.choice([ash, shadow, hair, sleet]),
            27,
            6,
        )
        arc(
            [
                q,
                q + 0.039 * Z + r * s * X,
                q + 0.059 * Y + 0.057 * Z + r * s * X,
                q + d + 0.028 * Z,
                q + d + 0.074 * Y - 0.041 * Z,
            ],
            lambda t: 0.002 * (1 - t**3),
            H,
            rng.choice([hemp, sleet, hair]),
            21,
            4,
        )
    p = head + 0.117 * s * X - 0.023 * Z
    oval(p, 0.023 * X, 0.023 * Y, 0.044 * Z, skin, H)
    ring(p + 0.011 * F, 0.021 * X, 0.039 * Z, 0.006, H, blush, 17)
    w = group(f"Beard.{s}")
    for i in range(34):
        a = i * 0.047
        q = head + V((s * 0.107 * sin(a), -0.114 * cos(a), -0.077 + 0.043 * sin(a)))
        tip = (
            q
            + (0.101 + 0.059 * sin(a)) * F
            - (0.249 - 0.116 * sin(a) + rand(-0.021, 0.031)) * Z
        )

        def wave(t):
            return (
                q.lerp(tip, t)
                + 0.017 * sin(17 * t + i) * sin(pi * t) * X
                + 0.021 * F * sin(t * pi * 3)
            )

        wt = lambda t: mix("Head", f"Beard.{s}", ease(t * 1.719))
        tube(
            wave,
            lambda t: 0.017 * (1 - t**3),
            wt,
            (
                rng.choice([ash, shadow, hair, sleet])
                if i > 8
                else rng.choice([hemp, cloud, sleet])
            ),
            24,
            6,
        )
        tube(
            lambda t: wave(t) + 0.009 * F,
            lambda t: 0.0027 * (1 - t * t),
            wt,
            rng.choice([hemp, sleet, hair]),
            23,
            4,
        )
    for i in range(11):
        q = facepos(s * (11 + 3 * i), -67 + i, 7)
        a = q + 0.036 * s * X + 0.011 * F - 0.006 * Z
        arc(
            [
                q,
                a,
                a + 0.029 * s * X - 0.019 * Z,
                a + 0.071 * s * X - 0.041 * Z - 0.023 * F,
                a + 0.085 * s * X - 0.048 * Z - 0.046 * F,
            ],
            lambda t: 0.006 * (1 - t * t),
            H,
            rng.choice([ash, hair, sleet]),
            17,
            5,
        )

    for i in range(11):
        a = 0.19 * i + 0.23
        q = head + V((0.111 * s * sin(a), -0.105 * cos(a), 0.031 + 0.072 * cos(a)))

        def strand(t):
            return (
                q
                + (0.017 + 0.031 * sin(11 * t + i)) * s * X
                + (0.191 * t + 0.011 * cos(14 * t + i)) * Y
                + (0.081 * sin(4 * t) - 0.147 * t * t + 0.007 * sin(18 * t)) * Z
            )

        tube(
            strand,
            lambda t: 0.0047 * (1 - t * t),
            lambda t: mix("Head", f"Lock.{s}", ease(1.918 * t - 0.717)),
            [hair, shadow, ash][i % 3],
            23,
            5,
        )
    for i in range(3):
        tube(
            lambda t: facepos(
                s * (11 + 103 * t), 75 + i * 15 + 7 * sin(6 * t) - 7 * t, 1.9
            ),
            lambda t: 0.00076 * sin(pi * t),
            H,
            fold,
            19,
            4,
        )

# Combed waves follow the crown right down the nape.
for i in range(-12, 13):
    s = 1 if i >= 0 else -1
    x = i / 13

    def crown(t):
        a = -0.441 + t * 2.581
        r = (1 - 0.914 * x * x) ** 0.5
        return head + V(
            (
                0.124 * x + 0.005 * sin(11 * t + 2 * i),
                0.034 + 0.162 * r * sin(a),
                0.021 + 0.175 * r * cos(a),
            )
        )

    tube(
        crown,
        lambda t: 0.0127 * (1 - 0.492 * t * t),
        H,
        [ash, shadow, hair, ash, sleet][i % 5],
        26,
        6,
    )
    tube(
        lambda t: crown(t)
        + 0.011 * (Y * sin(-0.441 + t * 2.581) + Z * cos(-0.441 + t * 2.581)),
        lambda t: 0.0019 * (1 - 0.713 * t),
        H,
        [hair, sleet, ash][i % 3],
        23,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.317, 0.249, 0.904),
            (0.311, 0.236, 1.087),
            (0.317, 0.249, 1.279),
            (0.334, 0.261, 1.411),
            (0.351, 0.276, 1.519),
            (0.346, 0.219, 1.608),
            (0.291, 0.173, 1.683),
            (0.123, 0.121, 1.726),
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
        uv(298 + 15 * sin(tau * v), 159 + 41 * u),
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
            + 0.004 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def shell(q, d, w, r):
    v = d.cross(X).normalized()
    u = v.cross(d).normalized()
    p = q + d * r
    post(q, p, r, w, cream, 7, 0.73 * r)
    ring(p, 0.617 * r * u, 0.617 * r * v, 0.193 * r, w, fibre, 9, 4)
    oval(p + 0.064 * r * d, 0.491 * r * u, 0.491 * r * v, 0.117 * r * d, boot, w, 7, 4)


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
        lambda t, v: uv(264 + 15 * sin(v * tau), 646 + 82 * t),
    )
    oval(b + 0.067 * F - 0.047 * Z, 0.117 * X, 0.186 * Y, 0.061 * Z, boot, shoe, 19, 13)
    oval(b + 0.069 * F - 0.096 * Z, 0.119 * X, 0.196 * Y, 0.015 * Z, dark, shoe, 21, 13)
    post(b - 0.036 * Z, k, 0.096, shin, boot, 21, 0.141)
    for j in range(6):
        p = b.lerp(k, 0.119 + 0.091 * j)
        ring(
            p,
            (0.103 + 0.006 * j) * X,
            (0.102 + 0.006 * j) * Y + 0.023 * s * Z,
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
        [0.137, 0.164, 0.153, 0.149, 0.137, 0.124, 0.107, 0.096, 0.077],
        lambda t, v: uv(151 + 12 * sin(tau * v), 169 + 31 * t),
    )
    oval(
        a - 0.037 * s * X,
        0.209 * X,
        0.173 * Y,
        0.163 * Z,
        panel,
        group(f"Arm.{s}"),
        19,
        13,
        uv(184, 139),
    )
    for j in range(4):
        t = 0.037 + 0.071 * j
        for i in range(14):
            p = arm(t, i / 14)
            d = (p - path([a, k, b], t)).normalized()
            v = d.cross(Z).normalized()
            oval(
                p + 0.047 * d,
                v * 0.057,
                d * 0.019,
                Z * 0.087 - 0.026 * d,
                plate,
                aw(t),
                11,
                8,
            )
            bead(p + 0.073 * d + 0.041 * Z, 0.006, aw(t), frame)
    axis = (k - b).normalized()
    u = axis.cross(X).normalized()
    v = axis.cross(u)
    w = group(f"Forearm.{s}")
    post(b + 0.027 * axis, b + 0.197 * axis, 0.091, w, boot, 23, 0.143)
    for i in range(8):
        q = b + (0.027 + 0.023 * i) * axis
        r = 0.096 + 0.007 * i
        ring(q, r * u, r * v, 0.011, w, plate if i % 3 else boot, 24)
    p = legs[s][2] + 0.231 * F - 0.054 * Z
    for i in range(7):
        x = 0.026 * (i - 3)
        shell(p + x * X - 0.046 * Y + 0.991 * x * x * Y, F, shoe, 0.016)

    def oilcoat(t, v):
        a = s * (0.219 + 3.041 * v)
        r = (
            0.341
            + 0.141 * t
            + 0.026 * sin(21 * a - 3 * t)
            + 0.021 * cos(31 * a + 4 * t)
        )
        p = V(
            (
                r * sin(a),
                0.059 * t - 0.861 * r * cos(a),
                1.226
                - (0.686 + 0.177 * v) * t
                + 0.031 * t * sin(31 * a)
                + 0.059 * t * sin(11 * a),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(1.191 * t)),
            uv(163 + 71 * v, 349 + 197 * t),
        )

    grid(36, 81, oilcoat, panel, s > 0)
    tube(lambda v: oilcoat(1, v)[0], 0.011, group(f"Tail.{s}"), boot, 86)
    for j in range(11):
        p, w, _ = oilcoat(0.087 + 0.079 * j, 0.036)
        bead(p, 0.011, w, frame)

    def belt(t, v):
        x = s * (-0.267 + 0.529 * t) + 0.066 * (v - 0.5)
        return (
            V((x, -0.334 + 0.893 * x * x, 1.171 + 0.531 * t - 0.071 * (v - 0.5))),
            torso,
            uv(279 + 21 * v, 182 + 63 * t),
        )

    grid(29, 6, belt, panel, s < 0)
    tube(lambda t: belt(t, 0)[0], 0.009, torso, boot, 29)
    tube(lambda t: belt(t, 1)[0], 0.009, torso, boot, 29)
ring(
    V((0, -0.362, 1.476)),
    0.051 * X + 0.041 * Z,
    0.049 * X - 0.051 * Z,
    0.011,
    torso,
    frame,
    17,
)
for j in range(6):
    ring(
        V((0, -0.031, 1.627 + 0.026 * j)),
        (0.286 - 0.017 * j) * X,
        (0.243 - 0.017 * j) * Y + 0.049 * Z + 0.033 * sin(j) * X,
        0.041,
        torso,
        twill,
        39,
    )
for j in range(2):
    ring(
        root + 0.026 * F + (0.061 + 0.081 * j) * Z,
        0.339 * X,
        0.297 * Y + 0.069 * j * X,
        0.039,
        waist,
        boot,
        41,
    )
    ring(
        root + 0.341 * F + 0.087 * X + (0.061 + 0.081 * j) * Z,
        0.069 * X,
        0.047 * Z,
        0.011,
        waist,
        frame,
        15,
    )
for i in range(3):
    w = group(f"Float.{i}")
    p = root - 0.176 * X + 0.311 * F + 0.061 * Z
    q = p - 0.104 * i * X - (0.167 + 0.089 * i) * Z + 0.034 * F
    arc([p, p - 0.053 * Z - 0.036 * i * X, q], 0.016, w, fibre, 19)
    oval(q, 0.071 * X, 0.071 * Y, 0.081 * Z, sea if i % 2 else boot, w)
    for j in range(4):
        a = j * pi / 4
        ring(q, 0.079 * (X * sin(a) + F * cos(a)), 0.087 * Z, 0.006, w, fibre, 23, 4)
    ring(q, 0.077 * X, 0.077 * Y, 0.006, w, fibre, 21, 4)


w = group("Clapper")
post(grip - 0.884 * Z, grip + 0.219 * Z, 0.034, w, umber, 19, 0.029)
p = grip - 0.837 * Z
post(p - 0.133 * Z, p + 0.191 * Z, 0.083, w, umber, 21, 0.079)
oval(p - 0.127 * Z, 0.086 * X, 0.087 * Y, 0.079 * Z, umber, w)
oval(p + 0.166 * Z, 0.084 * X, 0.084 * Y, 0.109 * Z, umber, w)
for i in range(17):
    a = tau * i / 17
    d = X * sin(a) + F * cos(a)
    arc(
        [
            p - 0.176 * Z + 0.061 * d,
            p - 0.116 * Z + 0.084 * d,
            p + 0.106 * Z + 0.081 * d,
            p + 0.201 * Z + 0.077 * d,
            p + 0.277 * Z + 0.031 * d,
        ],
        0.005,
        w,
        boot if i % 3 else plate,
        24,
        5,
    )
for i in range(29):
    a = rand(0, tau)
    d = X * sin(a) + F * cos(a)
    shell(p + 0.079 * d + rand(-0.131, 0.064) * Z, d, w, rand(0.011, 0.026))
for j in range(5):
    ring(grip + (0.157 + 0.013 * j) * Z, 0.041 * X, 0.041 * Y, 0.009, w, fibre, 19)
w = group("Tie")
q = grip + 0.191 * Z - 0.037 * X
for s in sides:
    arc(
        [
            q,
            q - 0.029 * X - 0.043 * Z,
            q - 0.066 * X - 0.174 * Z,
            q - 0.091 * X - 0.224 * Z + 0.014 * s * Y,
        ],
        0.009,
        w,
        fibre,
        21,
    )
bead(q - 0.091 * X - 0.221 * Z, 0.023, w, fibre)
w = group("Bell")
ring(book - 0.081 * Z, 0.084 * X, 0.083 * Z, 0.021, w, sea, 27)
q = book - 0.174 * Z
post(q + 0.029 * Z, q - 0.041 * Z, 0.041, w, sea)


def bell(t, v):
    z, r = profile(
        [
            (0, 0.001),
            (0.011, 0.069),
            (0.034, 0.109),
            (0.071, 0.139),
            (0.167, 0.147),
            (0.267, 0.167),
            (0.321, 0.191),
            (0.377, 0.231),
            (0.397, 0.234),
            (0.401, 0.219),
            (0.334, 0.176),
            (0.223, 0.139),
            (0.099, 0.119),
            (0.051, 0.077),
            (0.031, 0.001),
        ],
        t,
    )
    a = tau * v
    return (
        q - z * Z + r * (sin(a) * X + cos(a) * F),
        w,
        uv(458 + 28 * sin(a), 451 + 279 * z),
    )


grid(32, 63, bell, panel, True)
for z, r in [(0.071, 0.139), (0.284, 0.176), (0.316, 0.189), (0.391, 0.233)]:
    ring(q - z * Z, r * X, r * Y, 0.007, w, frame, 43)
for j in range(13):
    a = j * tau / 13
    d = sin(a) * X + cos(a) * F
    v = Z.cross(d)
    p = q + 0.143 * d - 0.086 * Z
    arc([p - 0.033 * v - 0.039 * Z, p, p + 0.033 * v - 0.039 * Z], 0.005, w, frame)
    p = q + 0.191 * d - 0.314 * Z
    arc([p - 0.046 * v, p - 0.019 * d + 0.034 * Z, p + 0.046 * v], 0.005, w, frame)
p = q + 0.183 * F - 0.249 * Z
arc(
    [p - 0.087 * X + 0.016 * Z + 0.026 * Y, p, p + 0.101 * X + 0.017 * Z + 0.026 * Y],
    0.009,
    w,
    frame,
)
for i in range(2):
    m = p + (0.057 * i - 0.037) * X
    post(m, m + (0.143 - 0.031 * i) * Z + 0.034 * Y, 0.004, w, frame, 8)
    for j in range(2):
        b = m + 0.031 * (j + 1) * Z + 0.011 * Y
        arc([b - 0.026 * X, b, b + 0.026 * X], 0.004, w, frame)
w = group("Tongue")
post(q - 0.034 * Z, q - 0.371 * Z, 0.014, w, boot)
oval(q - 0.376 * Z, 0.037 * X, 0.036 * Y, 0.051 * Z, sea, w)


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
mesh.finish("Paul Dornay • Keeper of the low tide bell")


counts = dict(Idle=184, Move=59, Attack=118, Hit=43, Victory=216, Yield=128)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 118, b / 118, c / 118, d / 118)

    step = float(name == "Move")
    turn = mark(0, 16, 19, 33)
    hush = mark(13, 29, 34, 51)
    lift = mark(31, 49, 53, 67)
    drive = mark(51, 68, 72, 89)
    swing = mark(56, 70, 74, 92)
    draw = mark(71, 86, 96, 117)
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
            - 0.411 * drive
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
        to = b + step * (0.207 * cos(phase) * F + 0.091 * max(0, sin(phase)) ** 2 * Z)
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
        - 0.297 * hush
        - 0.324 * lift
        + 0.543 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.221 * offer,
    ) @ Q(
        X,
        0.041
        + 0.027 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.316 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * greet
        + 0.417 * lower
        + 0.312 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.071
            - 0.191 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            - 0.364 * drive
            + 0.167 * draw
            + 0.314 * hit
            + 0.439 * greet
            + 0.176 * search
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
            + 0.074 * search
            + 0.147 * offer
            + 0.171 * lower
            + 0.233 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Tie",
        Q(
            X,
            -0.216
            + 0.069 * w
            + 0.309 * step
            - 0.439 * turn
            + 0.237 * hush
            - 0.149 * lift
            + 0.431 * drive
            - 0.291 * draw
            + 0.319 * hit
            + 0.211 * lower,
        ),
    )
    key(
        "Tongue",
        Q(
            Y,
            0.167 * sin(3 * p)
            + 0.134 * step * cos(p)
            - 0.331 * turn
            + 0.389 * lift
            - 0.319 * drive
            + 0.319 * draw
            - 0.351 * hit
            + 0.363 * sin(11 * p) * greet,
        ),
    )
    # Hold the bell level as the barnacled clapper swings into its lip.
    steady = beat("Victory", 0.296, 110 / 216, 120 / 216, 0.769)
    strike = beat("Victory", 0.394, 118 / 216, 119 / 216, 0.697)
    bellrot = Q(
        X,
        0.114 * w
        - 0.197 * step
        + 0.213 * turn
        - 0.217 * lift
        + 0.231 * drive
        - 0.279 * hit
        + 0.461 * sin(6 * p) * greet
        - 0.147 * lower,
    ) @ Q(
        Y,
        -0.063
        + 0.214 * cos(p)
        + 0.311 * turn
        - 0.217 * lift
        - 0.117 * drive
        + 0.141 * shake
        + 0.579 * cos(7 * p) * greet,
    )
    key("Bell", bellrot.slerp(Q(), steady))
    for i in range(3):
        key(
            f"Float.{i}",
            Q(
                X,
                -0.193
                + 0.111 * cos(p + i * 0.167)
                - 0.219 * step
                - 0.319 * drive
                + 0.107 * hit
                - 0.237 * bow,
            )
            @ Q(
                Y,
                0.131 * sin(2 * p + i * 0.231)
                + 0.211 * step
                - 0.217 * turn
                + 0.213 * drive
                - 0.171 * draw
                - 0.141 * lower,
            ),
        )
    for s in sides:
        key(
            f"Beard.{s}",
            Q(
                X,
                -0.077
                + 0.061 * cos(p)
                - 0.117 * step
                - 0.173 * hush
                + 0.261 * lift
                - 0.371 * drive
                + 0.341 * hit
                - 0.179 * shake
                - 0.143 * greet
                - 0.191 * bow,
            )
            @ Q(
                Y,
                0.067 * sin(2 * p + 1.127 * s)
                - 0.163 * turn
                + 0.214 * lift
                - 0.197 * draw
                + 0.093 * offer,
            ),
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
                    0.029 * w
                    - 0.183 * turn
                    + 0.241 * hush
                    + 0.157 * lift
                    + 0.119 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * greet
                    - 0.131 * offer
                    - 0.149 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * hush
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * greet
                    - 0.257 * offer
                    - 0.131 * bow,
                    0.027
                    + 0.021 * w
                    + 0.047 * turn
                    + 0.132 * hush
                    + 0.041 * lift
                    + 0.093 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.491 * greet
                    + 0.111 * offer
                    - 0.087 * lower
                    + 0.094 * bow,
                )
            )
            rot = Q(
                Z,
                0.097
                + 0.081 * w
                - 0.213 * turn
                + 0.331 * hush
                - 0.097 * drive
                + 0.214 * hit
                - 0.117 * offer,
            )
        else:
            move = V(
                (
                    0.031 * w
                    - 0.116 * turn
                    + 0.061 * hush
                    - 0.079 * lift
                    + 0.419 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * greet
                    + 0.109 * lower
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * hush
                    + 0.033 * lift
                    - 0.589 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * greet
                    - 0.186 * lower
                    - 0.237 * bow,
                    0.048
                    + 0.039 * w
                    + 0.053 * turn
                    + 0.284 * hush
                    + 0.641 * lift
                    + 0.238 * drive
                    + 0.331 * draw
                    + 0.127 * hit
                    + 0.154 * greet
                    + 0.111 * lower
                    + 0.247 * bow,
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
                    + 0.136 * greet,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.046 * w
                    - 0.092 * turn
                    - 0.314 * hush
                    - 0.711 * lift
                    - 1.471 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.137 * greet
                    - 0.131 * offer
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w + 0.497 * lift - 0.016 * drive + 0.391 * draw)
            )
        target = b + move
        centre = V((0.431, -0.477, 1.611))
        if s > 0:
            target += (centre - target) * steady
            rot = rot.slerp(Q(), steady)
        else:
            peal = Q(Y, -0.856)
            contact = centre + V((-0.232, -0.043, -0.634))
            target += (contact - peal @ V((0.055, -0.043, -1.111)) - target) * strike
            rot = rot.slerp(peal, strike)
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
                - 0.112 * greet
                + 0.127 * search
                + 0.051 * offer
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * greet + 0.157 * lower)),
        )
    key("Clapper", Q())


bake(rig, tuple(counts.values()), pose)
