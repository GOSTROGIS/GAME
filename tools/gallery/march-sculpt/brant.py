"""Brant Glasswick • Cold glass cutter. Blender 4.3 -- model.glb."""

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
    "Brant Glasswick", bpy.data.armatures.new("Ember Gate")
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
rng = random.Random(4277)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.038, 1.85))
case = V((0, -0.451, 1.267))
pivot = case + V((0, 0.089, 0.034))
wheel = case + V((0, -0.055, 0.023))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Apron", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
joint("Box", case, case + 0.19 * X, "Root")
joint("Lid", pivot, pivot + 0.154 * Z, "Box")
joint("Axle", wheel, wheel + 0.062 * Z, "Box")
joint("Wheel", wheel + 0.062 * Z, wheel + 0.113 * Z, "Axle")
joint("Reflection", wheel, wheel + F * 0.19, "Root")
joint("Glint", wheel, wheel + Z * 0.055, "Root")
joint("Tie", head + 0.139 * F, head - 0.166 * Z, "Chest")
tails = [
    V(p)
    for p in [
        (0, 0.138, 1.106),
        (-0.093, 0.332, 0.973),
        (-0.198, 0.461, 0.781),
        (-0.282, 0.501, 0.58),
        (-0.412, 0.519, 0.392),
    ]
]
for i in range(4):
    joint(f"Tail.{i}", tails[i], tails[i + 1], "Root" if not i else f"Tail.{i-1}")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.107, 0, 1.05))
    knee = V((s * 0.136, -0.047, 0.578))
    ankle = V((s * 0.148, 0.014 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.224, 0, 1.662))
    elbow = V((s * 0.312, -0.086, 1.309))
    wrist = V((s * 0.197, -0.403, 1.245))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Box")
    ear = head + V((s * 0.096, 0.017, 0.213))
    joint(f"Ear.{s}", ear, ear + 0.1 * Z, "Head")
