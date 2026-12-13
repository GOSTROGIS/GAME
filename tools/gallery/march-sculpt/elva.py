"""Elva Lehr • Annealer of flawed lenses. Blender 4.3 -- model.glb."""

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
    "Elva Lehr", bpy.data.armatures.new("Lucent Synod")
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
rng = random.Random(81472)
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
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.323, -0.041, 1.285))
    wrist = V((-0.326, -0.312, 1.199)) if s < 0 else V((0.27, -0.363, 1.221))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
orbgrip = arms[1][2] + F * 0.088
reader = arms[-1][2] + F * 0.084
stem = (Z + 0.235 * X + F * 0.074).normalized()
lens = orbgrip + 0.371 * stem
joint("Lens", orbgrip, lens, "Hand.1")
joint("Bubble", lens, lens + X * 0.056, "Lens")
joint("Sample", reader, reader + Z * 0.162, "Hand.-1")
for s in sides:
    a = head + V((s * 0.107, 0.027, -0.023))
    joint(f"Braid.{s}", a, a - 0.208 * Z, "Head")
    joint(f"Tip.{s}", a - 0.208 * Z, a - 0.357 * Z, f"Braid.{s}")
    b = head + V((s * 0.137, 0.014, 0.036))
    joint(f"Star.{s}", b, b - 0.192 * Z, "Head")
