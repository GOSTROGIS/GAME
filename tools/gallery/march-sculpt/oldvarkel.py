"""Old Varkel • Porter of shoes. Blender 4.3 -- model.glb."""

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
    "Old Varkel", bpy.data.armatures.new("Smothered Kiln")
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
rng = random.Random(37041)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.151, 1.891))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.164, 0, 1.05))
    knee = V((s * 0.221, -0.051, 0.578))
    ankle = V((s * 0.249, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.307, 0, 1.656))
    elbow = V((s * 0.471, -0.077, 1.372))
    wrist = V((-0.563, -0.437, 1.649)) if s < 0 else V((0.49, -0.357, 1.465))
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
rack = arms[1][2] + 0.043 * F - 0.083 * Z
joint("Rack", rack, rack + 0.091 * Z, "Hand.1")
for i in range(2):
    p = grip - 0.069 * Z
    joint(f"Pair.{i}", p, p - 0.297 * Z, "Hand.-1")
    for s in sides:
        q = rack + (0.176 * s + 0.043) * X + (0.721 - 0.293 * i) * Z
        joint(f"Last.{i}.{s}", q, q - 0.164 * Z, "Rack")
q = rack + 0.416 * X + 0.409 * Z
joint("Light", q, q - 0.264 * Z, "Rack")
joint("Tongue", head + 0.184 * F - 0.137 * Z, head + 0.269 * F - 0.266 * Z, "Head")
joint("Halo", head + 0.108 * Y + 0.297 * Z, head + 0.108 * Y + 0.417 * Z, "Chest")
joint(
    "Keys",
    root + 0.216 * X + 0.289 * F + 0.079 * Z,
    root + 0.219 * X + 0.289 * F - 0.174 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Kiln twill",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/old_varkel.png",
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


skin = finish("Hands", (0.187, 0.072, 0.047))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.133, 0.072, 0.041))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000726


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


# Adapt the Reed Sisters face loft to the porter’s shark grin and vast batter-bruised forehead.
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
        + 52 * g(x, z + 38, 27, 52)
        + 47 * g(x, z + 85, 35, 34)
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
    f += 7.91 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 6.03 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Varkel. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.391, 0.218, 0.172]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
# Register the illustration at the eyes, philtrum and jaw. Keep the
# sculpted eyelids, nostrils and lips free of baked feature shadows.
painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
sw, sh = painting.size
pixels = np.empty(sw * sh * 4, np.float32)
painting.pixels.foreach_get(pixels)
plate = pixels.reshape(sh, sw, 4)[:, :, :3]
px = 283 + 0.091 * x - 0.013 * z
py = 118 - 0.058 * z - 0.011 * x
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
im = bpy.data.images.new("Varkel • weathered cheeks", width=W, height=D)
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
oval(head - 0.198 * Z, 0.122 * X, 0.136 * Y, 0.211 * Z, skin, torso, 26, 17)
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
                        (0.761 + tint, 0.071 + tint, 0.015 + tint)
                        if r <= 16
                        else (0.106, 0.057, 0.041)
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
        z = 16 + 13 * sin(i * pi / 23) + s * 4 + i * 1.53 + rand(-3, 3)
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
    oval(facepos(s * 34, -99, 2), 0.0042 * X, 0.0014 * F, 0.0019 * Z, fold, H)


