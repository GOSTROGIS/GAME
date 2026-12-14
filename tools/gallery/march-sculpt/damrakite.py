"""Damra Kite • Surface diver. Blender 4.3 -- model.glb."""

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
    "Damra Kite", bpy.data.armatures.new("Anchor Field")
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
rng = random.Random(19522)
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
    shoulder = V((s * 0.237, 0, 1.656))
    elbow = V((s * 0.351, -0.038, 1.309))
    wrist = V((-0.424, -0.112, 1.017)) if s < 0 else V((0.477, -0.314, 1.551))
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


grip = arms[-1][2] + 0.045 * Y - 0.104 * Z
for j in range(6):
    p = grip - 0.091 * j * Z
    joint(f"Link.{j}", p, p - 0.091 * Z, f"Link.{j-1}" if j else "Hand.-1")
p = grip - 0.546 * Z
joint("Ring", p, p - 0.126 * Z, "Link.5")
piece = arms[1][2] + 0.059 * Y - 0.108 * Z
joint("Bread", piece, piece - 0.046 * Z, "Hand.1")
belt = root - 0.216 * X + 0.139 * F + 0.121 * Z
joint("Lantern", belt, belt - 0.353 * Z, "Root")
postring = V((0.213, -0.146, 1.736))
joint("Tether", postring, postring + 0.223 * Z, "Chest")


mesh.sculpt()
panel = mesh.front = paint(
    "Salt leather",
    Path(__file__).resolve().parents[3] / "site/factions/chain_divers/damra_kite.png",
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


skin = finish("Hands", (0.211, 0.097, 0.061))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.317, 0.291, 0.252))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000552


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


# Adapt the Reed Sisters face loft to the diver’s strong brow and square jaw.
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
        + 44 * g(x, z + 38, 27, 52)
        + 38 * g(x, z + 85, 35, 34)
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
    f += 4.57 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.69 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Damra. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.438, 0.225, 0.137]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 228 + 0.081 * x - 0.014 * z
py = 46 - 0.049 * z - 0.012 * x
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
im = bpy.data.images.new("Damra • weathered cheeks", width=W, height=D)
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
oval(head - 0.198 * Z, 0.071 * X, 0.075 * Y, 0.168 * Z, skin, torso, 26, 17)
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
                        (0.053 + tint, 0.043 + tint, 0.028 + tint)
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
        z = 35 + 19 * sin(i * pi / 23) + s * 4 - i * 0.71 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00134 * (1.1 - t),
            H,
            rng.choice([pearl, pearl, hair]),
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
        + ((11 if k else -10) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.289, 0.132, 0.083]) + grad * np.array(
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
ash = finish("Smoked wool", (0.429, 0.407, 0.367))
hemp = finish("Waxed cotton", (0.361, 0.332, 0.313))
cloud = finish("Silver wave", (0.772, 0.749, 0.684))
shadow = finish("Natural umber", (0.182, 0.166, 0.157))
sleet = finish("Silvered roots", (0.613, 0.571, 0.503))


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


frame = finish("Patinated bronze", (0.218, 0.113, 0.046), 0.777, 0.322)
lens = finish("Scoured brass", (0.483, 0.283, 0.114), 0.713, 0.298)
glass = finish("Boreal lens", (0.079, 0.491, 0.503), 0.237, 0.149, 0.369)
nail = finish("Salt nails", (0.229, 0.108, 0.069), 0.087, 0.422)
wine = finish("Tarred cord", (0.139, 0.034, 0.012), 0.126, 0.601)
boot = finish("Tallow leather", (0.058, 0.033, 0.023), 0.184, 0.571)
lead = finish("Lead soles", (0.118, 0.09, 0.068), 0.639, 0.547)
chalk = finish("Chalk lashes", (0.839, 0.775, 0.679), 0.039, 0.666)
chain = finish("Oil blackened iron", (0.052, 0.043, 0.041), 0.772, 0.374)
pale = finish("Yeast", (0.731, 0.437, 0.178), 0.062, 0.709)
crust = finish("Fired crust", (0.279, 0.091, 0.013), 0.061, 0.632)
flame = finish("Lamp heart", (0.974, 0.566, 0.158), 0.044, 0.176, 1.716)
for s in sides:
    q = head + V((s * 0.103, -0.011, -0.039))
    oval(q, 0.019 * X, 0.023 * Y, 0.041 * Z, skin, H, 15, 9)
    oval(q + 0.012 * s * X, 0.009 * X, 0.016 * Y, 0.022 * Z, blush, H, 12, 8)
    for j in range(43):
        a = 1.04 + 0.055 * j
        pts = []
        for k in range(17):
            t = k / 16
            v = a + 0.083 * cos(13 * t + 0.131 * j)
            u = 0.673 + 1.746 * t
            r = 0.122 + 0.014 * sin(13 * t + 0.147 * j)
            q = head + V(
                (
                    s * r * sin(a) * sin(u),
                    0.017 - 0.151 * cos(a) * sin(u) + 0.017 * t**3,
                    0.174 * cos(u) + 0.014 * sin(15 * t + j),
                )
            )
            pts.append(q)
        lock(
            pts,
            0.0086,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.541) * 1.92)),
            j % 4 == 0,
            13,
        )
    # Salt-white eyebrows bend around an old scar at the outer corner.
    for i in range(27):
        u = i / 26
        x = s * (36 + 86 * u)
        z = -6 + 8 * u + sin(pi * u) ** 0.74 * (12 + 4 * (1 - u))
        p = facepos(x, z, 3.1 + 7.6 * sin(pi * u) ** 0.74)
        n = 5 + 8 * u
        arc(
            [
                p,
                p + 0.003 * F + 0.002 * s * X,
                p + 0.005 * F + 0.004 * s * X + 0.005 * Z,
            ],
            lambda t: 0.00079 * (1 - 0.916 * t),
            H,
            chalk,
            5,
            4,
        )
    for i in range(23):
        x = s * (24 + i * 4.3)
        z = 37 + 14 * sin(i * pi / 22) - i * 0.529
        if s > 0 and 15 < i < 20:
            continue
        arc(
            [
                facepos(x, z, 1.7),
                facepos(x + s * 11, z + 8, 2.2),
                facepos(x + s * 19, z + 4, 1.9),
            ],
            lambda t: 0.00116 * (1 - 0.811 * t),
            H,
            chalk,
            5,
            4,
        )
    for j in range(42):
        x = s * rand(41, 136)
        z = rand(-114, -33)
        bead(facepos(x, z, 0.86), rand(0.00047, 0.00131), H, fold if j % 3 else blush)
