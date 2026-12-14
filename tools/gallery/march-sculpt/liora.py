"""Subcanon Liora • Keeper of the Seventh Apology. Blender 4.3 -- model.glb."""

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
    "Subcanon Liora", bpy.data.armatures.new("Lucent Synod")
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
rng = random.Random(85073)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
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
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.656))
    elbow = V((s * 0.313, -0.057, 1.298))
    wrist = V((s * 0.419, -0.169, 0.973))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
joint("Stole", V((0, -0.198, 1.197)), V((0, -0.244, 0.431)), "Root")
censer = V((-0.179, -0.292, 1.287))
relic = V((0.176, -0.266, 1.27))
joint("Censer", censer, censer - Z * 0.399, "Root")
joint("Reliquary", relic, relic - Z * 0.284, "Root")
veilroot = V((0, 0.196, 1.735))
joint("Mantle", veilroot, veilroot - Z * 0.51, "Chest")
joint("Lace", veilroot - Z * 0.51, veilroot - Z * 1.108, "Mantle")
mounts = {}
palms = {}
for s in sides:
    for i in range(3):
        a = V((s * (0.215 + 0.011 * i), 0.222 + 0.028 * i, 1.748 - i * 0.101))
        mounts[s, i] = a
        joint(f"Horizon.{s}.{i}", a, a + s * X * 0.286, f"Chest")
    b = head + V((s * 0.083, -0.042, -0.034))
    joint(f"Plait.{s}", b, b + F * 0.153 - Z * 0.272, "Head")
    joint(
        f"Tassel.{s}",
        b + F * 0.153 - Z * 0.272,
        b + F * 0.161 - Z * 0.536,
        f"Plait.{s}",
    )
    joint(
        f"Orphrey.{s}",
        V((s * 0.107, -0.155, 1.218)),
        V((s * 0.156, -0.271, 0.615)),
        "Root",
    )
    h = arms[s][2]
    long = V((s * 0.203, -0.176, -0.967)).normalized()
    wide = (Y - long * Y.dot(long)).normalized()
    palm = wide.cross(long) * s
    palms[s] = wide, long, palm
    for i in range(5):
        base = (
            h
            + long * (0.032 if i == 4 else 0.089 - 0.006 * max(i - 1, 0))
            + wide * ((i - 1.5) * 0.021 if i < 4 else -0.03)
        )
        joint(f"Digit{s}_{i}", base, base + long * 0.056, f"Hand.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "Stored horizons",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-subcanon_liora_seventh_apology.webp",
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
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 663, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.396, 0.232, 0.176))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Fallow ash", (0.233, 0.165, 0.117))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000414


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 2, -124, 1),
    (-272, 47, -102, 95),
    (-240, 99, -61, 153),
    (-207, 123, -38, 174),
    (-171, 149, -21, 189),
    (-126, 165, -7, 202),
    (-82, 176, 1, 207),
    (-52, 181, 3, 213),
    (0, 178, 8, 209),
    (72, 179, 10, 215),
    (131, 172, 14, 209),
    (172, 163, 13, 198),
    (219, 142, 23, 167),
    (253, 91, 27, 106),
    (283, 1, 28, 1),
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
    side = x / 174
    x = abs(x)
    nose = (
        20 * g(x, z - 6, 19, 72)
        + 31 * g(x, z + 49, 20, 42)
        + 48 * g(x, z + 74, 25, 17)
        + 16 * g(x - 25, z + 85, 13, 14)
    )
    cheek = 27 * g(x - 101, z + 67, 56, 58) - 8 * g(x - 123, z + 128, 39, 58)
    socket = (
        -23 * g(x - 88, z, 48, 32)
        + 14 * g(x - 81, z - 53, 52, 25)
        + 13 * g(x - 85, z + 1, 34, 17)
    )
    socket -= 3 * g(x - 92, z + 25, 35, 7)
    lips = (
        17 * g(x, z + 157, 65, 47)
        + 16 * g(x - 17, z + 144, 25, 15)
        + 17 * g(x, z + 174, 39, 14)
    )
    chin = 18 * g(x, z + 235, 59, 36) - 7 * g(x, z + 199, 38, 11)
    return -(nose + socket + cheek + lips + chin) + 1.1 * side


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


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return (
        p,
        H,
        uv(
            max(326, min(383, 354 + 0.182 * x)),
            max(24, min(106, 60.7 - 0.17 * z - 0.003 * x)),
        ),
    )


grid(136, 145, portrait, panel)
for s in sides:
    ear = pt(s * 178, 6, -72)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (41 + 89 * u), -3 + 10 * u + k * (16 if k > 0 else 10) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.31, 0.226, 0.183)), s > 0)
    for k in [-1, 1]:
        tube(
            lambda u: lid(u, k),
            lambda u: (0.00126 if k > 0 else 0.00091) * sin(pi * u) ** 0.55,
            H,
            sable if k > 0 else blush,
            25,
            6,
        )
        arc(
            [lid(t, k) + k * Z * 0.003 - Y * 0.0007 for t in [0, 0.25, 0.55, 0.81, 1]],
            lambda u: 0.0015 * sin(pi * u),
            H,
            skin if k > 0 else blush,
            23,
            6,
        )
    center = cornea(0.398, 0.632)[0] + F * 0.00045
    oval(center, X * 0.00624, Y * 0.0025, Z * 0.00639, eye, H, 21, 9)
    oval(center + F * 0.0019, X * 0.00396, Y * 0.0014, Z * 0.0041, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00085, H, pearl)
    for i in range(22):
        x = 31 + 4.24 * i
        z = 46 + 14 * sin(pi * i / 22) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00041 * (1 - u),
            H,
            hair,
            6,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(11, -84), (21, -78), (32, -81)]],
        lambda t: 0.00097 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(123 * u - 61.5, -159 + 3 * sin(3 * pi * u), 1.52),
    lambda u: 0.00118 * sin(pi * u),
    H,
    fold,
    37,
    6,
)