def mouth(u, v, k):
    x = 254 * (u - 0.5)
    z = (
        -160
        + 42 * abs(2 * u - 1) ** 2
        + 15.1 * (u - 0.5)
        + 2 * sin(u * 4 * pi)
        + ((19 if k else -47) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((27 if k else -52) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.211, 0.071, 0.054]) + grad * np.array(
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
ash = finish("Smoked wool", (0.164, 0.119, 0.077))
hemp = finish("Waxed cotton", (0.109, 0.049, 0.026))
cloud = finish("Silver wave", (0.36, 0.251, 0.169))
shadow = finish("Natural umber", (0.071, 0.036, 0.021))
sleet = finish("Silvered roots", (0.261, 0.183, 0.129))


# Ropes of hair beneath the roots of his horns. Build each lock as an
# elliptic curl with secondary strands following its whorl.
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


frame = finish("Kiln brass", (0.294, 0.156, 0.064), 0.771, 0.313)
lens = finish("Porter gold", (0.553, 0.309, 0.121), 0.803, 0.26)
glass = finish("Varkel ember", (0.976, 0.057, 0.004), 0.054, 0.289, 2.729)
nail = finish("Hoof", (0.024, 0.013, 0.011), 0.213, 0.391)
wine = finish("Wrong vermilion", (0.206, 0.019, 0.013), 0.124, 0.639)
boot = finish("Oxhide", (0.083, 0.038, 0.021), 0.193, 0.543)
chain = finish("Black chain", (0.044, 0.026, 0.023), 0.734, 0.39)
blue = finish("Wedding silk", (0.051, 0.101, 0.151), 0.061, 0.569)
ivory = finish("Yellowed teeth", (0.574, 0.291, 0.097), 0.013, 0.511)
gum = finish("Cinder flesh", (0.271, 0.026, 0.017), 0.137, 0.341)
# Grooves cut into a bald crown, continuing the ridges of the horns.
for j in range(7):
    tube(
        lambda t: facepos((j - 3) * 19 + 26 * sin(t * pi), 71 + 163 * t, 1.7),
        0.0021,
        H,
        fold,
        17,
        5,
    )
    tube(
        lambda t: facepos((j - 3) * 19 + 26 * sin(t * pi) + 5, 71 + 163 * t, 1.6),
        0.0014,
        H,
        skin,
        17,
        5,
    )
for s in sides:
    p = head + s * 0.126 * X - 0.063 * Z
    arc(
        [p, p + 0.053 * s * X + 0.027 * Z, p + 0.136 * s * X + 0.113 * Z],
        lambda t: 0.051 * (1 - t),
        H,
        blush,
        18,
        9,
    )
    arc(
        [
            p + 0.034 * F,
            p + 0.061 * s * X + 0.021 * F + 0.041 * Z,
            p + 0.131 * s * X + 0.109 * Z,
        ],
        lambda t: 0.013 * (1 - t),
        H,
        skin,
        17,
        7,
    )

    def hornpath(t):
        return head + path(
            [
                V((s * x, y, z))
                for x, y, z in [
                    (0.089, 0.023, 0.084),
                    (0.191, -0.004, 0.147),
                    (0.297, 0.03, 0.218),
                    (0.431, 0.086, 0.187),
                    (0.487, 0.021, 0.079),
                    (0.467, -0.027, 0.011),
                    (0.412, -0.046, -0.009),
                    (0.378, -0.079, 0.047),
                ]
            ],
            t,
        )

    arc(
        [hornpath(i / 24) for i in range(25)],
        lambda t: 0.104 * (1 - t) ** 0.77 + 0.005 * sin(131 * t) * (1 - t) + 0.001,
        H,
        nail,
        69,
        15,
    )
    for i in range(27):
        t = 0.033 + 0.033 * i
        p = hornpath(t)
        d = (hornpath(t + 0.001) - p).normalized()
        x = d.cross(Z).normalized()
        y = d.cross(x)
        r = 0.103 * (1 - t) ** 0.77
        ring(
            p, r * x, r * y, 0.011 * (1 - 0.886 * t), H, boot if i % 5 else frame, 16, 5
        )
    for j in range(23):
        pts = []
        for k in range(17):
            t = k / 16
            pts.append(
                head
                + V(
                    (
                        s * (0.104 + 0.018 * cos(j * 0.74) + 0.013 * sin(14 * t + j)),
                        0.036 - 0.114 * t + 0.023 * cos(j + 8 * t),
                        -0.021 - 0.283 * t - 0.026 * sin(j),
                    )
                )
            )
        lock(pts, 0.008, lambda t: mix("Head", f"Lock.{s}", ease(t)), j % 4 == 1, 12)
    for j in range(3):

        def plait(t):
            a = t * 29 + tau * j / 3
            return head + V(
                (
                    s * (0.097 - 0.046 * t) + 0.024 * cos(a),
                    -0.139 - 0.037 * sin(t * pi) + 0.022 * sin(a),
                    -0.104 - 0.343 * t,
                )
            )

        tube(
            plait,
            0.016,
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            hemp if j % 2 else hair,
            52,
            6,
        )
        for k in range(3):
            q = plait(0.969)
            arc(
                [
                    q,
                    q - 0.072 * Z + 0.028 * sin(k) * X,
                    q - 0.126 * Z + 0.031 * cos(k) * Y,
                ],
                lambda t: 0.014 * (1 - 0.913 * t),
                group(f"Lock.{s}"),
                hemp,
                13,
                5,
            )
    for j in range(4):
        p = head + s * 0.057 * X - 0.149 * Y - (0.391 + 0.012 * j) * Z
        ring(p, 0.043 * X, 0.044 * Y, 0.009, group(f"Lock.{s}"), wine, 15, 5)
    for i in range(5):
        tube(
            lambda t: facepos(s * (39 + 114 * t), -21 - 8 * i - 24 * sin(pi * t), 1.9),
            lambda t: 0.0013 * sin(t * pi),
            H,
            fold,
            18,
            5,
        )
    bead(facepos(74 * s, -2, 10), 0.0031, H, glass)
for i in range(13):
    t = 0.176 + 0.054 * i
    p = mouth(t, 0, 1)
    q = mouth(t, 0, 0)
    for j in [0, 1]:
        u = q if j else p
        v = u.lerp(p if j else q, 0.437 if j else 0.593 + 0.061 * sin(i * 3))
        post(u, v, 0.005, H, lens if i in (1, 5, 11) else ivory, 9, 0.0032)
p = head + 0.178 * F - 0.127 * Z
arc(
    [
        p,
        p + 0.043 * F + 0.016 * X,
        p + 0.079 * F + 0.049 * X - 0.049 * Z,
        p + 0.123 * F + 0.034 * X - 0.139 * Z,
    ],
    lambda t: 0.022 * (1 - 0.941 * t * t),
    group("Tongue"),
    gum,
    27,
    9,
)
arc(
    [
        p + 0.019 * Z,
        p + 0.049 * F + 0.011 * X + 0.009 * Z,
        p + 0.092 * F + 0.051 * X - 0.071 * Z,
    ],
    0.002,
    group("Tongue"),
    blush,
    18,
    4,
)
p = head + 0.108 * Y + 0.297 * Z
w = group("Halo")
for j in range(3):
    ring(p + 0.016 * j * Z, 0.31 * X, 0.274 * Y, 0.011, w, chain, 43, 7)
for i in range(13):
    q = p + 0.306 * cos(i * tau / 13) * X + 0.274 * sin(i * tau / 13) * Y
    post(q, q - 0.109 * Z, 0.016, w, frame, 11, 0.001)
    bead(q + 0.017 * Z, 0.009, w, glass)
for s in sides:
    for i in range(26):
        p = (
            head
            + s * rand(0.079, 0.114) * X
            + rand(0.127, 0.156) * F
            - rand(0.059, 0.101) * Z
        )
        q = p + rand(0.029, 0.067) * F - rand(0.164, 0.307) * Z
        arc(
            [
                p,
                p + 0.048 * F + 0.031 * s * X - 0.031 * Z,
                p + 0.048 * F - 0.113 * Z,
                q + 0.024 * s * X,
                q - 0.042 * Z,
            ],
            lambda t: 0.004 * (1 - 0.841 * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t)),
            [hair, hemp, cloud, boot][i % 4],
            15,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.377, 0.291, 0.904),
            (0.386, 0.317, 1.087),
            (0.361, 0.292, 1.279),
            (0.311, 0.256, 1.411),
            (0.332, 0.226, 1.519),
            (0.323, 0.184, 1.608),
            (0.277, 0.151, 1.683),
            (0.166, 0.137, 1.726),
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
        uv(271 + 14 * sin(v * tau), 264 - 83 * u),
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


# Carpet slippers split at the front to admit two polished black claws.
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
        [0.153, 0.141, 0.123, 0.112, 0.098, 0.109, 0.116, 0.077, 0.079],
        lambda t, v: uv(124 + 21 * sin(tau * v), 428 + 217 * t),
    )
    oval(b + 0.066 * F - 0.097 * Z, 0.143 * X, 0.213 * Y, 0.014 * Z, boot, shoe, 19, 11)
    for j in sides:
        p = b + 0.064 * j * X + 0.144 * F - 0.038 * Z
        oval(p, 0.061 * X, 0.147 * Y, 0.072 * Z, nail, shoe, 19, 13)
        for i in range(4):
            arc(
                [
                    p - 0.021 * Z + 0.131 * F + i * 0.009 * X,
                    p + 0.051 * Z + 0.084 * F + i * 0.008 * X,
                    p + 0.063 * Z + 0.019 * F,
                ],
                0.002,
                shoe,
                boot,
                11,
                4,
            )

    def slipper(t, v):
        u = (v - 0.5) * pi
        q = (
            b
            + 0.146 * sin(u) * X
            + (0.199 * t - 0.081) * F
            + (0.177 * cos(u) - 0.067 - 0.021 * t) * Z
        )
        return q, shoe, uv(144 + 62 * v, 733 + 52 * t)

    grid(13, 23, slipper, panel)
    for j in [0, 0.943]:
        tube(lambda v: slipper(j, v)[0], 0.011, shoe, lens, 19)
    for j in range(4):
        p = slipper(0.492, 0.193 + 0.213 * j)[0]
        for i in range(5):
            a0 = tau * i / 5
            q = p + 0.017 * (X * cos(a0) + Y * sin(a0))
            bead(q, 0.006, shoe, straw)
    for i in range(11):
        p = b + 0.146 * s * X + 0.046 * F
        arc(
            [
                p,
                p + 0.016 * s * X + 0.017 * Z,
                p + rand(0.021, 0.043) * s * X + rand(0.016, 0.051) * F - 0.054 * Z,
            ],
            0.003,
            shoe,
            straw,
            7,
            4,
        )
    for j in range(39):
        p = leg(0.779 + 0.034 * sin(j), j / 39)
        arc(
            [p, p + 0.013 * s * X - 0.047 * Z, p + 0.014 * Y - 0.097 * Z],
            lambda t: 0.008 * (1 - 0.96 * t),
            shin,
            hair,
            8,
            4,
        )

    def wrap(t, v):
        a = s * (0.411 + (pi - 0.392) * v)
        r = (
            0.376
            + 0.211 * t
            + 0.026 * sin(17 * a + 4 * t)
            + 0.018 * cos(23 * a + 7 * t)
        )
        p = V(
            (
                r * sin(a),
                0.141 * t - 0.917 * r * cos(a),
                1.27 - t * (0.883 + 0.081 * v) + 0.063 * t * sin(28 * v),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.419)),
            uv(93 + 33 * v, 446 + 181 * t),
        )

    grid(23, 37, wrap, panel, s > 0)
    for j in range(32):
        p, w, _ = wrap(0.986, j / 32)
        arc(
            [p, p + 0.019 * F - 0.031 * Z, p - 0.009 * Y - rand(0.042, 0.117) * Z],
            rand(0.002, 0.008),
            w,
            boot if j % 3 else wine,
            7,
            4,
        )

    def stole(t, v):
        x = s * (0.263 + 0.119 * t + 0.163 * (v - 0.5))
        y = -0.193 - 0.267 * t + 0.016 * sin(21 * v + 5 * t)
        z = 1.737 - t * (1.317 if s < 0 else 0.691) + 0.061 * (1 - t) ** 5
        q = V((x, y, z))
        return (
            q,
            mix("Chest", f"Tail.{s}", ease((t - 0.367) * 1.936)),
            uv(182 + 27 * v, 174 + 114 * t),
        )

    grid(23, 14, stole, panel, s > 0)
    for v in [0.025, 0.981]:
        tube(lambda t: stole(t, v)[0], 0.007, lambda t: stole(t, v)[1], lens, 27, 5)
    for j in range(13):
        p, w, _ = stole(0.993, j / 13)
        arc([p, p + 0.009 * F - 0.061 * Z], 0.005, w, straw, 7, 4)
    for i in range(8):
        p, w, _ = stole(0.043 + 0.121 * i, 0.5)
        ring(p, 0.031 * X, 0.029 * Z, 0.004, w, frame, 13, 4)
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.129, 0.177, 0.143, 0.139, 0.116, 0.127, 0.101, 0.079, 0.071],
        lambda t, v: uv(164 + 14 * cos(tau * v), 163 + 54 * t),
    )
    for j in range(5):
        t = 0.584 + 0.063 * j
        tube(
            lambda v: arm(t + 0.013 * sin(v * 9), v),
            0.021,
            aw(t),
            wine if j < 3 else boot,
            21,
        )

    def drape(t, v):
        q = arm(0.791 + 0.037 * sin(pi * v), v)
        return (
            q + 0.093 * Y * t - 0.359 * Z * t * (1 + 0.17 * sin(31 * v)),
            group(f"Forearm.{s}"),
            uv(138 + 29 * v, 167 + 124 * t),
        )

    grid(14, 24, drape, panel)
    tube(lambda v: drape(0.039, v)[0], 0.013, aw(0.81), lens, 24)
    p = V((s * 0.221, -0.057, 1.73))
    arc(
        [
            p,
            p + 0.144 * s * X + 0.074 * Z,
            p + 0.194 * s * X + 0.226 * F - 0.016 * Z,
            p + 0.147 * s * X + 0.309 * F - 0.143 * Z,
        ],
        lambda t: 0.098 * (1 - t) + 0.002,
        torso,
        boot,
        29,
        9,
    )