mesh.sculpt()
panel = mesh.front = paint(
    "Ember Gate • summer coat",
    Path(__file__).resolve().parents[3]
    / "site/factions/pelt_court/brant_glasswick.png",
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
nose = finish("Black glass", (0.014, 0.009, 0.007), 0.11, 0.24)
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Malt", (0.093, 0.038, 0.007), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
velvet = finish("Madder lake", (0.089, 0.006, 0.004))
wine = finish("Burgundy", (0.041, 0.003, 0.003))
sage = finish("Mourning scarf", (0.021, 0.03, 0.026))
wood = finish("Walnut", (0.063, 0.025, 0.008))
silver = finish("Silver foil", (0.527, 0.421, 0.305), 0.78, 0.23)
glass = finish("Cut crown", (0.457, 0.721, 0.738), 0.47, 0.179, 0.26)
ray = finish("Daystar", (0.987, 0.748, 0.44), 0, 0.36, 2.312)


def uv(x, y):
    return (x / 680, 1 - y / 1020)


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


def brush(p, d, r, w, x, y, n=5):
    tube(
        lambda t: p + t * d + Z * r * 0.624 * sin(t * pi),
        lambda t: r * (1.009 - t**1.06),
        w,
        panel,
        n,
        4,
        sampled(x, y, 11, 22),
    )


skull = group("Head")
torso = group("Chest")


# Double coat. A pale cheek ruff follows the zygomatic arch. Over it the
# darker guard hairs run out from the brow and end just behind each ear.
def fox(u, a):
    z, x, y, d = profile(
        [
            (-0.008, 0.019, 0.039, 0.042),
            (0.023, 0.104, 0.096, 0.033),
            (0.064, 0.148, 0.119, 0.014),
            (0.108, 0.139, 0.126, 0.009),
            (0.154, 0.128, 0.128, 0),
            (0.198, 0.119, 0.111, -0.001),
            (0.245, 0.082, 0.08, -0.008),
            (0.263, 0.003, 0.009, 0),
        ],
        u,
    )
    c = cos(a)
    cheek = 0.014 * exp(-(((z - 0.085) / 0.039) ** 2))
    socket = 0.009 * exp(
        -(((z - 0.136) / 0.025) ** 2) - ((abs(sin(a)) - 0.48) / 0.19) ** 2
    )
    return head + X * sin(a) * (x + cheek * c * c) + Z * z + F * (d + y * c - socket)


def skullmap(u, v):
    a = tau * v
    return fox(u, a), skull, uv(294 + 37 * sin(a), 145 - u * 87 - 12 * cos(a))


grid(38, 54, skullmap, panel)
for i in range(690):
    a = rand(-pi, pi)
    u = rand(0.073, 0.936)
    if u < 0.66 and abs(a) < 0.795:
        continue
    q = fox(u, a)
    d = sin(a) * X - cos(a) * Y
    brush(
        q - 0.0041 * d,
        d * rand(0.005, 0.016) + Y * 0.026 + Z * (u - 0.48) * 0.018,
        rand(0.0029, 0.0067),
        skull,
        rand(248, 281),
        rand(61, 102),
    )


# Long, slightly dished muzzle with a pair of separate whisker pads.
def muzzle(u, v):
    a = tau * v
    d, z, x, r = profile(
        [
            (0.058, 0.078, 0.083, 0.067),
            (0.124, 0.086, 0.057, 0.058),
            (0.169, 0.074, 0.041, 0.042),
            (0.215, 0.069, 0.034, 0.027),
            (0.23, 0.072, 0.02, 0.016),
        ],
        u,
    )
    return (
        head + d * F + z * Z + x * cos(a) * X + r * sin(a) * Z,
        skull,
        uv(315 + 12 * cos(a), 81 + 27 * u - 9 * sin(a)),
    )


grid(21, 32, muzzle, panel)
textile(
    head + 0.158 * F + 0.041 * Z, 0.054 * X, 0.079 * Y, 0.026 * Z, skull, (287, 124)
)
for s in sides:

    def H(x, d, z):
        return head + s * x * X + d * F + z * Z

    textile(H(0.024, 0.192, 0.061), 0.032 * X, 0.041 * Y, 0.026 * Z, skull, (309, 125))
    arc(
        [
            H(0.001, 0.232, 0.057),
            H(0.031, 0.223, 0.04),
            H(0.052, 0.19, 0.043),
            H(0.055, 0.161, 0.043),
            H(0.065, 0.127, 0.046),
        ],
        lambda t: 0.0021 * sin(t * pi) ** 0.45,
        skull,
        sable,
    )
    # Tear ducts, amber irises, eyelid edges and the dark track in the register.
    p = H(0.059, 0.103, 0.137)
    d = (s * 0.447 * X + F).normalized()
    b = Z.cross(d) * s
    oval(p, 0.031 * b, 0.015 * d, 0.021 * Z, sable, skull, 20, 12)
    oval(p + 0.006 * d, 0.026 * b, 0.014 * d, 0.015 * Z, eye, skull, 20, 12)
    oval(
        p + 0.018 * d - 0.003 * b, 0.012 * b, 0.006 * d, 0.012 * Z, amber, skull, 18, 11
    )
    oval(p + 0.023 * d - 0.003 * b, 0.006 * b, 0.003 * d, 0.009 * Z, jet, skull, 18, 11)
    bead(p + 0.027 * d - 0.007 * b + 0.005 * Z, 0.0035, skull, pearl)
    for j in [-1, 1]:
        tube(
            lambda t: p
            + b * (0.063 * t - 0.031)
            + Z * (j * 0.017 * sin(t * pi) + 0.006 * (t - 0.5))
            + d * (0.013 + 0.008 * sin(pi * t)),
            lambda t: (0.004 if j > 0 else 0.0025) * (0.23 + sin(pi * t)),
            skull,
            umber,
            14,
        )
    arc(
        [
            H(0.026, 0.129, 0.157),
            H(0.056, 0.125, 0.171),
            H(0.101, 0.084, 0.167),
            H(0.128, 0.028, 0.148),
        ],
        lambda t: 0.01 * sin(t * pi) ** 0.5,
        skull,
        panel,
        14,
        7,
        sampled(262, 63, 14, 19),
    )
    if s < 0:
        arc(
            [
                H(0.066, 0.126, 0.128),
                H(0.071, 0.128, 0.112),
                H(0.072, 0.127, 0.094),
                H(0.078, 0.123, 0.075),
                H(0.079, 0.114, 0.053),
            ],
            lambda t: 0.001 + 0.007 * (1 - t) ** 0.57,
            skull,
            tear,
            17,
        )
        oval(H(0.072, 0.129, 0.101), 0.004 * X, 0.004 * Y, 0.009 * Z, tear, skull)
        bead(H(0.072, 0.134, 0.107), 0.0018, skull, shine)
    for j in range(13):
        p = H(0.044, 0.171 + rand(-0.003, 0.024), rand(0.052, 0.078))
        arc(
            [
                p,
                p + s * 0.049 * X + F * 0.01 + Z * 0.005,
                p
                + s * rand(0.07, 0.13) * X
                + F * rand(-0.034, 0.056)
                - Z * rand(0.005, 0.042),
            ],
            lambda t: 0.00074 * (1.02 - t),
            skull,
            whisker,
            8,
            4,
        )
        bead(p, 0.0016, skull, umber)
    for j in range(143):
        u = rand(0.026, 0.106)
        x = rand(0.068, 0.132)
        y = 0.011 + 0.118 * sqrt(1 - (x / 0.151) ** 2)
        brush(
            H(x, y, u),
            s * X * rand(0.012, 0.033) + Y * 0.027 - Z * rand(0.011, 0.022),
            rand(0.003, 0.006),
            skull,
            rand(238, 275),
            rand(98, 119),
        )
    # Concave pinna folds over at the narrow tip.
    w = group(f"Ear.{s}")

    def ear(u, v):
        width = (
            0.064
            * (0.331 + 0.732 * sin(2.076 * u) ** 0.44)
            * (1 - u * 0.357)
            * sqrt(max(0, 1 - u * u))
        )
        q = (v - 0.5) * 2
        x = 0.08 + 0.048 * u + width * q
        z = 0.155 + 0.158 * u + 0.011 * q * (1 - u)
        y = (
            0.005
            - 0.024 * u
            + 0.041 * q * q * (1 - u * u)
            - 0.014 * sin(u * pi)
            + 0.017 * sin(pi * u) * q
        )
        return H(x, y, z)

    grid(
        22,
        19,
        lambda u, v: (ear(u, v), w, uv(259 + 32 * v - 7 * u, 67 - 52 * u)),
        panel,
        s > 0,
    )
    grid(
        22,
        19,
        lambda u, v: (
            ear(u, v) + Y * (0.054 - 0.011 * u) * sin(v * pi) * (1 - u * u),
            w,
            uv(269 + 21 * v, 77 - 33 * u),
        ),
        panel,
        s < 0,
    )
    for v in [0, 1]:
        tube(
            lambda t: ear(t, v),
            lambda t: 0.012 * (1.02 - t * t),
            w,
            panel,
            16,
            7,
            sampled(249, 53, 19, 42),
        )
    for j in range(84):
        u = rand(0.041, 0.967)
        v = rand(0.01, 0.2) if j % 2 else rand(0.8, 0.99)
        brush(
            ear(u, v),
            Z * 0.016 + X * s * (0.5 - v) * 0.036 + F * 0.007,
            0.0052,
            w,
            rand(248, 273),
            rand(77, 114),
        )
oval(head + 0.226 * F + 0.078 * Z, 0.027 * X, 0.019 * Y, 0.018 * Z, nose, skull, 21, 13)
for s in sides:
    oval(
        head + 0.242 * F + 0.079 * Z + 0.013 * s * X,
        0.008 * X,
        0.004 * Y,
        0.004 * Z,
        sable,
        skull,
    )
arc(
    [
        head + 0.245 * F + 0.079 * Z,
        head + 0.238 * F + 0.064 * Z,
        head + 0.231 * F + 0.053 * Z,
    ],
    0.002,
    skull,
    sable,
)


# A continuous tail skin with blended bends and tapering guard hairs.
def tail(u, v):
    c = path(tails, u)
    a = (path(tails, min(1, u + 0.001)) - path(tails, max(0, u - 0.001))).normalized()
    b = a.cross(X).normalized()
    d = b * cos(tau * v) + a.cross(b) * sin(tau * v)
    r = 0.065 * (1 - u) + 0.087 * sin(pi * u) ** 0.79
    return c + r * d, d, a


def tw(u):
    f = min(3, max(0, 4 * u - 0.51))
    i = min(2, int(f))
    return mix(f"Tail.{i}", f"Tail.{i+1}", ease(f - i))


grid(
    36,
    19,
    lambda u, v: (
        tail(u, v)[0],
        tw(u),
        uv(151 + 27 * sin(tau * v) - 28 * u, 592 + 139 * u),
    ),
    panel,
)
for i in range(700):
    u = rand(0.018, 0.985)
    p, d, a = tail(u, rand(0, 1))
    brush(
        p - 0.008 * d,
        rand(0.043, 0.115) * a + rand(0.012, 0.041) * d,
        rand(0.007, 0.015),
        tw(u),
        rand(139, 162) - 24 * u,
        577 + 150 * u,
    )


# Worn hide, linen and the leather work apron. Sample cloth, suede and
# metal separately to avoid transferring the silhouette onto the garment.
def coatpoint(u, a):
    x, d, z = profile(
        [
            (0.272, 0.211, 1.005),
            (0.228, 0.176, 1.123),
            (0.201, 0.156, 1.255),
            (0.219, 0.179, 1.455),
            (0.251, 0.174, 1.634),
            (0.221, 0.143, 1.694),
            (0.125, 0.112, 1.767),
            (0.118, 0.117, 1.849),
        ],
        u,
    )
    tuck = (
        0.008
        * (0.62 + 0.38 * cos(3 * pi * u))
        * (sin(19 * a + 3 * u) + 0.436 * sin(33 * a - 6 * u))
    )
    return (
        X * (x + tuck) * sin(a)
        + F * (d + tuck) * cos(a)
        + Z * (z + 0.008 * sin(7 * a) * (1 - u))
    )


def cw(u):
    return mix("Root", "Chest", ease((u - 0.121) * 3.4))


grid(
    41,
    69,
    lambda u, v: (
        coatpoint(u, tau * v),
        cw(u),
        uv(229 + 26 * sin(tau * v), 364 - 133 * u),
    ),
    panel,
)
for u in [0.015, 0.873, 0.964, 0.995]:
    tube(lambda t: coatpoint(u, tau * t), 0.005, cw(u), leather, 47)
for s in sides:
    a = s * 0.153
    tube(lambda u: coatpoint(u, a), 0.0036, cw, leather, 22)
    for i in range(6):
        u = 0.62 + 0.051 * i
        bead(coatpoint(u, a), 0.009, cw(u), brass)
    # The tie is cinched below the chin.
    for i in range(3):
        ring(
            V((0, -0.007, 1.805 + 0.017 * i)),
            0.113 * X,
            0.117 * Y - 0.016 * s * Z,
            0.019,
            torso,
            sage,
            32,
        )
    p = V((0, -0.139, 1.781))
    oval(p, 0.038 * X, 0.028 * Y, 0.032 * Z, sage, torso)
    arc(
        [
            p,
            p + 0.022 * s * X - 0.042 * Y - 0.077 * Z,
            p + 0.038 * s * X - 0.059 * Y - 0.171 * Z,
        ],
        lambda t: 0.018 + 0.012 * sin(pi * t),
        group("Tie"),
        sage,
        14,
    )
    for j in range(3):
        arc(
            [
                p + 0.009 * F,
                p + (0.021 * s + 0.009 * (j - 1)) * X - 0.068 * Y - 0.081 * Z,
                p + 0.039 * s * X - 0.071 * Y - 0.167 * Z,
            ],
            0.002,
            group("Tie"),
            umber,
        )


def apron(u, v):
    q = 2 * v - 1
    x, d, z = profile(
        [
            (0.246, 0.258, 0.622),
            (0.235, 0.23, 0.835),
            (0.228, 0.239, 1.032),
            (0.201, 0.202, 1.152),
            (0.191, 0.166, 1.262),
            (0.164, 0.182, 1.429),
            (0.124, 0.184, 1.606),
        ],
        u,
    )
    r = 0.004 * sin(18 * v + 4 * u) + 0.004 * cos(37 * v - 8 * u)
    return (
        X * q * x
        + F * (d + 0.011 + r - (0.035 + 0.044 * u) * q * q)
        + Z * (z + 0.009 * sin(9 * v) * (1 - u) ** 4)
    )


def aw(u):
    return mix("Apron", "Chest", ease((u - 0.49) * 3.7))


grid(
    43,
    43,
    lambda u, v: (
        apron(u, v),
        aw(u),
        uv(267 + 139 * v, 692 - 148 * u if u < 0.46 else 606 - 37 * (u - 0.46)),
    ),
    panel,
)
# Use uninterrupted grain, away from the hands and box in the painting.
for s in sides:
    i = (s + 1) / 2
    tube(lambda t: apron(t, i), 0.0048, aw, leather, 28)
    stitch(lambda t: apron(t, i - 0.021 * s) + 0.003 * F, aw, floss, 52)
    line = [
        apron(1, 0.5 + s * 0.378),
        V((s * 0.123, -0.176, 1.66)),
        V((s * 0.145, -0.119, 1.725)),
        V((s * 0.152, -0.022, 1.737)),
        V((s * 0.149, 0.109, 1.708)),
        V((s * 0.106, 0.161, 1.434)),
        V((s * 0.025, 0.162, 1.262)),
    ]

    def strap(t, q):
        return path(line, t) + q * 0.021 * X

    grid(
        31,
        6,
        lambda t, v: (strap(t, 2 * v - 1), torso, uv(276 + 17 * v, 189 + 50 * t)),
        panel,
    )
    for j in [-1, 1]:
        tube(lambda t: strap(t, j), 0.003, torso, leather, 25)
    p = strap(0.134, 0) + F * 0.009
    ring(p, 0.026 * X, 0.026 * Z, 0.005, torso, brass, 12)
    arc([p - 0.023 * Z, p + 0.007 * Z + 0.006 * F], 0.003, torso, brass)
    for j in [0.016, 0.071, 0.208]:
        bead(strap(j, 0) + 0.005 * F, 0.006, torso, brass)


# The back harness is riveted into a broad waist strap.
def belt(t, u):
    return 0.209 * X * sin(t * tau) + 0.174 * Y * cos(t * tau) + Z * (1.236 + 0.06 * u)


grid(44, 6, lambda t, u: (belt(t, u), torso, uv(286 + 16 * u, 494 + 39 * t)), panel)
for j in [0, 1]:
    tube(lambda t: belt(t, j), 0.003, torso, leather, 42)
ring(V((0, 0.179, 1.264)), 0.035 * X, 0.031 * Z, 0.005, torso, brass)
for s in sides:
    bead(V((s * 0.025, 0.181, 1.26)), 0.007, torso, brass)
for u in [0, 1]:
    tube(lambda t: apron(u, t), 0.004, aw(u), leather, 39)
    stitch(lambda t: apron(u * 0.982 + 0.009, t) + 0.004 * F, aw(u), floss, 28)


def pocket(u, v):
    return apron(0.316 + 0.17 * u, 0.206 + 0.588 * v) + F * (
        0.006 + 0.017 * sin(pi * v) * u
    )


grid(
    14,
    24,
    lambda u, v: (pocket(u, v), group("Apron"), uv(267 + 115 * v, 567 - 61 * u)),
    panel,
)
for j in [0, 1]:
    for fn in [lambda t: pocket(j, t), lambda t: pocket(t, j)]:
        tube(fn, 0.0029, group("Apron"), leather, 19)
        stitch(lambda t: fn(t) + 0.003 * F, group("Apron"), floss, 17)
    bead(pocket(0.968, 0.021 + 0.958 * j) + 0.003 * F, 0.0064, group("Apron"), brass)


# An articulated sleeve uses a single surface across the bend.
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
    n = f"Thigh.{s}"
    l = f"Shin.{s}"
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a + 0.07 * Z,
        k,
        h,
        n,
        l,
        [0.109, 0.125, 0.118, 0.104, 0.089, 0.087, 0.055, 0.05, 0.046],
        lambda u, v: uv(
            223 + 12 * sin(tau * v), 726 + 74 * u if u < 0.6 else 817 + 87 * (u - 0.6)
        ),
    )
    for i in [0.512, 0.623, 0.917]:
        tube(lambda t: leg(i, t), 0.006, lw(i), leather, 26)
    p = leg(0.601, 0.73 if s < 0 else 0.27)
    for j in [-1, 1]:
        arc(
            [p, p + 0.045 * j * X + 0.009 * F, p + 0.04 * j * X + 0.02 * F - 0.069 * Z],
            lambda t: 0.01 * (1.01 - t * 0.79),
            lw(0.601),
            panel,
            8,
            6,
            sampled(235, 784, 13, 22),
        )
    textile(
        h - 0.046 * Y - 0.049 * Z,
        0.056 * X,
        0.102 * Y + 0.027 * Z,
        0.049 * Z,
        shoe,
        (228, 964),
    )
    textile(h - 0.012 * Z, 0.049 * X, 0.054 * Y, 0.072 * Z, shoe, (220, 925))
    for j in range(33):
        t = rand(-1.94, 1.94)
        p = h + F * 0.053 * cos(t) + X * 0.044 * sin(t) - Z * 0.033
        brush(p, F * 0.067 + X * sin(t) * 0.009 - Z * 0.03, 0.008, shoe, 217, 937)
    for j in range(4):
        p = h + (j - 1.5) * 0.028 * X + (0.137 - 0.011 * abs(j - 1.5)) * F - 0.081 * Z
        textile(p, 0.019 * X, 0.048 * Y, 0.02986 * Z, shoe, (220, 964), 12, 10)
        arc(
            [p + 0.039 * F, p + 0.056 * F - 0.009 * Z, p + 0.058 * F - 0.022 * Z],
            lambda t: 0.006 * (1.02 - t),
            shoe,
            ink,
            6,
        )
    a, k, h = arms[s]
    n = f"Arm.{s}"
    l = f"Forearm.{s}"
    sleeve, sw = limb(
        a + 0.024 * Z,
        k,
        h,
        n,
        l,
        [0.094, 0.095, 0.086, 0.081, 0.099, 0.083, 0.075, 0.078, 0.087],
        lambda u, v: uv(197 + 25 * sin(tau * v), 239 + 145 * u),
    )
    textile(a, 0.103 * X, 0.114 * Y, 0.093 * Z, group(n), (214, 231))
    textile(a - 0.057 * X * s, 0.104 * X, 0.119 * Y, 0.078 * Z, torso, (217, 234))
    arc([a + 0.11 * Y, a + 0.086 * Z, a - 0.11 * Y], 0.0043, group(n), leather, 17)
    for j in [0.141, 0.704]:
        tube(lambda t: sleeve(j, t), 0.005, sw(j), leather, 28)
    d = (h - k).normalized()
    b = d.cross(Z).normalized()
    c = d.cross(b)

    def cuff(u, t):
        return (
            h
            - (0.151 - 0.167 * u) * d
            + (0.094 + 0.006 * cos(tau * u)) * (b * cos(t * tau) + c * sin(t * tau))
        )

    grid(
        16,
        32,
        lambda u, v: (cuff(u, v), group(l), uv(245 + 19 * cos(tau * v), 391 + 45 * u)),
        panel,
    )
    oval(h + d * 0.01, 0.093 * b, 0.092 * c, 0.008 * d, wine, group(l), 22, 8)
    for j in [0.021, 0.856, 0.973]:
        tube(lambda t: cuff(j, t), 0.004, group(l), wine, 27)
    for j in range(9):
        tube(
            lambda t: cuff(
                0.44 + 0.172 * cos(tau * t), (j + 0.5 + 0.268 * sin(tau * t)) / 9
            ),
            0.0023,
            group(l),
            copper,
            14,
            5,
        )
        bead(cuff(0.44, (j + 0.5) / 9), 0.0048, group(l), brass)
    # Palms cup the lower corners, thumbs curl over the rim.
    w = group(f"Hand.{s}")
    textile(h + 0.047 * F - 0.012 * Z, 0.061 * X, 0.084 * Y, 0.054 * Z, w, (312, 418))
    for j in range(4):
        p = h + F * (0.033 + j * 0.022) - Z * (0.029 - 0.004 * j)
        arc(
            [
                p,
                p - 0.043 * s * X - 0.017 * Z + 0.024 * F,
                p - 0.101 * s * X - 0.013 * Z + 0.034 * F,
                p - 0.119 * s * X + 0.029 * F,
            ],
            lambda t: 0.015 * (1.13 - 0.46 * t),
            w,
            panel,
            11,
            7,
            sampled(304, 405, 15, 18),
        )
        bead(p - 0.119 * s * X + 0.029 * F, 0.006, w, umber)
    arc(
        [
            h + 0.014 * Z,
            h + 0.048 * F + 0.039 * Z,
            h + 0.096 * F + 0.041 * Z,
            h + 0.111 * F + 0.034 * Z - 0.044 * s * X,
        ],
        lambda t: 0.023 * (1.17 - 0.55 * t),
        w,
        panel,
        13,
        8,
        sampled(302, 409, 11, 16),
    )
