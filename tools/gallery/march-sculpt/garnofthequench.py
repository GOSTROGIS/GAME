"""Garn of the Quench • Kiln warden. Blender 4.3 -- model.glb."""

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
    "Garn of the Quench", bpy.data.armatures.new("Scald")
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
rng = random.Random(669741)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.036))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.201, 0, 1.05))
    knee = V((s * 0.318, -0.101, 0.578))
    ankle = V((s * 0.303, 0.003 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.367, 0, 1.667))
    elbow = V((s * 0.571, -0.061, 1.304))
    wrist = V((-0.729, -0.347, 1.072)) if s < 0 else V((0.657, -0.406, 1.534))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.261 * s * X, root + 0.321 * s * X - 0.614 * Z, "Root")
    joint(f"Plate.{s}", shoulder, shoulder + 0.113 * s * X, f"Arm.{s}")
mouth = head + V((0, -0.189, -0.107))
joint("Tongue", mouth, mouth - 0.144 * Z, "Head")
tip = mouth + 0.171 * F - 0.149 * Z
joint("Tip", tip, tip - 0.137 * Z, "Tongue")
joint("Lid", head + 0.169 * F + 0.033 * Z, head + 0.163 * F + 0.094 * Z, "Head")
bucket = arms[-1][2] + 0.093 * F
joint("Bucket", bucket, bucket - 0.471 * Z, "Hand.-1")
water = bucket - 0.302 * Z
joint("Steam", water, water + 0.209 * Z, "Bucket")
centre = V((0, -2.264, 0.047))
joint("Quench", centre, centre + 0.351 * Z, "Root")
# Six falling knots of boiling water follow the moving lip of the bucket.
pours = [
    (-0.28697, -1.36469, 1.73768),
    (-0.28331, -1.41289, 1.64269),
    (-0.28066, -1.45471, 1.55886),
    (-0.27925, -1.48755, 1.49192),
    (-0.27928, -1.50882, 1.44758),
    (-0.28095, -1.51596, 1.43159),
]
for j, p in enumerate(pours):
    joint(f"Pour.{j}", V(p), V(p) + 0.158 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/garn_of_the_quench.png"
)
panel = mesh.front = paint(
    "Kiln hide", painting if painting.is_file() else Path("garn_of_the_quench.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Ruddy hide", (0.196, 0.033, 0.023), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Black ink", (0.009, 0.002, 0.006), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.194, 0.161, 0.126), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
iron = finish("White steel", (0.512, 0.531, 0.581), 0.89, 0.231)
chalk = finish("Chalk", (0.692, 0.557, 0.443), 0.028, 0.686)
cedar = finish("Cedar cut", (0.351, 0.138, 0.033), 0.037, 0.648)
reed = finish("Split rush", (0.142, 0.078, 0.031), 0.017, 0.837)
scour = finish("Cedar stain", (0.436, 0.332, 0.203), rough=0.711)
blush = finish("Soft crease", (0.113, 0.034, 0.021), rough=0.914)
nail = finish("Shell", (0.349, 0.171, 0.113), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (0.991, 0.141, 0.016), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Mulberry", (0.077, 0.011, 0.019), rough=0.896)
wine = finish("Wine ribbon", (0.155, 0.023, 0.042), rough=0.638)
warm = finish("Vesper", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Matins", (0.151, 0.607, 1), 0.017, 0.501, 2.281)
ivory = finish("Rib", (0.659, 0.491, 0.361), rough=0.411)
char = finish("Pitch", (0.011, 0.004, 0.009), rough=0.587)
satin = finish("Fuchsia", (0.339, 0.009, 0.071), 0.183, 0.421)
foil = finish("Obsidian", (0.028, 0.019, 0.036), 0.631, 0.261)
ink = finish("Stain", (0.029, 0.003, 0.017), rough=0.769)
azure = finish("Audience", (0.011, 0.617, 0.991), 0.157, 0.223, 3.212)
magenta = finish("Command", (0.997, 0.009, 0.349), 0.113, 0.217, 3.061)
violet = finish("Caged throat", (0.278, 0.013, 0.437), 0.213, 0.391, 0.423)
wisp = finish("Soprano", (0.627, 0.063, 0.936), 0.151, 0.277, 0.817)
lip = finish("Arsenic", (0.147, 0.016, 0.029), rough=0.419)
hearth = finish("Ash iron", (0.049, 0.033, 0.029), 0.769, 0.339)
flint = finish("Coal", (0.016, 0.013, 0.009), 0.617, 0.431)
rust = finish("Rust", (0.18, 0.049, 0.013), 0.61, 0.644)
gape = finish("Socket", (0.004, 0.001, 0.001), rough=0.646)
flesh = finish("Speaks", (0.259, 0.014, 0.012), rough=0.299)
tusk = finish("Canine", (0.466, 0.298, 0.129), rough=0.532)
quench = finish("Boil", (0.989, 0.748, 0.547), 0.012, 0.21, 3.289)
hot = finish("Fired", (0.98, 0.117, 0.002), 0.037, 0.37, 2.49)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000807


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -75, 0.1),
    (-269, 71, -71, 93),
    (-251, 129, -57, 137),
    (-219, 169, -34, 174),
    (-172, 177, -29, 187),
    (-118, 181, -16, 196),
    (-79, 178, -7, 211),
    (-41, 189, 4, 212),
    (0, 181, 11, 211),
    (57, 191, 16, 201),
    (113, 167, 19, 207),
    (166, 143, 24, 184),
    (212, 117, 28, 137),
    (264, 52, 32, 71),
    (283, 1, 39, 1),
]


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
    f = -34 * g(x - 132, z + 57, 41, 53) + 11 * g(x - 94, z + 93, 13, 57)
    f += 26 * g(x - 87, z, 51, 28) - 43 * g(x - 83, z - 29 - 0.141 * x, 67, 38)
    f -= (
        27 * g(x, z - 3, 24, 42)
        + 32 * g(x, z + 37, 47, 19)
        + 34 * g(x - 38, z + 33, 21, 19)
    )
    f += 19 * g(x - 29, z + 39, 11, 9) + 9 * g(x - 57, z + 45, 7, 17)
    f += 19 * g(x - 69 + (z + 57) * 0.421, z + 71, 9, 39)
    f -= 18 * g(x, z + 107, 88, 34)
    f += 17 * g(x, z + 178, 64, 19) - 33 * g(x, z + 214, 67, 42)
    f -= 16 * g(x - 48, z - 31, 23, 21)
    f += 12 * g(x - 14 - 0.143 * z, z - 48, 9, 36)
    return f + 4 * sin(0.26 * z - 0.0011 * x * x) * g(x, z - 91, 92, 57)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


import numpy as np

W, D = 416, 264
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(72341).normal(0.969, (0.071), (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.573 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.157 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.411, 0.137, 0.089]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(73):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Garn • Stage blood", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - 0.68 * sin(tau * v)
    w, y, d = section(z)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


grid(127, 144, lambda u, v: (skull(u, v), H, (v, u)), complexion)
# A single scalding orbit. Its lid turns independently during the pour.
for s in sides:
    p = facepos(s * 87, 0, 17)
    oval(p, 0.042 * X, 0.014 * Y, 0.027 * Z, gape, H, 21, 12)
    lid = group("Lid") if s < 0 else H
    if s < 0:
        oval(p + 0.009 * F, 0.028 * X, 0.019 * Y, 0.019 * Z, quench, H, 18, 13)
        for j in range(19):
            q = p + rand(-0.026, 0.026) * X + rand(-0.009, 0.013) * Z + 0.026 * F
            bead(q, rand(0.001, 0.005), H, pearl)
        for j in range(3):
            tube(
                lambda t: p
                - 0.023 * X
                - 0.033 * t * X
                + 0.012 * sin(t * 10 + j) * X
                + 0.019 * F
                + 0.073 * t * Z,
                lambda t: 0.0014 * sin(pi * t),
                lid,
                ash,
                13,
                4,
            )
    arc(
        [
            p - 0.042 * s * X + 0.007 * Z + 0.019 * F,
            p + 0.026 * Z + 0.019 * F,
            p + 0.057 * s * X + 0.013 * Z,
        ],
        lambda t: 0.016 * sin(pi * t) ** 0.329,
        lid,
        skin,
        21,
        7,
    )
    for j in range(5):
        tube(
            lambda t: facepos(
                s * (31 + 113 * t), 33 + j * 8 + 24 * t + 19 * sin(pi * t), 9
            ),
            lambda t: 0.0097 * sin(pi * t) ** 0.393,
            H,
            skin if j % 2 else blush,
            24,
            6,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (42 + 97 * t), -13 - j * 13 - 13 * sin(pi * t) + 7 * t, 8
            ),
            lambda t: 0.0046 * sin(pi * t),
            H,
            blush,
            17,
            6,
        )
    oval(facepos(s * 29, -39, 11), 0.013 * X, 0.007 * Y, 0.008 * Z, gape, H)
    for j in range(2):
        tube(
            lambda t: facepos(s * (58 + 81 * t + 19 * j), -36 - 119 * t, 7),
            lambda t: 0.005 * sin(pi * t),
            H,
            fold,
            17,
            5,
        )
    # Ram horns are grown as a continuous curved taper with raised transverse ridges.
    route = [
        head + V((s * x, y, z))
        for x, y, z in [
            (0.086, 0.019, 0.118),
            (0.21, 0.003, 0.196),
            (0.347, 0.006, 0.143),
            (0.417, 0.041, 0.014),
            (0.419, 0.007, -0.081),
            (0.384, -0.063, -0.097),
            (0.339, -0.114, -0.031),
            (0.291, -0.124, -0.047),
        ]
    ]

    def horn(t):
        return path(route, t)

    def gauge(t):
        return 0.103 * (1 - t) ** 0.819 * (1 + 0.047 * sin(41 * pi * t))

    tube(horn, gauge, H, flint, 96, 17)
    for j in range(26):
        t = 0.022 + 0.036 * j
        d = (horn(t + 0.01) - horn(t)).normalized()
        b = d.cross(Z).normalized()
        ring(
            horn(t),
            b * gauge(t),
            d.cross(b) * gauge(t),
            0.007 * (1 - t),
            H,
            hearth if j % 6 else rust,
            16,
            5,
        )
    ear = head + V((0.156 * s, -0.031, -0.033))
    arc(
        [ear, ear + 0.048 * s * X + 0.017 * Z, ear + 0.104 * s * X + 0.063 * Z],
        lambda t: 0.047 * (1 - t),
        H,
        skin,
        13,
        8,
    )
    ring(ear - 0.033 * Z, 0.016 * X, 0.017 * Z, 0.003, H, rust)


# Black interior backed by uneven, yellowed teeth.
def jaw(t, v):
    a = (t - 0.5) * 2
    return facepos(
        94 * a, -112 - 23 * a * a + 53 * (2 * v - 1) * sin(pi * t) ** 0.513, 23
    )


grid(27, 11, lambda t, v: (jaw(t, v), H, (t, v)), gape)
for j in [0, 1]:
    tube(lambda t: jaw(t, j), lambda t: 0.009 * sin(pi * t) ** 0.421, H, flesh, 34, 7)
    for i in range(11):
        t = 0.074 + i * 0.085
        q = jaw(t, j)
        arc(
            [q, q + 0.006 * F + (1 - 2 * j) * rand(0.013, 0.026) * Z],
            lambda t: 0.0069 * (1.151 - t),
            H,
            tusk,
            7,
            7,
        )


def tongue(t):
    return path(
        [
            mouth,
            mouth + 0.103 * F + 0.013 * Z,
            tip,
            tip + 0.023 * F - 0.081 * Z,
            tip + 0.076 * F + 0.077 * X - 0.167 * Z,
            tip + 0.073 * F + 0.043 * X - 0.241 * Z,
        ],
        t,
    )


def tw(t):
    return mix("Tongue", "Tip", ease((t - 0.294) / 0.193))


tube(tongue, lambda t: 0.043 * (1 - t) ** 0.657, tw, flesh, 57, 12)
for i in range(34):
    t = rand(0.07, 0.681)
    bead(
        tongue(t) + 0.036 * (1 - t) ** 0.731 * F + rand(-0.013, 0.013) * X,
        0.004,
        tw(t),
        lip,
    )
# The halo is pitched to keep the face clear through the bow.
nimbus = V((0, 0.019, 2.379))
side = 0.629 * X
up = 0.433 * Y - 0.143 * Z
ring(nimbus, side, up, 0.027, torso, rust, 74, 9)
for j in range(31):
    a = tau * j / 31
    p = nimbus + cos(a) * side + sin(a) * up
    d = (-0.643 * sin(a) * Y - 0.773 * Z - 0.31 * cos(a) * X).normalized()
    arc([p - 0.017 * d, p + 0.126 * d], lambda t: 0.016 * (1 - t), torso, hearth, 9, 7)
    bead(p - 0.031 * d, 0.018, torso, hearth)
oval(head + 0.134 * F - 0.171 * Z, 0.116 * X, 0.063 * Y, 0.063 * Z, skin, H, 24, 11)
for s in sides:
    for k in range(4):
        tube(
            lambda t: facepos(
                s * (51 + 64 * t + 6 * k), -159 + 33 * t - 19 * sin(pi * t) - 7 * k, 9
            ),
            lambda t: 0.006 * sin(pi * t),
            H,
            blush,
            16,
            6,
        )


def body(t, v, extra=0):
    a = tau * v
    x, y, z = profile(
        [
            (0.381, 0.351, 0.887),
            (0.426, 0.356, 1.114),
            (0.424, 0.384, 1.29),
            (0.457, 0.397, 1.456),
            (0.473, 0.363, 1.597),
            (0.397, 0.269, 1.716),
            (0.221, 0.172, 1.849),
            (0.127, 0.109, 1.998),
        ],
        t,
    )
    r = extra + 0.011 * sin(37 * t + 4 * cos(a)) + 0.009 * sin(a * 13 + 7 * t)
    return V(((x + r) * sin(a), -(y + r) * cos(a), z))


def bw(t):
    return mix("Root", "Chest", ease((t - 0.201) / 0.324))


grid(
    39,
    54,
    lambda t, v: (body(t, v), bw(t), uv(469 + 41 * sin(tau * v), 526 - 75 * t)),
    panel,
)
oval(1.799 * Z, 0.212 * X, 0.173 * Y, 0.137 * Z, skin, torso, 21, 14)
for i in range(9):
    tube(
        lambda v: body(
            0.49
            + 0.039 * i
            + 0.048 * sin(2 * tau * v + i * 0.271)
            + 0.017 * sin(9 * tau * v + 3 * i),
            v,
            0.002,
        ),
        0.009,
        torso,
        blush if i % 4 else fold,
        47,
        6,
    )
for s in sides:

    def strap(t):
        return path(
            [
                V((0.212 * s, -0.39, 1.408)),
                V((0.233 * s, -0.331, 1.692)),
                V((0.231 * s, -0.103, 1.841)),
                V((s * 0.243, 0.269, 1.72)),
                V((-0.24 * s, 0.284, 1.193)),
            ],
            t,
        )

    tube(strap, 0.041, torso, tar, 36, 7)
    for j in range(5):
        bead(strap(0.047 * j) + 0.051 * F, 0.018, torso, gilt)
    ring(strap(0.143) + 0.077 * F, 0.051 * X, 0.061 * Z, 0.016, torso, hearth)
for j in range(11):
    t = j / 10
    p = V(
        (
            0.427 * (t - 0.5),
            -0.423 - 0.063 * sin(pi * t),
            1.589 - 0.076 * sin(pi * t) - 0.098 * t,
        )
    )
    ring(
        p,
        0.056 * X - 0.011 * Z,
        0.041 * (Z if j % 2 else F),
        0.013,
        torso,
        hearth,
        16,
        6,
    )


def apron(t, v):
    a = 3.741 * (v - 0.5)
    z = (
        0.396
        + 0.167 * abs(sin(a))
        + 0.069 * sin(21 * a + 4 * cos(7 * a))
        + 0.049 * sin(57 * a)
    )
    top = body(0.448, a / tau, 0.031)
    foot = V((0.557 * sin(a), -0.486 * cos(a), z))
    return foot.lerp(top, t) + F * (0.024 * sin(19 * a + 6 * t) + 0.043 * sin(t * pi))


def aw(t, v):
    return mix(
        "Hem" if abs(v - 0.5) < 0.197 else "Skirt." + str(1 if v > 0.5 else -1),
        "Chest",
        ease((t - 0.567) / 0.413),
    )


for j in range(8):

    def strip(t, v):
        return apron(t, (v * 0.99 + j) / 8)

    grid(
        23,
        23,
        lambda t, v: (
            strip(t, v),
            aw(t, (v + j) / 8),
            uv(451 + 47 * j % 148 + 69 * v, 946 - 297 * t),
        ),
        panel,
    )
    tube(lambda v: strip(0, v), 0.006, lambda v: aw(0, (v + j) / 8), fire, 23, 5)
    for k in range(7):
        v = rand(0.02, 0.97)
        bead(
            strip(rand(0.01, 0.06), v) + 0.009 * F,
            rand(0.005, 0.017),
            aw(0, (j + v) / 8),
            hot,
        )
for j in range(3):
    tube(lambda t: body(0.237 + 0.019 * j, t, 0.056), 0.024, waist, tar, 43, 7)
textile(1.008 * Z, 0.401 * X, 0.33 * Y, 0.219 * Z, waist, (473, 856), 24, 12)
for i in range(19):
    a = rand(0.09, 0.91)
    u = rand(0.318, 0.673)
    tube(
        lambda t: body(
            u + 0.06 * t + 0.006 * sin(13 * t),
            a + 0.029 * t + 0.009 * sin(7 * t + i),
            0.006,
        ),
        lambda t: 0.004 * sin(pi * t),
        torso,
        fire,
        17,
        4,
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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    u = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.166, 0.179, 0.176, 0.166, 0.131, 0.127, 0.131, 0.096, 0.094],
        lambda t, v: uv(402 + 27 * sin(tau * v), 991 + 257 * t),
    )
    oval(k + 0.097 * F, 0.139 * X, 0.106 * Y, 0.137 * Z, hearth, lw(0.5))
    ring(k + 0.169 * F, 0.106 * X, 0.11 * Z, 0.011, lw(0.5), rust)
    for z in [0.647, 0.819, 0.893]:
        tube(lambda v: leg(z, v), 0.021, lw(z), hearth, 29, 7)
    oval(h - 0.082 * Z + 0.067 * F, 0.129 * X, 0.214 * Y, 0.029 * Z, flint, u, 24, 11)
    textile(
        h - 0.013 * Z + 0.077 * F,
        0.122 * X,
        0.201 * Y,
        0.091 * Z,
        u,
        (322, 1401),
        21,
        11,
    )
    for j in range(4):
        c = h + (0.067 + 0.041 * j) * F - 0.016 * Z
        tube(
            lambda t: c
            + 0.113 * cos(pi * t) * X
            + (0.106 - 0.009 * j) * sin(pi * t) * Z,
            0.012,
            u,
            hearth,
            14,
            5,
        )
    a, k, h = arms[s]
    sleeve, sw = limb(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.173, 0.169, 0.18, 0.163, 0.14, 0.146, 0.12, 0.099, 0.078],
        lambda t, v: uv(173 + 19 * sin(tau * v), 513 + 101 * t),
    )
    pw = group(f"Plate.{s}")
    oval(a, 0.197 * X, 0.201 * Y, 0.183 * Z, flint, pw)
    for j in range(3):

        def plate(t, v):
            b = tau * v
            return (
                a
                + s * (0.209 * t + 0.071 * j) * X
                + (0.189 + 0.016 * j + 0.021 * t) * cos(b) * Y
                + (0.143 - 0.081 * j - 0.179 * t + 0.064 * sin(b)) * Z
            )

        grid(
            11,
            31,
            lambda t, v: (plate(t, v), pw, uv(289 + 67 * t, 361 + 31 * sin(tau * v))),
            panel,
        )
        tube(lambda v: plate(1, v), 0.013, pw, hearth, 32, 6)
        for i in range(6):
            bead(plate(i / 6, 0.5) + 0.009 * F, 0.013, pw, brass)
    for t in [0.669, 0.731, 0.789, 0.847, 0.904]:
        tube(lambda v: sleeve(t, v), 0.023, sw(t), hearth, 24, 7)
    c = sleeve(0.821, 0.54)
    ring(c, 0.04 * X, 0.046 * Z, 0.009, sw(0.821), brass)
    w = group(f"Hand.{s}")
    textile(
        h + 0.056 * F,
        0.096 * X,
        0.089 * Y,
        0.083 * Z,
        w,
        (132, 784) if s < 0 else (874, 487),
    )
    if s < 0:
        for j in range(4):
            p = bucket + (0.057 - 0.039 * j) * X
            arc(
                [
                    p + 0.049 * Y + 0.041 * Z,
                    p + 0.036 * F + 0.047 * Z,
                    p + 0.068 * F - 0.016 * Z,
                    p + 0.039 * F - 0.057 * Z,
                ],
                0.023,
                w,
                hearth,
                13,
                7,
            )
            ring(p + 0.068 * F - 0.016 * Z, 0.021 * X, 0.021 * Y, 0.004, w, rust, 13, 5)
        arc(
            [
                bucket + 0.074 * X,
                bucket + 0.063 * X + 0.071 * Z,
                bucket + 0.029 * X + 0.051 * F,
            ],
            0.029,
            w,
            hearth,
        )
    else:
        c = h + 0.116 * F + 0.011 * Z
        oval(c, 0.091 * X, 0.043 * Y, 0.104 * Z, skin, w)
        for j in range(5):
            a = 0.909 * (2 - j) + 0.731
            d = cos(a) * X + sin(a) * Z
            q = c + (0.161 + 0.026 * sin(a)) * d + 0.127 * F
            arc(
                [c, c + 0.107 * d + 0.023 * F, q],
                lambda t: 0.036 - 0.014 * t,
                w,
                skin,
                13,
                8,
            )
            arc(
                [q, q + 0.061 * F + 0.019 * d, q + 0.097 * F - 0.039 * d],
                lambda t: 0.024 * (1 - t),
                w,
                flint,
                12,
                7,
            )