tube(
    lambda t: facepos(133 - 51 * t, 119 - 117 * t, 1.2),
    lambda t: 0.0017 * sin(t * pi),
    H,
    blush,
    21,
    5,
)
tube(
    lambda t: facepos(137 - 51 * t, 119 - 117 * t, 1.2),
    lambda t: 0.001 * sin(t * pi),
    H,
    skin,
    21,
    5,
)
for j in range(6):
    p = mouth(0.34 + 0.059 * j, 0, 1)
    oval(p - 0.0013 * Z - 0.001 * F, 0.0029 * X, 0.001 * Y, 0.0024 * Z, linen, H, 7, 5)
for s in sides:
    for i in range(28):
        u = i / 27
        pts = [
            head + V((s * x, y, z + 0.006 * sin(i + j)))
            for j, (x, y, z) in enumerate(
                [
                    (0.087 * u, -0.096 + 0.024 * u, 0.103 - 0.041 * u),
                    (0.091 * u, -0.088 + 0.027 * u, 0.139 - 0.038 * u),
                    (0.098 * u, -0.023, 0.157 - 0.04 * u),
                    (0.105 * u, 0.043, 0.157 - 0.037 * u),
                    (0.118 * u, 0.107, 0.091 - 0.062 * u),
                    (0.126 * u, 0.141, 0.031 - 0.067 * u),
                ]
            )
        ]
        lock(pts, 0.0073, lambda t: H, i % 3 == 0, 12)
    for i in range(7):
        pts = [
            head + V((s * x, y + 0.011 * i, z))
            for x, y, z in [
                (0.079, -0.067, 0.081),
                (0.109, -0.061, 0.047),
                (0.131, -0.019, 0.044),
                (0.146, 0.017, 0.031),
                (0.139, 0.031, -0.018),
            ]
        ]
        arc(pts, lambda t: 0.0021 * (1 - 0.893 * t), H, sleet, 14, 4)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.247, 0.181, 0.904),
            (0.229, 0.179, 1.087),
            (0.191, 0.144, 1.279),
            (0.211, 0.171, 1.411),
            (0.243, 0.187, 1.519),
            (0.251, 0.151, 1.608),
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
        uv(186 + 14 * sin(v * tau), 239 - 52 * u),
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


