"""Avice Quoin • Admissions clerk. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Avice Quoin", bpy.data.armatures.new("The Rivet Hospice")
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
rng = random.Random(172884)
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
    shoulder = V((s * 0.217, 0, 1.656))
    elbow = V((s * 0.313, -0.056, 1.312))
    wrist = V((-0.404, -0.318, 1.159)) if s < 0 else V((0.419, -0.279, 1.497))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

rf = rand
jaw = head + V((0, -0.019, -0.033))
joint("Jaw", jaw, jaw + V((0, -0.126, -0.093)), "Head")
ledger = arms[-1][2] + V((-0.009, -0.074, 0.048))
joint("Ledger", ledger, ledger + 0.236 * Z, "Hand.-1")
spool = V((0.164, -0.19, 1.168))
joint("Spool", spool, spool + 0.119 * F, "Root")
for s in sides:
    c = head + V((s * 0.061, -0.121, 0.009))
    joint(f"Lens.{s}", c, c + 0.046 * F, "Head")
for i in range(5):
    p = spool + 0.057 * F + 0.07 * (i - 2) * X - 0.038 * Z
    joint(f"Ticket.{i}", p, p - 0.288 * Z, "Root")
for i in range(4):
    p = arms[1][2] + V(((i - 1.5) * 0.024, -0.037, 0.086))
    joint(f"Finger.{i}", p, p + 0.096 * Z, "Hand.1")
signers = {}
for s in (-1, 0, 1):
    p = V((s * 0.183, 0.246, 1.517)) if s else V((-0.276, 0.286, 1.738))
    q = V((s * 0.834, 0.544, 0.944)) if s else V((-0.303, 1.229, 1.355))
    b = V((s * 0.739, 0.052, 1.742)) if s else V((0, 0.303, 2.242))
    signers[s] = p, q, b
    joint(f"Intake.{s}", p, q, "Chest")
    joint(f"Extension.{s}", q, b, f"Intake.{s}")
    joint(f"Signature.{s}", b, b + 0.203 * Z, "Root")
    joint(f"Clasp.{s}", b + 0.124 * Z, b + 0.247 * Z, f"Signature.{s}")


mesh.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.305, 0.076, 0.017])
            if metal
            else (
                np.array([0.169, 0.069, 0.035])
                if rough > 0.7
                else np.array([0.262, 0.121, 0.068])
            )
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


mesh.front = iron = patina(
    "Mottled wrought iron", (0.059, 0.051, 0.048), 0.448, 0.697, 0.73
)
rust = patina("Red scale", (0.153, 0.052, 0.016), 0.582, 0.52, 0.71)
brass = patina("Hammered brass", (0.384, 0.162, 0.036), 0.328, 0.674, 0.39)
bright = patina("Scraped nickel", (0.362, 0.296, 0.232), 0.282, 0.71)
steel = patina("Steel", (0.118, 0.107, 0.089), 0.38, 0.634)
pitch = patina("Black pitch", (0.006, 0.004, 0.003), 0.31)
wool = patina("Sooted wool", (0.027, 0.027, 0.023), 0.867, 0, 0.091)
hide = patina("Rendered hide", (0.078, 0.027, 0.011), 0.73, 0, 0.397)
strap = patina("Black strap", (0.018, 0.011, 0.008), 0.507)
skin = patina("Ash pallor", (0.292, 0.151, 0.108), 0.628, 0, 0.41)
raw = patina("Inflamed graft", (0.191, 0.042, 0.026), 0.55, 0, 0.227)
blood = patina("Dried blood", (0.089, 0.008, 0.004), 0.428)
scar = patina("Keloid", (0.343, 0.113, 0.066), 0.71)
enamel = patina("Rotten ivory", (0.493, 0.334, 0.192), 0.517)
fire = patina("Flue heat", (0.976, 0.137, 0.009), 0.261, 0.093, glow=1.7)
sun = patina("Molten gold", (1, 0.626, 0.111), 0.182, 0.061, glow=2.4)
glass = patina("Ox-blood crystal", (0.214, 0.022, 0.006), 0.194, 0.382, glow=0.633)
teal = patina("Oxide glass", (0.011, 0.105, 0.102), 0.191, 0.438, glow=0.479)
soot = patina("Charcoal", (0.016, 0.009, 0.006), 0.779)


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
    return (x / 430, 1 - y / 724)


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


panel = wool
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.061, 0.013, 0.008))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def stud(p, d, r, w, m=brass):
    post(p, p + d * r * 0.636, r, w, m, 6)
    bead(p + d * r * 0.69, r * 0.311, w, steel)


def flange(p, d, r, height, w, m=iron):
    a = d.orthogonal().normalized()
    b = d.cross(a)
    post(p, p + d * height, r, w, m, 30)
    for i in range(8):
        v = i * tau / 8
        stud(p + d * height + 0.835 * r * (a * cos(v) + b * sin(v)), d, r * 0.081, w)


sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000587


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 61, -109, 74),
    (-242, 89, -75, 112),
    (-207, 132, -46, 149),
    (-173, 154, -26, 175),
    (-121, 163, -21, 195),
    (-79, 186, -7, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the clerk’s high cheeks and narrow, sunken temples.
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
    f = -26 * g(x - 113, z + 62, 56, 42) + 21 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 29 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 44 * g(x, z + 38, 27, 52)
        + 34 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 9 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 2.5 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 4.6 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 4 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 10.4 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 7.4 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 4.9 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 10 * g(x - 31, z + 79, 25, 24) + 6 * g(x, z + 87, 42, 25)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ren. Fine pores and liver spots wrap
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
pix[:, :, :3] = tone[:, :, None] * [0.624, 0.469, 0.409]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Avice • weathered cheeks", width=W, height=D)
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


grid(
    94,
    122,
    lambda u, v: (skull(0.282 + 0.718 * u, v), H, (v, 0.282 + 0.718 * u)),
    complexion,
)
oval(head - 0.211 * Z, 0.069 * X, 0.072 * Y, 0.149 * Z, skin, torso, 26, 17)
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
            0.134 * sin(a) * sin(u),
            0.015 - 0.156 * cos(a) * sin(u),
            0.188 * cos(u) + 0.003,
        )
    )


grid(
    29,
    70,
    lambda t, v: (base(t, v), H, (v, t)),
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
        24,
        6,
    )
    for k in range(3):
        ang = tau * k / 3
        tube(
            lambda t: strand(t, ang),
            lambda t: r * 0.16 * (1 - t**3) + 0.00019,
            w,
            rng.choice([sleet, cloud, hemp] if light else [shadow, hair, shadow, ash]),
            17,
            3,
        )


# Separate rosette mounts for the swivelling oculars. A cloudy blue
# prosthesis on the left and a heat-darkened ruby eye on the right.
lime = patina("Discharge silk", (0.039, 0.298, 0.096), 0.696, 0.087, 0.187)
flash = patina("Sea glass", (0.117, 0.731, 0.333), 0.183, 0.192, glow=0.814)
for s in sides:
    c = head + V((s * 0.061, -0.121, 0.009))
    r = 0.056 if s < 0 else 0.063
    oval(c + 0.014 * Y, X * r * 1.177, Y * 0.036, Z * r * 1.255, raw, H)
    post(c + 0.029 * Y, c + 0.043 * F, r, H, iron, 26)
    for j in range(4):
        ring(
            c + F * (0.002 + 0.013 * j),
            r * X,
            r * Z,
            0.0046,
            H,
            brass if j % 2 else rust,
            23,
        )
    for j in range(12):
        a = tau * j / 12
        q = c + 0.049 * F + r * (X * sin(a) + Z * cos(a))
        stud(q, F, 0.0049, H, bright)
    w = group(f"Lens.{s}")
    x = c + 0.047 * F
    oval(
        x,
        X * r * 0.89,
        Y * r * 0.656,
        Z * r * 0.891,
        teal if s < 0 else glass,
        w,
        26,
        14,
    )
    for i in range(8):
        a = tau * i / 8
        p = x + r * (0.199 * F + 0.764 * (X * sin(a) + Z * cos(a)))
        arc(
            [
                p,
                x + r * (0.571 * F + 0.399 * (X * sin(a + 0.414) + Z * cos(a + 0.414))),
            ],
            0.0025,
            w,
            brass,
            6,
        )
    ring(x + 0.606 * r * F, 0.386 * r * X, 0.386 * r * Z, 0.0029, w, bright)
    oval(x + 0.609 * r * F, 0.27 * r * X, 0.139 * r * Y, 0.284 * r * Z, pitch, w)
    bead(x + 0.739 * r * F + 0.003 * X, 0.008, w, flash if s < 0 else fire)
    bead(x + 0.669 * r * F - 0.013 * X + 0.014 * Z, 0.0039, w, pearl)
    oval(facepos(25 * s, -97, 6), 0.0056 * X, 0.003 * Y, 0.003 * Z, pitch, H)
    q = head + V((s * 0.116, -0.016, -0.032))
    post(q - 0.026 * s * X, q + 0.021 * s * X, 0.033, H, iron, 17)
    post(q + 0.019 * s * X, q + 0.034 * s * X, 0.021, H, brass, 9)
    arc(
        [q, c + 0.036 * s * X - 0.016 * F, c + 0.054 * s * X + 0.021 * F],
        0.017,
        H,
        hide,
        13,
    )
    for j in range(4):
        a = j * 0.172
        t = q - 0.021 * Z + 0.013 * j * F
        arc([t - 0.008 * Z, t + 0.019 * X * s, t + 0.016 * Z], 0.0025, H, bright, 6)


# The lower face is gone. The organic lip ends at the upper incisors.
def lip(t):
    x = 2 * t - 1
    return head + V(
        (
            0.068 * x,
            0.049 * x * x - 0.153,
            -0.077 + 0.004 * cos(t * 4 * pi) + 0.009 * x * x,
        )
    )


tube(lip, 0.0091, H, raw, 31, 8)
for j in range(11):
    p = lip((j + 0.5) / 11)
    post(p, p - 0.017 * Z, 0.0058, H, brass if j in (1, 4, 8) else enamel, 7, 0.0041)
jaww = group("Jaw")


def plate(t, v):
    a = (v - 0.5) * 2.812
    r = 0.127 - 0.046 * t * t
    return jaw + V(
        (
            r * sin(a),
            -(r + 0.021) * cos(a) - 0.016 * t,
            -0.061 - 0.062 * t + 0.046 * t * (1 - cos(a)) + 0.044 * (1 - cos(a)) ** 2,
        )
    )


grid(17, 44, lambda t, v: (plate(t, v), jaww, (v, t)), brass, True)
grid(
    15,
    38,
    lambda t, v: (
        lip(v).lerp(plate(0, v), t) + 0.017 * Y * sin(pi * t),
        mix("Head", "Jaw", t),
        (t, v),
    ),
    pitch,
)
for t in [0, 0.781, 1]:
    tube(lambda v: plate(t, v), 0.005, jaww, bright if t else rust, 36)
for j in range(17):
    v = (j + 0.5) / 17
    p = plate(0, v)
    post(p, p + 0.013 * Z, 0.0056, jaww, bright, 6)
    tube(lambda t: plate(0.117 + 0.504 * t, v) + 0.002 * F, 0.0052, jaww, pitch, 8, 5)
    bead(plate(0.864, v), 0.004, jaww, rust)
for s in sides:
    q = plate(0.203, 0.5 + 0.497 * s)
    arc([jaw + 0.116 * s * X, q, q - 0.041 * Z], 0.019, jaww, brass, 9, 8)
    for i in range(6):
        p = plate(0.286, 0.5 + s * (0.037 + 0.042 * i))
        arc(
            [p, p - 0.017 * Z, p - 0.032 * Z + 0.008 * Y],
            lambda t: 0.0026 * (1 - t),
            jaww,
            blood,
            7,
            4,
        )
# One side shaved to make room for the cranial drain. A short dark
# bob and an asymmetrically pinned admissions cap on the other.
for s in sides:
    for i in range(15):
        pts = []
        for j in range(17):
            t = j / 16
            a = 0.737 + 0.179 * i + 0.147 * cos(4 * t + i)
            r = (0.157 + 0.047 * t) * sin(0.192 + min(1.38, 3.31 * t))
            pts.append(
                head
                + V(
                    (
                        s * r * sin(a) + 0.012 * cos(i + 18 * t),
                        0.038 - (r + 0.024) * cos(a) + 0.067 * t,
                        0.168
                        - (0.413 if s < 0 else 0.312) * t**1.523
                        + 0.011 * cos(17 * t + i)
                        + 0.039 * cos(i) * t,
                    )
                )
            )
        lock(
            pts,
            0.019,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.543) * 2.16)),
            i % 7 == 3,
            7.6,
        )
    for i in range(4):
        pts = [
            head
            + V((s * x + 0.008 * sin(i + j), y + 0.005 * i, z + 0.011 * cos(i - j)))
            for j, (x, y, z) in enumerate(
                [
                    (-0.023, -0.072, 0.157),
                    (0.027, -0.112, 0.147),
                    (0.064, -0.124, 0.114),
                    (0.116, -0.101, 0.069),
                    (0.127, -0.067, 0.021),
                    (0.157, -0.056, -0.063),
                ]
            )
        ]
        lock(pts, 0.011, H, False, 8.6)
muslin = patina("Theatre cloth", (0.476, 0.389, 0.271), 0.867, 0, 0.326)


def cap(t, v):
    x = v - 0.5
    return head + V(
        (
            x * (0.297 + 0.148 * t),
            -0.077 - 0.03 * t + 0.215 * x * x,
            0.106 + 0.139 * t - 0.093 * x - 0.157 * x * x,
        )
    )


grid(11, 26, lambda t, v: (cap(t, v), H, (v, t)), muslin)
for t in [0, 0.873, 1]:
    tube(lambda v: cap(t, v), 0.006, H, hide, 31)
for d in [X, Z]:
    p = cap(0.546, 0.478) + 0.013 * F
    post(p - 0.044 * d, p + 0.044 * d, 0.011, H, blood, 5)
for i in range(11):
    q = cap(rf(0.031, 0.676), rf(0.682, 0.896))
    bead(q + 0.003 * F, rf(0.002, 0.009), H, blood)
# Segment the artificial irises on the outer curve of the glass. Split
# one ocular and set riveted side plates where it tore the cheek.
for s in sides:
    c = head + V((s * 0.061, -0.121, 0.009))
    r = 0.056 if s < 0 else 0.063
    w = group(f"Lens.{s}")
    x = c + 0.047 * F

    def iris(t, a):
        d = t * 0.467 + 0.366
        return x + r * (
            d * (X * sin(a) + Z * cos(a))
            + (0.656 * sqrt(1 - (d / 0.89) ** 2) + 0.009) * F
        )

    for j in range(14):
        a = j * tau / 14
        tube(
            lambda t: iris(t, a + 0.251 * t), 0.0013, w, rust if j % 3 else brass, 8, 4
        )
        if j % 2 == 0:
            bead(iris(0.716, a + 0.18), 0.0017, w, bright)
    if s < 0:
        tube(
            lambda t: iris(t, 0.684 + 0.017 * sin(t * 36) + 0.179 * abs(t - 0.43)),
            0.0011,
            w,
            pitch,
            24,
            4,
        )
        tube(
            lambda t: iris(0.396 + t * 0.399, 0.764 + 0.394 * t),
            0.0007,
            w,
            pearl,
            11,
            4,
        )
    q = head + V((s * 0.128, -0.019, -0.033))
    for j in range(7):
        a = j * tau / 7
        bead(q + 0.014 * s * X + 0.03 * (Y * sin(a) + Z * cos(a)), 0.005, H, rust)
    for j in range(5):
        p = head + V(
            (s * (0.054 + 0.008 * j), -0.117 + 0.007 * j, -0.049 - 0.006 * sin(3 * j))
        )
        arc([p, p - 0.007 * Z + 0.01 * F, p - 0.019 * Z], 0.0019, H, bright, 5, 4)
    q = jaw + V((s * 0.112, -0.039, -0.029))
    p = head + V((s * 0.143, -0.054, 0.012))
    arc(
        [p, p + 0.011 * s * X - 0.032 * Z, q + 0.024 * s * X, q],
        0.008,
        lambda t: mix("Head", "Jaw", t),
        rust,
        11,
        6,
    )
    for i in range(4):
        p = plate(0.232, 0.5 + s * (0.054 + 0.076 * i))
        oval(p + 0.004 * F, 0.005 * X, 0.004 * Y, 0.018 * Z, blood, jaww, 9, 6)
# A black drainage line reaches each side of the collar.
for j in range(4):
    ring(
        head - Z * (0.159 + j * 0.016),
        0.089 * X,
        0.091 * Y,
        0.011,
        torso,
        brass if j % 3 == 0 else iron,
        31,
    )
for s in sides:
    points = [
        head + V((s * 0.14, -0.031, -0.046)),
        head + V((s * 0.169, -0.119, -0.112)),
        head + V((s * 0.126, -0.139, -0.188)),
        head + V((s * 0.057, -0.071, -0.204)),
    ]
    tube(
        lambda t: path(points, t),
        0.01,
        lambda t: mix("Head", "Chest", ease(t)),
        hide,
        28,
    )
    for i in range(8):
        t = i * 0.091 + 0.094
        d = (path(points, t + 0.03) - path(points, t)).normalized()
        a = d.orthogonal().normalized()
        ring(
            path(points, t),
            0.012 * a,
            0.012 * d.cross(a),
            0.002,
            mix("Head", "Chest", ease(t)),
            brass,
            11,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.236, 0.175, 0.904),
            (0.201, 0.154, 1.087),
            (0.163, 0.121, 1.279),
            (0.183, 0.145, 1.411),
            (0.218, 0.179, 1.519),
            (0.224, 0.154, 1.608),
            (0.171, 0.104, 1.683),
            (0.076, 0.069, 1.726),
        ],
        u,
    )
    fold = 0.0041 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        (v, u),
    ),
    panel,
)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(74 + 19 * t, 413 + 16 * v)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: fn(t, k * width * 0.5), 0.0028, w, wood, 36, 5)
        stitch(lambda t: fn(t, k * width * 0.37) + 0.003 * F, w, straw, 32)


def buckle(p, angle, w, r):
    a = Q(Y, angle) @ X
    b = Q(Y, angle) @ Z
    corners = [p + r * (a * i + b * k) for i, k in [(-1, 1), (1, 1), (1, -1), (-1, -1)]]
    for i in range(4):
        arc([corners[i], corners[(i + 1) % 4]], 0.005, w, brass, 3, 7)
        bead(corners[i], 0.006, w, copper)
    arc([p - r * b, p + r * b], 0.003, w, copper, 3)
    arc([p, p + a * r * 1.27 + 0.004 * F], 0.003, w, brass, 4)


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


# Oil-dark clothes, split bloodied theatre apron, and buckled field boots.
for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.096, 0.099, 0.103, 0.087, 0.076, 0.087, 0.083, 0.063, 0.058],
        lambda u, v: (v, u),
    )
    oval(h - 0.061 * Y - 0.027 * Z, 0.079 * X, 0.159 * Y, 0.078 * Z, hide, shoe, 21, 13)
    oval(h - 0.061 * Y - 0.101 * Z, 0.081 * X, 0.159 * Y, 0.0099 * Z, iron, shoe, 22, 9)
    oval(h + 0.156 * F - 0.043 * Z, 0.078 * X, 0.072 * Y, 0.051 * Z, rust, shoe, 17, 9)
    for j in [0.606, 0.664, 0.812, 0.939]:
        tube(lambda v: leg(j, v), 0.014, lw(j), hide, 21, 5)
        buckle(leg(j, 0.746), 0.041 * s, lw(j), 0.014)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.101, 0.117, 0.103, 0.091, 0.076, 0.071, 0.057, 0.046, 0.041],
        lambda u, v: (v, u),
    )
    oval(a, 0.1 * X, 0.091 * Y, 0.102 * Z, wool, group(upper))
    grid(
        13,
        31,
        lambda t, v: (
            sleeve(0.497 + 0.489 * t, v)
            + 0.006
            * (
                sleeve(0.497 + 0.489 * t, v) - path([a, k, h], 0.497 + 0.489 * t)
            ).normalized(),
            group(lower),
            (v, t),
        ),
        hide,
    )
    for j in [0.134, 0.319, 0.534, 0.698, 0.884, 0.952]:
        tube(lambda v: sleeve(j, v), 0.011, sw(j), brass if j > 0.64 else rust, 21, 5)
    w = group(f"Tail.{s}")

    def skirt(t, v):
        b = s * (0.161 + v * 2.999)
        r = 0.237 + 0.121 * t + 0.023 * sin(13 * b + 6 * t)
        return V(
            (
                r * sin(b),
                -(r - 0.011) * cos(b) + 0.039 * t,
                1.164 - 0.707 * t + 0.053 * t * sin(5 * b),
            )
        )

    grid(
        22,
        29,
        lambda t, v: (skirt(t, v), mix("Root", f"Tail.{s}", ease(t * 2)), (t, v)),
        panel,
        s < 0,
    )
    tube(lambda v: skirt(1, v), 0.006, w, hide, 33)

    def harness(t, v):
        return (
            path(
                [
                    V((0.096 * s, -0.184, 1.21)),
                    V((0.163 * s, -0.211, 1.516)),
                    V((0.167 * s, -0.068, 1.744)),
                    V((0.164 * s, 0.112, 1.692)),
                    V((0.141 * s, 0.223, 1.487)),
                ],
                t,
            )
            + X * v
        )

    leather_band(harness, lambda t: torso, 0.061)
    buckle(harness(0.224, 0) + 0.004 * F, 0.13 * s, torso, 0.027)
    for i in range(5):
        p = harness(0.261 + 0.044 * i, 0)
        stud(p, F, 0.009, torso)


def bib(t, v):
    x = 2 * v - 1
    y, z, r = profile(
        [
            (-0.233, 1.552, 0.167),
            (-0.211, 1.453, 0.153),
            (-0.181, 1.298, 0.152),
            (-0.212, 1.143, 0.201),
            (-0.267, 0.973, 0.238),
            (-0.322, 0.719, 0.251),
            (-0.384, 0.56, 0.252),
        ],
        t,
    )
    return V(
        (
            x * r,
            y + 0.042 * x * x + 0.011 * sin(19 * v + t * 9),
            z + 0.033 * sin(13 * v) * t**3,
        )
    )


def bw(t):
    return (
        mix("Chest", "Root", ease((t - 0.081) * 2.91))
        if t < 0.46
        else mix("Root", "Hem", ease((t - 0.473) * 2.52))
    )


grid(30, 31, lambda t, v: (bib(t, v), bw(t), (v, t)), muslin)
for j in [0, 1]:
    tube(lambda t: bib(t, j), 0.006, bw, hide, 28)
    stitch(lambda t: bib(t, 0.018 + 0.964 * j) + 0.003 * F, bw, straw, 39)
    tube(lambda v: bib(j, v), 0.006, bw(j), hide, 31)
for i in range(91):
    t = rf(0.056, 0.93)
    v = rf(0.083, 0.636) + 0.019 * sin(43 * t)
    tube(
        lambda u: bib(t + u * (0.121 if i % 3 == 0 else 0.026), v + 0.008 * sin(u * pi))
        + 0.003 * F,
        lambda u: rf(0.002, 0.008) * (1 - u),
        bw(t),
        blood,
        6,
        4,
    )
for j in [-1, 1]:
    p = bib(0.177, 0.498) + 0.012 * F
    post(
        p - 0.048 * (X if j < 0 else Z),
        p + 0.048 * (X if j < 0 else Z),
        0.012,
        torso,
        blood,
        5,
    )
for i in range(3):
    ring(
        V((0, -0.027, 1.189 + 0.021 * i)), X * 0.229, Y * 0.202, 0.021, waist, hide, 41
    )
buckle(V((-0.045, -0.246, 1.217)), 0.047, waist, 0.044)
for j in range(4):
    q = V((-0.121 - j * 0.043, -0.226 + j * 0.021, 1.118 + 0.026 * j))
    post(q - 0.168 * Z, q + 0.039 * Z, 0.022, waist, iron, 9)
    post(q - 0.126 * Z, q - 0.029 * Z, 0.024, waist, glass if j % 2 else teal, 9)
    ring(q + 0.023 * Z, 0.026 * X, 0.026 * Y, 0.004, waist, brass, 11)
    post(q + 0.038 * Z, q + 0.086 * Z, 0.009, waist, bright, 7)
# A row of green tickets with punched brass tabs.
post(spool - 0.14 * X, spool + 0.152 * X, 0.054, waist, iron)
w = group("Spool")
for j in range(6):
    p = spool + X * (j - 2.5) * 0.061
    ring(p, 0.061 * Y, 0.061 * Z, 0.008, w, rust)
    arc([p - 0.062 * Z, p + 0.062 * Z], 0.007, w, brass, 4)
for i in range(5):
    p = spool + 0.057 * F + 0.07 * (i - 2) * X - 0.038 * Z
    w = group(f"Ticket.{i}")

    def ribbon(t, v):
        return p + V(
            (
                (v - 0.5) * 0.052 + 0.014 * sin(i + t * 8) + 0.021 * t * i,
                -0.147 * t + 0.017 * sin(8 * t + i) + 0.012 * sin(pi * v),
                -(0.343 + 0.089 * cos(i * 3.41)) * t + 0.026 * (0.5 - abs(v - 0.5)) * t,
            )
        )

    grid(19, 8, lambda t, v: (ribbon(t, v), w, (v, t)), lime)
    tube(lambda t: ribbon(t, 0.923), 0.0018, w, enamel, 16, 4)
    ring(ribbon(0.878, 0.5), X * 0.013, Z * 0.016, 0.003, w, brass, 13, 4)
    for j in range(i + 1):
        tube(
            lambda v: ribbon(0.231 + 0.046 * j, 0.19 + 0.611 * v) + 0.003 * F,
            0.002,
            w,
            pitch,
            4,
            4,
        )
# A row of numbered tally cards, two tissue clamps on the apron and
# jointed shoulder caps. A wet line stains the sleeve below each socket.
for s in sides:
    p = arms[s][0]
    w = group(f"Arm.{s}")

    def shield(t, v):
        a = tau * v
        q = t * 1.737 + 0.136
        return p + V(
            (
                0.137 * sin(q) * sin(a) + s * 0.044 * t,
                -0.127 * sin(q) * cos(a),
                0.126 * cos(q) + 0.014 * s * sin(a),
            )
        )

    grid(12, 31, lambda t, v: (shield(t, v), w, (v, t)), iron)
    for j in [0.316, 0.793, 1]:
        tube(lambda v: shield(j, v), 0.005, w, brass, 29)
    for i in range(12):
        bead(shield(0.906, i / 12), 0.008, w, rust)
    for j in range(5):
        p0 = shield(0.917, 0.011 + 0.031 * j)
        arc(
            [p0, p0 - 0.022 * Z + 0.006 * F, p0 - 0.066 * Z - 0.027 * F],
            lambda t: 0.006 * (1 - 0.981 * t),
            w,
            blood,
            8,
            4,
        )
    q = bib(0.392, 0.499 + 0.219 * s) + 0.011 * F
    for j in sides:
        p = q + 0.016 * X * j
        ring(p, 0.011 * X, 0.016 * Z, 0.003, waist, bright, 16)
        arc(
            [p, q - 0.039 * Z, q - 0.114 * Z - 0.016 * X * j], 0.004, waist, steel, 7, 5
        )
    bead(q - 0.039 * Z, 0.007, waist, brass)
    for j in range(7):
        q = bib(0.601 + 0.039 * j, 0.092 if s < 0 else 0.871)
        arc(
            [q, q + 0.017 * X - 0.013 * Z + 0.008 * F, q + 0.026 * X - 0.008 * Z],
            0.0019,
            group("Hem"),
            straw,
            4,
            4,
        )
    # Strapped soles and kickplates.
    foot = group(f"Foot.{s}")
    a = legs[s][-1]
    oval(a - 0.059 * Y - 0.099 * Z, 0.083 * X, 0.161 * Y, 0.012 * Z, hide, foot, 23, 8)
    for j in range(4):
        q = a - 0.123 * Y + 0.019 * j * Y
        arc([q - 0.069 * X, q + 0.041 * Z, q + 0.069 * X], 0.008, foot, hide, 13)
        bead(q + 0.043 * Z, 0.006, foot, brass)


# Corroded admissions manifold and the three prosthetic signing hands.
post(V((0, 0.254, 1.197)), V((0, 0.254, 1.779)), 0.178, torso, rust, 21)
for j in range(6):
    ring(V((0, 0.254, 1.217 + 0.111 * j)), 0.187 * X, 0.187 * Y, 0.014, torso, iron, 29)
dial = V((0, 0.427, 1.489))
flange(dial, Y, 0.112, 0.028, torso)
post(dial + 0.028 * Y, dial + 0.031 * Y, 0.081, torso, enamel)
arc(
    [dial + 0.034 * Y, dial + 0.034 * Y + 0.036 * X + 0.047 * Z], 0.005, torso, blood, 5
)
for s, (p, q, b) in signers.items():
    arm = group(f"Intake.{s}")
    wrist = group(f"Extension.{s}")
    w = group(f"Signature.{s}")
    post(p, q, 0.057, arm, iron, 13)
    post(q, b, 0.051, wrist, rust, 13)
    for a, d, g in [(p, q, arm), (q, b, wrist)]:
        axis = (d - a).normalized()
        normal = axis.orthogonal().normalized()
        cross = axis.cross(normal)
        side = normal if s < 1 else -normal
        post(a.lerp(d, 0.119), a.lerp(d, 0.556), 0.074, g, rust, 13)
        post(a.lerp(d, 0.446), a.lerp(d, 0.877), 0.058, g, steel, 13)
        arc(
            [a, a.lerp(d, 0.242) + side * 0.165, a.lerp(d, 0.721) + side * 0.116, d],
            0.016,
            g,
            hide,
            16,
        )
        for i in [-1, 1]:
            post(a + 0.064 * cross * i, d + 0.064 * cross * i, 0.012, g, bright, 7)
        for t in [0.114, 0.183, 0.49, 0.563, 0.887]:
            c = a.lerp(d, t)
            ring(
                c,
                normal * 0.073,
                cross * 0.073,
                0.01,
                g,
                brass if t < 0.56 else iron,
                16,
                4,
            )
        for j in range(8):
            a0 = j * tau / 8
            n = normal * sin(a0) + cross * cos(a0)
            c = a.lerp(d, rf(0.19, 0.43)) + 0.074 * n
            arc(
                [c, c + 0.076 * axis, c + 0.137 * axis],
                lambda t: 0.008 * (1 - t),
                g,
                blood,
                6,
                4,
            )
    for c, g in [(p, arm), (q, wrist), (b, w)]:
        oval(c, 0.096 * X, 0.094 * Y, 0.093 * Z, iron, g, 14, 8)
        post(c + 0.078 * Y, c + 0.108 * Y, 0.053, g, brass, 9)
        ring(c + 0.086 * F, X * 0.044, Z * 0.044, 0.009, g, bright, 14, 5)
    palm = b + 0.076 * Z
    oval(palm, 0.116 * X, 0.052 * Y, 0.123 * Z, brass, w, 21, 13)
    post(palm + 0.039 * F, palm + 0.062 * F, 0.061, w, iron, 16)
    ring(palm + 0.066 * F, 0.051 * X, 0.051 * Z, 0.006, w, flash, 19)
    # The same signature occurs on all three palms.
    arc(
        [
            palm + V((x, -0.069, z))
            for x, z in [
                (-0.034, -0.014),
                (-0.009, 0.029),
                (0.004, -0.027),
                (0.031, 0.021),
                (0.017, 0.003),
                (-0.032, 0.009),
            ]
        ],
        0.0036,
        w,
        lime,
        24,
        4,
    )
    arc(
        [
            palm - 0.064 * X,
            palm - 0.143 * X + 0.019 * Z,
            palm - 0.162 * X + 0.087 * Z + 0.034 * F,
        ],
        0.026,
        w,
        rust,
        12,
    )
    for i in range(4):
        p = b + 0.127 * Z + 0.047 * (i - 1.5) * X
        length = [0.159, 0.182, 0.144, 0.117][i]
        u = group(f"Clasp.{s}")
        for j in range(3):
            q = p + Z * length * j / 3 + Y * (-0.009 * j * j)
            a = p + Z * length * (j + 1) / 3 + Y * (-0.009 * (j + 1) ** 2)
            post(q, a, 0.019, u, brass if j else iron, 8, 0.016)
            bead(q, 0.022, u, steel)
        bead(a, 0.015, u, blood)
        arc([a, a + 0.041 * F], lambda t: 0.011 * (1 - t), u, bright, 5, 4)
# Grease-dark braided tubing, ratchet collars and intake pressure lines.
for s, (p, q, b) in signers.items():
    for bone, a, d in [(f"Intake.{s}", p, q), (f"Extension.{s}", q, b)]:
        w = group(bone)
        u = (d - a).normalized()
        h = u.orthogonal().normalized()
        v = u.cross(h)

        def hose(t):
            return a.lerp(d, t) + v * 0.127 * sin(pi * t) + h * 0.096 * sin(2 * pi * t)

        tube(hose, 0.012, w, strap, 29)
        tube(
            lambda t: hose(t) + 0.011 * (cos(57 * t) * v + sin(57 * t) * h),
            0.003,
            w,
            brass,
            63,
            4,
        )
        for j in range(8):
            c = a.lerp(d, 0.644 + 0.017 * j)
            ring(c, h * 0.059, v * 0.059, 0.006, w, rust if j % 3 else steel, 15, 4)
        for j in range(5):
            a0 = j * tau / 5
            n = h * cos(a0) + v * sin(a0)
            c = a.lerp(d, 0.291) + n * 0.073
            stud(c, n, 0.008, w)
    w = group(f"Signature.{s}")
    for j in range(8):
        a = j * tau / 8
        c = b + 0.085 * Z + 0.042 * F + 0.074 * (X * cos(a) + Z * sin(a))
        bead(c, 0.009, w, bright if j % 2 else blood)
    for j in [-1, 1]:
        arc(
            [
                b + 0.031 * j * X - 0.063 * Z + 0.074 * F,
                b + 0.066 * j * X + 0.047 * F,
                b + 0.107 * j * X + 0.086 * Z,
            ],
            0.009,
            w,
            hide,
        )
    for j in range(4):
        q = b + 0.141 * Z + 0.047 * (j - 1.5) * X
        ring(q, X * 0.021, Y * 0.022, 0.004, group(f"Clasp.{s}"), brass, 13, 4)
# Bracket on the manifold carries the upper arm outside the cap.
p = signers[0][0]
arc(
    [V((0.049, 0.264, 1.638)), V((-0.146, 0.254, 1.644)), p], 0.071, torso, iron, 13, 10
)
post(p + 0.038 * Y, p + 0.109 * Y, 0.073, torso, rust, 12)


h = arms[1][2]
w = group("Hand.1")
oval(h + 0.034 * Z + 0.022 * F, 0.054 * X, 0.037 * Y, 0.071 * Z, skin, w)
arc(
    [h, h + 0.037 * Z - 0.062 * X, h + 0.084 * Z - 0.076 * X + 0.049 * F],
    0.017,
    w,
    skin,
    11,
)
for j in range(4):
    p = h + V(((j - 1.5) * 0.024, -0.037, 0.086))
    w = group(f"Finger.{j}")
    q = p + Z * (0.106 - 0.006 * j) + X * 0.007 * (j - 1.5)
    arc(
        [p, p.lerp(q, 0.371), p.lerp(q, 0.721) + 0.009 * F, q + 0.026 * F],
        lambda t: 0.013 - 0.005 * t,
        w,
        skin,
        14,
        8,
    )
    bead(q + 0.026 * F, 0.009, w, blood)
    ring(p + 0.028 * Z, 0.013 * X, 0.013 * Y, 0.003, w, brass, 13, 4)
# Admission folio with stitched spine, tally marks and buckle.
h = arms[-1][2]
w = group("Hand.-1")
oval(h + 0.032 * F, 0.057 * X, 0.056 * Y, 0.041 * Z, hide, w)
for j in range(4):
    p = ledger + (j - 1.5) * 0.024 * X
    arc(
        [
            h + 0.034 * F + (j - 1.5) * 0.022 * X,
            p - 0.069 * Z + 0.064 * F,
            p + 0.072 * F - 0.011 * Z,
            p + 0.061 * F + 0.033 * Z,
        ],
        0.012,
        w,
        hide,
        13,
    )
    bead(p + 0.061 * F + 0.027 * Z, 0.009, w, brass)
arc(
    [h + 0.041 * X, h + 0.084 * X + 0.081 * F, ledger + 0.062 * X + 0.057 * Z],
    0.016,
    w,
    hide,
)
w = group("Ledger")


def leaf(t, v, d=0):
    return ledger + V(
        (
            (v - 0.5) * 0.276 + 0.019 * t,
            0.119 * t + d,
            0.341 * t - 0.057 * (v - 0.5) - 0.023,
        )
    )


for d in [-0.046, 0.046]:
    grid(18, 19, lambda t, v: (leaf(t, v, d), w, (v, t)), hide)
    for j in [0, 1]:
        tube(lambda v: leaf(j, v, d), 0.006, w, brass, 14)
        tube(lambda t: leaf(t, j, d), 0.005, w, hide, 14)
for j in [0, 1]:
    grid(7, 19, lambda t, v: (leaf(j, v, 0.086 * (t - 0.5)), w, (t, v)), enamel)
    grid(
        7,
        19,
        lambda t, v: (leaf(v, j, 0.086 * (t - 0.5)), w, (t, v)),
        enamel if j else hide,
    )
for j in range(9):
    tube(
        lambda v: leaf(0.191 + 0.046 * j, 0.151 + 0.677 * v, -0.049),
        0.003,
        w,
        pitch,
        11,
    )
    ring(
        leaf(0.191 + 0.046 * j, 0.071, -0.021),
        0.023 * Y,
        0.014 * Z,
        0.003,
        w,
        brass,
        12,
    )
p = leaf(0.77, 0.5, -0.058)
ring(p, 0.066 * X, 0.072 * Z, 0.006, w, brass)
for d in [X, Z]:
    post(p - 0.044 * d, p + 0.044 * d, 0.012, w, blood, 5)
mesh.finish("Avice Quoin • Admissions")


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
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.26)))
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
            -0.114
            + 0.122 * breath
            + 0.329 * brace
            - 0.317 * show
            - 0.26 * lift
            + 0.443 * search
            - 0.488 * hit,
        )
        @ Q(
            X,
            -0.012
            + 0.032 * sin(p * 2)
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
        if s > 0:
            move = V(
                (
                    0.023 * breath
                    - 0.185 * brace
                    + 0.116 * lift
                    - 0.161 * show
                    - 0.118 * settle
                    + 0.053 * hit
                    - 0.189 * bow,
                    -0.022 * breath
                    - 0.301 * show
                    - 0.024 * lift
                    - 0.041 * settle
                    + 0.106 * hit,
                    0.043 * sin(2 * p)
                    + 0.026 * step
                    - 0.239 * brace
                    + 0.221 * lift
                    + 0.104 * show
                    - 0.196 * settle
                    + 0.283 * salute
                    - 0.309 * bow,
                )
            )
            rotation = Q(
                Y,
                0.126 * breath
                - 0.191 * brace
                + 0.392 * lift
                - 0.116 * show
                - 0.431 * settle,
            ) @ Q(X, 0.191 * show + 0.021 * step - 0.468 * bow)
        else:
            move = V(
                (
                    0.131 * brace
                    - 0.031 * lift
                    - 0.046 * show
                    + 0.046 * settle
                    + 0.026 * bow,
                    0.014 * breath + 0.097 * lift + 0.059 * show + 0.118 * bow,
                    0.029 * breath
                    + 0.121 * brace
                    + 0.042 * lift
                    + 0.111 * show
                    + 0.092 * settle
                    + 0.088 * salute
                    - 0.107 * bow
                    + 0.159 * hit,
                )
            )
            rotation = Q(Z, 0.074 * breath - 0.153 * show + 0.102 * step) @ Q(
                X, -0.03 + 0.064 * breath - 0.226 * brace + 0.076 * lift - 0.247 * bow
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.742 + Y * 0.169 - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        key(
            f"Lens.{s}",
            Q(Y, 0.486 * breath + 1.29 * show - 0.521 * brace + 1.442 * salute),
        )
    key(
        "Jaw",
        Q(
            X,
            0.114 * (1 - cos(4 * p))
            + 0.271 * brace
            + 0.337 * show
            + 0.29 * hit
            + 0.241 * salute,
        ),
    )
    key("Ledger")
    key("Spool", Q(X, 0.287 * breath - 0.745 * show + 1.412 * salute))
    for j in range(5):
        key(
            f"Ticket.{j}",
            Q(
                X,
                -0.133
                + 0.083 * sin(2 * p + j * 0.41)
                - 0.29 * step
                - 0.173 * show
                - 0.178 * kneel,
            )
            @ Q(Y, 0.116 * cos(p + j * 0.347) + 0.231 * hit),
        )
    for j in range(4):
        roll = (0 if j == 0 else 1.81) + 0.122 * sin(2 * p + j)
        key(f"Finger.{j}", Q(X, roll * (1 - show) * (1 - salute) + 0.37 * bow))
    for s, (a, k, h) in signers.items():
        start = chest + turn @ (a - chest)
        liftarm = cue(11 + 3 * s, 33, 35, 55)
        strike = 50 + 8 * s
        press = cue(strike - 16, strike, strike + 2, strike + 25)
        if s:
            aim = V(
                (
                    s
                    * (
                        0.763
                        + 0.044 * breath
                        + 0.076 * step
                        + 0.439 * liftarm
                        - 0.198 * brace
                        - 0.092 * hit
                        + 0.176 * salute
                    ),
                    -0.014
                    + 0.082 * sin(p + s)
                    + 0.143 * step * cos(p)
                    - 0.397 * liftarm
                    - 0.126 * salute,
                    1.697
                    + 0.054 * sin(2 * p + s)
                    + 0.163 * liftarm
                    - 0.151 * brace
                    + 0.284 * salute
                    - 0.51 * bow,
                )
            )
            plane = X * s - 0.481 * Z + Y * 0.347
        else:
            aim = V(
                (
                    0.061 * sin(p * 2),
                    0.279 + 0.052 * breath - 0.677 * liftarm,
                    2.387
                    + 0.044 * breath
                    + 0.448 * liftarm
                    + 0.192 * salute
                    - 0.124 * bow,
                )
            )
            plane = (
                Y * (aim.z - start.z)
                - Z * (aim.y - start.y)
                - X * (0.072 + 1.433 * press)
            )
        aim = aim.lerp(V((s * 0.396, -1.689, 1.182 + 0.179 * (s == 0))) - offset, press)
        if not s:
            aim += 0.451 * sin(pi * press) * Z
        top, bottom, slide = solve(a, k, h, start, aim, plane)
        key(f"Intake.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Extension.{s}", top.inverted() @ bottom)
        key(
            f"Signature.{s}",
            Q(Y, 0.181 * sin(p + s) + 0.291 * liftarm + 0.097 * s * salute)
            @ Q(X, 0.114 * step - 0.28 * liftarm + 0.136 * press + 0.591 * bow),
            aim - h,
        )
        key(
            f"Clasp.{s}",
            Q(
                X,
                0.211
                + 0.176 * sin(p * 2 + s)
                + 0.632 * brace
                - 0.364 * liftarm
                + 0.972 * press
                - 0.191 * salute
                + 0.198 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