def apron(t, v):
    x = (v - 0.5) * (0.637 + 0.139 * t)
    return (
        V(
            (
                x,
                -0.346 - 0.113 * t + 0.449 * x * x + 0.021 * cos(29 * v),
                1.173 - 0.759 * t + 0.034 * cos(18 * v) * t**5,
            )
        ),
        group("Hem"),
        uv(231 + 133 * v, 391 + 179 * t),
    )


grid(29, 36, apron, panel, True)
for i in range(31):
    p, w, _ = apron(0.989, i / 31)
    arc(
        [p, p - 0.011 * Y - 0.049 * Z, p - 0.019 * X - rand(0.058, 0.119) * Z],
        rand(0.003, 0.011),
        w,
        boot,
        7,
        5,
    )
for i in range(4):
    p = root + (0.024 + 0.029 * i) * Z
    ring(p, 0.387 * X, 0.353 * Y, 0.023, waist, boot, 41)
for j in range(7):
    p = V(((j - 3) * 0.091, -0.368 + 0.011 * (j - 3) ** 2, 1.143 - 0.041 * sin(j)))
    ring(p, 0.018 * X, 0.021 * Z, 0.006, waist, lens, 12)
    ring(p - 0.066 * Z, 0.027 * X, 0.051 * Z, 0.007, waist, straw, 15)
    post(p - 0.043 * Z, p - 0.013 * Z, 0.014, waist, straw, 11)