def buckle(c, x, z, w):
    for s in sides:
        post(c + s * x - z, c + s * x + z, 0.006, w, lens, 7)
        post(c + s * z - x, c + s * z + x, 0.006, w, lens, 7)
    post(c - 0.79 * x, c + 0.24 * x, 0.004, w, frame, 7)


def colony(p, w, n):
    for j in range(n):
        q = p + V((rand(-0.026, 0.026), rand(-0.016, 0.016), rand(-0.021, 0.021)))
        r = rand(0.004, 0.014)
        post(q, q + 0.016 * F, r, w, linen, 7, 0.644 * r)
        ring(q + 0.016 * F, 0.674 * r * X, 0.699 * r * Z, 0.0017, w, chalk, 8, 4)
        bead(q + 0.014 * F, 0.521 * r, w, tar)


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
        [0.119, 0.131, 0.123, 0.097, 0.104, 0.103, 0.081, 0.072, 0.055],
        lambda t, v: uv(211 + 11 * sin(tau * v), 436 + 118 * t),
    )
    oval(b + 0.069 * F - 0.031 * Z, 0.091 * X, 0.187 * Y, 0.067 * Z, boot, shoe, 19, 11)
    oval(b + 0.066 * F - 0.079 * Z, 0.097 * X, 0.193 * Y, 0.032 * Z, lead, shoe, 24, 14)
    ring(b + 0.067 * F - 0.064 * Z, 0.093 * X, 0.184 * Y, 0.011, shoe, chain, 29)
    for j in range(13):
        bead(
            b
            + 0.068 * F
            + 0.094 * cos(j * 0.483) * X
            + 0.182 * sin(j * 0.483) * F
            - 0.061 * Z,
            0.008,
            shoe,
            lens,
        )
    post(b, b.lerp(k, 0.551), 0.081, shin, boot, 19, 0.091)
    for j in [0, 1]:
        p = b.lerp(k, 0.093 + 0.423 * j)
        ring(p, 0.087 * X, 0.092 * Y, 0.017, shin, boot, 21)
        buckle(p + 0.102 * F, 0.024 * X, 0.018 * Z, shin)
    p = k + 0.071 * F
    oval(p, 0.097 * X, 0.061 * Y, 0.128 * Z, frame, shin, 19, 15)
    ring(p + 0.031 * F, 0.094 * X, 0.117 * Z, 0.009, shin, lead, 24)
    for i in range(8):
        bead(
            p + 0.044 * F + 0.089 * cos(i * tau / 8) * X + 0.104 * sin(i * tau / 8) * Z,
            0.009,
            shin,
            lens,
        )
    for j in [0.389, 0.598, 0.679]:
        tube(lambda v: leg(j + 0.031 * sin(tau * v), v), 0.013, lw(j), boot, 26)
    for i in range(4):
        p = (
            b
            + 0.067 * F
            + 0.089 * cos(1.233 * i) * X
            + 0.18 * sin(1.233 * i) * F
            - 0.039 * Z
        )
        colony(p, shoe, 5)
    colony(b + 0.076 * F + 0.049 * Z, shin, 8)
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.096, 0.119, 0.102, 0.096, 0.089, 0.093, 0.071, 0.058, 0.048],
        lambda t, v: uv(172 + 27 * sin(tau * v), 163 + 84 * t),
    )
    grid(
        11,
        22,
        lambda t, v: (
            arm(0.673 + 0.327 * t, v)
            + 0.007
            * (
                arm(0.673 + 0.327 * t, v) - path([a, k, b], 0.673 + 0.327 * t)
            ).normalized(),
            aw(0.673 + 0.327 * t),
            (t, v),
        ),
        skin,
    )
    for i in range(4):
        u = 0.513 + 0.051 * i
        tube(
            lambda v: arm(u + 0.021 * sin(tau * v), v),
            0.016,
            aw(u),
            tar if i % 2 else boot,
            22,
        )

    def guard(t, v):
        u = tau * v
        return (
            a
            + 0.156 * (X * sin(u) + F * cos(u)) * sin(t * 0.5 * pi)
            + 0.101 * Z * cos(0.57 * pi * t)
            + 0.011 * cos(u * 11) * t * t * Z,
            aw(0.021),
            (v, t),
        )

    grid(13, 26, guard, chain, True)
    tube(lambda v: guard(0.991, v)[0], 0.006, aw(0.021), lead, 27)
    for i in range(8):
        bead(guard(0.837, i * 0.125)[0], 0.007, aw(0.021), frame)
    # Two broad canvas straps cross at different heights front and back.
    for back in [False, True]:

        def webbing(t, v):
            u = 0.089 + 0.789 * t
            a = pi * back + s * (2 * t - 1) * 1.175 + 0.462 * (v - 0.5)
            p = jerkin(u, a, 0.034 + 0.017 * (s > 0))
            return p, jw(u), uv(229 + 8 * v, 172 + 8 * t)

        grid(31, 12, webbing, panel)
        for v in [0.036, 0.963]:
            tube(
                lambda t: webbing(t, v)[0],
                0.004,
                lambda t: webbing(t, v)[1],
                straw,
                29,
                5,
            )
            stitch(
                lambda t: webbing(t, v)[0] + 0.003 * F,
                lambda t: webbing(t, v)[1],
                tar,
                27,
                0.0014,
            )
        if not back:
            p, w, _ = webbing(0.713, 0.5)
            buckle(
                p + 0.009 * F, 0.049 * X - 0.029 * s * Z, 0.037 * Z + 0.033 * s * X, w
            )

    # The ends of the harness fray beyond the hip knots.
    def streamer(t, v):
        p = root + V(
            (
                s * (0.178 + 0.119 * t) + 0.074 * (v - 0.5),
                -0.168 - 0.143 * t + 0.021 * sin(t * 14 + v * 5),
                0.169 - 0.436 * t + 0.069 * s * t,
            )
        )
        return p, group(f"Tail.{s}"), uv(331 + 22 * v, 308 + 94 * t)

    grid(21, 8, streamer, panel, True)
    for j in range(9):
        q, w, _ = streamer(1, j / 8)
        arc(
            [q, q + 0.007 * X - 0.038 * Z, q - 0.008 * Y - rand(0.049, 0.103) * Z],
            0.003,
            w,
            linen,
            8,
            4,
        )