# Inlaid walnut travelling case. The insert pivots around an axle at the
# front of the cavity. A separate back hinge supports the padded cover.
tray = group("Box")
lid = group("Lid")
disc = group("Wheel")


def block(c, a, b, d, w, m):
    for r in [-1, 1]:
        for x, y, z in [(a, b, d), (b, d, a), (d, a, b)]:
            base = len(mesh.faces)
            grid(
                1,
                1,
                lambda u, v: (c + x * (2 * u - 1) + y * (2 * v - 1) + z * r, w, (u, v)),
                m,
                x.cross(y).dot(z) * r > 0,
            )
            mesh.flat.add(base)


def edging(c, a, b, r, w, m):
    for j in [-1, 1]:
        tube(lambda t: c + j * a + (2 * t - 1) * b, r, w, m, 3)
        tube(lambda t: c + j * b + (2 * t - 1) * a, r, w, m, 3)


block(case - 0.011 * Z, 0.139 * X, 0.092 * Y, 0.026 * Z, tray, wood)
block(case + 0.017 * Z, 0.129 * X, 0.083 * Y, 0.009 * Z, tray, wine)
for i in range(16):
    p = case + X * (i - 7.5) * 0.0158 + Z * (0.021 + 0.007 * abs(i - 7.5) / 8)
    oval(p, 0.012 * X, 0.084 * Y, 0.008 * Z, velvet, tray, 14, 7)
