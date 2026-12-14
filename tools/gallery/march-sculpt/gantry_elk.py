"""Gantry Elk • Keel Orchard. Blender 4.3 -- model.glb."""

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
    "Gantry Elk", bpy.data.armatures.new("Listing Keel")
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
rng = random.Random(718652)
rand = rng.uniform
root = V((0, 0, 1.27))
neck = V((0, -0.443, 1.406))
head = V((0, -0.936, 1.919))
tail = V((0, 0.784, 1.443))
bones["Root"].head = root
bones["Root"].tail = root + 0.11 * Z
joint("Neck", neck, head, "Root")
joint("Head", head, head + 0.243 * F, "Neck")
joint("Tail", tail, tail + 0.364 * Y - 0.291 * Z, "Root")
legs = {}
base = head + 0.153 * Z
palms = {}
for s in sides:
    a = head + 0.082 * s * X + 0.055 * Z
    joint(f"Ear.{s}", a, a + 0.181 * s * X + 0.093 * Z, "Head")
    c = base + 0.911 * s * X + 0.073 * Y + 0.043 * s * Z
    palms[s] = c
    joint(f"Antler.{s}", c, c + 0.321 * s * X, "Head")
    for fore in [True, False]:
        loc = "fore" if fore else "hind"
        suffix = f".{loc}.{s}"
        a = V((s * 0.192, -0.473 if fore else 0.547, 1.274))
        k = V((s * 0.226, -0.535 if fore else 0.849, 0.609))
        h = V((s * 0.254, (-0.551 if fore else 0.639) + s * 0.073, 0.141))
        legs[suffix] = (a, k, h, s, fore)
        joint("Leg" + suffix, a, k, "Root")
        joint("Shin" + suffix, k, h, "Leg" + suffix)
        joint("Hoof" + suffix, h, h + 0.15 * F - 0.064 * Z, "Shin" + suffix)