for j in range(3):
    p = root + (0.132 + 0.026 * j) * Z
    ring(p, 0.269 * X, 0.223 * Y, 0.017, waist, boot, 33)
buckle(root + 0.147 * Z + 0.243 * F, 0.057 * X, 0.044 * Z, waist)
for j in range(4):
    tube(
        lambda v: head
        + 0.121 * X * sin(v * tau)
        + 0.113 * F * cos(v * tau)
        - (0.157 + 0.011 * j + 0.023 * sin(tau * v)) * Z,
        0.014,
        torso,
        linen,
        29,
    )
arc(
    [
        head + 0.111 * F - 0.169 * Z,
        head + 0.154 * F - 0.208 * Z,
        head + 0.186 * F - 0.319 * Z,
    ],
    0.017,
    torso,
    linen,
)


# Alternating interlocked links and a plain salvage ring at the end.
for j in range(6):
    p = grip - (j + 0.5) * 0.091 * Z
    w = group(f"Link.{j}")
    u = X if j % 2 == 0 else Y
    ring(p, 0.035 * u, 0.063 * Z, 0.013, w, chain, 24, 7)
    ring(p, 0.031 * u, 0.059 * Z, 0.005, w, lead, 24, 4)
p = grip - 0.623 * Z
ring(p, 0.093 * X, 0.099 * Z, 0.023, group("Ring"), chain, 32, 10)
ring(p + 0.021 * F, 0.093 * X, 0.097 * Z, 0.003, group("Ring"), frame, 31, 4)
ring(postring, 0.067 * X, 0.059 * Z, 0.017, torso, lens, 21)
post(postring - 0.069 * Z, postring - 0.159 * Z, 0.046, torso, frame, 12)
# The free end of the line is cut short to allow free movement in the yard.
w = group("Tether")
a = postring + 0.043 * Z
for j in range(3):

    def strand(t):
        u = t * tau * 6 + j * tau / 3
        return a + 0.013 * (sin(u) * X + cos(u) * F) + 0.067 * t * X + 0.249 * t * Z

    tube(strand, 0.013, w, straw, 37, 6)