for j in [-1, 1]:
    block(case + 0.089 * j * Y, 0.14 * X, 0.005 * Y, 0.034 * Z, tray, wood)
    block(case + 0.135 * j * X, 0.005 * X, 0.092 * Y, 0.034 * Z, tray, wood)
    edging(case + 0.034 * j * Z, 0.139 * X, 0.093 * Y, 0.003, tray, brass)
    for k in [-1, 1]:
        p = case + 0.137 * j * X + 0.092 * k * Y
        arc([p - 0.023 * j * X, p, p - 0.023 * k * Y], 0.005, tray, copper, 8)
    p = pivot + 0.085 * j * X
    oval(p, 0.038 * X, 0.008 * Y, 0.008 * Z, brass, tray)
cover = pivot + 0.092 * Z
block(cover, 0.14 * X, 0.009 * Y, 0.092 * Z, lid, wood)
block(cover + 0.009 * F, 0.127 * X, 0.004 * Y, 0.079 * Z, lid, wine)
for j in range(11):
    oval(
        cover + F * 0.012 + X * (j - 5) * 0.022,
        0.016 * X,
        0.005 * Y,
        0.078 * Z,
        velvet,
        lid,
        12,
        6,
    )
for j in [1, -1]:
    edging(cover + 0.01 * j * F, 0.14 * X, 0.092 * Z, 0.003, lid, brass)
    edging(cover + 0.015 * j * F, 0.126 * X, 0.077 * Z, 0.003, lid, copper)