veil = finish("Twilight", (0.027, 0.022, 0.024), rough=0.809)
lace = finish("Old lace", (0.402, 0.292, 0.193), 0.218, 0.533)
weft = finish("Linen edge", (0.369, 0.255, 0.161))
pale = finish("Wheat", (0.454, 0.364, 0.251))
filigree = finish("Electrum", (0.538, 0.317, 0.127), 0.696, 0.319)
shadow = finish("Petition cord", (0.071, 0.043, 0.027))
tar = finish("Brushed calf", (0.036, 0.026, 0.022))
welt = filigree


def hood(t, v):
    a = tau * v
    phi = (0.912 + 0.813 * (1 - cos(a)) + 0.006 * cos(a * 11)) * (1 - t)
    r = 0.114 + 0.004 * sin(14 * a) + 0.009 * sin(3 * a + t * 4)
    return head + V(
        (
            r * sin(a) * sin(phi),
            0.013 - (r + 0.035) * cos(a) * sin(phi),
            0.159 * cos(phi),
        )
    )


grid(
    26,
    83,
    lambda t, v: (hood(t, v), H, uv(188 + 12 * cos(tau * v), 334 + 47 * t)),
    panel,
)
for i in [0, 0.061, 0.12]:
    tube(lambda v: hood(i, v), 0.0032, H, filigree if i == 0 else shadow, 79, 5)
for i in range(36):
    a = i / 36
    bead(hood(0.013, a), 0.0051, H, filigree)
    for s in sides:
        arc(
            [hood(0.012, a), hood(0.084, a + s * 0.008), hood(0.136, a + s * 0.011)],
            lambda u: 0.0036 * sin(pi * u),
            H,
            lace,
            7,
            4,
        )
for s in sides:
    b = head + V((s * 0.083, -0.042, -0.034))
    for j in range(67):
        v = s * (j * 0.0034 + 0.001)
        p0 = hood(0, v)
        p1 = p0 + V((s * 0.016, -0.011, -0.017))
        p2 = b + V((s * rand(-0.009, 0.024), rand(-0.054, 0.027), rand(-0.067, 0.014)))
        end = p2 + V(
            (s * rand(-0.018, 0.011), rand(-0.027, 0.016), rand(-0.133, -0.042))
        )
        arc(
            [p0, p1, p2, p2.lerp(end, 0.47) + X * rand(-0.027, 0.027), end],
            lambda u: rand(0.00083, 0.00218) * (1 - u) ** 0.38,
            H,
            rng.choice([hair, pale, hair, weft]),
            22,
            5,
        )

    # Three strands alternately cross the front of each braid.
    def plait(t):
        return path(
            [
                b,
                b + V((0.025 * s, -0.021, -0.072)),
                b + V((0.028 * s, -0.116, -0.192)),
                b + V((0.042 * s, -0.162, -0.289)),
                b + V((0.053 * s, -0.128, -0.409)),
                b + V((0.013 * s, -0.163, -0.518)),
            ],
            t,
        )

    def tress(t):
        return mix(f"Plait.{s}", f"Tassel.{s}", ease((t - 0.436) * 6.9))

    for j in range(3):

        def curl(t):
            a = tau * j / 3 + 26 * t
            return plait(t) + V((0.021 * sin(a), 0.011 * cos(a * 2), 0)) * (
                1 - t * 0.52
            )

        tube(curl, lambda t: 0.0163 * (1 - 0.52 * t), tress, hair, 66, 9)
        for k in [-1, 0, 1]:
            tube(
                lambda t: curl(t) + F * (0.015 - 0.008 * t) + k * X * 0.006,
                0.0011,
                tress,
                pale if k == 0 else weft,
                61,
                4,
            )
    for t in [0.399, 0.442, 0.885, 0.951]:
        ring(
            plait(t),
            X * (0.041 - 0.021 * t),
            Y * (0.034 - 0.016 * t),
            0.004,
            tress(t),
            filigree,
            19,
        )
    bead(plait(1), 0.013, tress(1), filigree)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.159, 0.124, 1.279),
            (0.185, 0.145, 1.411),
            (0.211, 0.157, 1.519),
            (0.208, 0.138, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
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
        uv(383 + 19 * sin(tau * v), 590 - 143 * u),
    ),
    panel,
)


def neck(t, v):
    a = tau * v
    r = 0.052 + 0.017 * (1 - t) ** 2 + 0.003 * cos(4 * a)
    return head + V((r * sin(a), -r * cos(a), 0.217 * t - 0.31)), torso, (t, v)


grid(23, 44, neck, skin)
# Structured pearl standing collar below an interrupted horizon.
light = finish("The Gentle Horizon", (0.851, 0.499, 0.133), 0.31, 0.22, 1.14)


def collar(t, v):
    a = 0.095 + v * (tau - 0.19)
    r = 0.078 + 0.057 * (1 - t) ** 2 + 0.013 * t**5
    return V(
        (r * sin(a), -0.023 - r * 0.901 * cos(a), 1.574 + t * (0.246 - 0.014 * cos(a)))
    )