p = root + 0.407 * F - 0.156 * Z
post(p + 0.073 * Z, p - 0.063 * Z, 0.011, waist, lens)
post(p - 0.04 * X - 0.021 * Z, p + 0.04 * X - 0.021 * Z, 0.009, waist, lens)
for j in range(4):
    w = group("Keys")
    p = root + (0.217 + j * 0.031) * X + 0.359 * F - 0.011 * Z
    ring(p, 0.026 * X, 0.031 * Z, 0.007, w, frame, 14)
    post(p - 0.027 * Z, p - 0.166 * Z, 0.008, w, lens, 7)
    block(p + 0.011 * X - 0.153 * Z, 0.013 * X, 0.009 * Y, 0.013 * Z, w, lens)


def cobble(p, r, kind, w):
    # An upper loft with a real opening and a separate inset footbed.
    width, length = (0.069 * r, 0.137 * r) if kind else (0.054 * r, 0.132 * r)

    def upper(t, v):
        a = tau * v
        x = width * sin(a)
        y = length * cos(a)
        f = (1 + cos(a)) * 0.5
        if kind:
            scale, z, d = profile(
                [
                    (0.904, 0.008, 0),
                    (0.987, 0.027, 0),
                    (0.984, 0.066, 0),
                    (0.861, 0.108, 0.016),
                    (0.693, 0.134, 0.043),
                    (0.687, 0.214, 0.049),
                    (0.586, 0.214, 0.049),
                    (0.584, 0.146, 0.042),
                    (0.261, 0.103, 0.039),
                    (0.001, 0.091, 0.033),
                ],
                t,
            )
        else:
            scale, z, d = profile(
                [
                    (0.91, 0.007, 0),
                    (0.997, 0.024, 0),
                    (0.987, 0.071, 0),
                    (0.834, 0.077, 0.013),
                    (0.774, 0.069, 0.013),
                    (0.711, 0.037, 0.011),
                    (0.001, 0.032, 0),
                ],
                t,
            )
        return (
            p
            + V(
                (
                    x * scale,
                    y * scale + d * r,
                    r * z + 0.021 * r * sin(a * 2) * (1 - kind),
                )
            ),
            w,
            (t, v),
        )

    grid(16, 22, upper, boot if kind else blue)
    oval(p + 0.012 * r * Z, width * X, length * Y, 0.014 * r * Z, nail, w, 16, 9)
    tube(lambda v: upper(0.551, v)[0], 0.006 * r, w, straw, 21, 5)
    if kind:
        for j in range(4):
            q = p + r * ((0.098 + 0.023 * j) * Z - (0.083 - 0.011 * j) * F * -1)
            arc(
                [
                    q - 0.036 * r * X,
                    q + 0.009 * r * F,
                    q + 0.036 * r * X + 0.012 * r * Z,
                ],
                0.004 * r,
                w,
                straw,
                9,
                4,
            )
    else:
        q = p + 0.103 * r * F + 0.069 * r * Z
        for j in range(5):
            a = tau * j / 5
            bead(q + 0.017 * r * (cos(a) * X + sin(a) * Y), 0.007 * r, w, lens)


