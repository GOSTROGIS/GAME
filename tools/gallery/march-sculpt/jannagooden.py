"""Janna Gooden • Exiled sign painter. Blender 4.3 -- model.glb."""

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
    "Janna Gooden", bpy.data.armatures.new("Last road home")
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
rng = random.Random(322914)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.142, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.237, 0, 1.624))
    elbow = V((s * 0.432, -0.067, 1.311))
    if s > 0:
        elbow = V((0.514, -0.061, 1.681))
    wrist = V((-0.517, -0.163, 1.044)) if s < 0 else V((0.656, -0.113, 1.896))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.194 * s * X, root + 0.307 * s * X - 0.414 * Z, "Root")
    c = V((s * 0.043, -0.081, 1.783))
    joint(f"Plait.{s}", c, c - 0.431 * Z, "Chest")
    c = V((s * 0.163, 0.024, 1.586))
    joint(f"Mantle.{s}", c, c - 0.52 * Z, "Chest")
    c = V((s * 0.327, -2.133, 0.042))
    joint(f"Path.{s}", c, c + 0.31 * Z, "Root")
grip = arms[-1][2] - 0.061 * Z + 0.017 * F
joint("Brush", grip, grip - 0.349 * Z, "Hand.-1")
joint("Pigment", V((0.197, -0.176, 1.207)), V((0.197, -0.176, 1.038)), "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/noon_exiles/janna_gooden.png"
)
panel = mesh.front = paint(
    "Exile linen", painting if painting.is_file() else Path("janna_gooden.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.002, 0.001, 0.002), rough=0.797)
skin.name = "Cut paper"
skin.roughness = 1.0
skin.use_nodes = True
skin.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.013
skin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.0012,
    0.001,
    0.0018,
    1,
)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.004, 0.002, 0.004), rough=0.631)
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
fire = finish("Ember light", (1, 0.581, 0.081), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Lapis", (0.051, 0.058, 0.123), rough=0.896)
wine = finish("Suncloth", (0.697, 0.367, 0.039), rough=0.638)
warm = finish("Sealed gates", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Fresh pigment", (0.911, 0.013, 0.002), 0.017, 0.501, 2.281)
red = finish("Vermilion", (0.839, 0.027, 0.005), 0.031, 0.274, 0.419)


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
mm = 0.000501


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 46, -121, 56),
    (-244, 81, -113, 96),
    (-211, 109, -67, 139),
    (-172, 136, -32, 171),
    (-127, 149, -12, 191),
    (-78, 179, -4, 211),
    (-41, 183, 3, 216),
    (0, 177, 6, 217),
    (57, 171, 7, 217),
    (113, 164, 15, 213),
    (166, 145, 21, 194),
    (212, 121, 27, 161),
    (264, 68, 32, 91),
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
    s = 1 if x > 0 else -1
    f = 0.039 * x * g(x, z + 111, 93, 62)
    x = abs(x)
    f -= 19 * g(x - 111, z + 66, 58, 44) + 5 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 32 * g(x + s * 3, z + 44, 26, 51)
        + 33 * g(x, z + 78, 29, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 2 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 0.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 17 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 4 * g(x - 149, z + 131, 37, 51)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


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


grid(88, 92, lambda u, v: (skull(u, v), H, (v, u)), skin)
oval(head - 0.154 * Z, 0.057 * X, 0.066 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def slit(t, v):
        return facepos(
            s * (36 + 91 * t), -4 + 12 * t + 29 * sin(pi * t) ** 0.84 * (v - 0.5), 11
        )

    grid(13, 29, lambda t, v: (slit(t, v), H, (t, v)), warm)
    oval(slit(0.614, 0.5) + 0.001 * F, 0.0011 * X, 0.001 * Y, 0.007 * Z, skin, H, 9, 5)
    oval(
        head + 0.096 * s * X - 0.039 * Z,
        0.029 * X,
        0.061 * Y,
        0.083 * Z,
        hair,
        H,
        16,
        10,
    )

    def plait(t):
        return path(
            [
                head + 0.092 * s * X - 0.067 * Z,
                0.078 * s * X + 0.157 * F + 1.731 * Z,
                0.094 * s * X + 0.253 * F + 1.594 * Z,
                0.073 * s * X + 0.267 * F + 1.397 * Z,
                0.107 * s * X + 0.284 * F + 1.177 * Z,
            ],
            t,
        )

    def braid(t):
        return mix("Head", f"Plait.{s}", ease((t - 0.039) / 0.269))

    for j in range(3):

        def twine(t):
            a = 17 * pi * t + tau * j / 3
            return plait(t) + (0.019 - 0.009 * t) * (sin(a) * X + cos(2 * a) * Y)

        tube(twine, lambda t: 0.016 * (1.036 - t**4), braid, hair, 106, 7)
        tube(lambda t: twine(t) + 0.011 * F, 0.0013, braid, skin, 101, 4)
    ring(plait(0.879), 0.02 * X, 0.019 * Y, 0.004, braid(0.879), brass)
oval(head + 0.054 * Y + 0.027 * Z, 0.107 * X, 0.116 * Y, 0.144 * Z, hair, H, 26, 19)


def rush(t, a):
    r, z = profile(
        [
            (0.433, -0.024),
            (0.339, 0.046),
            (0.216, 0.083),
            (0.134, 0.113),
            (0.099, 0.191),
            (0.061, 0.244),
            (0.036, 0.297),
            (0.003, 0.364),
        ],
        t,
    )
    return (
        head
        + (0.01 * sin(4 * a) + 0.018 * cos(7 * a)) * Z * (1 - t)
        + r * (sin(a) * X + cos(a) * F)
        + (z + 0.021 * cos(a) + 0.071 * max(0, cos(a)) * (1 - t)) * Z
        - 0.167 * t * t * X
        + 0.36 * r * sin(a) * Z
    )


grid(
    39,
    103,
    lambda t, v: (rush(t, tau * v), H, uv(334 + 56 * sin(tau * v), 187 - 91 * t)),
    panel,
)
for i in range(84):
    a = i * tau / 84
    edge = rush(0, a)
    tube(lambda t: rush(t * 0.938, a), 0.0024, H, scour if i % 3 else reed, 28, 5)
    arc(
        [
            edge,
            edge
            + rand(0.008, 0.043) * (sin(a) * X + cos(a) * F)
            - rand(0.005, 0.027) * Z,
        ],
        0.003,
        H,
        reed,
    )
for t in [0.067, 0.247, 0.398, 0.433, 0.562, 0.699]:
    tube(lambda v: rush(t, tau * v), 0.007, H, reed, 55, 6)


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.421, 0.369, 0.271),
            (0.408, 0.361, 0.42),
            (0.389, 0.336, 0.742),
            (0.321, 0.274, 1.036),
            (0.194, 0.159, 1.272),
            (0.221, 0.196, 1.483),
            (0.253, 0.161, 1.623),
            (0.075, 0.079, 1.764),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.557:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.339))
    return mix("Root", "Chest", ease((t - 0.552) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(282 + 17 * sin(tau * v), 1164 - 103 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, linen, 46, 7)
for s in sides:
    arc(
        [
            head - 0.091 * Z + 0.071 * s * X,
            head - 0.177 * Z + 0.061 * F + 0.061 * s * X,
            head - 0.249 * Z + 0.079 * F + 0.019 * s * X,
        ],
        lambda t: 0.017 * sin(pi * t),
        torso,
        skin,
    )


def apron(t, v):
    a = (v - 0.5) * (1.131 + 0.329 * sin(pi * t)) + 0.121
    u = 0.107 + 0.449 * t + 0.018 * sin(8 * v)
    return gown(u, a, 0.027 + 0.009 * cos(25 * t + 7 * v)), gw(u, a)


grid(41, 41, lambda t, v: (*apron(t, v), uv(369 + 169 * v, 1073 - 381 * t)), panel)
for j in range(2):
    tube(
        lambda t: gown(0.569 + 0.021 * j + 0.014 * sin(tau * t), tau * t, 0.027),
        0.016,
        waist,
        tar,
        44,
        6,
    )
for j in range(24):
    t = rand(0.043, 0.837)
    p, w = apron(t, rand(0.084, 0.947))
    bead(p + 0.001 * F, rand(0.002, 0.009), w, wine if j % 3 else red)
p = V((0.213, -0.239, 1.101))
w = group("Pigment")
oval(p, 0.072 * X, 0.071 * Y, 0.086 * Z, cedar, w, 19, 11)
ring(p + 0.068 * Z, 0.052 * X, 0.053 * Y, 0.009, w, brass)
oval(p + 0.068 * Z, 0.051 * X, 0.051 * Y, 0.009 * Z, red, w, 19, 7)
for j in range(5):
    a = j * tau / 5
    d = sin(a) * X + cos(a) * F
    arc(
        [
            p + 0.064 * d + 0.071 * Z,
            p + 0.075 * d + 0.011 * Z,
            p + 0.069 * d - rand(0.002, 0.034) * Z,
        ],
        0.003,
        w,
        red,
    )
for s in sides:

    def cape(u, v):
        a = pi * v
        w = 0.019 * sin(a * 14 + u) + 0.009 * cos(a * 8 + 3 * u)
        x, y, z = profile(
            [
                (0.096, 0.105, 1.751),
                (0.227, 0.197, 1.669),
                (0.312, 0.237, 1.537),
                (0.347, 0.241, 1.432),
            ],
            u,
        )
        return (
            (x + w) * s * sin(a) * X
            + (y + w) * cos(a) * F
            + (0.031 * u + z - 0.083 * u * sin(a * 3 + 0.721)) * Z
        )

    grid(
        21, 58, lambda t, v: (cape(t, v), torso, uv(554 + 38 * v, 361 + 35 * t)), panel
    )
    for j in range(3):
        tube(
            lambda v: cape(0.729 + j * 0.099 + 0.021 * cos(v * 49), v),
            0.003,
            torso,
            scour if j == 2 else brass,
            68,
            5,
        )

    def mantle(t, v):
        x = 0.001 + 0.323 * v + 0.216 * t * v
        y = 0.109 + 0.074 * cos(3 * v) + 0.287 * t + 0.031 * t * sin(17 * v + 4 * t)
        return x * s * X + y * Y + (1.684 - 0.377 * t - 0.081 * t * sin(7 * v)) * Z

    def mw(t):
        return mix("Chest", f"Mantle.{s}", ease((t - 0.091) / 0.486))

    grid(
        31,
        31,
        lambda t, v: (mantle(t, v), mw(t), uv(631 + 42 * v, 483 + 51 * t)),
        panel,
    )
    tube(lambda v: mantle(0.961, v), 0.008, mw(0.961), scour, 28, 5)
    tube(lambda t: mantle(t, 1), 0.007, mw, reed, 34, 6)
bead(gown(0.898, 0, 0.061), 0.029, torso, gilt)
tube(
    lambda t: gown(0.519 + 0.323 * t, -1.218 + 1.507 * t, 0.029),
    0.023,
    lambda t: gw(0.519 + 0.323 * t, 0),
    tar,
    37,
    7,
)
# Each of the three planks is bound to a pair of old uprights.
p = V((-0.214, 0.489, 1.552))
e = V((1, 0, 0.214)).normalized()
d = V((-0.214, 0, 1)).normalized()
for i in range(3):
    q = p + 0.074 * (i - 1) * d

    def timber(t, v):
        h, z = profile(
            [
                (0.021, 0.036),
                (0.026, 0.031),
                (0.026, -0.031),
                (0.021, -0.036),
                (-0.021, -0.036),
                (-0.026, -0.031),
                (-0.026, 0.031),
                (-0.021, 0.036),
                (0.021, 0.036),
            ],
            v,
        )
        return q + 0.619 * (2 * t - 1) * e + z * d + h * Y

    grid(
        27,
        8,
        lambda t, v: (timber(t, v), torso, uv(118 + 147 * t, 548 - 47 * i + 17 * v)),
        panel,
    )
    for j in [0, 1]:
        grid(
            1,
            8,
            lambda t, v: (
                timber(j, v).lerp(q + (2 * j - 1) * 0.619 * e, t),
                torso,
                (t, v),
            ),
            reed,
        )
for k in [-1, 1]:
    o = p + 0.034 * k * Y
    arc([o - 0.519 * e, o - 0.131 * e], 0.017, torso, red)
    for s in sides:
        arc([o - 0.437 * e + 0.061 * s * d, o - 0.529 * e], 0.013, torso, red)
    for j in [-1, 1]:
        b = o + 0.576 * j * e
        arc([b + 0.098 * d, b - 0.098 * d], 0.012, torso, tar)
        for i in [-1, 1]:
            bead(b + 0.069 * i * d, 0.014, torso, iron)
    r = p + (0.217 + 0.108 * k) * e
    arc([r + 0.107 * d, r - 0.274 * d], 0.028, torso, reed)
    arc(
        [
            r - 0.239 * d,
            V((k * 0.139, 0.195, 1.322)),
            V((k * 0.189, 0.137, 1.691)),
            r + 0.086 * d,
        ],
        0.031,
        torso,
        tar,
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

    for lo, hi, mat in (
        [(0, 0.531, plum), (0.531, 1, skin)]
        if upper.startswith("Arm.")
        else [(0, 1, panel)]
    ):

        def sample(t, v):
            u = lo + (hi - lo) * t
            return point(u, v), weights(u), patch(u, v)

        grid(round(38 * (hi - lo)), 27, sample, mat)

    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.093, 0.084, 0.081, 0.079, 0.071, 0.065, 0.061, 0.057, 0.044],
        lambda u, v: uv(322 + 24 * sin(tau * v), 1214 + 81 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.087 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(361 + 14 * sin(tau * v), 1432 - u * 57)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (422, 1387))
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.059 * k,
                        -0.116 + 0.019 * i,
                        0.025 - 0.011 * i + 0.028 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.005,
            shoe,
            tar,
            9,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.084, 0.082, 0.079, 0.076, 0.069, 0.071, 0.064, 0.053, 0.036],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.089 * X, 0.088 * Y, 0.087 * Z, group(upper), (367, 543))
    for j in range(3):
        tube(lambda t: sleeve(0.489 + 0.018 * j, t), 0.011, sw(0.49), plum, 28, 6)
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h - 0.041 * Z, 0.046 * X, 0.031 * Y, 0.066 * Z, skin, w, 17, 10)
        for j in range(4):
            p = grip + 0.023 * (j - 1.5) * Z
            arc(
                [
                    p - 0.043 * X + 0.031 * Y,
                    p - 0.041 * X + 0.019 * F,
                    p - 0.009 * X + 0.029 * F,
                    p + 0.024 * X + 0.013 * F,
                ],
                0.012,
                w,
                skin,
            )
        arc(
            [h + 0.021 * X, grip + 0.039 * X + 0.024 * Z, grip + 0.026 * X + 0.007 * F],
            0.014,
            w,
            skin,
        )
        bw = group("Brush")
        arc([grip + 0.281 * Z, grip - 0.293 * Z], 0.011, bw, reed)
        arc([grip - 0.219 * Z, grip - 0.296 * Z], 0.017, bw, brass)
        for i in range(15):
            a = tau * i / 15
            d = sin(a) * X + cos(a) * F
            tube(
                lambda t: grip
                + 0.016 * d * sin(1.291 + t * 1.591)
                - (0.294 + 0.129 * t) * Z
                + 0.021 * t * t * X,
                lambda t: 0.009 * (1.023 - t) ** 0.66,
                bw,
                red if i % 3 else wine,
                11,
                5,
            )
    else:
        # This hand has almost no depth, even along the raised fingertips.
        oval(h + 0.047 * Z, 0.057 * X, 0.007 * Y, 0.079 * Z, skin, w, 25, 14)
        for j in range(5):
            p = (
                h + (0.026 * (j - 2.5)) * X + 0.091 * Z
                if j
                else h - 0.041 * X + 0.044 * Z
            )
            length = [0.081, 0.119, 0.133, 0.117, 0.087][j]
            d = Z + ([-1.056, -0.279, -0.073, 0.226, 0.661][j]) * X
            q = p + d * length
            oval(
                p.lerp(q, 0.477),
                0.013 * X,
                0.006 * Y,
                0.633 * length * d,
                skin,
                w,
                15,
                11,
            )
            oval(q, 0.011 * X, 0.0062 * Y, 0.021 * d, red, w, 15, 11)