for p, w in [(case + 0.095 * F, tray), (cover + 0.103 * Z, lid)]:
    block(p, 0.028 * X, 0.004 * Y, 0.013 * Z, w, brass)
    block(p + 0.005 * F, 0.005 * X, 0.002 * Y, 0.008 * Z, w, ink)
    for j in [-1, 1]:
        bead(p + 0.005 * F + j * 0.019 * X, 0.0027, w, bronze)
# Fluted crown with alternating facets and a pierced hub.
hub = wheel + 0.062 * Z


def spoke(a):
    return X * cos(a) + Z * sin(a)


for j in range(20):
    a = j * tau / 20
    p = hub + 0.025 * spoke(a)
    arc([p, hub + 0.062 * spoke(a + 0.06)], 0.0017, disc, brass, 4, 5)
    for side in [-1, 1]:
        start = len(mesh.faces)

        def facet(u, v):
            x = (j + u) * tau / 20
            r = 0.014 + 0.049 * v + 0.003 * cos(tau * u) * v
            cut = 0.004 + 0.006 * sin(pi * v) + 0.004 * sin(pi * u)
            return hub + r * spoke(x + 0.049 * v) + F * side * cut, disc, (u, v)

        grid(3, 3, facet, [silver, glass, brass, silver][j % 4], side < 0)
        mesh.flat.update(range(start, len(mesh.faces)))
    bead(hub + 0.064 * spoke(a + 0.049), 0.0035, disc, pearl)