point = base + V((0.729, -0.204, 0.621))
joint("Rake", point, point + 0.09 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Stag hide",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/keel_orchard/gantry-elk-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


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


H = group("Head")
B = group("Root")
N = group("Neck")
eye = finish("Glass eye", (0.217, 0.104, 0.031), 0.313, 0.137)
ink = finish("Pitch", (0.012, 0.008, 0.005), 0.074, 0.316)
bright = finish("Gleam", (0.95, 0.826, 0.581), 0.162, 0.17)
moss = finish("Eel grass", (0.059, 0.049, 0.009), 0.136, 0.372)
fruit = finish("Wrack fruit", (0.353, 0.179, 0.013), 0.216, 0.226)
fur = finish("Umber", (0.093, 0.061, 0.037))
hair = finish("Flax", (0.286, 0.229, 0.152))
pale = finish("Tallow", (0.464, 0.363, 0.226))
wood = finish("Salt oak", (0.135, 0.078, 0.033))
tar = finish("Caulk", (0.028, 0.021, 0.011))
green = finish("Keel stripe", (0.068, 0.104, 0.098), 0.117, 0.537)
hoof = finish("Horn", (0.069, 0.041, 0.022), 0.135, 0.42)
bone = finish("Cork", (0.251, 0.172, 0.092))


def uv(x, y):
    return (x / 782, 1 - y / 587)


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


def taper(u):
    return 0.045 + 0.955 * (1 - u) ** 0.74


def patch(x, y, dx=24, dy=27):
    return lambda u, v: uv(x + dx * u, y + dy * cos(tau * v))


# Low cheek and nasal bridge, upturned nostrils and a heavy lip.
def muzzle(t, v):
    d, z, w, h = profile(
        [
            (-0.15, -0.015, 0.008, 0.008),
            (-0.089, -0.009, 0.116, 0.137),
            (0.023, 0, 0.149, 0.161),
            (0.128, -0.021, 0.123, 0.146),
            (0.227, -0.043, 0.094, 0.101),
            (0.311, -0.053, 0.107, 0.092),
            (0.359, -0.048, 0.084, 0.061),
            (0.382, -0.057, 0.008, 0.005),
        ],
        t,
    )
    a = tau * v
    return (
        head + d * F + (z + h * sin(a)) * Z + w * cos(a) * X,
        H,
        uv(488 + 59 * t, 170 - 98 * (z + h * sin(a))),
    )


grid(23, 36, muzzle, panel)
nose = head + 0.347 * F - 0.024 * Z
oval(nose, 0.103 * X, 0.054 * Y, 0.059 * Z, hoof, H)
for s in sides:
    r = s * X
    p = nose + 0.055 * r + 0.041 * F + 0.009 * Z
    oval(p, 0.026 * X, 0.009 * Y, 0.017 * Z, tar, H)
    arc(
        [
            p - 0.026 * r,
            p - 0.031 * r + 0.021 * Z,
            p + 0.023 * r + 0.026 * Z,
            p + 0.024 * r - 0.018 * Z,
        ],
        0.006,
        H,
        fur,
    )
    arc(
        [
            head + 0.177 * F + 0.073 * r - 0.093 * Z,
            head + 0.31 * F + 0.094 * r - 0.081 * Z,
            head + 0.364 * F + 0.062 * r - 0.083 * Z,
            head + 0.375 * F - 0.091 * Z,
        ],
        0.007,
        H,
        ink,
    )
    p = head + 0.119 * r + 0.084 * F + 0.039 * Z
    d = 0.73 * r + 0.69 * F
    u = 0.73 * F - 0.69 * r
    bead(p, 0.046, H, fur)
    bead(p + 0.015 * d, 0.035, H, eye)
    oval(p + 0.049 * d, 0.016 * X, 0.016 * Y, 0.01 * Z, ink, H)
    bead(p + 0.057 * d + 0.014 * Z + 0.006 * u, 0.0065, H, bright)
    for j in sides:
        arc(
            [
                p + 0.03 * d - 0.04 * u,
                p + 0.042 * d + 0.028 * j * Z,
                p + 0.028 * d + 0.04 * u - 0.009 * Z,
            ],
            0.006,
            H,
            hair if j < 0 else fur,
        )
    arc(
        [
            p + 0.019 * d - 0.066 * u + 0.019 * Z,
            p + 0.011 * d + 0.062 * Z,
            p + 0.069 * u + 0.028 * Z,
        ],
        lambda t: 0.019 * sin(pi * t) + 0.002,
        H,
        fur,
    )
    for j in range(13):
        k = (
            head
            + r * rand(0.056, 0.119)
            + F * rand(0.103, 0.225)
            - Z * rand(0.085, 0.117)
        )
        arc(
            [k, k - 0.06 * Z, k - 0.09 * Z + 0.018 * Y],
            lambda t: 0.009 * taper(t),
            H,
            rng.choice((fur, hair, pale)),
            4,
            4,
        )
    e = head + 0.082 * r + 0.055 * Z
    w = group(f"Ear.{s}")

    def leaf(t, v):
        a = tau * v
        f = 0.002 + sin(pi * t) ** 0.76 * (1 - 0.44 * t)
        return (
            e
            + t * (0.249 * r + 0.056 * Y + 0.072 * Z)
            + f * (0.045 * Y * cos(a) + 0.093 * Z * sin(a))
            + 0.016 * sin(a * 2) * f * Y,
            w,
            uv(458 + 44 * t, 149 - 9 * sin(a)),
        )

    grid(17, 16, leaf, panel, reverse=s < 0)
    arc(
        [
            e,
            e + 0.114 * r + 0.013 * Y + 0.089 * Z,
            e + 0.249 * r + 0.056 * Y + 0.072 * Z,
        ],
        lambda u: 0.014 * taper(u),
        w,
        hair,
    )
    arc(
        [
            e,
            e + 0.117 * r + 0.012 * Y + 0.009 * Z,
            e + 0.247 * r + 0.051 * Y + 0.072 * Z,
        ],
        lambda u: 0.018 * taper(u),
        w,
        tar,
    )


def trunk(t, v):
    y, z, w, h = profile(
        [
            (-0.821, 1.371, 0.031, 0.031),
            (-0.73, 1.32, 0.211, 0.302),
            (-0.468, 1.304, 0.307, 0.363),
            (-0.186, 1.261, 0.317, 0.32),
            (0.133, 1.257, 0.304, 0.285),
            (0.395, 1.31, 0.283, 0.266),
            (0.66, 1.305, 0.287, 0.296),
            (0.838, 1.301, 0.197, 0.221),
            (0.892, 1.281, 0.032, 0.045),
        ],
        t,
    )
    a = tau * v
    z += h * sin(a) + 0.008 * sin(9 * a + 17 * t)
    return V((w * cos(a), y, z)), B, uv(365 - 175 * y, 299 - 181 * (z - 1.27))


grid(41, 42, trunk, panel, True)


def throat(t, v):
    d, w, h = profile(
        [
            (-0.163, 0.173, 0.216),
            (0.003, 0.294, 0.349),
            (0.237, 0.247, 0.293),
            (0.503, 0.194, 0.202),
            (0.725, 0.13, 0.164),
            (0.797, 0.056, 0.036),
        ],
        t,
    )
    a = tau * v
    p = (
        neck
        + d * (F + Z).normalized()
        + w * cos(a) * X
        + h * sin(a) * (Y + Z).normalized()
    )
    return p, N, uv(412 + 72 * t - 29 * sin(a), 309 - 131 * t - 34 * sin(a))


grid(28, 32, throat, panel)


# Long ragged blades grow from the mane and hang separately from the crown.
def wrack(p, d, w, length, width, phase=0):
    def kelp(t, v):
        a = tau * v
        r = 0.015 + sin(pi * t) ** 0.58 * (1 + 0.088 * cos(43 * t + phase))
        side = d.cross(Y + 0.4 * X).normalized()
        drift = side * (0.06 * sin(8 * t + phase) + 0.013 * cos(22 * t)) * length
        u = Q(d.normalized(), 1.4 * t + phase) @ side
        return (
            p
            + length * t * d
            + drift
            + r * width * (u * cos(a) + 0.164 * d.cross(u) * sin(a)),
            w,
            uv(432 + 14 * cos(a), 245 + 47 * t),
        )

    grid(21, 6, kelp, panel)
    tube(lambda t: kelp(t, 0.237)[0], lambda u: 0.005 * taper(u), w, moss, 18, 4)


for s in sides:
    for i in range(36):
        t = rand(0.167, 0.814)
        v = rand(0.067, 0.229)
        p = throat(t, v if s > 0 else 0.5 - v)[0]
        d = V((s * rand(0.19, 0.548), rand(0.398, 1.046), rand(-0.91, -0.309)))
        wrack(p, d, N, rand(0.303, 0.724), rand(0.026, 0.082), rand(-1, 1))
    for j in range(76):
        t = rand(0.174, 0.923)
        v = rand(0.758, 0.962)
        p = throat(t, v if s > 0 else 1.5 - v)[0]
        d = V((s * 0.036, -0.041, -rand(0.089, 0.207)))
        arc(
            [p + 0.086 * Z + 0.044 * Y, p, p + d * 0.561, p + d + 0.052 * Y],
            lambda t: rand(0.014, 0.021) * taper(t),
            N,
            rng.choice((hair, fur, pale) if j % 4 == 1 else (fur, wood)),
            7,
            5,
        )
    for i in range(5):
        start = throat(0.631, 0.056 if s > 0 else 0.444)[0] - 0.052 * s * X
        p = throat(0.64, 0.042 if s > 0 else 0.458)[0] + 0.006 * s * X + 0.036 * i * Y
        arc([start, p], 0.015, N, moss, 5, 6)
        for j in range(rng.randint(2, 4)):
            q = p + V((s * 0.029, rand(-0.073, 0.036), -rand(0.089, 0.131)))
            arc([p, q], 0.011, N, moss, 3, 5)
            oval(q, 0.027 * X, 0.032 * Y, 0.059 * Z, fruit, N, 10, 7)
            p = q
    for i in range(91):
        t = rand(0.174, 0.895)
        v = rand(-0.238, 0.239)
        p = trunk(t, v % 1 if s > 0 else 0.5 - v)[0]
        d = V((s * 0.027, rand(0.044, 0.183), rand(-0.117, 0.018)))
        arc(
            [p, p + 0.522 * d + 0.015 * Z, p + d],
            lambda t: rand(0.009, 0.024) * taper(t),
            B,
            rng.choice((hair, wood, fur, fur)),
            5,
            4,
        )
for i in range(36):
    p = tail + V((rand(-0.096, 0.096), rand(-0.03, 0.03), rand(-0.104, 0.069)))
    arc(
        [
            p,
            p + 0.151 * Y - 0.031 * Z,
            p + 0.304 * Y - 0.209 * Z,
            p + rand(0.286, 0.415) * Y - rand(0.335, 0.48) * Z,
        ],
        lambda t: rand(0.012, 0.04) * taper(t),
        group("Tail"),
        rng.choice((hair, fur, wood, moss)),
        11,
        5,
    )

for suffix, (a, k, h, s, fore) in legs.items():
    thigh = group("Leg" + suffix)
    shin = group("Shin" + suffix)
    foot = group("Hoof" + suffix)
    # Forward belly of stifle and the hock behind it, in the same weight chain.
    bulge = 0.078 * Y if fore else 0.127 * F

    def upper(t, v):
        a0 = tau * v
        d, width, depth = profile(
            [
                (0, 0.104, 0.116),
                (0.153, 0.137, 0.193),
                (0.327, 0.097, 0.123),
                (0.612, 0.068, 0.075),
                (0.87, 0.045, 0.05),
                (1, 0.064, 0.067),
            ],
            t,
        )
        p = a.lerp(k, d) + sin(pi * d) * bulge
        return (
            p + cos(a0) * width * X + sin(a0) * depth * Y,
            thigh,
            uv((394 if fore else 217) + 22 * sin(a0), 306 + 93 * t),
        )

    grid(24, 21, upper, panel, True)
    oval(k, 0.067 * X, 0.076 * Y, 0.09 * Z, panel, shin, 14, 10, uv(402, 435))
    tube(
        lambda t: k.lerp(h, t) + 0.019 * F * sin(pi * t),
        lambda t: 0.044 + 0.021 * cos(t * tau) - 0.009 * sin(t * tau),
        shin,
        panel,
        21,
        15,
        patch(389, 425, 12, 18),
    )
    tube(
        lambda t: k.lerp(h, t) + 0.018 * Y + 0.026 * s * X,
        lambda t: 0.016 + 0.005 * cos(tau * t),
        shin,
        fur,
        13,
        6,
    )
    oval(h, 0.069 * X, 0.074 * Y, 0.084 * Z, panel, foot, 14, 8, uv(397, 497))
    for j in range(19):
        u = tau * j / 19
        p = h + 0.048 * (X * cos(u) + Y * sin(u)) + 0.037 * Z
        q = p + 0.024 * (X * cos(u) + Y * sin(u)) - rand(0.082, 0.136) * Z
        arc(
            [p, p.lerp(q, 0.6) + 0.021 * Y, q],
            lambda t: 0.019 * taper(t),
            foot,
            rng.choice((fur, wood, hair)),
            5,
            4,
        )
    for j in sides:
        oval(
            h + 0.036 * j * X + 0.063 * Y - 0.03 * Z,
            0.021 * X,
            0.022 * Y,
            0.039 * Z,
            hoof,
            foot,
        )

        def cleft(t, v):
            z, d, r, l = profile(
                [
                    (0, 0.086, 0.036, 0.106),
                    (0.003, 0.083, 0.041, 0.112),
                    (0.027, 0.066, 0.039, 0.095),
                    (0.069, 0.044, 0.036, 0.078),
                    (0.106, 0.016, 0.034, 0.052),
                    (0.124, 0, 0.019, 0.012),
                ],
                t,
            )
            return (
                h
                + Z * (z - 0.141)
                + X * (j * (0.033 + 0.127 * d) + r * cos(tau * v))
                + F * (d - l * sin(tau * v)),
                foot,
                uv(391 + 19 * v, 544 - 15 * t),
            )

        grid(12, 16, cleft, hoof)
        oval(
            h + 0.044 * j * X + 0.079 * F - 0.135 * Z,
            0.036 * X,
            0.101 * Y,
            0.006 * Z,
            ink,
            foot,
        )


def tine(points, r, w):
    arc(
        points,
        lambda t: r * (0.045 + 0.955 * (1 - t) ** 0.66),
        w,
        panel,
        18,
        10,
        patch(403, 114, 54, 7),
    )
    for j in range(4):
        a = tau * j / 4
        tube(
            lambda t: path(points, t) + r * (cos(a) * Z + sin(a) * F) * (1 - t) ** 0.68,
            lambda u: 0.007 * taper(u),
            w,
            bone,
            15,
            4,
        )


for s in sides:
    side = s * X
    c = palms[s]
    limb = [
        base + 0.054 * side - 0.058 * Z,
        base + 0.183 * side + 0.029 * Z,
        base + 0.358 * side - 0.014 * Z,
        base + 0.601 * side + 0.006 * Z,
        c,
    ]
    arc(
        limb,
        lambda t: 0.061 + 0.007 * sin(13 * t),
        H,
        panel,
        28,
        13,
        patch(336, 126, 79, 6),
    )
    for j in range(7):
        a = tau * j / 7
        tube(
            lambda t: path(limb, t) + 0.059 * (Z * cos(a) + Y * sin(a)),
            lambda t: 0.009 + 0.003 * sin(35 * t + a),
            H,
            rng.choice((bone, wood, fur)),
            22,
            4,
        )
    for i in range(3):
        p = path(limb, (0.231, 0.47, 0.793)[i])
        rise = (0.394, 0.489, 0.552)[i] + 0.057 * s
        r = p + (0.121 + rand(-0.043, 0.042)) * side + 0.153 * Z + 0.088 * F
        tip = r - 0.042 * side + (rise - 0.153) * Z + 0.126 * F
        if s == 1 and i == 2:
            tip = point
        tine(
            [p, r - 0.046 * Z + 0.011 * side, r + 0.124 * Z + 0.064 * F, tip], 0.049, H
        )
    o = group(f"Antler.{s}")
    bead(c, 0.068, o, bone)
    q = c + 0.171 * side + 0.093 * Z
    tine(
        [
            c,
            q,
            c + 0.233 * side + 0.318 * Z,
            c + (0.149 if s > 0 else 0.267) * side + (0.462 if s > 0 else 0.543) * Z,
        ],
        0.074,
        o,
    )
    tine(
        [
            q,
            q + 0.141 * side + 0.06 * Z,
            q + 0.189 * side + 0.18 * Z,
            q + 0.167 * side + 0.252 * Z,
        ],
        0.041,
        o,
    )
    tine(
        [c, c + 0.112 * side + 0.149 * Y, c + 0.182 * side + 0.239 * Y + 0.209 * Z],
        0.044,
        o,
    )
    for i in range(14):
        p = c + rand(-0.047, 0.151) * side + rand(-0.046, 0.079) * Y
        wrack(
            p,
            V((s * 0.029, rand(-0.241, 0.316), -1)),
            o,
            rand(0.139, 0.504),
            rand(0.011, 0.031),
            rand(-1.57, 1.57),
        )
    for i in range(4):
        ring(c + side * 0.014 * (i - 1), 0.081 * Y, 0.067 * Z, 0.009, o, moss)


# Carvel planks wrap a hollow skiff, with ribs, gunwales, clinker nails and limpets.
def boat(t, v):
    x = t * 2 - 1
    depth = 1 - 0.919 * x * x
    return base + V(
        (
            0.912 * x,
            0.06 + 0.207 * depth * v,
            0.101 + 0.296 * x * x + 0.216 * (abs(v) ** 1.82) * depth + 0.027 * x,
        )
    )


for s in sides:
    for j in range(6):

        def plank(t, v):
            p = boat(t, s * (j + v) / 6)
            return p, H, uv(329 + 230 * t, 97 - 7 * j - 13 * (2 * t - 1) ** 2)

        grid(32, 3, plank, panel if j != 4 else green, s < 0)
        tube(lambda t: boat(t, s * (j / 6)), 0.0037, H, tar, 39, 5)
    tube(lambda t: boat(t, s), 0.015, H, wood, 38, 6)
    for i in range(11):
        f = (i + 0.479) / 11
        tube(lambda t: boat(f, s * t), 0.017, H, bone, 12, 6)
        for j in [2, 4, 5]:
            bead(boat(f, s * (j + 0.44) / 6) + 0.016 * s * Y, 0.008, H, tar)
    for j in range(36):
        p = boat(rand(0.21, 0.45), s * rand(0.133, 0.61))
        r = rand(0.006, 0.018)
        bead(p, r, H, pale)
        bead(p + 0.828 * s * r * Y, 0.511 * r, H, fur)
for t in [0.24, 0.49, 0.68]:
    p = boat(t, -0.886)
    q = boat(t, 0.886)
    arc([p, q], 0.03, H, wood, 3, 6)
for s in sides:
    p = boat(0.5 + 0.5 * s, 0)
    arc(
        [p - 0.043 * s * X - 0.021 * Z, p + 0.018 * s * X + 0.097 * Z],
        0.021,
        H,
        bone,
        5,
        6,
    )
bead(point, 0.009, group("Rake"), pale)
mesh.finish("Listing Keel")
counts = dict(Idle=116, Move=48, Attack=114, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    look = beat("Idle", 0.123, 0.313, 0.489, 0.891)
    cock = beat("Attack", 0.03, 0.222, 0.299, 0.436)
    fall = beat("Attack", 0.206, 0.386, 0.512, 0.691)
    rake = beat("Attack", 0.376, 0.518, 0.544, 0.734)
    follow = beat("Attack", 0.506, 0.631, 0.72, 0.947)
    hit = beat("Hit", 0, 0.27, 0.32, 0.711)
    check = beat("Hit", 0.313, 0.627, 0.689, 0.966)
    bray = beat("Victory", 0.1, 0.296, 0.613, 0.953)
    shake = beat("Victory", 0.21, 0.417, 0.602, 0.814)
    bow = beat("Yield", 0.024, 0.671)
    drop = beat("Yield", 0.456, 0.886)
    shift = V(
        (
            0.011 * sin(p)
            + 0.036 * walk * cos(p)
            - 0.063 * cock
            + 0.058 * rake
            - 0.074 * follow
            + 0.072 * hit,
            0.02 * cos(p) + 0.067 * cock - 0.193 * rake + 0.099 * hit - 0.052 * bow,
            -0.011
            + 0.009 * sin(p)
            - 0.031 * walk * (1 + cos(2 * p))
            - 0.046 * cock
            - 0.111 * rake
            - 0.039 * hit
            - 0.156 * bow,
        )
    )
    key("Root", Q(), shift)
    key(
        "Neck",
        Q(
            Z,
            0.043 * sin(p)
            - 0.23 * look
            + 0.241 * cock
            - 0.127 * fall
            - 0.392 * rake
            - 0.299 * follow
            - 0.239 * hit
            + 0.083 * check,
        )
        @ Q(
            X,
            0.024 * cos(p)
            + 0.084 * walk * sin(2 * p)
            - 0.162 * cock
            + 0.156 * fall
            + 0.581 * rake
            + 0.221 * follow
            - 0.14 * hit
            + 0.101 * check
            - 0.273 * bray
            + 0.736 * bow,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.041 * cos(p)
            - 0.087 * look
            - 0.12 * cock
            + 0.387 * fall
            + 0.198 * rake
            - 0.143 * follow
            - 0.308 * hit
            + 0.143 * check
            + 0.156 * shake * sin(5 * p)
            + 0.118 * bow,
        )
        @ Q(
            Z,
            0.034 * sin(2 * p)
            - 0.186 * look
            - 0.143 * fall
            - 0.233 * follow
            + 0.161 * check
            + 0.095 * shake,
        )
        @ Q(
            X,
            -0.014
            + 0.026 * sin(p)
            + 0.081 * walk * cos(2 * p)
            - 0.133 * cock
            + 0.146 * fall
            + 0.417 * rake
            + 0.159 * follow
            + 0.237 * hit
            - 0.232 * bray
            + 0.433 * drop,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.197 * sin(2 * p)
            + 0.246 * walk
            - 0.357 * hit
            + 0.52 * rake
            + 0.394 * bray,
        )
        @ Q(X, 0.142 * cos(p) - 0.239 * bow),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.121 * sin(3 * p + s)
                    + 0.156 * walk
                    + 0.277 * look
                    + 0.483 * rake
                    - 0.481 * hit
                    - 0.295 * bray
                    + 0.447 * bow
                ),
            ),
        )
        key(
            f"Antler.{s}",
            Q(
                Y,
                s
                * (
                    0.041 * sin(2 * p + s)
                    - 0.083 * walk * sin(2 * p)
                    + 0.095 * cock
                    - 0.123 * rake
                    + 0.119 * follow
                    - 0.18 * hit
                    + 0.143 * shake * sin(4 * p)
                    + 0.114 * drop
                ),
            ),
        )
    for suffix, (a, k, h, s, fore) in legs.items():
        cycle = (t + 0.5 * (s > 0) + 0.5 * fore) % 1
        phase = tau * cycle
        lift = max(0, sin(phase)) ** 2
        target = h + walk * (0.261 * cos(phase) * Y + lift * 0.161 * Z)
        upper, lower, slide = solve(
            a, k, h, a + shift, target, (F if fore else Y) + 0.018 * s * X
        )
        key("Leg" + suffix, upper, slide)
        key("Shin" + suffix, upper.inverted() @ lower)
        key("Hoof" + suffix, lower.inverted())


bake(rig, tuple(counts.values()), pose)