w = group("Bucket")
tube(
    lambda t: bucket + 0.191 * cos(pi * t) * X - 0.291 * (1 - sin(pi * t)) * Z,
    0.014,
    w,
    hearth,
    34,
    7,
)


def kettle(t, v):
    a = tau * v
    r = 0.157 + 0.039 * t
    return water + 0.349 * (t - 1) * Z + r * (sin(a) * X + cos(a) * Y)


grid(13, 31, lambda t, v: (kettle(t, v), w, uv(73 + 79 * v, 1211 - 79 * t)), panel)
for j in [0.041, 0.73, 0.993]:
    tube(lambda v: kettle(j, v), 0.019, w, hearth, 33, 7)
    for i in range(14):
        bead(kettle(j, i / 14), 0.022, w, brass)
oval(water - 0.347 * Z, 0.162 * X, 0.159 * Y, 0.022 * Z, flint, w)
oval(water, 0.188 * X, 0.188 * Y, 0.019 * Z, quench, w, 23, 11)
u = group("Steam")
for i in range(16):
    a = i * tau / 16
    d = cos(a) * X + sin(a) * Y
    r = rand(0.051, 0.143)
    bead(water + r * d + 0.017 * Z, rand(0.009, 0.033), u, pearl)
    tube(
        lambda t: water
        + d * (r + 0.017 * sin(13 * t + i))
        + 0.013 * cos(13 * t + i) * Y
        + 0.21 * t * Z,
        lambda t: 0.007 * (1 - t),
        u,
        ash if i % 3 else quench,
        17,
        4,
    )