w = group("Rack")
post(rack - 1.123 * Z, rack + 0.852 * Z, 0.024, w, boot, 16, 0.031)
for j in range(2):
    q = rack + (0.721 - 0.293 * j) * Z
    arc(
        [
            q - 0.213 * X - 0.049 * Z,
            q - 0.167 * X + 0.041 * Z,
            q,
            q + 0.247 * X + 0.016 * Z,
            q + 0.412 * X - 0.084 * Z,
        ],
        0.022,
        w,
        chain,
        21,
        7,
    )
    for s in sides:
        p = rack + (0.176 * s + 0.043) * X + (0.721 - 0.293 * j) * Z
        W = group(f"Last.{j}.{s}")
        ring(p, 0.023 * X, 0.038 * Z, 0.007, w, frame, 16)
        ring(p - 0.054 * Z, 0.014 * Y, 0.026 * Z, 0.005, W, frame, 12)
        post(p - 0.061 * Z, p - 0.159 * Z, 0.007, W, boot, 9)
        cobble(p - 0.196 * Z - 0.026 * Y, 0.691, j == int(s > 0), W)
    post(q - 0.026 * Y, q - 0.066 * Y, 0.037, w, wine, 16)
    ring(q + 0.061 * F, 0.029 * X, 0.029 * Z, 0.004, w, lens, 14)