for s in sides:
    m = group(f"Path.{s}")
    p = V((0.327 * s, -2.133, 0.042))
    ring(p, 0.523 * X, 0.523 * Y, 0.007, m, warm, 43, 5)
    for j in range(7):
        q = p + (0.157 + 0.119 * j) * Z
        arc([q - 0.416 * s * X, q + 0.418 * s * X], 0.008, m, cold)
        for side in [-1, 1]:
            arc(
                [q + 0.236 * s * X + 0.114 * side * Z, q + 0.418 * s * X],
                0.009,
                m,
                cold,
            )

mesh.finish("Last road home")
counts = dict(Idle=132, Move=54, Attack=102, Hit=28, Victory=119, Yield=108)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 102, b / 102, c / 102, d / 102)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(1, 13, 16, 27)
    rise = cue(12, 24, 27, 37)
    draw = cue(24, 38, 41, 51)
    close = cue(44, 60, 63, 79)
    stagger = cue(62, 79, 82, 99)
    knock = beat("Hit", 0.009, 0.193, 0.243, 0.689)
    catch = beat("Hit", 0.202, 0.419, 0.516, 0.951)
    recognise = beat("Victory", 0.037, 0.279, 0.683, 0.968)
    lift = beat("Victory", 0.261, 0.539, 0.67, 0.867)
    grieve = beat("Yield", 0.049, 0.601)
    fall = beat("Yield", 0.294, 0.953)
    shift = V(
        (
            0.017 * sin(p)
            + 0.047 * walk * cos(p)
            - 0.035 * trace
            + 0.094 * listen
            - 0.061 * rise
            - 0.067 * draw
            + 0.083 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.231 * draw
            - 0.214 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.041 * draw
            - 0.067 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.173 * cos(phase) * Y + 0.163 * max(0, sin(phase)) ** 2 * Z)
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
        0.029 * sin(p)
        + 0.133 * walk * cos(p)
        + 0.143 * trace
        - 0.149 * press
        - 0.296 * listen
        - 0.407 * rise
        + 0.097 * draw
        + 0.396 * close
        + 0.127 * stagger
        - 0.323 * knock
        + 0.21 * recognise
        - 0.137 * grieve,
    ) @ Q(
        X,
        0.014 * cos(p)
        + 0.089 * walk
        + 0.067 * trace
        + 0.093 * listen
        - 0.126 * rise
        + +0.193 * draw
        + 0.241 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.313 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.257
            + 0.065 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.349 * trace
            + 0.349 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.014 * draw
            - 0.293 * close
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            0.044 * sin(p)
            + 0.129 * trace
            + 0.189 * press
            + 0.174 * listen
            - 0.029 * rise
            + 0.031 * draw
            - 0.068 * close
            + 0.137 * stagger
            + 0.203 * catch
            - 0.094 * recognise
            - 0.196 * lift
            + 0.213 * fall,
        )
        @ Q(
            Y,
            -0.074
            + 0.063 * sin(p)
            - 0.101 * trace
            + 0.204 * press
            + 0.161 * listen
            + 0.204 * draw
            - 0.173 * close
            - 0.209 * knock
            - 0.219 * recognise
            + 0.197 * fall,
        ),
    )
    key(
        "Pigment",
        Q(Y, 0.044 * sin(p) + 0.124 * walk + 0.166 * draw - 0.119 * close)
        @ Q(X, 0.26 + 0.051 * cos(p) + 0.113 * walk + 0.127 * draw + 0.139 * fall),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    -0.043
                    + 0.021 * cos(p)
                    - 0.129 * walk
                    - 0.083 * trace
                    - 0.189 * press
                    - 0.283 * listen
                    + 0.051 * rise
                    - 0.141 * draw
                    + 0.018 * close
                    - 0.121 * knock
                    - 0.314 * recognise
                    - 0.069 * lift
                    - 0.233 * fall,
                    -0.079 * walk * cos(p)
                    - 0.183 * press
                    - 0.234 * listen
                    - 0.061 * rise
                    - 0.263 * draw
                    + 0.032 * close
                    - 0.202 * knock
                    - 0.083 * catch
                    - 0.161 * recognise
                    - 0.141 * fall,
                    0.044 * sin(p)
                    - 0.468 * walk
                    + 0.104 * trace
                    - 0.236 * press
                    - 0.406 * listen
                    + 0.139 * rise
                    - 0.169 * draw
                    - 0.218 * close
                    - 0.391 * stagger
                    - 0.287 * knock
                    + 0.115 * recognise
                    + 0.162 * lift
                    - 0.761 * grieve,
                )
            )
        else:
            goal = h + V(
                (
                    -0.033 * walk
                    + 0.103 * trace
                    - 0.084 * press
                    + 0.197 * listen
                    - 0.174 * rise
                    + 0.263 * draw
                    + 0.637 * close
                    - 0.101 * knock
                    + 0.219 * recognise
                    + 0.163 * lift
                    - 0.113 * fall,
                    0.179 * walk * cos(p)
                    - 0.201 * trace
                    - 0.247 * listen
                    - 0.163 * rise
                    - 0.517 * draw
                    - 0.467 * close
                    + 0.093 * knock
                    - 0.291 * recognise
                    - 0.212 * lift
                    - 0.125 * grieve,
                    0.026 * sin(p)
                    + 0.117 * walk
                    + 0.296 * trace
                    + 0.414 * listen
                    + 0.676 * rise
                    + 0.356 * draw
                    + 0.526 * close
                    + 0.147 * stagger
                    + 0.124 * knock
                    + 0.486 * recognise
                    + 0.213 * lift
                    - 0.053 * grieve,
                )
            )
        rot = Q(
            Y,
            s
            * (
                0.321
                + 0.073 * sin(p)
                - 0.126 * press
                + 0.153 * knock
                - 0.216 * draw
                + 0.387 * close
            ),
        ) @ Q(
            X,
            0.039 * cos(p)
            + 0.078 * walk
            - 0.141 * listen
            + 0.121 * rise
            - 0.314 * draw
            - 0.269 * close
            + 0.141 * recognise
            + 0.23 * fall,
        )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.721 * s * X + 0.197 * Y - 0.79 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        if s < 0:
            tilt = Q(
                Y,
                0.287
                + 0.138 * cos(p)
                - 0.199 * trace
                - 0.547 * rise
                - 0.619 * draw
                + 0.419 * close
                + 0.289 * knock
                - 0.431 * lift,
            ) @ Q(
                X,
                -0.159
                + 0.079 * sin(p)
                + 0.149 * walk
                - 0.556 * trace
                - 0.451 * listen
                - 0.833 * rise
                - 1.221 * draw
                - 1.452 * close
                - 0.439 * knock
                - 0.747 * recognise
                - 0.412 * lift,
            )
            key("Brush", rot.inverted() @ tilt)
        key(
            f"Mantle.{s}",
            Q(
                X,
                0.341
                + 0.079 * sin(p)
                + 0.211 * walk
                + 0.176 * draw
                + 0.266 * close
                + 0.213 * knock
                + 0.17 * lift,
            )
            @ Q(Y, -0.291 * s + 0.161 * cos(p) + 0.273 * draw - 0.313 * close),
        )
        key(
            f"Plait.{s}",
            Q(
                X,
                -0.047
                + 0.073 * cos(p + s)
                - 0.113 * walk
                - 0.094 * trace
                - 0.141 * close
                - 0.169 * fall,
            )
            @ Q(
                Y,
                -s
                * (
                    0.036
                    + 0.06 * sin(p)
                    + 0.076 * walk
                    + 0.13 * draw
                    - 0.17 * close
                    + 0.123 * knock
                ),
            ),
        )
        n = f"Path.{s}"
        f = 39 if s < 0 else 61
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 6, f, f + 3, f + 16),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