for i in range(7):
    p = a + 0.107 * Z + 0.011 * i * Z + 0.041 * X
    ring(p, 0.038 * X, 0.036 * Y, 0.006, w, boot, 15)
for j in range(9):
    q = a + 0.067 * X + 0.249 * Z
    arc(
        [
            q,
            q + rand(-0.024, 0.024) * X + 0.024 * Z,
            q + rand(-0.066, 0.066) * X + rand(0.04, 0.087) * Z,
        ],
        0.003,
        w,
        linen,
        9,
        4,
    )
w = group("Lantern")
for i in range(5):
    p = belt - 0.01 * Z - 0.037 * i * Z + 0.079 * (i / 4) * (X * -1 + F)
    ring(p, 0.017 * (X if i % 2 else Y), 0.029 * Z, 0.007, w, frame, 15, 6)
p = belt - 0.279 * Z + 0.079 * (F - X)
oval(p, 0.079 * X, 0.079 * Y, 0.092 * Z, glass, w, 24, 15)
for i in range(7):
    a = i * tau / 7
    tube(
        lambda t: p
        + 0.082 * sin(pi * t) * (sin(a) * X + cos(a) * F)
        + 0.093 * cos(pi * t) * Z,
        0.005,
        w,
        lens,
        18,
        5,
    )
post(p + 0.079 * Z, p + 0.116 * Z, 0.056, w, frame, 14, 0.024)
ring(p, 0.081 * X, 0.081 * Y, 0.007, w, frame, 22)
ring(p - 0.052 * Z, 0.071 * X, 0.071 * Y, 0.004, w, lens, 22)
oval(p + 0.075 * F, 0.011 * X, 0.009 * Y, 0.031 * Z, flame, w, 12, 7)
# A small irregular piece of dry bread. Tiny darker crumbs ride
# outside the torn edge and are carried on the palm through every clip.
w = group("Bread")


def loaf(t, v):
    u = v * tau
    r = sin(pi * t) * (0.974 + 0.107 * cos(5 * u) + 0.063 * sin(12 * u + t * 15))
    return (
        piece + V((0.053 * r * sin(u), 0.046 * r * cos(u), 0.063 * cos(pi * t))),
        w,
        (t, v),
    )


grid(23, 28, loaf, pale)
for i in range(74):
    t = rand(0.031, 0.913)
    v = rand(0.031, 0.944)
    p = loaf(t, v)[0]
    bead(p, rand(0.003, 0.009), w, crust if v < 0.33 or v > 0.647 else linen)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.051 * Z, 0.051 * X, 0.031 * Y, 0.061 * Z, skin, w, 17, 11)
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
    u = axis.cross(X).normalized()
    v = axis.cross(u)
    w = group(f"Cuff.{s}")
    oval(q, 0.051 * X, 0.049 * Y, 0.054 * Z, skin, w, 14, 9)
    post(q + 0.019 * axis, q + 0.132 * axis, 0.073, w, frame, 24, 0.091)
    for j in [0, 1]:
        p = q + (0.017 + 0.113 * j) * axis
        ring(p, (0.071 + 0.017 * j) * u, (0.071 + 0.017 * j) * v, 0.009, w, lens, 21)
    for j in range(11):
        a = j * tau / 11
        bead(q + 0.079 * axis + 0.081 * (sin(a) * u + cos(a) * v), 0.014, w, lens)


painting.scale(456, 684)
painting.pack()
mesh.finish("Damra Kite • Surface diver")