for j in range(2):
    q = rack + (0.833 + 0.021 * j) * Z
    ring(q, 0.057 * X, 0.063 * Z, 0.011, w, chain, 21)
p = rack + 0.416 * X + 0.409 * Z
w = group("Light")
for j in range(4):
    ring(p - 0.038 * j * Z, 0.019 * (Y if j % 2 else X), 0.029 * Z, 0.007, w, frame, 13)
q = p - 0.216 * Z
oval(q, 0.049 * X, 0.048 * Y, 0.087 * Z, glass, w, 13, 10)
for s in sides:
    post(q + 0.069 * s * Z, q + 0.097 * s * Z, 0.066, w, chain, 13, 0.049)
for j in range(6):
    a = tau * j / 6
    d = 0.069 * (cos(a) * X + sin(a) * Y)
    post(q + d - 0.079 * Z, q + d + 0.079 * Z, 0.006, w, chain, 6)
p = grip - 0.069 * Z
arc([grip - 0.026 * Z, p, p - 0.013 * Z], 0.018, group("Hand.-1"), straw, 8)
for j in range(2):
    w = group(f"Pair.{j}")
    q = p + X * (-0.133 + 0.249 * j) - Z * (0.334 + 0.016 * j)
    cobble(q, 1.113, j, w)
    for s in sides:
        arc(
            [p, q + 0.049 * s * X + 0.171 * Z, q + 0.047 * s * X + 0.081 * Z],
            0.005,
            w,
            straw,
            13,
        )


# Curl each pair of phalanges about a separate knuckle. The thumb
# braces against the tension of the mismatched shoes.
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
mesh.finish("Old Varkel • Porter of shoes")