grid(
    19,
    42,
    lambda t, v: (collar(t, v), torso, uv(367 + 14 * sin(tau * v), 564 - 94 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: collar(t, v), 0.0038, torso, lace, 21)
tube(lambda v: collar(1, v), 0.0033, torso, lace, 44)


def halo(v):
    a = 0.294 + (tau - 0.588) * v
    return V((0.142 * sin(a), -0.027 - 0.149 * cos(a), 1.757 - 0.015 * cos(a)))


tube(halo, 0.0076, torso, light, 72, 7)
for s in sides:
    p = halo(0 if s == 1 else 1)
    bead(p, 0.008, torso, light)
    arc(
        [p, p + X * s * 0.036 - 0.093 * Z],
        lambda t: 0.0038 * (1 - 0.95 * t),
        torso,
        light,
        13,
    )
# Articulated, staggered trains. Fluted surfaces carry the edge bands
# and appliqué, so the stitching bends and swings with the garment.
for s in sides:
    for tier in range(3):

        def train(t, v):
            a = s * (
                0.173
                + 0.159 * t
                + 0.112 * tier
                + (pi - 0.168 - 0.158 * t - 0.106 * tier) * v
            )
            ripple = 0.019 * sin(a * 17 + 2 * t + tier) + 0.008 * sin(35 * a - t * 6)
            r = (
                0.208
                + (0.238 - 0.043 * tier) * t
                + 0.016 * tier
                + 0.049 * sin(pi * t)
                + ripple * (0.51 + 0.49 * t)
            )
            hem = 0.904 - 0.147 * tier + 0.044 * sin(7 * a + tier) + 0.043 * cos(a * 3)
            return V(
                (
                    r * sin(a),
                    -(r + 0.021) * cos(a) + 0.094 * t * t,
                    1.209 - t * hem + 0.016 * t * sin(12 * a + tier),
                )
            )

        def tw(t, v):
            return mix("Root", f"Tail.{s}", ease(t * 2.31) * ease((1 - v) * 3.824))

        grid(
            31,
            61,
            lambda t, v: (
                train(t, v),
                tw(t, v),
                uv(330 + 26 * sin(tau * v * 5), 464 + 167 * t),
            ),
            panel,
            s > 0,
        )
        for v in [0, 0.016, 0.814]:
            tube(lambda t: train(t, v), 0.0031, lambda u: tw(u, v), lace, 34, 5)
        for t in [0.979, 1]:
            tube(lambda v: train(t, v), 0.0029, lambda v: tw(t, v), lace, 97, 4)
        for j in range(22):
            v = j / 22
            bead(train(0.997, v), 0.005, tw(1, v), filigree)

    # A long pointed orphrey on each side of the central alleluia.
    def strip(t, v):
        x = s * (
            0.119 + 0.094 * t + 0.057 * sin(t * 3.4) + (v - 0.5) * (0.099 + 0.066 * t)
        )
        return V(
            (
                x,
                -0.225 - 0.167 * t - 0.052 * sin(3 * t) + 0.012 * sin(v * 7 + t * 2),
                1.266 - t * (0.773 + 0.059 * sin(v * pi)),
            )
        )

    w = group(f"Orphrey.{s}")
    grid(37, 17, lambda t, v: (strip(t, v), w, uv(213 + 43 * v, 533 + 198 * t)), panel)
    for v in [0, 0.061, 0.92, 1]:
        tube(lambda t: strip(t, v), 0.0027, w, lace, 37, 5)
    for t in [0.717, 0.747, 0.971, 1]:
        tube(lambda v: strip(t, v), 0.0025, w, lace, 21, 4)
    for j in range(4):
        v = 0.18 + 0.209 * j
        tube(
            lambda u: strip(0.975 - 0.212 * u, v + 0.083 * sin(u * pi)),
            0.0018,
            w,
            filigree,
            18,
            5,
        )
        bead(strip(0.766, v), 0.0059, w, filigree)
    for a in [0.232, 0.79, 1.891, 2.764]:
        tube(lambda t: jerkin(t, s * a, 0.003), 0.0023, jw, lace, 33)


def stole(t, v):
    return V(
        (
            (v - 0.5) * (0.117 + 0.131 * t),
            -0.229 - 0.176 * t - 0.009 * cos(5 * pi * v) - 0.018 * sin(t * 5),
            1.262 - t * (0.711 + 0.046 * v + 0.014 * sin(2 * pi * v)),
        )
    )


w = group("Stole")
grid(36, 24, lambda t, v: (stole(t, v), w, uv(328 + 58 * v, 469 + 252 * t)), panel)
for v in [0.019, 0.971]:
    tube(lambda t: stole(t, v), 0.0026, w, lace, 31)
for j in range(14):
    t = 0.132 + j * 0.061
    bead(stole(t, 0.641) + F * 0.006, 0.0051, w, filigree)
for s in sides:
    tube(
        lambda t: jerkin(0.258 + 0.158 * t, s * (0.05 + 0.055 * sin(8 * t)), 0.028),
        0.003,
        torso,
        filigree,
        33,
    )
for i in range(2):

    def belt(t, v):
        a = tau * v
        z = 0.237 + 0.065 * cos(a + 0.5 * tau) - 0.075 * i + 0.033 * t
        return jerkin(z, a, 0.051) + F * 0.074 * max(0, cos(a)) ** 4

    grid(6, 48, lambda t, v: (belt(t, v), waist, (t, v)), shadow)
    for t in [0, 1]:
        tube(lambda v: belt(t, v), 0.0028, waist, lace, 61)
    for j in range(27):
        bead(belt(0.5, j / 27), 0.0055, waist, filigree)
    c = belt(0.5, 0)
    ring(c, 0.029 * X, 0.022 * Z, 0.006, waist, filigree)
    bead(c, 0.014, waist, brass)
c = jerkin(0.639, 0.002, 0.034)
for i in range(4):
    v = Q(Y, pi * 0.5 * i) @ Z
    r = Q(Y, pi * 0.5 * i) @ X
    arc(
        [c, c + v * 0.046, c + v * 0.088],
        lambda t: 0.0095 + 0.005 * t,
        torso,
        filigree,
        9,
    )
    for s in sides:
        arc(
            [
                c + v * 0.041,
                c + v * 0.064 + r * s * 0.023,
                c + v * 0.077 + r * s * 0.019,
                c + v * 0.068 + r * s * 0.013,
            ],
            0.003,
            torso,
            filigree,
            10,
        )
bead(c, 0.018, torso, brass)
bead(c + F * 0.014, 0.008, torso, light)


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
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(232 + 16 * sin(tau * v), 827 + 85 * u),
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
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(226 + 17 * sin(tau * v), 920 + 49 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (216, 907))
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
        [0.093, 0.091, 0.085, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            236 + 10 * sin(tau * v),
            330 + 47 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (265, 218))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(247, 278 if i < 0.55 else 296, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    across, up, out = palms[s]

    # Continuous wrist into the palm, two thenar masses and flexion lines.
    def pad(t, v):
        a = tau * v
        x = mesh.smooth([0.035, 0.042, 0.048, 0.046, 0.047, 0.009], t * 5)
        r = mesh.smooth([0.035, 0.033, 0.026, 0.023, 0.019, 0.006], t * 5)
        return h + up * (0.131 * t - 0.032) + x * sin(a) * across + r * cos(a) * out

    grid(24, 27, lambda t, v: (pad(t, v), w, (t, v)), skin, s > 0)
    for d in [-1, 1]:
        oval(
            h + up * 0.051 + d * across * 0.025 + out * 0.009,
            across * 0.025,
            out * 0.021,
            up * 0.043,
            skin,
            w,
            16,
            11,
        )
    for t in [0.557, 0.687, 0.735]:
        arc(
            [
                h
                + up * (t * 0.108 + 0.005 * sin(pi * v))
                + across * (v - 0.5) * 0.089
                + out * 0.027
                for v in [0, 0.3, 0.6, 1]
            ],
            0.00069,
            w,
            blush,
            12,
            5,
        )
    for i in range(5):
        name = f"Digit{s}_{i}"
        base = rig.data.bones[name].head_local.copy()
        if i == 4:
            points = [
                base - up * 0.016,
                base - across * 0.017 + up * 0.022 + out * 0.014,
                base - across * 0.042 + up * 0.048 + out * 0.026,
                base - across * 0.047 + up * 0.065 + out * 0.029,
            ]
        else:
            length = [0.091, 0.099, 0.093, 0.074][i]
            points = [base - up * 0.014]
            for t in [0.329, 0.683, 1]:
                bend = 0.024 + 0.004 * i
                spread = 0.004 * (i - 1.6)
                points.append(
                    base
                    + up * (length * t - 0.012 * t * t)
                    + across * spread * t**1.6
                    + out * bend * t**1.67
                )
        g = group(name)
        radius = 0.014 if i == 4 else 0.0115 - 0.00061 * i
        arc(
            points,
            lambda t: radius * (1 - 0.237 * t + 0.041 * sin(5 * pi * t)),
            g,
            skin,
            23,
            9,
        )
        bead(points[-1], radius * 0.754, g, skin)
        for point in points[1:3]:
            bead(point, radius * 0.954, g, skin)
            arc(
                [
                    point + out * 0.009 - across * 0.006,
                    point + out * 0.011,
                    point + out * 0.009 + across * 0.006,
                ],
                0.00073,
                g,
                blush,
                7,
                5,
            )
        tangent = (points[-1] - points[-2]).normalized()
        oval(
            points[-1] - out * radius * 0.653 - tangent * 0.004,
            across * 0.0061,
            out * 0.0028,
            tangent * 0.0081,
            finish("Opal nail", (0.517, 0.278, 0.197)) if i == 0 and s < 0 else skin,
            g,
            9,
            6,
        )
    # Fallen capes around each sleeve.
    for i in range(4):
        bone = group(upper if i < 2 else lower)

        def cuff(t, v):
            a = tau * v
            p = a0.lerp(a1, t)
            r = (0.083 + 0.021 * cos(i * 0.87)) + 0.024 * t + 0.007 * cos(a * 7 + t * 2)
            return p + V(
                (
                    r * sin(a),
                    -r * cos(a),
                    -0.049 * t * (1 - cos(a)) - 0.041 * t * s * sin(a),
                )
            )

        a0 = path([a, k, h], [0.002, 0.213, 0.516, 0.671][i])
        a1 = path([a, k, h], [0.124, 0.325, 0.663, 0.848][i])
        grid(
            14,
            36,
            lambda t, v: (cuff(t, v), bone, uv(232 + 12 * sin(tau * v), 329 + 58 * t)),
            panel,
        )
        for t in [0.944, 0.998]:
            tube(lambda v: cuff(t, v), 0.0028, bone, lace, 44, 5)
        for j in range(16):
            bead(cuff(0.99, j / 16), 0.0037, bone, filigree)
    oval(a, 0.111 * X, 0.105 * Y, 0.098 * Z, panel, group(upper), 18, 12, uv(284, 223))
    # Looped gold fasteners over the dark gaiters.
    g = group(f"Shin.{s}")
    ankle = legs[s][2]
    for i in range(4):
        c = ankle + V((s * 0.007, -0.073 - 0.012 * i, 0.056 + 0.064 * i))
        ring(c, 0.014 * X, 0.014 * Z, 0.0027, g, filigree, 12, 5)
        for d in sides:
            arc(
                [
                    c - X * 0.008 * d - Z * 0.016,
                    c + X * 0.019 * d,
                    c + X * 0.041 * d + Y * 0.017 + Z * 0.024,
                ],
                0.0035,
                g,
                shadow,
                8,
                5,
            )
        bead(c + F * 0.005, 0.0056, g, filigree)


# Braid the veil into the edge of the hood, then transition from
# skull to shoulders to the two independent sections of the train.
def veilpoint(t, v):
    top = hood(0, 0.123 + 0.754 * v)
    a = 0.71 + v * (tau - 1.42)
    height = t**0.879
    ripple = (0.011 * sin(a * 14 + t * 6) + 0.007 * sin(a * 28 - t * 9)) * (
        0.25 + 0.75 * t
    )
    width = 0.128 + 0.226 * t + 0.108 * sin(pi * t) + ripple
    lower = V(
        (
            width * sin(a) - 0.094 * t * t,
            0.058 + 0.415 * t - width * 0.711 * cos(a),
            1.903
            - 1.48 * height
            + 0.098 * t * sin(5 * a + 1.37)
            + 0.031 * t * cos(13 * a),
        )
    )
    return top.lerp(lower, ease(t / 0.184))


def vw(t):
    if t < 0.183:
        return mix("Head", "Chest", ease(t / 0.183))
    if t < 0.414:
        return mix("Chest", "Mantle", ease((t - 0.183) / 0.231))
    return mix("Mantle", "Lace", ease((t - 0.414) / 0.239))


grid(
    51,
    81,
    lambda t, v: (
        veilpoint(t, v),
        vw(t),
        uv(196 - 18 * t + 6 * sin(tau * v * 4), 288 + 34 * t),
    ),
    panel,
)
for v in [0.003, 0.029, 0.131, 0.502, 0.869, 0.971, 0.997]:
    tube(
        lambda t: veilpoint(t, v),
        0.004 if v in [0.003, 0.997] else 0.0026,
        vw,
        lace if v in [0.003, 0.997] else shadow,
        61,
        5,
    )
for s in sides:

    def edge(t, v):
        return veilpoint(t, v if s < 0 else 1 - v)

    tube(lambda t: edge(t, 0.016 + 0.004 * sin(68 * t)), 0.0026, vw, filigree, 92, 5)
    for k in range(25):
        t = 0.074 + 0.036 * k
        for j in [-1, 1]:
            tube(
                lambda u: edge(
                    t + 0.026 * u, 0.016 + 0.004 * sin(68 * t) + j * u * 0.008
                ),
                lambda u: 0.0046 * sin(pi * u),
                vw(t),
                lace,
                5,
                4,
            )
tube(lambda v: veilpoint(1, v), 0.0042, vw(1), filigree, 108, 5)
for s in sides:
    for i in range(3):

        def sprig(t):
            a = 0.5 + s * (0.052 + 0.105 * i + 0.018 * sin(14 * t + 1.73 * i))
            return veilpoint(t, a) + Y * 0.003

        tube(sprig, 0.0025, vw, lace, 47, 5)
        for j in range(12):
            t = 0.318 + j * 0.052
            c = sprig(t)
            bead(c, 0.0059, vw(t), filigree)
            for d in sides:
                arc(
                    [
                        c,
                        c + X * d * 0.019 + Z * 0.012 + Y * 0.003,
                        c + X * d * 0.029 + Z * 0.028,
                    ],
                    lambda u: 0.0038 * sin(pi * u),
                    vw(t),
                    lace,
                    6,
                    4,
                )
# Border splines follow the six individual glass landscapes in the painting.
# Return z and x in portrait pixels. Transverse ribs fix the lens thickness.
windows = [
    (
        [(184, 143), (164, 99), (119, 66), (61, 38), (17, 13)],
        [(175, 154), (141, 144), (86, 121), (41, 81), (17, 13)],
    ),
    (
        [(184, 181), (141, 162), (102, 153), (51, 151), (15, 155)],
        [(179, 193), (133, 222), (84, 223), (41, 189), (15, 155)],
    ),
    (
        [(182, 241), (134, 240), (84, 256), (43, 281), (18, 328)],
        [(180, 249), (155, 281), (112, 305), (64, 321), (18, 328)],
    ),
]


def boundary(seq, t):
    return V(tuple(spline(a, t) for a in zip(*seq)))


for (s, i), base in mounts.items():
    wing = group(f"Horizon.{s}.{i}")
    p0, p1 = windows[i]

    def image(t, v):
        return boundary(p0, t).lerp(boundary(p1, t), v)

    def glass(t, v, side=-1):
        x, z = image(t, v)
        anchor = image(0, 0.5)
        bulge = 0.004 + 0.021 * sin(pi * t) * sin(pi * v)
        return base + V(
            (
                s * (0.076 + (anchor.x - x) * 0.002625),
                0.043 * t + side * bulge,
                (anchor.y - z) * 0.00234,
            )
        )

    def art(t, v):
        x, y = image(t, v)
        return uv(x if s < 0 else 662 - x, y)

    for d in sides:
        grid(36, 14, lambda t, v: (glass(t, v, d), wing, art(t, v)), panel, s * d > 0)
    # Cast ribs on a closed frame, with discontinuous glints along the edges.
    for v in [0, 1]:
        tube(lambda t: glass(t, v, 0), 0.0089, wing, shadow, 48, 7)
        for d in sides:
            tube(
                lambda t: glass(t, v, d) + Y * d * 0.003, 0.0046, wing, filigree, 51, 6
            )
            tube(
                lambda t: glass(t, 0.036 if v == 0 else 0.964, d),
                0.0017,
                wing,
                lace,
                43,
                5,
            )
        for j in range(1, 7):
            bead(glass(j / 7, v), 0.0069, wing, filigree)
    for t in [0.13, 0.76]:

        def join(v):
            return glass(t + 0.029 * sin(6.279 * v) + 0.017 * sin(12 * v), v)

        tube(join, 0.00186, wing, filigree, 24, 5)
        for v in [0.22, 0.58, 0.802]:
            bead(join(v), 0.0037, wing, lace)
    bead(glass(1, 0.5), 0.011, wing, filigree)
    # Each hinge is socketed into the shoulder girdle under the veil.
    for v in [0, 1]:
        q = glass(0, v)
        r = glass(0.159, v)
        mid = base + V((s * 0.055, -0.011, (1 - 2 * v) * 0.036))
        arc([base, mid, q, r], lambda u: 0.0117 - 0.006 * u, wing, filigree, 17, 7)
        arc(
            [mid, q + Z * 0.013 * (1 - 2 * v) - Y * 0.005, r],
            0.0046,
            wing,
            shadow,
            15,
            5,
        )
        bead(q, 0.014, wing, brass)
    oval(base, 0.029 * X, 0.023 * Y, 0.03 * Z, brass, torso, 15, 9)
    ring(base + F * 0.014, 0.025 * X, 0.025 * Z, 0.005, wing, lace, 24)
    arc(
        [V((s * 0.096, 0.048, 1.625)), V((s * 0.164, 0.154, 1.647)), base],
        0.023,
        torso,
        shadow,
        15,
        9,
    )
    bead(base + F * 0.025, 0.009, wing, light)
# A small swinging thurible hangs free of her left hip.
w = group("Censer")
cup = censer + V((-0.066, -0.157, -0.429))
arc([jerkin(0.413, -0.841, 0.023), censer], 0.009, waist, shadow)
ring(censer, 0.026 * X, 0.027 * Z, 0.0051, w, filigree)
for j in range(3):
    a = tau * j / 3
    end = cup + V((0.057 * sin(a), -0.057 * cos(a), 0.008))
    tube(lambda u: censer.lerp(end, u), 0.0027, w, shadow, 18, 5)
    for k in range(27):
        center = censer.lerp(end, k / 27)
        ring(
            center, (X if k % 2 else Y) * 0.0053, Z * 0.0084, 0.00164, w, filigree, 8, 4
        )
oval(cup, 0.058 * X, 0.058 * Y, 0.053 * Z, shadow, w, 21, 12)
for i in range(11):
    a = i * tau / 11

    def lobes(t):
        theta = pi * (t - 0.5)
        r = 0.062 * cos(theta)
        return cup + V(
            (
                r * sin(a + 0.256 * sin(theta * 3)),
                -r * cos(a + 0.256 * sin(theta * 3)),
                0.072 * sin(theta),
            )
        )

    tube(lobes, 0.0037, w, filigree, 23, 5)
    bead(lobes(0.296), 0.0052, w, light)
for z in [-0.062, -0.033, -0.003, 0.007, 0.051, 0.074]:
    r = 0.062 * sqrt(max(0.063, 1 - (z / 0.078) ** 2))
    ring(cup + Z * z, r * X, r * Y, 0.0062, w, filigree)
arc(
    [cup - Z * 0.034, cup - Z * 0.134],
    lambda t: 0.0087 + 0.0045 * sin(t * 14),
    w,
    brass,
)
bead(cup - Z * 0.144, 0.012, w, filigree)
# A travelling shrine. Paired pointed arches on both sides of the book.
w = group("Reliquary")
p = relic + V((0.102, -0.129, -0.193))
for s in sides:
    anchor = relic + X * s * 0.011
    ring(anchor, X * 0.014, Z * 0.024, 0.0049, w, brass)
    arc([anchor, p + X * 0.058 * s + Z * 0.094], 0.0067, w, shadow)
for d in sides:

    def cover(t, v):
        return p + V(((v - 0.5) * 0.122, d * 0.037, (t - 0.5) * 0.184))

    grid(11, 9, lambda t, v: (cover(t, v), w, uv(431 + 24 * v, 457 - 39 * t)), panel)
    for v in [0, 1]:
        tube(lambda t: cover(t, v), 0.006, w, brass, 11, 6)
        tube(lambda t: cover(v, t), 0.006, w, brass, 10, 6)
    for i in range(2):
        x = (i - 0.5) * 0.053
        for s in sides:
            c = p + V((x, d * 0.043, 0))
            arc(
                [
                    c + X * s * 0.021 - Z * 0.072,
                    c + X * s * 0.021 + Z * 0.034,
                    c + X * s * 0.014 + Z * 0.051,
                    c + Z * 0.067,
                ],
                0.0032,
                w,
                filigree,
                13,
                5,
            )
        bead(c + Z * 0.021, 0.0062, w, filigree)
for s in sides:
    grid(
        4,
        6,
        lambda u, v: (
            p + V((s * 0.06, 0.071 * (v - 0.5), 0.179 * (u - 0.5))),
            w,
            (u, v),
        ),
        shadow,
    )
    for j in sides:
        q = p + Z * 0.091 * s + X * 0.061 * j
        arc([q - Y * 0.039, q + Y * 0.039], 0.007, w, filigree)
        bead(q - Y * 0.038, 0.0086, w, filigree)
    grid(
        4,
        6,
        lambda u, v: (
            p + V((0.118 * (u - 0.5), 0.071 * (v - 0.5), 0.088 * s)),
            w,
            (u, v),
        ),
        shadow,
    )

mesh.finish("Indulgence of the Uncrossed Horizon")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    gather = cue(4, 18, 28, 50)
    focus = cue(13, 29, 39, 50)
    cast = cue(29, 50, 50, 77)
    settle = cue(51, 64, 72, 95)
    gleam = cue(39, 50, 50, 67)
    hit = beat("Hit", 0.012, 0.232, 0.291, 0.833)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.031, 0.33, 0.716, 0.991)
    exchange = beat("Victory", 0.302, 0.537, 0.612, 0.859)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.391, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.052 * step * cos(p)
            - 0.053 * gather
            + 0.039 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.061 * gather - 0.169 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.063 * step
            - 0.023 * step * cos(p * 2)
            - 0.027 * gather
            - 0.061 * cast
            - 0.093 * hit
            - 0.106 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.185 * cos(phase) * F + 0.083 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.947)))
    turn = Q(
        Z,
        0.054 * breath
        + 0.118 * step * sin(p)
        + 0.112 * gather
        - 0.168 * cast
        - 0.314 * hit
        + -0.043 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.127 * cast
        + 0.082 * step
        - 0.277 * hit
        + 0.061 * return_to_stance
        + 0.231 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.014
            - 0.036 * breath
            - 0.27 * gather
            + 0.173 * cast
            - 0.258 * hit
            + -0.047 * examine
            + 0.233 * exchange,
        )
        @ Q(
            X,
            -0.11
            + 0.024 * sin(2 * p)
            + 0.037 * gather
            - 0.085 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            - 0.166 * examine
            + 0.418 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.512 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.014 * sin(phase)
                    + 0.096 * step
                    + 0.027 * kneel
                    + 0.063 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            shift = V(
                (
                    0.013 * sin(phase)
                    - 0.078 * gather
                    + 0.207 * focus
                    - 0.319 * cast
                    + 0.102 * hit
                    - 0.159 * examine
                    + 0.213 * exchange
                    - 0.049 * bow,
                    0.101 * step * cos(p)
                    - 0.184 * gather
                    - 0.221 * focus
                    - 0.212 * cast
                    - 0.168 * hit
                    - 0.244 * examine
                    - 0.072 * exchange
                    - 0.279 * bow,
                    0.021 * cos(p)
                    + 0.091 * step
                    + 0.283 * gather
                    + 0.264 * focus
                    + 0.631 * cast
                    + 0.188 * hit
                    + 0.576 * examine
                    + 0.071 * exchange
                    - 0.067 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    0.046 * sin(phase)
                    + 0.523 * gather
                    - 0.477 * focus
                    + 0.95 * cast
                    - 0.237 * hit
                    + 1.009 * examine
                    - 0.43 * exchange,
                )
                @ Q(Z, -0.46 * gather + 0.767 * cast + 0.487 * hit + 0.498 * examine)
                @ Q(
                    X,
                    0.012 * breath
                    - 1.31 * gather
                    - 1.019 * focus
                    - 0.584 * cast
                    - 0.304 * hit
                    - 1.291 * examine
                    - 0.463 * exchange
                    - 0.714 * bow,
                )
            )
        else:
            shift = V(
                (
                    0.012 * sin(phase)
                    + 0.14 * gather
                    - 0.419 * focus
                    - 0.523 * cast
                    + 0.054 * hit
                    + 0.171 * examine
                    - 0.202 * exchange
                    + 0.139 * bow,
                    -0.082 * step * cos(p)
                    - 0.127 * gather
                    - 0.278 * focus
                    - 0.768 * cast
                    - 0.154 * hit
                    - 0.176 * examine
                    - 0.189 * exchange
                    - 0.127 * bow,
                    0.021 * sin(p)
                    + 0.08 * step
                    + 0.252 * gather
                    + 0.419 * focus
                    + 0.464 * cast
                    + 0.177 * settle
                    + 0.225 * hit
                    + 0.621 * examine
                    + 0.147 * exchange
                    + 0.064 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.18 * gather
                    + 1.336 * cast
                    + 0.221 * hit
                    - 0.169 * examine
                    + 0.73 * exchange,
                )
                @ Q(
                    Y,
                    -0.032 * sin(phase)
                    - 0.39 * gather
                    + 0.422 * focus
                    + 0.136 * cast
                    - 0.306 * hit
                    - 0.991 * examine
                    + 0.321 * exchange
                    - 0.411 * bow,
                )
                @ Q(
                    X,
                    -0.015 * breath
                    - 0.446 * gather
                    - 1.486 * focus
                    - 2.764 * cast
                    - 0.621 * settle
                    - 0.812 * hit
                    - 1.086 * examine
                    - 0.473 * exchange
                    - 0.49 * bow,
                )
            )
        target = h + shift
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.351 + Y * 0.76 - Z * 0.31
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        across, up, out = palms[s]
        for i in range(5):
            flex = (
                0.04 * sin(phase - i * 0.72)
                + 0.039 * step
                + 0.379 * hit
                + 0.267 * bow
                + 0.302 * gather
                + 0.157 * focus
                - 0.237 * cast
                - 0.154 * examine
                + 0.343 * exchange
            )
            key(
                f"Digit{s}_{i}",
                Q(across, s * flex)
                @ Q(
                    out,
                    (i - 1.56) * (0.012 * sin(phase) + 0.079 * cast + 0.052 * examine),
                ),
            )
        key(
            f"Orphrey.{s}",
            Q(
                Y,
                -s
                * (
                    0.016 * sin(phase)
                    + 0.041 * step
                    + 0.097 * cast
                    + 0.081 * hit
                    + 0.099 * examine
                ),
            )
            @ Q(X, -0.044 - 0.016 * sin(phase) - max(0, clearance - 0.148) * 1.376),
        )
        key(
            f"Plait.{s}",
            Q(Y, s * (0.039 * cos(phase) - 0.063 * cast - 0.052 * hit))
            @ Q(
                X,
                0.059
                + 0.018 * sin(phase)
                - 0.069 * step
                + 0.063 * focus
                - 0.071 * cast
                + 0.196 * hit
                - 0.524 * bow
                + 0.086 * examine,
            ),
        )
        key(
            f"Tassel.{s}",
            Q(Y, s * (0.087 * sin(phase) - 0.179 * cast - 0.153 * hit))
            @ Q(
                X,
                -0.021
                + 0.039 * sin(phase)
                + 0.071 * focus
                + 0.057 * cast
                + 0.133 * hit
                - 0.092 * bow,
            ),
        )
        # Each landscape shutters in a wave, then all six unfold on the same beat.
        for i in range(3):
            close = cue(4 + i * 4, 20 + i * 5, 32 + i * 4, 50)
            spread = cue(32 + 3 * i, 50, 50, 74 + i * 6)
            drift = 0.062 * sin(p - 0.691 * i + s * 0.791)
            sweep = (
                drift
                + 0.166 * step
                + 0.848 * close
                - 0.293 * spread
                + 0.307 * settle
                + 0.621 * hit
                - 0.242 * examine
                + 0.094 * exchange
                + 1.007 * bow
            )
            rise = (
                (i - 1)
                * (
                    0.038 * cos(phase)
                    + 0.042 * step
                    + 0.103 * close
                    + 0.178 * spread
                    + 0.124 * examine
                )
                - 0.123 * spread
                + 0.129 * hit
                + 0.24 * bow
            )
            key(
                f"Horizon.{s}.{i}",
                Q(Z, s * sweep)
                @ Q(Y, s * rise)
                @ Q(
                    X,
                    0.057 * sin(phase + i)
                    + 0.269 * close
                    - 0.208 * spread
                    + 0.288 * hit,
                ),
            )
    key(
        "Stole",
        Q(
            X,
            -0.041
            - max(0, (clearance - 0.143) * 1.553)
            - 0.028 * sin(p)
            - 0.052 * cast
            - 0.096 * hit,
        )
        @ Q(Y, -0.038 * sin(p) + 0.102 * hit),
    )
    key(
        "Mantle",
        Q(
            X,
            0.072
            + 0.038 * breath
            + 0.146 * step
            + 0.173 * gather
            + 0.074 * cast
            + 0.257 * hit
            + 0.217 * examine
            - 0.257 * bow,
        )
        @ Q(Y, 0.091 * sin(p) + 0.163 * focus - 0.107 * cast),
    )
    key(
        "Lace",
        Q(
            X,
            0.062
            + 0.064 * sin(p)
            + 0.127 * step
            + 0.164 * cast
            - 0.153 * settle
            + 0.193 * hit
            + 0.096 * examine
            + 0.063 * bow,
        )
        @ Q(Y, 0.107 * cos(p) + 0.216 * focus - 0.191 * cast),
    )
    key(
        "Censer",
        Q(
            Y,
            0.068 * breath
            + 0.197 * step * cos(p)
            + 0.296 * gather
            - 0.238 * cast
            + 0.124 * settle
            + 0.289 * hit
            + 0.223 * examine,
        )
        @ Q(
            X,
            -0.048
            + 0.067 * sin(2 * p)
            - 0.153 * step
            - 0.104 * focus
            - 0.237 * cast
            - 0.156 * hit
            - 0.156 * bow,
        ),
    )
    key(
        "Reliquary",
        Q(Y, 0.046 * sin(p) - 0.087 * step - 0.177 * gather + 0.203 * cast - 0.29 * hit)
        @ Q(
            X,
            -0.097
            + 0.056 * sin(phase)
            - 0.089 * step
            - 0.132 * cast
            - 0.148 * examine
            - 0.291 * bow,
        ),
    )


counts = dict(Idle=122, Move=48, Attack=96, Hit=28, Victory=112, Yield=80)
bake(rig, tuple(counts.values()), pose)
