"""Rasp Snail · Sahr’s paper mill.
blender -b -t 1 -P raspsnail.py -- /tmp/rasp_snail/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(5339)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/rasp_snail.png"
h.front = scale = paint("Slate mantle", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.394


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Amber eye", (0.724, 0.313, 0.023), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 507, 1 - v / 760


arm = bpy.data.armatures.new("Taken through six sheets")
rig = h.rig = bpy.data.objects.new("Rasp Snail", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13

hide = layer("Pustules", 0.292, 0.151)
oak = layer("Scorched oak", 0.402, 0.218)
vellum = layer("Laid paper", 0.573, 0.043)
rasp = layer("Pewter", 0.309, 0.362)
silver = ink("Radula", (0.512, 0.47, 0.391), 0.258, 0.749)
metal = ink("Aged silver", (0.267, 0.231, 0.21), 0.398, 0.615)
rust = ink("Vermilion edge", (0.318, 0.019, 0.008), 0.445)
wax = ink("Carmine seal", (0.194, 0.009, 0.004), 0.277)
rim = ink("Chitin", (0.113, 0.084, 0.059), 0.341)
wet = ink("Snail slime", (0.312, 0.245, 0.178), 0.196, 0.266, 0.021, 0.541)
spindle = V((0, 0.191, 0.969))
head = V((0, -0.592, 0.411))
mouth = V((0, -0.841, 0.338))
joint("Spindle", spindle, spindle + X * 0.394, "Root")
joint("Head", head, head + F * 0.236, "Root")
joint("Maw", mouth, mouth - Z * 0.093, "Head")
for s in sides:
    p = head + V((s * 0.117, -0.102, 0.149))
    joint(f"Stalk.{s}", p, p + V((s * 0.076, -0.013, 0.25)), "Head")
    joint(
        f"Eye.{s}",
        p + V((s * 0.076, -0.013, 0.25)),
        p + V((s * 0.109, -0.117, 0.397)),
        f"Stalk.{s}",
    )
for i in range(8):
    p = V((0, -0.862 + 0.267 * i, 0.034))
    joint(f"Sole.{i}", p, p + Z * 0.123, "Root")


# Each silver segment is attached to a sample along the tongue so the
# individual rows of enamel remain rigid through the snap and recoil.
def resting(t):
    return V(
        (
            -0.224 * sin(tau * t) * sin(pi * t) ** 0.519,
            -0.735 - 0.931 * t,
            0.319 - 0.234 * ease(t / 0.402) + 0.015 * sin(t * 10),
        )
    )


N = 18
for i in range(N + 1):
    p = resting(i / N)
    joint(f"Rasp.{i}", p, p + F * 0.068, "Root")


def sheet(t):
    return path(
        [
            V(q)
            for q in [
                (0.293, -0.257, 1.062),
                (0.351, -0.302, 0.823),
                (0.482, -0.361, 0.623),
                (0.617, -0.337, 0.422),
                (0.614, -0.409, 0.19),
                (0.588, -0.643, 0.087),
                (0.502, -0.887, 0.079),
                (0.56, -1.106, 0.049),
                (0.614, -1.348, 0.052),
            ]
        ],
        t,
    )


for i in range(10):
    p = sheet(min(i, 4) / 8 if i < 5 else (i - 1) / 8)
    joint(f"Leaf.{i}", p, p + F * 0.133, "Root")
h.sculpt()
face = group("Head")
rotor = group("Spindle")


def weights(prefix, x, n):
    i = max(0, min(n - 1, int(x)))
    return mix(prefix + str(i), prefix + str(i + 1), max(0, min(1, x - i)))


def footweight(t):
    return weights("Sole.", 7 * t, 7)


# Rippling foot, uninterrupted wet rim and underbelly. The upper mantle
# folds over the sole at the sides, exposing the wave travelling below.
def pad(t, v):
    a = tau * v
    z, r = profile(
        [
            (0.001, 0.004),
            (0.002, 0.79),
            (0.009, 0.976),
            (0.025, 1),
            (0.072, 0.969),
            (0.14, 0.876),
            (0.21, 0.771),
            (0.314, 0.554),
            (0.35, 0.01),
        ],
        t,
    )
    ripple = 0.008 * sin(81 * a + 3 * t) + 0.008 * cos(52 * a - 4 * t)
    q = V(((0.49 + 0.034 * cos(a)) * sin(a) * r, -0.012 - 0.986 * cos(a) * r, z))
    q += V((sin(a), -cos(a), 0.471)) * ripple * sin(pi * t)
    return q, footweight((q.y + 0.993) / 1.993), uv(321 + 39 * sin(5 * a), 462 - t * 56)


grid(21, 198, pad, scale)
for t, m in [(0.355, wet), (0.384, rim)]:
    tube(lambda v: pad(t, v)[0], 0.0034, lambda v: pad(t, v)[1], m, 177, 4)
for i in range(87):
    v = i / 87
    tube(
        lambda t: pad(0.374 + t * 0.262, v + 0.005 * sin(t * 2 + i))[0],
        lambda t: 0.0021 + 0.006 * sin(pi * t),
        lambda t: pad(0.374 + t * 0.262, v)[1],
        hide,
        8,
        5,
        lambda t, a: uv(354 + 6 * sin(a * tau), 439 - 21 * t),
    )
# Inward turn from the soft mouth ridges into a dark continuous throat.
body = [
    (-0.624, 0.337, 0.008, 0.014),
    (-0.783, 0.342, 0.126, 0.087),
    (-0.914, 0.324, 0.173, 0.121),
    (-0.95, 0.327, 0.206, 0.155),
    (-0.875, 0.341, 0.251, 0.193),
    (-0.742, 0.364, 0.304, 0.267),
    (-0.538, 0.374, 0.336, 0.335),
    (-0.301, 0.368, 0.348, 0.377),
    (0.007, 0.369, 0.365, 0.297),
    (0.297, 0.277, 0.384, 0.228),
    (0.546, 0.211, 0.322, 0.163),
    (0.812, 0.125, 0.183, 0.078),
    (0.949, 0.071, 0.014, 0.012),
]


def skin(t, v):
    a = v * tau
    y, z, r, h = profile(body, t)
    ripple = (0.009 * sin(19 * a + 12 * t) + 0.004 * cos(42 * a - 3 * t)) * (
        1 - 0.682 * t
    )
    q = V(
        (
            (r + ripple) * sin(a),
            y + 0.012 * sin(a * 5) * sin(t * pi),
            (h + ripple) * cos(a) + z,
        )
    )
    j = ease((-q.y - 0.261) / 0.309)
    i = min(6, int((q.y + 0.993) * 3.5))
    if j > 0.999:
        w = mix("Head", "Maw", ease((0.331 - q.z) / 0.153))
    elif j > 0:
        w = mix(f"Sole.{i}", "Head", j)
    else:
        w = footweight((q.y + 0.993) / 1.993)
    return (
        q,
        w,
        (
            uv(112 + 59 * sin(a), 453 - t * 311)
            if t < 0.411
            else uv(273 + 33 * sin(a), 316 + 61 * (1 - cos(a)) * 0.5 + 17 * sin(t * 6))
        ),
    )


grid(55, 92, skin, scale)
for i in range(31):
    a = i / 31
    tube(
        lambda t: skin(0.113 + 0.234 * t, a + 0.004 * sin(t * 6 + i))[0],
        lambda t: 0.002 + 0.006 * sin(t * pi),
        lambda t: skin(0.113 + 0.234 * t, a)[1],
        hide,
        14,
        5,
        lambda t, v: uv(97 + 42 * t, 402 + 9 * sin(v * tau)),
    )
for i in range(23):
    t = 0.314 + 0.546 * i / 22
    for j in range(27):
        a = (j - 13 + i % 2 * 0.5) * 0.024
        p, w, _ = skin(t, a)
        if p.z < 0.185 or (abs(a) < 0.115 and t > 0.635):
            continue
        x = V((cos(tau * a), 0, -sin(tau * a)))
        n = x.cross(Y)
        m = rf(0.019, 0.037)
        oval(
            p,
            x * m,
            Y * m * 1.28,
            n * (m * 0.46),
            hide,
            w,
            8,
            5,
            uv(rf(245, 309), rf(309, 396)),
        )
# Paired retractile stalks with wet, dark lenses and an amber iris.
for s in sides:
    k = f".{s}"
    P = [
        head + V((s * x, y, z))
        for x, y, z in [
            (0.103, -0.101, 0.11),
            (0.139, -0.122, 0.211),
            (0.18, -0.081, 0.332),
            (0.254, -0.074, 0.464),
            (0.291, -0.112, 0.584),
            (0.28, -0.205, 0.648),
            (0.261, -0.285, 0.624),
        ]
    ]

    def eyestem(t):
        return mix("Stalk" + k, "Eye" + k, ease((t - 0.312) / 0.246))

    tube(
        lambda t: path(P, t),
        lambda t: 0.036 + 0.059 * (1 - t) ** 3 + 0.009 * cos(t * 7),
        eyestem,
        hide,
        33,
        21,
        lambda t, v: uv(161 + 9 * sin(tau * v), 343 - 69 * t),
    )
    for i in range(19):
        t = 0.152 + 0.036 * i
        p = path(P, t)
        d = (path(P, t + 0.02) - path(P, t - 0.02)).normalized()
        x = d.cross(Y).normalized()
        r = 0.036 + 0.059 * (1 - t) ** 3 + 0.009 * cos(t * 7)
        ring(p, x * r, d.cross(x) * r, 0.00164, eyestem(t), rim, 15, 4)
    p = P[-1]
    w = group("Eye" + k)
    d = (F + X * s * 0.132 - Z * 0.199).normalized()
    a = Z.cross(d).normalized()
    b = d.cross(a)
    oval(p, a * 0.061, b * 0.061, d * 0.063, hide, w, 24, 15, uv(175, 290))
    ring(p + d * 0.039, a * 0.048, b * 0.048, 0.008, w, bronze, 25, 7)
    oval(p + d * 0.044, a * 0.046, b * 0.046, d * 0.032, eye, w, 19, 12)
    oval(p + d * 0.052, a * 0.043, b * 0.043, d * 0.032, pupil, w, 24, 13)
    for j in [0, 1]:
        bead(
            p + d * 0.079 + a * (-0.013 + 0.012 * j) + b * 0.014,
            0.006 - 0.003 * j,
            w,
            sun,
        )


# Hand wheel, turned flanges, carved S-scroll spokes and concentric lays.
def roll(t, v):
    a = tau * v
    x = 0.817 * (t - 0.5)
    r = 0.462 + 0.003 * cos(199 * t + 0.43 * sin(3 * a)) + 0.002 * sin(38 * t + a)
    return (
        spindle + X * x + r * (Y * sin(a) - Z * cos(a)),
        rotor,
        uv(206 + 111 * t, 153 + 58 * sin(a)),
    )


grid(94, 66, roll, vellum)
for i in range(5):
    u = 0.267 + i * 0.029
    tube(lambda t: roll(u + 0.002 * sin(t * tau), t)[0], 0.0014, rotor, rim, 47, 4)
for s in sides:
    for i in range(11):
        t = 0.5 + s * (0.478 - i * 0.0096)
        tube(
            lambda v: roll(t + 0.002 * sin(v * tau + i), v)[0],
            0.0043,
            rotor,
            rust if i % 3 == 0 else rim if i % 5 == 0 else vellum,
            54,
            5,
            lambda a, b: uv(236 + 11 * sin(a * tau), 143 + 19 * sin(tau * b)),
        )

    def wheel(t, v):
        x, r = profile(
            [
                (0.391, 0.002),
                (0.397, 0.438),
                (0.399, 0.502),
                (0.403, 0.531),
                (0.424, 0.54),
                (0.453, 0.533),
                (0.466, 0.496),
                (0.462, 0.435),
                (0.452, 0.418),
                (0.449, 0.236),
                (0.46, 0.173),
                (0.469, 0.114),
                (0.492, 0.096),
                (0.502, 0.071),
                (0.57, 0.063),
                (0.589, 0.037),
                (0.59, 0.001),
            ],
            t,
        )
        a = tau * v
        return (
            spindle + X * x * s + r * (Y * sin(a) - Z * cos(a)),
            rotor,
            uv(424 + 23 * sin(a), 241 - 77 * cos(a)),
        )

    grid(46, 66, wheel, oak, s < 0)
    for x, r, d in [
        (0.412, 0.537, 0.005),
        (0.453, 0.526, 0.007),
        (0.464, 0.497, 0.005),
        (0.461, 0.451, 0.006),
        (0.46, 0.161, 0.009),
        (0.481, 0.098, 0.004),
        (0.549, 0.066, 0.005),
    ]:
        ring(
            spindle + X * x * s,
            Y * r,
            Z * r,
            d,
            rotor,
            bronze if x > 0.45 else brass,
            55,
            5,
        )
    for j in range(10):
        a = tau * j / 10
        u = Y * sin(a) + Z * cos(a)
        k = Y * cos(a) - Z * sin(a)
        c = spindle + X * 0.458 * s
        for side in sides:
            arc(
                [
                    c + u * r + side * k * offset
                    for r, offset in [
                        (0.174, 0.037),
                        (0.271, 0.009),
                        (0.335, 0.028),
                        (0.387, 0.05),
                        (0.399, 0.082),
                        (0.371, 0.093),
                        (0.354, 0.072),
                    ]
                ],
                lambda t: 0.007 + 0.011 * sin(pi * t),
                rotor,
                bronze,
                14,
                6,
            )
            bead(c + u * 0.354 + k * side * 0.072, 0.012, rotor, brass)
        bead(c + u * 0.479, 0.014, rotor, bronze)
        oval(c + u * 0.269, u * 0.055, k * 0.016, X * 0.018, tar, rotor, 9, 6)
    bead(spindle + X * 0.583 * s, 0.031, rotor, bronze)
# The last two leaves separate at the same jagged edge. A shallow curl
# and a pair of red rules remain readable from the opposite side.
for half in [0, 1]:

    def page(t, v):
        u = (half + t) * 0.5
        q = sheet(u)
        tangent = (sheet(min(u + 0.002, 1)) - sheet(max(u - 0.002, 0))).normalized()
        x = (X - tangent * tangent.x).normalized()
        y = tangent.cross(x)
        torn = 0.023 * sin(31 * v) + 0.009 * cos(79 * v)
        q += (
            x * ((v - 0.5) * 0.213)
            + y * (0.009 * cos(6 * v + 2 * u) + 0.009 * sin(4 * pi * u + 7 * v))
            + tangent * torn * (1 - abs(u - 0.5) * 2) ** 6
        )
        return q, weights("Leaf.", 5 * half + 4 * t, 9), uv(221 + 87 * v, 107 + 113 * u)

    grid(23, 34, page, vellum)
    for v in [0, 0.98, 1]:
        tube(lambda t: page(t, v)[0], 0.0034, lambda t: page(t, v)[1], rust, 30, 5)
    tube(
        lambda v: page(1 - half, v)[0],
        0.0018,
        lambda v: page(1 - half, v)[1],
        rim,
        42,
        4,
    )
c = sheet(0.958) + Z * 0.016
w = group("Leaf.9")
oval(c, X * 0.057, Y * 0.049, Z * 0.016, wax, w, 26, 13)
for j in range(18):
    a = tau * j / 18
    bead(c + X * 0.051 * sin(a) + Y * 0.044 * cos(a), rf(0.007, 0.012), w, wax)
ring(c + Z * 0.012, X * 0.042, Y * 0.037, 0.004, w, wax)
# Sahr's inverted crown impressed in red wax.
p = c + Z * 0.017 + Y * 0.014
ring(p, X * 0.031, Y * 0.007, 0.0032, w, wax)
for j in [-1, 0, 1]:
    tube(
        lambda t: p + X * j * 0.021 + F * t * (0.039 - 0.011 * abs(j)),
        lambda t: 0.005 - 0.003 * t,
        w,
        wax,
        6,
    )


# Silver teeth arranged on a coiled muscular radula.
def raspweight(t):
    return weights("Rasp.", N * t, N)


def radula(t, v):
    a = tau * v
    d = (resting(min(1, t + 0.002)) - resting(max(0, t - 0.002))).normalized()
    x = Z.cross(d).normalized()
    b = d.cross(x)
    r = (0.081 - 0.032 * t) * (1 - 0.97 * ease((t - 0.787) / 0.213))
    q = resting(t) + r * (x * sin(a) - b * 0.667 * cos(a))
    return q, raspweight(t), uv(107 + 21 * sin(a), 463 + 36 * t)


grid(77, 25, radula, rasp)
for j in range(39):
    t = 0.107 + j * 0.022
    for s in sides:
        v = 0.5 + s * 0.183
        q, w, _ = radula(t, v)
        d = (q - resting(t)).normalized()
        l = rf(0.023, 0.041) * (1 - 0.923 * ease((t - 0.784) / 0.22))
        arc(
            [
                q - d * 0.006,
                q + d * l * 0.474 + Z * 0.009,
                q + d * l * 0.736 + Z * l - Y * l * 0.256,
            ],
            lambda x: (0.011 - 0.01 * x) * (1 - 0.423 * t),
            w,
            silver,
            6,
            5,
        )
    tube(
        lambda v: radula(t, 0.237 + v * 0.526)[0],
        0.0028 * (1 - 0.551 * t),
        raspweight(t),
        metal,
        11,
        5,
    )
for v in [0.372, 0.629]:
    tube(
        lambda t: radula(t, v)[0],
        lambda t: 0.0035 * (1 - t * 0.885),
        raspweight,
        silver,
        62,
        5,
    )
# Foot tissue is anchored where it merges into the sole. The lowermost
# throat cannot follow the jaw below the floor when the creature tucks.
for index, (p, w) in enumerate(zip(h.verts, h.weights)):
    if p.z < 0.306 and any(bone in ("Maw", "Head") for bone, f in w):
        t = ease((p.z - 0.091) / 0.215)
        sole = footweight((p.y + 0.993) / 1.993)
        h.weights[index] = tuple((n, x * t) for n, x in w) + tuple(
            (n, x * (1 - t)) for n, x in sole
        )
        merged = {}
        for n, x in h.weights[index]:
            merged[n] = merged.get(n, 0) + x
        h.weights[index] = tuple(merged.items())
    p.z = max(0.0004, p.z)
h.finish("Six closed sheets")
counts = (112, 44, 84, 26, 88, 62)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(i / 84 for i in args))

    moving = name == "Move"
    breath = sin(p) * (name == "Idle")
    look = beat("Idle", 0.132, 0.448, 0.617, 0.965)
    crawl = sin(p) * moving
    wind = at(1, 29, 30, 38)
    tear = at(29, 34, 51, 71)
    strike = at(30, 41, 42, 61)
    recoil = at(42, 54, 57, 75)
    flinch = beat("Hit", 0, 0.201, 0.255, 0.692)
    wince = beat("Hit", 0.167, 0.499, 0.528, 1)
    raiseup = beat("Victory", 0, 0.312, 0.523, 0.927)
    trill = sin(5 * p) * raiseup
    tuck = beat("Yield", 0, 0.364, 0.442, 0.785)
    sink = beat("Yield", 0.214, 0.841)
    drop = beat("Yield", 0.562, 0.96)
    key("Root")
    lift = (
        0.011 * breath
        + 0.028 * crawl
        - 0.054 * wind
        + 0.047 * strike
        - 0.036 * recoil
        + 0.026 * flinch
        - 0.033 * wince
        + 0.069 * raiseup
        - 0.061 * tuck
        - 0.141 * sink
    )
    yaw = (
        0.076 * breath
        + 0.127 * look
        + 0.061 * crawl
        - 0.098 * wind
        + 0.087 * recoil
        + 0.111 * flinch
        - 0.092 * raiseup
        - 0.107 * tuck
        - 0.233 * sink
    )
    shift = V(
        (
            0.032 * look - 0.08 * flinch + 0.065 * sink,
            -0.049 * crawl
            + 0.069 * wind
            - 0.121 * strike
            + 0.071 * recoil
            + 0.114 * flinch
            + 0.067 * wince
            - 0.044 * raiseup
            + 0.13 * tuck
            + 0.132 * sink,
            lift,
        )
    )
    pitch = (
        0.032 * breath
        + 0.056 * crawl
        + 0.096 * wind
        - 0.147 * strike
        + 0.092 * recoil
        - 0.246 * flinch
        + 0.116 * wince
        - 0.312 * raiseup
        + 0.068 * trill
        + 0.122 * tuck
        + 0.161 * sink
    )
    tilt = Q(Z, yaw) @ Q(X, pitch)
    key("Head", tilt, shift)
    key(
        "Maw",
        Q(
            X,
            0.044 * breath
            + 0.10 * crawl
            - 0.156 * wind
            + 0.283 * strike
            - 0.081 * recoil
            + 0.149 * flinch
            + 0.179 * raiseup
            - 0.096 * tuck
            - 0.083 * sink,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Stalk" + k,
            Q(
                Y,
                s
                * (
                    0.054 * breath
                    + 0.087 * crawl
                    + 0.236 * wind
                    - 0.091 * strike
                    + 0.164 * flinch
                    + 0.217 * wince
                    + 0.206 * trill
                    + 0.267 * tuck
                    + 0.81 * sink
                ),
            )
            @ Q(
                X,
                -0.336 * wind
                + 0.16 * strike
                - 0.331 * flinch
                + 0.151 * raiseup
                + 0.487 * drop,
            ),
        )
        key(
            "Eye" + k,
            Q(
                X,
                0.145 * breath
                - 0.261 * look
                + 0.116 * crawl
                + 0.254 * wind
                - 0.112 * strike
                + 0.115 * recoil
                + 0.415 * wince
                + 0.229 * raiseup
                + 0.109 * trill
                + 0.317 * tuck
                + 0.541 * drop,
            )
            @ Q(Y, -s * 0.568 * sink + 0.127 * look),
        )
    for i in range(8):
        wave = sin(2 * p - 1.231 * i) * moving
        key(
            f"Sole.{i}",
            Q(Z, 0.023 * wave + 0.031 * flinch + 0.055 * sink),
            V(
                (
                    0.013 * wave,
                    -0.044 * wave + 0.026 * flinch - 0.046 * strike + 0.068 * sink,
                    0.013 * max(0, wave) ** 2 if i not in (0, 7) else 0,
                )
            ),
        )
    # The axle winds the skin taut, slips at the tear and spins back.
    roll = (
        0.042 * breath
        + 0.146 * crawl
        - 3.25 * wind
        + 0.417 * strike
        - 0.32 * recoil
        + 0.471 * flinch
        - 0.161 * wince
        + 2.153 * raiseup
        + 0.116 * trill
        - 0.321 * tuck
        - 0.672 * sink
    )
    drift = V(
        (
            0.063 * flinch - 0.114 * sink,
            0.032 * crawl - 0.043 * strike + 0.022 * wince,
            0.008 * breath
            + 0.015 * crawl
            + 0.026 * wind
            - 0.042 * strike
            + 0.046 * flinch
            + 0.038 * raiseup
            - 0.062 * sink,
        )
    )
    key(
        "Spindle",
        Q(
            Y,
            0.035 * crawl
            - 0.064 * wind
            + 0.051 * strike
            - 0.145 * flinch
            + 0.184 * sink,
        )
        @ Q(X, roll),
        drift,
    )
    for i in range(10):
        u = (i - (i >= 5)) / 8
        upper = i < 5
        peel = max(0, 1 - abs(0.5 - u) * 2)
        snap = tear * peel
        d = drift * (1 - u) ** 3
        d += V(
            (
                0.031 * peel * crawl + 0.056 * wind * peel + 0.079 * snap,
                0.029 * crawl * peel
                + 0.091 * wind * peel
                + (0.109 if upper else -0.116) * snap,
                0.011 * breath * peel
                + 0.112 * wind * peel
                + (0.221 if upper else -0.031) * snap
                + 0.089 * flinch * peel
                + 0.047 * raiseup * peel
                + 0.146 * tuck * peel,
            )
        )
        key(
            f"Leaf.{i}",
            Q(
                X,
                (0.341 if upper else -0.121) * snap
                + 0.053 * wind * peel
                + 0.118 * peel * flinch,
            )
            @ Q(Y, 0.137 * peel * trill + 0.125 * peel * sink),
            d,
        )

    def tongue(v):
        q = resting(v)
        root = head + shift + tilt @ (resting(0) - head)
        q += (root - resting(0)) * (1 - ease(v / 0.47))
        q.x += sin(v * pi * 0.78) * (
            0.041 * breath
            + 0.09 * look
            + 0.077 * crawl
            + 0.067 * wind
            - 0.069 * recoil
            + 0.122 * flinch
            + 0.118 * trill
        )
        q.y += v * (
            0.051 * crawl
            + 0.267 * wind
            + 0.242 * recoil
            + 0.143 * flinch
            + 0.047 * wince
            - 0.071 * raiseup
            + 0.186 * tuck
            + 0.288 * sink
        )
        q.z += v * (
            0.013 * breath
            + 0.019 * crawl
            + 0.014 * wind
            + 0.052 * recoil
            + 0.049 * flinch
            + 0.22 * raiseup
            + 0.029 * trill
            + 0.047 * tuck
        )
        along = root.lerp(V((0, -2.323, 0.235)), v)
        along.z += 0.079 * sin(pi * v)
        q = q.lerp(along, strike)
        q.z = max(0.089, q.z)
        return q

    for i in range(N + 1):
        v = i / N
        a, b = max(v - 0.003, 0), min(v + 0.003, 1)
        key(
            f"Rasp.{i}",
            (resting(b) - resting(a)).rotation_difference(tongue(b) - tongue(a)),
            tongue(v) - resting(v),
        )


bake(rig, counts, pose)