w = group("Quench")
for r in [0.467, 0.574, 0.617]:
    ring(centre, r * X, r * Y, 0.009, w, hot if r < 0.58 else quench, 49, 6)
for i in range(31):
    a = tau * i / 31
    h = rand(0.374, 1.037)
    d = cos(a) * X + sin(a) * Y
    tube(
        lambda t: centre + 0.531 * t * d + 4 * h * t * (1 - t) * Z,
        lambda t: 0.024 * (1 - t),
        w,
        hot if i % 4 else quench,
        23,
        5,
    )
    for j in range(4):
        bead(
            centre + rand(0.061, 0.594) * d + rand(0.096, 0.831) * Z,
            rand(0.006, 0.022),
            w,
            quench,
        )
for j, p in enumerate(pours):
    w = group(f"Pour.{j}")
    oval(V(p), 0.061 * X, 0.048 * Y, 0.103 * Z, quench, w, 13, 7)
    for i in range(14):
        bead(
            V(p) + V((rand(-0.11, 0.11), rand(-0.09, 0.09), rand(-0.117, 0.137))),
            rand(0.009, 0.029),
            w,
            quench if i % 3 else hot,
        )

mesh.finish("Scald")
counts = dict(Idle=131, Move=61, Attack=116, Hit=37, Victory=135, Yield=103)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 116, b / 116, c / 116, d / 116)

    walk = float(name == "Move")
    trace = beat("Idle", 0.041, 0.269, 0.32, 0.631)
    press = beat("Idle", 0.381, 0.567, 0.73, 0.917)
    listen = cue(1, 13, 19, 36)
    rise = cue(16, 32, 38, 51)
    draw = cue(28, 47, 54, 66)
    close = cue(49, 61, 70, 87)
    stagger = cue(69, 84, 89, 111)
    knock = beat("Hit", 0.009, 0.196, 0.274, 0.719)
    catch = beat("Hit", 0.19, 0.491, 0.56, 0.947)
    recognise = beat("Victory", 0.049, 0.271, 0.701, 0.94)
    lift = beat("Victory", 0.266, 0.498, 0.627, 0.838)
    grieve = beat("Yield", 0.059, 0.596)
    fall = beat("Yield", 0.341, 0.936)
    shift = V(
        (
            0.036 * sin(p)
            + 0.074 * walk * cos(p)
            - 0.068 * trace
            + 0.104 * listen
            - 0.077 * rise
            + 0.163 * draw
            - 0.176 * close
            + 0.109 * knock
            - 0.066 * fall,
            0.017 * cos(p)
            + 0.059 * listen
            - 0.074 * rise
            + 0.159 * draw
            - 0.286 * close
            + 0.093 * stagger
            + 0.181 * knock
            - 0.098 * fall,
            -0.024
            + 0.016 * sin(p)
            - 0.046 * walk
            - 0.027 * walk * cos(2 * p)
            - 0.071 * listen
            - 0.046 * draw
            - 0.093 * close
            - 0.089 * knock
            - 0.071 * catch
            - 0.131 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.223 * cos(phase) * Y + 0.19 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.244 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.016 * sin(p)
                    + 0.107 * walk
                    + 0.111 * listen
                    + 0.097 * close
                    + 0.086 * knock
                    + 0.077 * grieve
                ),
            )
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw - 0.116 * grieve),
        )
    key(
        "Hem",
        Q(
            X,
            -0.039
            - 0.233 * walk
            - 0.061 * listen
            - 0.127 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        0.036 * cos(p)
        + 0.211 * walk * cos(p)
        - 0.226 * trace
        + 0.163 * press
        - 0.164 * listen
        + 0.296 * rise
        - 0.443 * draw
        + 0.411 * close
        + 0.18 * stagger
        - 0.311 * knock
        + 0.196 * recognise
        - 0.143 * lift
        - 0.266 * fall,
    ) @ Q(
        X,
        0.023 * sin(p)
        + 0.091 * walk
        + 0.121 * trace
        + 0.09 * listen
        + 0.196 * rise
        - 0.164 * draw
        + 0.274 * close
        - 0.227 * knock
        + 0.213 * catch
        - 0.097 * recognise
        + 0.077 * lift
        + 0.249 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.091 * sin(p)
            - 0.144 * walk
            - 0.429 * trace
            + 0.306 * press
            + 0.113 * listen
            - 0.292 * rise
            + 0.317 * draw
            - 0.376 * close
            + 0.199 * stagger
            + 0.273 * knock
            + 0.223 * recognise
            - 0.474 * lift
            + 0.132 * fall,
        )
        @ Q(
            X,
            -0.089
            + 0.054 * cos(p)
            + 0.137 * trace
            - 0.09 * press
            + 0.166 * listen
            + 0.063 * rise
            - 0.083 * draw
            + 0.116 * close
            + 0.141 * stagger
            + 0.21 * catch
            - 0.249 * recognise
            + 0.183 * lift
            + 0.227 * fall,
        )
        @ Q(
            Y,
            0.113 * sin(p)
            - 0.167 * trace
            + 0.14 * press
            + 0.141 * listen
            - 0.184 * rise
            + 0.203 * draw
            - 0.127 * close
            - 0.171 * knock
            + 0.19 * recognise
            + 0.189 * fall,
        ),
    )
    key(
        "Tongue",
        Q(
            Y,
            0.183 * sin(3 * p)
            - 0.41 * walk
            + 0.39 * trace
            - 0.291 * draw
            + 0.511 * close
            - 0.339 * knock
            + 0.393 * recognise,
        )
        @ Q(
            X,
            -0.117
            + 0.146 * cos(p)
            - 0.313 * listen
            - 0.364 * rise
            + 0.106 * draw
            - 0.513 * close
            + 0.166 * catch
            - 0.614 * lift,
        ),
    )
    key(
        "Tip",
        Q(
            Z,
            0.423 * sin(6 * p)
            + 0.46 * walk
            + 0.729 * draw
            - 0.93 * close
            + 0.571 * knock,
        )
        @ Q(X, 0.247 * cos(4 * p) - 0.537 * rise - 0.647 * lift),
    )
    key(
        "Lid",
        Q(),
        Z
        * (
            0.002 * cos(9 * p)
            - 0.014 * trace
            + 0.009 * press
            - 0.011 * listen
            + 0.013 * draw
            - 0.013 * knock
            - 0.019 * fall
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.037 * sin(p)
                    - 0.127 * walk
                    + 0.118 * trace
                    + 0.053 * press
                    + 0.031 * listen
                    + 0.121 * rise
                    - 0.157 * draw
                    + 0.617 * close
                    + 0.061 * stagger
                    - 0.076 * knock
                    + 0.059 * recognise
                    + 0.219 * lift
                    - 0.103 * fall,
                    0.111 * walk * cos(p)
                    - 0.141 * trace
                    - 0.146 * listen
                    - 0.294 * rise
                    + 0.294 * draw
                    - 0.53 * close
                    - 0.177 * stagger
                    + 0.103 * knock
                    - 0.147 * recognise
                    - 0.191 * lift
                    + 0.033 * fall,
                    0.025 * cos(p)
                    + 0.099 * walk
                    + 0.116 * trace
                    + 0.218 * listen
                    + 0.503 * rise
                    + 0.879 * draw
                    + 0.342 * close
                    + 0.106 * stagger
                    + 0.148 * knock
                    + 0.093 * catch
                    + 0.329 * recognise
                    + 0.461 * lift
                    + 0.027 * grieve,
                )
            )
            rot = Q(
                Y,
                0.093 * sin(p)
                + 0.201 * trace
                + 0.111 * listen
                - 0.163 * rise
                - 0.357 * draw
                + 0.289 * close
                + 0.247 * knock
                + 0.273 * lift,
            ) @ Q(
                X,
                0.029 * cos(p)
                + 0.153 * walk
                + 0.167 * trace
                - 0.149 * listen
                - 0.14 * rise
                - 0.396 * draw
                + 0.117 * close
                + 0.119 * knock
                - 0.274 * lift
                + 0.116 * fall,
            )
        else:
            goal = h + V(
                (
                    0.029 * cos(p)
                    + 0.049 * walk
                    - 0.111 * trace
                    - 0.287 * press
                    - 0.143 * listen
                    - 0.436 * rise
                    + 0.111 * draw
                    + 0.096 * close
                    - 0.163 * stagger
                    - 0.147 * knock
                    - 0.117 * recognise
                    - 0.331 * lift
                    + 0.112 * fall,
                    -0.177 * walk * cos(p)
                    - 0.199 * trace
                    - 0.117 * press
                    + 0.146 * listen
                    - 0.281 * rise
                    + 0.166 * draw
                    + 0.321 * close
                    - 0.131 * stagger
                    - 0.093 * knock
                    - 0.093 * recognise
                    - 0.316 * lift
                    + 0.129 * fall,
                    0.064 * sin(p)
                    - 0.26 * walk
                    + 0.109 * trace
                    + 0.243 * press
                    - 0.26 * listen
                    + 0.054 * rise
                    - 0.044 * draw
                    - 0.311 * close
                    + 0.171 * stagger
                    - 0.16 * knock
                    + 0.196 * catch
                    + 0.289 * recognise
                    - 0.173 * lift
                    - 0.246 * grieve
                    - 0.129 * fall,
                )
            )
            rot = Q(
                Y,
                0.127 * sin(p)
                + 0.159 * walk
                + 0.371 * trace
                - 0.187 * press
                - 0.151 * listen
                + 0.319 * rise
                - 0.181 * draw
                + 0.249 * close
                + 0.321 * knock
                - 0.216 * lift
                - 0.194 * fall,
            ) @ Q(
                X,
                0.116 * cos(p)
                + 0.66 * walk
                - 0.216 * trace
                + 0.417 * listen
                + 0.17 * rise
                - 0.413 * draw
                + 0.681 * close
                + 0.194 * knock
                - 0.417 * recognise
                + 0.683 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.651 * s * X + 0.264 * Y - 0.664 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key(
            f"Plate.{s}",
            Q(
                Y,
                s
                * (
                    0.077 * cos(2 * p)
                    + 0.094 * walk
                    - 0.124 * rise
                    + 0.131 * draw
                    - 0.161 * close
                    + 0.104 * knock
                ),
            ),
        )
        if s < 0:
            tip = Q(
                X,
                -0.081 * cos(p)
                + 0.163 * walk * sin(p)
                - 0.166 * trace
                - 0.13 * listen
                - 0.23 * rise
                + 0.239 * draw
                - 2.257 * close
                - 0.186 * knock
                - 0.337 * lift
                - 0.113 * fall,
            ) @ Q(Y, 0.067 * sin(p) + 0.121 * walk + 0.219 * draw - 0.104 * close)
            key("Bucket", rot.inverted() @ tip)
    key("Steam", Q(Z, 1.91 * sin(2 * p) + 1.13 * draw - 1.86 * close))
    key("Quench", Q(), -shift)
    b = rig.pose.bones["Quench"]
    b.scale = (0.0002 + 0.9998 * cue(56, 67, 73, 93),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for j, pour in enumerate(pours):
        n = f"Pour.{j}"
        f = 61 + j
        flight = max(0, min(1, (116 * t - f) / 6)) * cue(f - 2, f, f + 7, f + 13)
        q = (
            V(pour).lerp(centre + 0.124 * Z + 0.216 * sin(4 * j) * X, flight)
            + 0.183 * sin(pi * flight) * Z
        )
        key(
            n,
            Q(Z, flight * tau),
            q - V(pour) - shift if name == "Attack" else V((0, 0, 0)),
        )
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 1, f + 1, f + 5, f + 7),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