counts = dict(Idle=156, Move=46, Attack=121, Hit=32, Victory=183, Yield=98)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 121, b / 121, c / 121, d / 121)

    step = float(name == "Move")
    cast = cue(0, 18, 26, 43)
    draw = cue(19, 46, 51, 68)
    lash = cue(47, 67, 71, 94)
    settle = cue(69, 92, 99, 118)
    hit = beat("Hit", 0, 0.203, 0.284, 0.712)
    recover = beat("Hit", 0.193, 0.517, 0.596, 0.953)
    take = beat("Victory", 0.029, 0.289, 0.396, 0.594)
    tug = beat("Victory", 0.342, 0.419, 0.451, 0.602)
    eye = beat("Victory", 0.4, 0.599, 0.758, 0.921)
    hide = beat("Victory", 0.496, 0.697, 0.817, 0.977)
    drop = beat("Yield", 0.023, 0.821)
    bow = beat("Yield", 0.327, 0.984)
    w = sin(p)
    offset = V(
        (
            0.031 * w
            + 0.039 * step * cos(p)
            + 0.092 * cast
            - 0.133 * draw
            + 0.132 * lash
            - 0.107 * hit
            + 0.117 * tug,
            -0.024 * w
            + 0.092 * draw
            - 0.376 * lash
            - 0.083 * settle
            + 0.121 * hit
            + 0.091 * tug
            + 0.103 * drop,
            -0.019
            - 0.014 * w
            - 0.067 * step
            - 0.031 * step * cos(2 * p)
            - 0.097 * draw
            - 0.147 * lash
            - 0.079 * hit
            + 0.021 * tug
            - 0.261 * drop,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.207 * cos(phase) * F + 0.106 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.169 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.038 - 0.041 * w - 0.096 * step - 0.129 * lash - 0.084 * drop))
    turn = Q(
        Z,
        0.068 * w
        + 0.149 * step * sin(p)
        + 0.219 * cast
        - 0.557 * draw
        + 0.581 * lash
        - 0.191 * settle
        - 0.317 * hit
        + 0.201 * take
        - 0.267 * hide,
    ) @ Q(
        X,
        0.024 * w
        + 0.056 * step
        - 0.116 * draw
        + 0.229 * lash
        - 0.186 * hit
        + 0.157 * recover
        + 0.147 * take
        - 0.241 * tug
        + 0.391 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.176
            + 0.164 * cos(p)
            - 0.196 * cast
            + 0.397 * draw
            - 0.376 * lash
            + 0.184 * settle
            + 0.451 * hit
            + 0.548 * take
            + 0.631 * eye
            - 0.221 * hide,
        )
        @ Q(
            X,
            -0.116
            + 0.053 * sin(2 * p)
            + 0.219 * cast
            + 0.188 * draw
            - 0.044 * lash
            - 0.221 * hit
            + 0.269 * recover
            + 0.421 * take
            - 0.419 * eye
            + 0.663 * bow,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            -0.19
            + 0.113 * w
            + 0.156 * step * sin(p)
            - 0.213 * draw
            + 0.203 * lash
            - 0.331 * settle
            - 0.191 * hit
            - 0.23 * drop,
        )
        @ Q(
            Y,
            0.341
            + 0.071 * cos(p)
            + 0.219 * draw
            - 0.293 * lash
            + 0.214 * hit
            + 0.123 * tug,
        ),
    )
    key(
        "Tether",
        Q(
            X,
            0.176 * w
            + 0.27 * step * cos(p)
            + 0.216 * cast
            - 0.471 * draw
            + 0.572 * lash
            - 0.363 * settle
            - 0.383 * hit
            + 0.274 * take
            - 0.439 * tug
            + 0.144 * eye
            - 0.623 * drop,
        )
        @ Q(
            Y,
            0.111 * cos(p)
            + 0.379 * cast
            - 0.196 * draw
            + 0.118 * hit
            - 0.397 * tug
            + 0.217 * drop,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.077 * sin(2 * p + s))
            @ Q(
                X,
                0.071 * cos(p + s)
                - 0.183 * draw
                + 0.196 * lash
                + 0.21 * hit
                - 0.242 * tug,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.096
                    + 0.047 * sin(p + s)
                    + 0.061 * step
                    + 0.167 * lash
                    + 0.117 * drop
                ),
            )
            @ Q(X, 0.073 * cos(p + s) + 0.191 * step + 0.217 * lash - 0.074 * bow),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.071
                    + 0.043 * w
                    - 0.172 * cast
                    - 0.243 * draw
                    + 0.189 * lash
                    + 0.041 * settle
                    - 0.141 * hit
                    - 0.311 * take
                    + 0.163 * tug
                    - 0.301 * hide,
                    -0.118
                    + 0.051 * step * cos(p)
                    - 0.067 * cast
                    - 0.194 * draw
                    + 0.261 * lash
                    - 0.088 * settle
                    - 0.121 * hit
                    - 0.132 * take
                    + 0.047 * tug
                    - 0.104 * hide,
                    0.063 * w
                    + 0.116 * cast
                    - 0.039 * draw
                    - 0.254 * lash
                    - 0.117 * settle
                    + 0.072 * hit
                    + 0.163 * take
                    - 0.089 * tug
                    - 0.163 * hide
                    - 0.226 * drop,
                )
            )
            rot = (
                Q(
                    Z,
                    0.044 * w
                    - 0.126 * step
                    - 0.744 * draw
                    + 0.441 * lash
                    - 0.429 * take
                    + 0.347 * tug
                    - 0.993 * hide,
                )
                @ Q(
                    X,
                    1.689
                    + 0.087 * w
                    + 0.144 * cast
                    - 0.092 * draw
                    + 0.121 * lash
                    - 0.224 * hit
                    + 0.126 * take
                    + 0.314 * tug
                    - 0.241 * drop,
                )
                @ Q(
                    Y,
                    pi
                    + 0.131 * w
                    + 0.191 * cast
                    - 0.193 * lash
                    + 0.219 * hit
                    + 0.136 * hide,
                )
            )
        else:
            move = V(
                (
                    -0.053
                    + 0.046 * w
                    + 0.209 * cast
                    - 0.341 * draw
                    + 0.386 * lash
                    - 0.241 * settle
                    + 0.123 * hit
                    + 0.093 * take
                    - 0.11 * tug
                    + 0.148 * drop,
                    -0.094
                    + 0.13 * step * cos(p)
                    - 0.223 * cast
                    + 0.227 * draw
                    - 0.532 * lash
                    - 0.152 * settle
                    - 0.127 * hit
                    - 0.116 * take
                    + 0.217 * tug
                    - 0.091 * drop,
                    0.067
                    + 0.043 * w
                    + 0.394 * cast
                    + 0.413 * draw
                    + 0.444 * lash
                    + 0.153 * settle
                    + 0.317 * hit
                    + 0.11 * take
                    + 0.188 * tug
                    + 0.074 * drop,
                )
            )
            rot = Q(
                X,
                0.069 * w
                + 0.133 * step
                - 0.214 * cast
                + 0.381 * draw
                - 0.641 * lash
                + 0.18 * settle
                - 0.217 * hit
                + 0.134 * tug
                - 0.237 * drop,
            ) @ Q(Y, 0.078 * w + 0.294 * draw - 0.216 * lash + 0.133 * hit)
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.639 * X + 0.119 * Y - 0.474 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            k0 = (
                0.217
                + 0.041 * i
                + 0.037 * cos(p + i)
                + 0.131 * draw
                + 0.147 * hit
                - 0.094 * take
                + 0.427 * tug
                + 0.377 * hide
                if s > 0
                else 1.031 + 0.037 * w + 0.109 * draw + 0.171 * lash + 0.061 * tug
            )
            key(f"Sign.{s}.{i}", Q(X, k0))
            key(f"Tip.{s}.{i}", Q(X, 1.131 * k0))
        key(
            f"Thumb.{s}",
            Q(
                Y,
                (
                    -0.209 - 0.278 * hide - 0.313 * tug
                    if s > 0
                    else 0.671 + 0.096 * w + 0.117 * lash
                ),
            ),
        )
    key("Bread", Q())
    # Delay the follow-through by a frame at each successive coupling.
    for i in range(6):
        theta = p - i * 0.31
        lead = cue(41 + i * 2, 59 + i, 67 + i, 83 + i * 2)
        weight = 0.684 if i == 0 else 0.063
        key(
            f"Link.{i}",
            Q(
                X,
                weight
                * (
                    0.143 * sin(theta)
                    + 0.169 * step * cos(theta)
                    + 0.719 * draw
                    - 1.219 * lead
                    + 0.416 * settle
                    + 0.369 * hit
                    - 0.184 * take
                    + 0.291 * tug
                ),
            )
            @ Q(
                Y,
                weight
                * (
                    0.121 * cos(theta)
                    - 0.229 * cast
                    + 0.473 * draw
                    - 0.081 * lead
                    + 0.231 * settle
                    + 0.321 * hit
                    + 0.191 * tug
                ),
            ),
        )
    key(
        "Ring",
        Q(
            X,
            0.218 * sin(p - 0.566)
            + 0.31 * step
            - 0.346 * draw
            - 0.287 * lash
            + 0.651 * settle
            - 0.217 * hit
            + 0.327 * tug,
        )
        @ Q(Z, 0.217 * w + 0.537 * cast - 0.786 * draw + 0.316 * lash + 0.183 * hit),
    )


bake(rig, tuple(counts.values()), pose)