counts = dict(Idle=161, Move=49, Attack=128, Hit=39, Victory=187, Yield=109)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 128, b / 128, c / 128, d / 128)

    step = float(name == "Move")
    weigh = mark(2, 20, 23, 37)
    draw = mark(22, 48, 50, 69)
    cast = mark(51, 71, 74, 101)
    yank = mark(74, 97, 101, 125)
    hit = beat("Hit", 0, 0.234, 0.248, 0.631)
    shake = beat("Hit", 0.246, 0.546, 0.574, 0.961)
    victory = beat("Victory", 0.046, 0.204, 0.808, 0.996)
    pick = beat("Victory", 0.168, 0.308, 0.384, 0.534)
    reject = beat("Victory", 0.372, 0.512, 0.583, 0.698)
    laugh = beat("Victory", 0.569, 0.669, 0.773, 0.925)
    drop = beat("Yield", 0.055, 0.842)
    drool = beat("Yield", 0.173, 0.988)
    w = sin(p)
    chuckle = sin(11 * p) * laugh
    offset = V(
        (
            0.043 * w
            + 0.052 * step * cos(p)
            + 0.067 * weigh
            - 0.081 * draw
            + 0.124 * cast
            - 0.142 * hit
            - 0.065 * pick,
            -0.021 * w
            + 0.097 * draw
            - 0.519 * cast
            - 0.161 * yank
            + 0.126 * hit
            + 0.115 * drop,
            -0.023
            - 0.012 * w
            - 0.063 * step
            - 0.026 * step * cos(2 * p)
            - 0.078 * draw
            - 0.145 * cast
            - 0.043 * hit
            - 0.138 * drop
            + 0.029 * chuckle,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.215 * cos(phase) * F + 0.113 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.285 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.115 - 0.071 * w - 0.279 * step - 0.192 * cast - 0.228 * drop))
    turn = Q(
        Z,
        0.071 * w
        + 0.162 * step * sin(p)
        + 0.341 * weigh
        - 0.534 * draw
        + 0.631 * cast
        - 0.237 * yank
        - 0.351 * hit
        + 0.205 * pick
        - 0.216 * reject,
    ) @ Q(
        X,
        0.031
        + 0.045 * w
        + 0.073 * step
        - 0.134 * draw
        + 0.293 * cast
        - 0.197 * hit
        + 0.191 * shake
        + 0.131 * pick
        - 0.236 * laugh
        + 0.428 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.062
            - 0.224 * cos(p)
            - 0.156 * weigh
            + 0.329 * draw
            - 0.487 * cast
            + 0.253 * yank
            + 0.511 * hit
            - 0.564 * pick
            + 0.318 * reject,
        )
        @ Q(
            X,
            0.037
            + 0.058 * sin(2 * p)
            + 0.217 * weigh
            - 0.139 * draw
            - 0.046 * cast
            - 0.252 * hit
            + 0.189 * shake
            + 0.287 * pick
            - 0.296 * laugh
            + 0.147 * chuckle
            + 0.306 * drool,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.023 * w
            + 0.177 * weigh
            - 0.338 * draw
            + 0.236 * cast
            + 0.281 * hit
            - 0.287 * pick
            + 0.164 * chuckle,
        ),
    )
    key(
        "Tongue",
        Q(
            Y,
            0.129 * sin(2 * p)
            + 0.316 * draw
            - 0.331 * cast
            + 0.418 * reject
            + 0.311 * chuckle,
        )
        @ Q(X, 0.082 * w - 0.323 * hit - 0.443 * laugh + 0.239 * drop),
    )
    key(
        "Keys",
        Q(
            X,
            0.121 * w
            + 0.147 * step
            - 0.236 * draw
            + 0.317 * cast
            - 0.294 * yank
            - 0.188 * hit
            + 0.317 * pick
            - 0.279 * reject,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.074 * sin(2 * p + s))
            @ Q(
                X,
                0.057 * cos(p + s)
                + 0.251 * weigh
                - 0.123 * cast
                - 0.167 * hit
                + 0.147 * pick,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.019 * sin(p + s)
                    + 0.096 * step
                    + 0.146 * cast
                    + 0.142 * drop
                ),
            )
            @ Q(X, 0.063 * cos(p + s) + 0.319 * step + 0.251 * cast + 0.131 * drop),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.158
                    + 0.041 * w
                    + 0.097 * weigh
                    + 0.038 * draw
                    + 0.253 * cast
                    + 0.122 * yank
                    + 0.129 * hit
                    + 0.141 * victory
                    + 0.085 * drop,
                    -0.087
                    + 0.103 * step * cos(p)
                    - 0.096 * weigh
                    - 0.194 * draw
                    + 0.208 * cast
                    - 0.156 * yank
                    - 0.183 * hit
                    - 0.146 * victory
                    + 0.113 * drop,
                    0.053
                    + 0.046 * w
                    + 0.171 * weigh
                    + 0.147 * draw
                    + 0.271 * cast
                    + 0.192 * yank
                    + 0.123 * hit
                    + 0.105 * victory
                    + 0.132 * pick
                    - 0.123 * reject
                    + 0.147 * drop,
                )
            )
            rot = Q(
                Y,
                0.118
                + 0.047 * w
                + 0.133 * weigh
                - 0.026 * draw
                + 0.337 * cast
                + 0.129 * yank
                + 0.269 * hit
                + 0.159 * victory
                + 0.443 * drop,
            ) @ Q(
                X,
                -0.129
                - 0.107 * w
                - 0.138 * weigh
                - 0.186 * draw
                + 0.193 * cast
                - 0.178 * yank
                - 0.224 * hit
                - 0.113 * victory
                + 0.158 * reject,
            )
        else:
            move = V(
                (
                    0.061 * w
                    + 0.254 * weigh
                    - 0.136 * draw
                    + 0.486 * cast
                    - 0.274 * yank
                    + 0.063 * hit
                    + 0.248 * victory
                    + 0.114 * pick
                    - 0.209 * reject,
                    -0.041
                    - 0.148 * step * cos(p)
                    - 0.194 * weigh
                    + 0.341 * draw
                    - 0.592 * cast
                    - 0.073 * yank
                    - 0.119 * hit
                    - 0.265 * victory
                    - 0.111 * pick
                    - 0.117 * drop,
                    0.029
                    + 0.071 * w
                    + 0.127 * weigh
                    - 0.119 * draw
                    - 0.121 * cast
                    + 0.171 * yank
                    + 0.087 * hit
                    + 0.139 * victory
                    + 0.203 * pick
                    - 0.198 * reject
                    - 0.421 * drop,
                )
            )
            rot = Q(
                Z,
                -0.126
                + 0.082 * w
                - 0.197 * weigh
                - 0.329 * draw
                + 0.163 * cast
                - 0.224 * yank
                - 0.171 * hit
                + 0.519 * pick
                - 0.387 * reject,
            ) @ Q(
                X,
                0.064 * w
                - 0.092 * weigh
                + 0.147 * draw
                - 0.291 * cast
                + 0.167 * yank
                + 0.083 * hit
                + 0.142 * victory
                - 0.236 * drop,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.669 * X + 0.188 * Y - 0.442 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.714
                + 0.027 * cos(p + i)
                + 0.021 * i
                + 0.147 * weigh
                + 0.103 * draw
                + 0.114 * cast
                + 0.083 * hit
                - 0.113 * pick
                + 0.133 * reject
                + 0.039 * chuckle
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.843 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.091 + 0.044 * cast - 0.094 * pick + 0.161 * reject)),
        )
    key("Rack", Q())
    key(
        "Light",
        Q(
            X,
            0.147 * sin(2 * p)
            + 0.272 * draw
            - 0.341 * cast
            + 0.412 * yank
            + 0.234 * hit
            + 0.351 * reject,
        ),
    )
    for i in range(2):
        swing = mark(52 + 6 * i, 68 + 5 * i, 74 + 4 * i, 96 + 6 * i)
        key(
            f"Pair.{i}",
            Q(
                Y,
                0.122 * sin(2 * p + i)
                - 0.341 * weigh
                + 0.219 * draw
                - 0.143 * cast
                + 0.143 * yank
                - 0.315 * hit
                + 0.379 * pick
                - 0.262 * reject,
            )
            @ Q(
                X,
                0.189 * cos(p + i)
                + 0.433 * weigh
                - 0.609 * draw
                - 1.137 * swing
                + 0.444 * yank
                - 0.313 * hit
                + 0.358 * pick
                - 0.296 * reject
                + 0.263 * chuckle,
            ),
        )
        for s in sides:
            key(
                f"Last.{i}.{s}",
                Q(
                    X,
                    0.149 * cos(2 * p + i + s)
                    + 0.211 * weigh
                    - 0.338 * draw
                    + 0.326 * swing
                    - 0.269 * yank
                    + 0.354 * shake
                    + 0.216 * victory
                    - 0.341 * reject
                    + 0.147 * chuckle,
                ),
            )


bake(rig, tuple(counts.values()), pose)