for r in [0.016, 0.041, 0.063]:
    for s in sides:
        ring(hub + 0.011 * s * F, r * X, r * Z, 0.0017, disc, brass, 40, 5)
oval(hub, 0.014 * X, 0.021 * Y, 0.014 * Z, tear, disc, 16, 11)
for s in sides:
    oval(hub + 0.019 * F * s, 0.006 * X, 0.006 * Y, 0.006 * Z, ray, disc)
# Three filaments connect the cut facets to a travelling star of light.
for i in range(3):
    tube(
        lambda t: wheel + t * F + 0.018 * spoke(8 * t + i * tau / 3) * sin(pi * t),
        lambda t: 0.002 + 0.0024 * sin(pi * t),
        group("Reflection"),
        ray if not i else glass,
        28,
        5,
    )
for j in range(8):
    a = j * tau / 8
    tube(
        lambda t: wheel + spoke(a) * t * (0.151 if j % 2 == 0 else 0.068),
        lambda t: 0.014 * (1.004 - t) ** 2,
        group("Glint"),
        ray,
        7,
        5,
    )
oval(wheel, 0.039 * X, 0.058 * Y, 0.039 * Z, ray, group("Glint"))
mesh.finish("Brant Glasswick")
print(len(mesh.faces), "quads")
counts = dict(Idle=108, Move=40, Attack=74, Hit=24, Victory=90, Yield=78)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def cue(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    step = float(name == "Move")
    gasp = cue(0, 16, 17, 32)
    lift = cue(15, 34, 41, 62)
    turn = cue(24, 39, 41, 53)
    sink = cue(43, 57, 58, 74)
    hit = beat("Hit", 0, 0.263, 0.28, 0.73)
    echo = beat("Hit", 0.24, 0.68, 0.683, 1)
    trophy = beat("Victory", 0, 0.319, 0.582, 0.944)
    bow = beat("Victory", 0.413, 0.743, 0.748, 1)
    tired = beat("Yield", 0.043, 0.893)
    breath = sin(p)
    offset = V(
        (
            0.012 * breath
            + 0.047 * step * sin(p)
            - 0.042 * gasp
            + 0.037 * turn
            - 0.073 * hit
            + 0.113 * tired,
            -0.015 * breath + 0.042 * gasp - 0.074 * turn + 0.062 * hit - 0.024 * echo,
            -0.012
            - 0.009 * breath
            - 0.025 * gasp
            - 0.014 * turn
            - 0.043 * step
            - 0.023 * step * cos(2 * p)
            - 0.042 * hit
            - 0.054 * echo
            - 0.018 * bow
            - 0.234 * tired,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Apron", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    chest_turn = (
        Q(
            Z,
            0.059 * breath
            + 0.156 * step * sin(p)
            + 0.294 * gasp
            - 0.133 * turn
            + 0.154 * sink
            - 0.334 * hit
            + 0.115 * echo
            + 0.212 * trophy,
        )
        @ Q(
            X,
            0.029 * breath
            + 0.119 * step
            - 0.131 * gasp
            + 0.138 * turn
            - 0.225 * hit
            + 0.119 * echo
            - 0.096 * trophy
            + 0.272 * bow
            + 0.43 * tired,
        )
        @ Q(F, 0.067 * gasp + 0.089 * hit - 0.262 * tired)
    )
    key("Chest", chest_turn)
    key(
        "Head",
        Q(
            Z,
            -0.138 * breath - 0.147 * gasp + 0.11 * turn + 0.193 * hit - 0.374 * trophy,
        )
        @ Q(
            X,
            0.073 * sin(2 * p)
            + 0.232 * gasp
            - 0.169 * turn
            + 0.163 * sink
            - 0.189 * hit
            + 0.175 * echo
            - 0.191 * trophy
            + 0.161 * bow
            + 0.272 * tired,
        ),
    )
    key(
        "Tie",
        Q(F, 0.103 * sin(p) + 0.17 * step * sin(2 * p) + 0.24 * hit)
        @ Q(X, 0.249 * tired + 0.085 * turn),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                X,
                0.135 * sin(2 * p + s * 0.27)
                + 0.179 * step
                + 0.352 * gasp
                - 0.152 * turn
                + 0.377 * hit
                + 0.229 * tired,
            )
            @ Q(Y, s * (0.076 * breath + 0.121 * hit + 0.381 * tired)),
        )
    for i in range(4):
        key(
            f"Tail.{i}",
            Q(
                Z,
                0.137 * sin(p - i * 0.42)
                + 0.123 * step * sin(2 * p - i * 0.4)
                + 0.147 * gasp
                - 0.103 * turn
                + 0.188 * hit
                - 0.073 * tired,
            )
            @ Q(
                X,
                0.041 * sin(p - i * 0.44)
                + 0.054 * step
                + 0.094 * turn
                + 0.047 * trophy
                + 0.079 * tired,
            ),
        )
    # Both palms are rigidly attached to the same tray. Solve their elbow
    # paths against the posed shoulder sockets, never stretching the sleeve.
    orient = (
        Q(
            Z,
            0.073 * breath
            + 0.114 * step * sin(p)
            + 0.272 * gasp
            - 0.031 * turn
            - 0.231 * hit
            + 0.21 * trophy,
        )
        @ Q(
            X,
            -0.031 * breath
            - 0.221 * gasp
            - 0.116 * lift
            + 0.269 * hit
            - 0.137 * trophy
            + 0.229 * tired,
        )
        @ Q(F, 0.047 * sin(p) + 0.111 * hit - 0.247 * tired)
    )
    shift = V(
        (
            0.014 * breath + 0.122 * gasp - 0.042 * turn - 0.066 * hit + 0.128 * tired,
            0.011 * breath + 0.032 * gasp - 0.106 * lift + 0.051 * hit - 0.087 * tired,
            0.023 * breath
            - 0.012 * step * cos(2 * p)
            - 0.065 * gasp
            + 0.304 * lift
            + 0.069 * turn
            - 0.047 * sink
            + 0.053 * hit
            - 0.059 * echo
            + 0.321 * trophy
            - 0.058 * bow
            - 0.089 * tired,
        )
    )
    for s, (a, k, h) in arms.items():
        start = chest + chest_turn @ (a - chest)
        end = case + shift + orient @ (h - case)
        delta = end - start
        shift -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.009
        )
    key("Box", orient, shift)
    for s, (a, k, h) in arms.items():
        start = chest + chest_turn @ (a - chest)
        end = case + shift + orient @ (h - case)
        top, bottom, slide = solve(a, k, h, start, end, X * s * 0.69 + Y * 0.31 - Z)
        assert slide.length < 0.001, (f, name, s, slide)
        key(f"Arm.{s}", chest_turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}")
    # Lid first. The diamond can then move without passing through the lid.
    opening = cue(5, 21, 56, 72) + beat("Victory", 0.02, 0.25, 0.693, 0.943)
    jewel = cue(17, 27, 48, 59) + beat("Victory", 0.19, 0.31, 0.59, 0.77)
    key("Lid", Q(X, (pi / 2) * (1 - opening) - 0.19 * opening))
    axle = Q(X, -pi * 0.5 * (1 - jewel))
    key("Axle", axle)
    spin = tau * (3 * beat("Attack", 25 / 74, 43 / 74) + beat("Victory", 0.29, 0.618))
    key("Wheel", Q(Y, spin))
    # Resolve the glint along the reflection, measured from the posed hub.
    origin = (
        case + shift + offset + orient @ (wheel - case + axle @ (0.062 * Z) + 0.024 * F)
    )
    contact = V((0, -2.48, 1.83))
    ray_length = cue(30, 39, 39, 47)
    glint = cue(28, 38, 40, 47)
    focus = origin.lerp(contact, ray_length)
    for n, q, d, size in [
        (
            "Reflection",
            F.rotation_difference(contact - origin),
            origin,
            (
                max(0.0001, glint),
                max(0.0001, (focus - origin).length),
                max(0.0001, glint),
            ),
        ),
        ("Glint", Q(Y, spin), focus, (0.0001 + glint,) * 3),
    ]:
        key(n, q, d - wheel - offset)
        b = rig.pose.bones[n]
        b.scale = size
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