joint("Apron", V((0, -0.251, 1.218)), V((0, -0.256, 0.523)), "Root")
# The hidden refraction dial is embedded in the molten core until the cast.
joint("Prism", lens, lens + Y * 0.024, "Lens")
p = V((-0.222, -0.133, 1.177))
joint("Samples", p, p - 0.147 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Light through amber",
    Path(__file__).resolve().parents[3] / "site/infirmary/elva_lehr.webp",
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


skin = finish("Soot shadow", (0.262, 0.138, 0.086))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Platinum braid", (0.37, 0.231, 0.141))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000529


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


# With the chin lifted, the jaw has a wide angular break below each ear.
# The eyes are shallow, and the right cheek is visibly scarred.
profiles = [
    (-281, 2, -137, 0.4),
    (-272, 78, -105, 104),
    (-249, 133, -65, 157),
    (-214, 156, -38, 178),
    (-169, 162, -17, 193),
    (-126, 168, -5, 202),
    (-74, 178, -1, 209),
    (-42, 181, 7, 221),
    (0, 171, 13, 211),
    (60, 171, 12, 211),
    (114, 166, 15, 217),
    (169, 164, 17, 194),
    (211, 138, 23, 166),
    (256, 95, 31, 111),
    (283, 1, 31, 1),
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
    # Ridge of the nose and two wings framing a dark septum
    nose = (
        24 * g(x, z - 8, 21, 62) + 41 * g(x, z + 38, 24, 41) + 44 * g(x, z + 63, 28, 21)
    )
    nose += 22 * g(x - 26, z + 77, 15, 16) + 12 * g(x, z + 87, 12, 17)
    cheek = 33 * g(x - 113, z + 45, 54, 42) - 17 * g(x - 114, z + 128, 29, 47)
    socket = (
        -26 * g(x - 87, z, 41, 27)
        + 24 * g(x - 91, z - 46, 55, 22)
        + 7 * g(x - 21, z - 14, 21, 29)
    )
    socket += 10 * g(x - 92, z, 24, 13) - 2 * g(
        x - 84, z + 22 + 0.002 * (x - 81) ** 2, 36, 5
    )
    lips = (
        19 * g(x, z + 149, 67, 48)
        + 11 * g(x - 19, z + 134, 29, 11)
        + 13 * g(x, z + 164, 39, 9)
    )
    lips += 3 * g(x - 11, z + 112, 6, 18) - 4 * g(
        x - 63 + 0.44 * (z + 137), z + 133, 8, 43
    )
    chin = 21 * g(x, z + 234, 62, 34) + 6 * g(x - 126, z + 206, 36, 21)
    return -(nose + socket + cheek + lips + chin) + 2 * side * sin(z * 0.07)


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


# Bind the portrait to eye centres, nose, lip line and forward chin.
# The low camera in the painting puts the mouth closer to the nose.
def map_face(x, z):
    q = 229.4 + 0.48 * x
    # keep the visor image on the actual visor
    y = max(104, 142.1 - 0.449 * z + 0.0126 * x)
    return uv(q, y)


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, map_face(x, z)


grid(142, 151, portrait, panel)


def neck(t, v):
    a = tau * v
    r = 0.065 + 0.022 * (1 - t) ** 2 - 0.005 * sin(pi * t) + 0.005 * cos(5 * a)
    return (
        head + V((r * sin(a), -0.98 * r * cos(a) + 0.006, 0.214 * t - 0.308)),
        torso,
        uv(224 + 56 * sin(a), 327 - 57 * t),
    )


grid(23, 48, neck, panel)
for s in sides:
    ear = pt(s * 179, 1, -68)
    oval(ear, 0.017 * X, 0.013 * Y, 0.036 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.014, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.015 * X - Y * 0.007, 0.004 * X, 0.005 * Y, 0.013 * Z, fold, H)
    for k in [-1, 1]:

        def lid(u):
            return facepos(
                s * (47 + 80 * u),
                (-2 + 6 * u) - s * 2 + k * (13 if k > 0 else 8) * sin(pi * u),
                1.33,
            )

        tube(
            lid,
            lambda u: (0.00092 if k > 0 else 0.00041) * sin(pi * u) ** 0.55,
            H,
            wood if k > 0 else blush,
            23,
            5,
        )
    for i in range(16):
        x = 34 + 5 * i
        z = 46 + 16 * sin(pi * i / 16) + rand(-4, 4)
        tube(
            lambda u: facepos(s * (x + 16 * u), z + 8 * sin(pi * u), 2),
            lambda u: 0.00043 * (1 - u),
            H,
            wood,
            6,
            4,
        )
    bead(facepos(s * 91 - 5, 3 - s * 2, 2), 0.00077, H, pearl)

# The glassblowers' crown. Two interlaced ropes of ash blonde hair
# descend behind the ears. Stray, heat-curled hairs lie over the cheeks.
ash = finish("Ash gold", (0.209, 0.129, 0.073), rough=0.728)
silver = finish("Silver straw", (0.379, 0.286, 0.191), rough=0.69)
pale = finish("Flax", (0.536, 0.446, 0.322), rough=0.62)
rootlock = finish("Low light", (0.065, 0.038, 0.022), rough=0.67)
smoke = finish("Tempered iron", (0.055, 0.049, 0.051), 0.62, 0.389)
alloy = finish("Dull pewter", (0.37, 0.301, 0.204), 0.79, 0.246)
glint = finish("Bruised gold", (0.775, 0.353, 0.041), 0.47, 0.267, 0.302)
spark = finish("Kiln star", (0.97, 0.613, 0.165), 0.21, 0.286, 1.44)


def tuft(t, a, d=0):
    b = 0.01 + t * (1.926 - 0.891 * cos(a) + 0.064 * sin(4 * a))
    return head + V(
        (
            (0.111 + d) * sin(a) * sin(b),
            -(0.146 + d) * cos(a) * sin(b) + 0.022,
            (0.16 + d) * cos(b) + 0.014,
        )
    )


grid(
    29,
    77,
    lambda t, v: (tuft(t, tau * v), H, uv(104 + 18 * cos(37 * v), 101 + 43 * t)),
    panel,
    True,
)
for j in range(72):
    a = tau * (j + 0.33) / 72
    start = rand(0.021, 0.37)

    def wisp(u):
        return tuft(
            start + (1 - start) * u,
            a + 0.271 * (1 - u) + 0.078 * sin(6 * u + j),
            0.003 + 0.0041 * sin(8 * u + j),
        )

    tube(
        wisp,
        lambda t: 0.0109 * sin(pi * t) ** 0.63,
        H,
        rng.choice([ash, rootlock]),
        17,
        7,
    )
    for hidx in range(2):
        tube(
            lambda t: wisp(t)
            + 0.01
            * V(
                (sin(a + 0.173 * hidx), -cos(a + 0.173 * hidx), 0.181 * cos(8 * t + j))
            ),
            lambda t: 0.0013 * sin(pi * t),
            H,
            rng.choice([silver, ash, rootlock]),
            15,
            4,
        )


def weights(t):
    if t < 0.348:
        return mix("Head", f"Braid.{s}", ease((t - 0.18) / 0.168))
    return mix(f"Braid.{s}", f"Tip.{s}", ease((t - 0.594) / 0.175))


for j in range(69):
    a = rand(0, tau)
    start = rand(0.017, 0.342)
    end = rand(0.58, 1.04)
    tube(
        lambda t: tuft(
            start + (end - start) * t,
            a + 0.181 * (1 - t) + 0.122 * sin(6 * t + j),
            0.007 + 0.006 * sin(12 * t + j),
        ),
        lambda t: 0.00121 * (1 - t * t),
        H,
        rng.choice([ash, silver, pale]),
        18,
        4,
    )
for s in sides:
    for n in range(3):

        def plait(t):
            b = t * 11 * pi + n * tau / 3
            p = path(
                [
                    V((s * 0.006, 0.012, 0.166)),
                    V((s * 0.081, 0.019, 0.128)),
                    V((s * 0.112, 0.032, 0.073)),
                    V((s * 0.115, 0.059, -0.045)),
                    V((s * 0.106, 0.103, -0.116)),
                    V((s * 0.112, 0.136, -0.182)),
                    V((s * 0.081, 0.181, -0.268)),
                    V((s * 0.07, 0.219, -0.335)),
                    V((s * 0.035, 0.218, -0.426)),
                ],
                t,
            )
            return (
                head
                + p
                + V((0.016 * sin(b), 0.014 * cos(b), 0.007 * sin(b + 1)))
                * (1 - 0.511 * t**3)
            )

        tube(
            plait,
            lambda t: 0.0179 * (1 - 0.668 * t**3),
            weights,
            [rootlock, ash, silver][n],
            86,
            8,
        )
        for k in [-1, 1]:
            tube(
                lambda t: plait(t)
                + k
                * (0.015 - 0.008 * t * t)
                * V(
                    (
                        sin(t * 11 * pi + n * tau / 3),
                        cos(t * 11 * pi + n * tau / 3),
                        0.17 * sin(7 * t),
                    )
                ),
                lambda t: 0.00221 * (1 - 0.623 * t * t),
                weights,
                [ash, silver, pale][n],
                83,
                5,
            )
    p = head + V((0.038 * s, 0.218, -0.397))
    ring(p, 0.024 * X, 0.027 * Y, 0.004, group(f"Tip.{s}"), brass)
    for j in range(13):
        delta = rand(-0.017, 0.017)
        fall = rand(0.065, 0.174)

        def wave(u):
            x = 0.073 + 0.04 * u + 0.009 * sin(10 * u + 0.41 * j) + delta * 0.89
            y = -0.112 + 0.085 * u + 0.008 * sin(8 * u + j)
            y = max(y, -0.048 - 0.083 * ease((u - 0.208) * 6))
            return head + V((s * x, y, 0.108 - u * (0.14 + fall)))

        def ww(t):
            return mix("Head", f"Braid.{s}", ease((t - 0.314) * 2.1))

        tube(
            wave,
            lambda u: (0.00346 if j % 4 else 0.0071) * (1 - u**2),
            ww,
            [silver, ash, rootlock, ash][j % 4],
            27,
            6,
        )
        tube(
            lambda u: wave(u) - Y * 0.0036 + X * 0.002 * sin(17 * u),
            lambda t: 0.00078 * (1 - t * t),
            ww,
            pale,
            25,
            4,
        )
    for j in range(22):
        base = rand(0.076, 0.112)
        drop = rand(0.146, 0.304)
        end = rand(-0.049, 0.041)

        def chaff(u):
            y = -0.058 + end * u + 0.013 * sin(8 * u + j)
            if 0.076 - drop * u > 0.023:
                y = max(y, -0.035)
            return head + V(
                (
                    s * (base + 0.025 * u + 0.013 * sin(12 * u + j + sin(4 * u))),
                    y,
                    0.076 - drop * u,
                )
            )

        tube(
            chaff,
            lambda u: 0.00088 * (1 - u**2),
            lambda u: mix("Head", f"Braid.{s}", ease((u - 0.25) * 2)),
            silver if j % 3 else pale,
            26,
            4,
        )


# Pierced, irregular rays on long gold wire sidechains.
def star(p, r, w):
    for j in range(8):
        a = j * pi / 4
        ray = (X * cos(a) + Z * sin(a)) * (0.63 if j % 2 else 1.25)
        tube(lambda u: p + u * r * ray, lambda u: r * 0.138 * (1 - u), w, glint, 5, 5)
    bead(p, 0.151 * r, w, spark)


for s in sides:
    w = group(f"Star.{s}")
    stemtop = head + V((s * 0.103, 0.016, 0.049))

    def filament(t):
        return stemtop + V(
            (
                s * (0.057 * sin(3.3 * t) + 0.021 * t),
                -0.041 * t + 0.018 * sin(7 * t),
                -0.246 * t,
            )
        )

    tube(filament, 0.00145, w, brass, 32, 6)
    for j, u in enumerate([0.19, 0.52, 0.646, 0.99]):
        star(filament(u), [0.013, 0.009, 0.007, 0.016][j], w)
    ring(head + V((s * 0.104, -0.011, -0.069)), X * 0.011, Z * 0.027, 0.0018, H, alloy)


# Fit the cracked visor to the forehead, carrying the painted starburst over
# bowed glass and modelled bridges. At the sides two pivots hold the leather.
def shield(u, v):
    a = 2 * u - 1
    x = 0.115 * sin(a * 1.244)
    top = 0.148 - 0.049 * abs(a) ** 2 - 0.014 * abs(a) ** 8
    low = (
        0.061
        + 0.018 * exp(-((a / 0.138) ** 2))
        - 0.034 * abs(a) ** 2
        + 0.009 * abs(a) ** 10
    )
    z = top * (1 - v) + low * v
    return head + V(
        (x, -0.158 + 0.113 * a * a - 0.011 * sin(pi * v) + 0.018 * (1 - v), z)
    )


def visor_uv(u, v):
    a = 2 * u - 1
    x = 228 + 98 * sin(a * 1.244)
    top = 19 + 34 * a * a
    low = 86 + 24 * a * a - 15 * exp(-((a / 0.148) ** 2))
    return uv(x, top * (1 - v) + low * v)


glass = panel.copy()
glass.name = "Scored amber shield"
node = glass.node_tree.nodes.get("Principled BSDF")
node.inputs["Metallic"].default_value = 0.273
node.inputs["Roughness"].default_value = 0.224
node.inputs["Emission Strength"].default_value = 0.26
glass.node_tree.links.new(
    next(n for n in glass.node_tree.nodes if n.type == "TEX_IMAGE").outputs[0],
    node.inputs["Emission Color"],
)
grid(42, 12, lambda u, v: (shield(u, v), H, visor_uv(u, v)), glass)
for k in [0, 1]:
    tube(lambda u: shield(u, k), 0.0034, H, alloy, 56, 7)
    tube(lambda v: shield(k, v), 0.004, H, alloy, 21, 8)
    p = shield(k, 0.479)
    s = -1 if k == 0 else 1
    arc(
        [
            p,
            p + V((s * 0.011, 0.028, 0.003)),
            p + V((s * 0.018, 0.083, -0.029)),
            p + V((s * 0.009, 0.124, -0.051)),
        ],
        0.009,
        H,
        leather,
        16,
        8,
    )
    bead(p, 0.009, H, bronze)
    bead(p - Y * 0.007, 0.003, H, pearl)
for i in range(9):
    a = i * tau / 9
    dx = 0.104 * cos(a)
    dy = 0.309 * sin(a)
    arc(
        [
            shield(0.685, 0.519) - Y * 0.001,
            shield(0.679 + dx * 0.54, 0.512 + dy * 0.54) - Y * 0.001,
            shield(0.69 + dx, 0.519 + dy) - Y * 0.001,
        ],
        lambda u: 0.00091 * (1 - u),
        H,
        spark,
        11,
        4,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.193, 0.149, 1.279),
            (0.228, 0.172, 1.411),
            (0.247, 0.182, 1.519),
            (0.249, 0.145, 1.608),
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
        uv(198 + 86 * sin(tau * v), 559 - 156 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)
tar = finish("Ash", (0.024, 0.014, 0.01))
auburn = finish("Heat darkened calf", (0.078, 0.032, 0.014), rough=0.63)
ochre = finish("Mending yarn", (0.287, 0.162, 0.071), rough=0.821)
gilt = finish("Synod embroidery", (0.435, 0.206, 0.044), 0.638, 0.363)
ember = finish("Ember", (0.481, 0.156, 0.014), 0.13, 0.37, 0.492)
char = finish("Cooked linen", (0.014, 0.009, 0.006), rough=0.739)
welt = finish("Apron edge", (0.156, 0.081, 0.039), rough=0.58)


# A high and split standing collar with an asymmetric charred shoulder.
def collar(u, v):
    a = 0.149 + (tau - 0.298) * v
    r = 0.093 + 0.074 * (1 - u) ** 2 + 0.005 * cos(15 * a + 3 * u) + 0.004 * sin(19 * a)
    z = 1.652 + 0.146 * u + 0.011 * sin(7 * a) * u**2
    return V((r * sin(a), -(r + 0.012) * cos(a) - 0.011, z))


grid(
    21,
    66,
    lambda u, v: (
        collar(u, v),
        torso,
        uv(209 + 62 * sin(0.149 + (tau - 0.298) * v), 453 - 109 * u),
    ),
    panel,
)
tube(lambda v: collar(1, v), 0.0039, torso, welt, 76)
for s in sides:
    v = (s + 1) * 0.5
    tube(lambda t: collar(t, v), 0.0036, torso, welt, 21, 6)
    for i in range(5):
        u = 0.16 + i * 0.148
        bead(collar(u, v) + F * 0.004, 0.0046, torso, gilt)
    ring(V((0, -0.018, 1.658)), 0.143 * X, 0.162 * Y, 0.007, torso, linen)
# A scorched overdress cut in two overlapping rear panels, with split hems.
for s in sides:
    w = group(f"Tail.{s}")

    def train(t, v):
        a = s * (0.421 + 2.859 * v)
        r = (
            0.239
            + 0.096 * t * t
            + 0.015 * sin(19 * a + t * 4)
            - 0.021 * (1 - ease(t / 0.172))
        )
        return V(
            (
                r * sin(a),
                -(r - 0.01) * cos(a) - 0.014,
                1.18 - t * (0.589 + 0.253 * v + 0.035 * cos(7 * a)),
            )
        )

    def hem(t):
        return mix("Root", f"Tail.{s}", ease(t * 2))

    grid(
        29,
        43,
        lambda t, v: (train(t, v), hem(t), uv(82 + 43 * cos(v * 16), 434 + 132 * t)),
        panel,
        s > 0,
    )
    for i in range(2):
        tube(lambda v: train(1 - 0.036 * i, v), 0.0049, hem(1), tar if i else ochre, 58)
    tube(lambda t: train(t, 0), 0.0059, hem, welt, 32)
    for j in range(16):
        u = rand(0.64, 0.99)
        v = rng.choice([rand(0.026, 0.15), rand(0.82, 0.968)])
        p = train(u, v)
        normal = V((s * sin(0.421 + 2.859 * v), -cos(0.421 + 2.859 * v), 0))
        side = normal.cross(Z)
        oval(
            p, 0.012 * side, 0.004 * normal, Z * rand(0.012, 0.044), char, hem(u), 8, 4
        )
        bead(p + 0.004 * normal, 0.0034, hem(u), ember)
# Rays laid on the actual contour of the bib. The lines converge at a
# loose stud worn beneath the collar.
p = jerkin(0.826, 0, 0.018)
for i in range(15):
    a = (i - 7) * 0.18
    length = 0.172 + 0.055 * (i % 2)

    def ray(t):
        return jerkin(
            0.826 - (0.036 + length * t) * cos(a), (0.109 + 0.561 * t) * sin(a), 0.013
        )

    tube(ray, lambda u: 0.0029 - 0.0011 * u, torso, gilt, 13, 5)
    bead(ray(1), 0.0044, torso, brass)
ring(p, X * 0.028, Z * 0.028, 0.0041, torso, alloy)
oval(p, 0.024 * X, 0.008 * Y, 0.024 * Z, welt, torso)
star(p + F * 0.012, 0.018, torso)


# The kiln hide is secured mid-chest and widens towards the knees.
def bib(u, v):
    a = (v - 0.5) * (1.412 + 1.09 * (1 - u))
    depth = (
        0.258
        - 0.031 * u
        + 0.012 * sin(9 * a + 4 * u)
        - 0.018 * exp(-(((u - 0.69) / 0.102) ** 2))
    )
    return V(
        (
            (0.351 - 0.071 * u - 0.023 * exp(-(((u - 0.69) / 0.126) ** 2))) * sin(a),
            -depth * cos(a) - 0.021,
            0.519 + 0.932 * u - 0.068 * (1 - u) * cos(3 * a) + 0.014 * sin(7 * a) * u,
        )
    )


def apron(u):
    return mix("Apron", "Chest", ease((u - 0.741) / 0.183))


grid(
    39,
    47,
    lambda t, v: (
        bib(t, v),
        apron(t),
        uv(217 + 68 * sin((v - 0.5) * 2.19), 669 - 93 * t),
    ),
    panel,
)
for v in [0, 1]:
    tube(lambda t: bib(t, v), 0.006, apron, welt, 32)
    stitch(lambda t: bib(t, 0.014 + v * 0.972) + F * 0.004, apron, ochre, 61)
for u in [0, 1]:
    tube(lambda v: bib(u, v), 0.0046, apron(u), auburn, 41)
stitch(lambda v: bib(0.019, v) + F * 0.006, apron(0.019), ochre, 52)
for i in range(9):
    bead(bib(0.964, i / 8) + F * 0.006, 0.005, apron(0.964), alloy)
for s in sides:
    v = 0.018 if s < 0 else 0.982
    q = bib(1, v)

    def shoulder(t, d):
        a = path(
            [
                q - Z * 0.025,
                q + Z * 0.1,
                V((s * 0.16, -0.102, 1.71)),
                V((s * 0.166, 0.016, 1.762)),
                V((s * 0.124, 0.121, 1.711)),
                V((s * 0.041, 0.164, 1.549)),
                V((-s * 0.129, 0.143, 1.211)),
            ],
            t,
        )
        a += Y * (0.009 if s == 1 and t > 0.713 else 0)
        return a + X * (d - 0.5) * 0.044

    grid(
        33,
        6,
        lambda t, v: (shoulder(t, v), torso, uv(131 + 18 * v, 418 + 131 * t)),
        panel,
    )
    for k in [0, 1]:
        tube(lambda t: shoulder(t, k), 0.0046, torso, auburn, 35, 6)
    ring(q + F * 0.009, X * 0.029, Z * 0.031, 0.0044, torso, brass)
    for i in [-1, 1]:
        bead(q + F * 0.009 + Z * 0.022 * i, 0.007, torso, alloy)


# Embossed belt, bucket of unmounted samples and crossed seams at the back.
def girdle(t, v):
    a = t * tau
    return V(
        (
            0.257 * sin(a),
            -(0.248 + 0.016 * cos(a)) * cos(a) - 0.011,
            1.143 + 0.066 * v + 0.007 * sin(3 * a),
        )
    )


grid(
    68,
    6,
    lambda t, v: (girdle(t, v), waist, uv(202 + 54 * cos(t * tau), 631 + 17 * v)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: girdle(t, v), 0.004, waist, welt, 68)
for j in range(24):
    bead(girdle(j / 24, 0.5), 0.007, waist, alloy)
plate = V((0, -0.276, 1.181))
oval(plate, X * 0.051, Y * 0.011, Z * 0.052, smoke, waist, 21, 12)
ring(plate + F * 0.009, X * 0.041, Z * 0.041, 0.0045, waist, gilt)
star(plate + F * 0.014, 0.034, waist)
w = group("Samples")
box = V((-0.239, -0.172, 1.132))
textile(box - Z * 0.061, X * 0.099, Y * 0.058, Z * 0.127, w, (202, 602))
for j in [-1, 0, 1]:
    a = box + X * 0.054 * j + F * 0.041
    ring(a, X * 0.024, Y * 0.023, 0.005, w, welt)
    oval(a + Z * 0.02, 0.019 * X, 0.02 * Y, 0.046 * Z, amber, w)
    ring(a + Z * 0.051, 0.014 * X, 0.016 * Y, 0.0034, w, alloy)
    oval(a + Z * 0.061, 0.012 * X, 0.012 * Y, 0.008 * Z, wood, w)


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
        lambda u, v: uv(173 + 32 * sin(tau * v), 586 + 78 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(242 + 33 * sin(tau * v), 598 + 46 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (193, 615))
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
        [0.102, 0.112, 0.124, 0.094, 0.094, 0.078, 0.071, 0.058, 0.041],
        lambda u, v: uv(
            78 + 44 * sin(tau * v),
            426 + 148 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (62, 451))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(57, 438 if i < 0.55 else 492, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    # Smoky wool scallops turned over the upper sleeves. Every fifth
    # radiating seam is held by a rivet against the sloping sleeve cap.
    def scallop(t, v):
        q = tau * v
        phi = 0.106 + t * (1.761 + 0.123 * cos(7 * q) + 0.189 * cos(q))
        dist = 0.135 + 0.004 * cos(17 * q) + 0.003 * sin(t * 9 + q * 3)
        pt = a + V(
            (s * dist * cos(q) * sin(phi), dist * sin(q) * sin(phi), 0.129 * cos(phi))
        )
        return pt + X * s * 0.023 * t - Y * 0.009

    cap = group(upper)
    grid(
        21,
        59,
        lambda t, v: (scallop(t, v), cap, uv(62 + 39 * cos(tau * v), 421 + 86 * t)),
        panel,
        s > 0,
    )
    for t in [0.923, 0.989]:
        tube(lambda v: scallop(t, v), 0.00413, cap, welt if t < 0.95 else ochre, 67, 5)
    for j in range(11):
        v = j / 11
        tube(
            lambda t: scallop(t, v),
            lambda u: 0.00193 * (1 - 0.52 * u),
            cap,
            ochre if j % 2 else welt,
            14,
            4,
        )
        bead(scallop(0.889, v), 0.00551, cap, brass)

    # Linen torn above the elbow. Sparse fused sparks at the edge of
    # the burn, then long coal-black cuffs and five individually curved digits.
    for i in range(21):
        v = i / 21
        arc(
            [
                sleeve(0.338, v),
                sleeve(0.394, v + 0.016) + s * X * 0.014,
                sleeve(rand(0.427, 0.536), v - 0.017),
            ],
            lambda u: 0.0064 * (1 - u),
            group(upper),
            linen if i % 6 else char,
            9,
            5,
        )

    def gauntlet(t, v):
        a = 0.621 + 0.378 * t
        p = sleeve(a, v)
        middle = path([arms[s][0], arms[s][1], arms[s][2]], a)
        return middle + (p - middle) * (1.131 + 0.132 * (1 - t) ** 3)

    grid(
        24,
        23,
        lambda t, v: (
            gauntlet(t, v),
            group(lower),
            uv(141 + 24 * cos(tau * v), 586 + 62 * t),
        ),
        panel,
    )
    for t in [0.008, 0.051, 0.721, 0.905]:
        tube(
            lambda v: gauntlet(t, v),
            0.006,
            group(lower),
            alloy if t == 0.051 else welt,
            29,
        )
    w = group(f"Hand.{s}")
    grip = orbgrip if s == 1 else reader
    x = X * s
    vertical = stem if s == 1 else Z
    oval(h + F * 0.048 + x * 0.014, 0.054 * X, 0.073 * Y, 0.059 * Z, auburn, w, 17, 11)
    for i in range(4):
        q = grip + vertical * ((i - 1.5) * 0.028)
        digits = [
            q + x * 0.047 - F * 0.044,
            q + x * 0.046 + F * 0.012,
            q + x * 0.015 + F * 0.038,
            q - x * 0.023 + F * 0.031,
            q - x * 0.028 - F * 0.013,
        ]
        arc(digits, lambda t: 0.016 - 0.005 * t, w, auburn, 17, 9)
        for point in digits[1:3]:
            oval(point, 0.014 * X, 0.018 * Y, 0.015 * Z, welt, w, 9, 6)
        arc(
            [digits[2] + x * 0.007 + F * 0.011, digits[3] + F * 0.009, digits[4]],
            lambda t: 0.015 - 0.005 * t,
            w,
            skin,
            9,
            7,
        )
        oval(digits[3] + F * 0.024, X * 0.008, Y * 0.0025, Z * 0.009, blush, w)
        arc(
            [digits[0], digits[1] + x * 0.014, digits[2] + F * 0.014],
            0.0015,
            w,
            ochre,
            9,
            4,
        )
    arc(
        [
            h - 0.016 * x,
            h + 0.041 * F - 0.034 * x + 0.061 * Z,
            grip - 0.03 * x + 0.069 * Z,
            grip + 0.066 * Z + F * 0.028,
        ],
        lambda t: 0.025 - 0.009 * t,
        w,
        auburn,
        13,
        9,
    )
    ring(grip + 0.047 * Z, X * 0.039, Y * 0.025, 0.0036, w, alloy)
    for j in range(12):
        a = 0.091 + rand(0, 0.31)
        v = rand(0, 1)
        c = sleeve(a, v)
        oval(c, 0.013 * X, 0.014 * Y, Z * rand(0.013, 0.029), char, group(upper), 7, 5)
        bead(c + s * 0.012 * X, 0.0043, group(upper), ember)

# Blown glass on an iron pontil. Its visible inclusion turns on the near
# quadrant of the bulb. The polished disc in the other hand has no bubble.
w = group("Lens")
ringaxis = stem.cross(Y).normalized()
tube(
    lambda t: orbgrip + stem * (0.659 * t - 0.318),
    lambda t: 0.019 - 0.006 * sin(t * pi),
    w,
    smoke,
    28,
    12,
)
for i in [-0.305, -0.234, -0.099, 0.11, 0.235, 0.25, 0.268]:
    ring(
        orbgrip + stem * i,
        ringaxis * 0.019,
        Y * 0.019,
        0.0046,
        w,
        alloy if i < 0.2 else gilt,
    )
oval(orbgrip - stem * 0.317, 0.024 * X, 0.025 * Y, 0.033 * Z, smoke, w)
oval(
    orbgrip + stem * 0.267, 0.046 * ringaxis, 0.046 * Y, 0.053 * stem, brass, w, 20, 10
)
for j in range(4):
    ring(
        orbgrip + stem * (0.229 + 0.013 * j),
        ringaxis * (0.018 + j * 0.01),
        Y * (0.018 + j * 0.01),
        0.0051,
        w,
        gilt,
    )


# Use a tangent map for the front and reflected half of the globe.
# Small inlaid colour bands under the lip preserve the blowpipe weld.
def bulb(u, v):
    a = tau * v
    x = sin(pi * u) * sin(a)
    y = -sin(pi * u) * cos(a)
    z = -cos(pi * u)
    return lens + 0.113 * V((x, y, z)), w, uv(375 + 47 * x, 429 - 51 * z)


grid(31, 43, bulb, glass)
for j in range(3):
    ring(
        lens - stem * (0.078 + 0.014 * j),
        ringaxis * (0.079 - 0.017 * j),
        Y * (0.079 - 0.017 * j),
        0.0031,
        w,
        glint,
    )
for j in range(2):
    a = 0.021 + j * 0.039
    tube(
        lambda t: bulb(0.588 + t * 0.193, a)[0] + F * 0.002,
        lambda t: 0.0018 * sin(pi * t),
        w,
        pearl,
        18,
        5,
    )
w = group("Bubble")
bubble = lens + V((0.028, -0.103, 0.025))
oval(bubble, 0.022 * X, 0.01 * Y, 0.022 * Z, amber, w, 21, 12)
ring(bubble + F * 0.006, X * 0.018, Z * 0.018, 0.0028, w, spark)
bead(bubble + F * 0.014 + Z * 0.007 - X * 0.005, 0.0049, w, pearl)
for j in range(4):
    bead(
        bubble + V((0.013 - 0.006 * j, -0.004, -0.032 - 0.011 * j)),
        0.004 - 0.0007 * j,
        w,
        glint,
    )
w = group("Sample")
sample = reader + Z * 0.251
tube(lambda t: reader + Z * (0.297 * t - 0.118), 0.014, w, alloy, 16, 9)
for i in range(3):
    ring(
        reader + Z * (0.109 + i * 0.019),
        X * (0.017 + i * 0.002),
        Y * (0.017 + i * 0.002),
        0.0042,
        w,
        gilt,
    )
oval(sample, 0.094 * X, 0.018 * Y, 0.094 * Z, glass, w, 32, 17, uv(376, 437))
ring(sample, 0.095 * X, 0.095 * Z, 0.0091, w, brass, 49, 8)
ring(sample + F * 0.01, 0.088 * X, 0.088 * Z, 0.003, w, alloy, 43, 6)
for j in range(12):
    a = tau * j / 12
    d = X * cos(a) + Z * sin(a)
    bead(sample + 0.097 * d + F * 0.007, 0.0051, w, pearl)
    if j % 3 == 0:
        arc(
            [sample + d * 0.096, sample + d * 0.128],
            lambda t: 0.011 * (1 - t),
            w,
            brass,
            5,
        )
# The flare is authored at 1/16 scale inside the bulb. It is only seen
# during refraction and the brief inspection on Victory.
w = group("Prism")
for i in range(19):
    a = tau * i / 19
    d = V((cos(a), -0.132 * cos(4 * a), sin(a)))
    length = 0.013 + 0.011 * (i % 3 == 0) + 0.004 * sin(a * 5)
    tube(
        lambda u: lens + (0.003 + u * length) * d,
        lambda u: 0.00035 * (1 - u),
        w,
        spark,
        6,
        5,
    )
    ring(lens + 0.014 * d, 0.00042 * X, 0.00042 * Z, 0.00009, w, glint, 8, 4)
for r in [0.0126, 0.0139]:
    ring(lens, X * r, Z * r, 0.000111, w, spark, 64, 4)
for j in range(4):
    a = j * tau / 4
    d = X * cos(a) + Z * sin(a)
    ring(lens + d * 0.016, 0.00148 * X, 0.00148 * Z, 0.000105, w, glint, 20, 4)
    bead(lens + d * 0.016, 0.00035, w, spark)
mesh.finish("The flaw Elva kept")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 90, b / 90, c / 90, d / 90)

    step = float(name == "Move")
    gather = cue(3, 20, 28, 48)
    focus = cue(11, 29, 37, 51)
    cast = cue(32, 48, 48, 78)
    settle = cue(47, 61, 69, 88)
    gleam = cue(38, 48, 48, 58)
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
            + 0.095 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.061 * gather - 0.169 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.063 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.061 * cast
            - 0.093 * hit
            - 0.173 * kneel,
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
    key(
        "Apron",
        Q(
            X,
            -max(0, (clearance - 0.086) * 1.749)
            - 0.022 * sin(p)
            - 0.047 * cast
            - 0.052 * hit,
        ),
    )
    key(
        "Samples",
        Q(Y, 0.087 * breath + 0.17 * focus - 0.129 * cast + 0.098 * kneel)
        @ Q(X, -0.139 * step - 0.208 * hit),
    )
    turn = Q(
        Z,
        0.054 * breath
        + 0.148 * step * sin(p)
        + 0.257 * gather
        - 0.378 * cast
        - 0.314 * hit
        + 0.185 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.227 * cast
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
            0.048
            - 0.162 * breath
            - 0.27 * gather
            + 0.32 * cast
            - 0.258 * hit
            + 0.238 * examine
            - 0.496 * exchange,
        )
        @ Q(
            X,
            -0.073
            + 0.035 * sin(2 * p)
            + 0.037 * gather
            - 0.177 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            + 0.073 * examine
            + 0.511 * bow,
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
                    + 0.081 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, 0.041 + 0.033 * cos(phase) + 0.115 * step + 0.124 * cast),
        )
        key(
            f"Braid.{s}",
            Q(
                X,
                0.071
                + 0.076 * sin(phase)
                + 0.129 * step
                + 0.156 * cast
                + 0.147 * hit
                + 0.108 * kneel,
            )
            @ Q(Y, s * (0.056 * cos(p) + 0.15 * focus - 0.21 * settle)),
        )
        key(
            f"Tip.{s}",
            Q(
                X,
                0.092 * cos(2 * phase)
                + 0.18 * step
                + 0.218 * cast
                - 0.196 * settle
                + 0.221 * hit,
            )
            @ Q(Y, 0.143 * sin(phase) + 0.21 * focus + 0.19 * hit),
        )
        key(
            f"Star.{s}",
            Q(
                X,
                0.096 * sin(phase)
                + 0.143 * step
                - 0.296 * cast
                + 0.19 * focus
                + 0.246 * hit
                - 0.273 * bow,
            )
            @ Q(Y, -s * (0.038 + 0.061 * cos(2 * phase) + 0.169 * cast)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.016 * breath
                    + 0.21 * gather
                    - 0.242 * cast
                    + 0.062 * hit
                    + 0.123 * examine
                    + 0.077 * exchange
                    - 0.151 * bow,
                    0.053 * step * cos(p)
                    - 0.154 * gather
                    - 0.132 * focus
                    + 0.061 * cast
                    - 0.106 * hit
                    - 0.136 * examine
                    - 0.212 * bow,
                    0.03 * cos(p)
                    + 0.114 * step
                    + 0.207 * gather
                    + 0.146 * focus
                    + 0.302 * cast
                    + 0.167 * hit
                    + 0.164 * examine
                    + 0.219 * exchange
                    - 0.161 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    0.093 * breath
                    + 0.219 * focus
                    - 0.171 * cast
                    - 0.258 * hit
                    + 0.237 * examine
                    + 0.298 * exchange,
                )
                @ Q(Z, 0.143 * breath + 0.157 * focus - 0.786 * cast + 0.31 * exchange)
                @ Q(X, 0.116 * cos(p) + 0.087 * focus - 0.171 * hit + 0.489 * bow)
            )
        else:
            move = V(
                (
                    0.026 * breath
                    + 0.136 * focus
                    - 0.368 * cast
                    + 0.063 * hit
                    - 0.161 * examine
                    + 0.389 * exchange
                    + 0.076 * kneel,
                    -0.049 * step * cos(p)
                    - 0.061 * focus
                    - 0.54 * cast
                    - 0.11 * hit
                    - 0.127 * settle
                    - 0.158 * examine
                    - 0.162 * bow,
                    0.018 * sin(p)
                    + 0.061 * step
                    + 0.208 * gather
                    + 0.335 * focus
                    + 0.445 * cast
                    + 0.142 * settle
                    + 0.112 * hit
                    + 0.228 * examine
                    - 0.171 * exchange
                    - 0.13 * bow,
                )
            )
            rotation = (
                Q(Z, -0.281 * cast)
                @ Q(
                    Y,
                    -0.051
                    + 0.109 * breath
                    - 0.334 * focus
                    - 0.353 * cast
                    + 0.189 * hit
                    - 0.274 * examine
                    + 0.137 * exchange,
                )
                @ Q(
                    X,
                    0.097
                    + 0.049 * sin(phase)
                    - 0.543 * focus
                    + 1.338 * cast
                    + 0.487 * hit
                    + 0.264 * settle
                    - 0.104 * examine
                    + 0.457 * exchange
                    + 0.783 * bow,
                )
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.89 + Y * 0.171 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    twist = Q(
        stem,
        0.187 * breath + 0.39 * focus - 0.436 * cast + 0.229 * hit - 0.273 * examine,
    )
    key("Lens", twist)
    key(
        "Bubble",
        Q(
            Y,
            0.47 * sin(p) + 1.044 * focus - 1.404 * cast + 0.78 * hit - 0.9 * exchange,
        ),
    )
    key(
        "Sample",
        Q(
            Z,
            0.123 * sin(p)
            + 0.49 * focus
            - 0.233 * cast
            + 0.16 * hit
            - 0.749 * exchange,
        ),
    )
    key(
        "Prism",
        (rotation @ twist).inverted()
        @ Q(Z, -0.23 * cast)
        @ Q(
            Y,
            0.094 * breath
            + 0.791 * focus
            - 1.31 * cast
            + 0.836 * exchange
            + 0.792 * gleam,
        ),
    )
    flare = rig.pose.bones["Prism"]
    flare.scale = (1 + 15 * gleam + 8 * exchange,) * 3
    flare.keyframe_insert("scale", frame=round(t * counts[name]))


counts = dict(Idle=108, Move=46, Attack=90, Hit=26, Victory=100, Yield=78)
bake(rig, tuple(counts.values()), pose)
