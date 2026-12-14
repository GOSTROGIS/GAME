"""Vigil Stag • Hollow Abbey. Blender 4.3 -- model.glb."""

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
    "Vigil Stag", bpy.data.armatures.new("Litany of Patients")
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
rng = random.Random(823215)
rand = rng.uniform
root = V((0, 0, 1.27))
neck = V((0, -0.498, 1.414))
head = V((0, -0.846, 2.302))
tail = V((0, 0.784, 1.443))
bones["Root"].head = root
bones["Root"].tail = root + 0.11 * Z
joint("Neck", neck, head, "Root")
joint("Head", head, head + 0.243 * F, "Neck")
joint("Tail", tail, tail + 0.364 * Y - 0.291 * Z, "Root")
legs = {}
base = head + 0.153 * Z
tags = []
for s in sides:
    a = head + 0.082 * s * X + 0.055 * Z
    joint(f"Ear.{s}", a, a + 0.181 * s * X + 0.093 * Z, "Head")
    for fore in [True, False]:
        loc = "fore" if fore else "hind"
        suffix = f".{loc}.{s}"
        a = V((s * 0.192, -0.473 if fore else 0.647, 1.318))
        k = V((s * 0.226, -0.584 if fore else 0.96, 0.609))
        h = V((s * 0.254, (-0.571 if fore else 0.793) + s * 0.073, 0.141))
        legs[suffix] = (a, k, h, s, fore)
        joint("Leg" + suffix, a, k, "Root")
        joint("Shin" + suffix, k, h, "Leg" + suffix)
        joint("Hoof" + suffix, h, h + 0.15 * F - 0.064 * Z, "Shin" + suffix)
jaw = head + 0.073 * F - 0.071 * Z
joint("Jaw", jaw, jaw + 0.217 * F, "Head")
bell = V((0, -0.869, 1.239))
joint("Bell", bell, bell - 0.212 * Z, "Root")
joint("Train", V((0, -0.837, 1.384)), V((0, -0.837, 0.768)), "Root")
for s in sides:
    for x, y, z in [
        (0.317, 0.004, 0.075),
        (0.508, 0.103, 0.148),
        (0.711, 0.176, 0.28),
        (0.849, 0.162, 0.092),
        (1.032, 0.045, 0.008),
        (1.241, 0.08, 0.087),
        (0.658, -0.025, -0.159),
        (0.993, -0.12, -0.212),
    ]:
        p = base + V((s * x, y, z + 0.029 * s * sin(11 * x)))
        i = len(tags)
        tags.append(p)
        joint(f"Tag.{i}", p, p - 0.178 * Z, "Head")
        joint(f"Chime.{i}", bell, bell + 0.062 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Vigil hide",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/vigil_stag.webp",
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
J = group("Jaw")
eye = finish("Candle eye", (0.958, 0.817, 0.581), 0.26, 0.197, 0.52)
eye.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.551,
    0.483,
    0.372,
    1,
)
ink = finish("Ink", (0.031, 0.014, 0.006), 0.117, 0.412)
tar = finish("Pores", (0.062, 0.025, 0.016))
hoof = finish("Old brass", (0.284, 0.168, 0.062), 0.618, 0.324)
hair = finish("Flax", (0.481, 0.376, 0.239))
fur = finish("Undercoat", (0.241, 0.151, 0.083))
pale = finish("Ivory", (0.632, 0.527, 0.391))
bone = finish("Vellum", (0.557, 0.412, 0.246))
gold = finish("Gilt", (0.583, 0.327, 0.099), 0.759, 0.293)
wood = finish("Burr", (0.188, 0.116, 0.048), 0.251, 0.447)
chime = finish("Prayer bell", (0.979, 0.627, 0.174), 0.313, 0.231, 1.17)
chime.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.763,
    0.457,
    0.211,
    1,
)


def uv(x, y):
    return (x / 674, 1 - y / 710)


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
            (0.227, -0.016, 0.079, 0.066),
            (0.311, -0.013, 0.086, 0.063),
            (0.359, -0.007, 0.071, 0.039),
            (0.382, -0.019, 0.008, 0.005),
        ],
        t,
    )
    a = tau * v
    return (
        head + d * F + (z + h * sin(a)) * Z + w * cos(a) * X,
        H,
        uv(431 + 69 * t, 143 - 91 * (z + h * sin(a))),
    )


grid(23, 36, muzzle, panel)
nose = head + 0.347 * F + 0.017 * Z
oval(nose, 0.086 * X, 0.046 * Y, 0.042 * Z, ink, H)
for s in sides:
    r = s * X
    p = nose + 0.042 * r + 0.041 * F + 0.009 * Z
    oval(p, 0.026 * X, 0.009 * Y, 0.017 * Z, fur, H)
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
    p = head + 0.119 * r + 0.084 * F + 0.039 * Z
    d = 0.73 * r + 0.69 * F
    u = 0.73 * F - 0.69 * r
    bead(p, 0.046, H, fur)
    bead(p + 0.015 * d, 0.035, H, eye)
    bead(p + 0.057 * d + 0.014 * Z + 0.006 * u, 0.0065, H, pale)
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
            uv(431 - 38 * t, 140 - 9 * sin(a)),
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
# The upward cry opens a separate lower jaw.
oval(
    jaw + 0.113 * F - 0.027 * Z,
    0.076 * X,
    0.141 * Y,
    0.043 * Z,
    panel,
    J,
    22,
    13,
    uv(476, 171),
)
oval(jaw + 0.113 * F + 0.004 * Z, 0.066 * X, 0.121 * Y, 0.023 * Z, tar, J)
for s in sides:
    r = s * X
    arc(
        [
            jaw + 0.052 * r,
            jaw + 0.076 * r + 0.114 * F,
            jaw + 0.041 * r + 0.231 * F,
            jaw + 0.247 * F,
        ],
        0.012,
        J,
        fur,
    )
    for j in range(4):
        p = jaw + 0.053 * r + (0.206 - 0.013 * j) * F + 0.013 * Z
        oval(p, 0.009 * X, 0.008 * Y, 0.021 * Z, pale, J, 8, 5)
    for j in range(21):
        p = jaw + r * rand(0.029, 0.068) + rand(0.01, 0.176) * F - 0.044 * Z
        arc(
            [p, p + 0.016 * F - 0.094 * Z, p + rand(-0.017, 0.029) * Y - 0.173 * Z],
            lambda t: 0.004 * taper(t),
            J,
            rng.choice((hair, pale, fur)),
            6,
            4,
        )


def trunk(t, v):
    y, z, w, h = profile(
        [
            (-0.821, 1.371, 0.031, 0.031),
            (-0.73, 1.32, 0.211, 0.302),
            (-0.468, 1.304, 0.256, 0.374),
            (-0.186, 1.261, 0.259, 0.338),
            (0.133, 1.257, 0.237, 0.296),
            (0.395, 1.31, 0.283, 0.266),
            (0.66, 1.305, 0.287, 0.296),
            (0.874, 1.301, 0.219, 0.291),
            (0.983, 1.281, 0.032, 0.045),
        ],
        t,
    )
    a = tau * v
    z += h * sin(a) + 0.008 * sin(9 * a + 17 * t)
    return V((w * cos(a), y, z)), B, uv(316 - 155 * y, 362 - 149 * (z - 1.27))


grid(41, 42, trunk, panel, True)


def throat(t, v):
    d, w, h = profile(
        [
            (-0.163, 0.173, 0.216),
            (0.003, 0.294, 0.349),
            (0.237, 0.247, 0.293),
            (0.503, 0.194, 0.202),
            (0.832, 0.113, 0.152),
            (1.021, 0.057, 0.069),
        ],
        t,
    )
    a = tau * v
    p = (
        neck
        + d * (head - neck).normalized()
        + w * cos(a) * X
        + h * sin(a) * (0.93 * Y + 0.369 * Z).normalized()
    )
    return p, N, uv(436 + 34 * t + 16 * cos(a), 287 - 121 * t - 8 * sin(a))


grid(28, 32, throat, panel)


# A patient train, worn down to individual lengths of warp at the hem.
def train(p, w, d, v, width, phase):
    def strip(t, u):
        r = 1 - (0.941 + 0.172 * sin(31 * u)) * t**4
        q = (
            p
            + t * d
            + 0.024 * sin(12 * t + phase + u) * Y
            + 0.038 * sin(7 * t + phase) * X
        )
        return (
            q + width * (u - 0.5) * r * v + 0.024 * cos(6 * u + 3 * t) * Z,
            w,
            uv(462 + 27 * u, 383 + 126 * t),
        )

    grid(23, 12, strip, panel)
    for j in range(9):
        u = rand(0.026, 0.968)
        q = strip(0.812, u)[0]
        h = q + d * rand(0.164, 0.281)
        arc(
            [q, strip(0.921, u)[0], h],
            lambda t: 0.004 * taper(t),
            w,
            rng.choice((hair, bone, pale)),
            6,
            4,
        )
    for u in [0.031, 0.943]:
        tube(lambda t: strip(t, u)[0], 0.005, w, gold, 19, 5)


for s in sides:
    r = s * X
    for i in range(184):
        t = rand(0.118, 0.889)
        v = rand(-0.243, 0.16)
        p = throat(t, (v if s > 0 else 0.5 - v) % 1)[0]
        length = rand(0.096, 0.399)
        d = V((s * rand(0.018, 0.086), rand(-0.144, 0.186), -length))
        arc(
            [
                p + 0.021 * Z - 0.013 * r,
                p + d * 0.29 + 0.016 * r,
                p + d * 0.712 - 0.036 * Y,
                p + d,
            ],
            lambda t: rand(0.006, 0.017) * taper(t),
            N,
            rng.choice((pale, hair, fur, hair)),
            9,
            4,
        )
    for j in range(51):
        p = tail + r * rand(0, 0.087) + Z * rand(-0.031, 0.116)
        arc(
            [
                p,
                p + 0.181 * Y - 0.041 * Z,
                p + 0.247 * Y - 0.168 * Z,
                p + rand(0.246, 0.414) * Y - rand(0.266, 0.462) * Z,
            ],
            lambda t: 0.018 * taper(t),
            group("Tail"),
            rng.choice((pale, fur, hair)),
            9,
            4,
        )
    for j, y in enumerate([0.681, 0.221, -0.193, -0.354]):
        p = V((s * 0.18, y, 1.522))
        d = V((s * 0.14, 0.106 + 0.102 * sin(j), -0.544 - 0.082 * (j % 3)))
        train(p, B, d, Y, 0.114 + 0.049 * sin(4 * j), s + j)
    # Recessed hollows in the skin of the haunch.
    for j in range(51):
        p = trunk(rand(0.739, 0.857), rand(-0.082, 0.092) + (0 if s > 0 else 0.5))[0]
        r0 = rand(0.007, 0.023)
        ring(p, r0 * Y, r0 * Z, 0.0047, B, fur, 11, 4)
        oval(p + 0.003 * r, 0.009 * X, r0 * Y, r0 * Z, tar, B, 8, 5)
    chain = [
        V((s * 0.021, -0.23, 1.632)),
        V((s * 0.267, -0.387, 1.574)),
        V((s * 0.302, -0.643, 1.448)),
        bell,
    ]
    for j in range(27):
        p = path(chain, j / 26)
        d = (
            path(chain, min(1, (j + 1) / 26)) - path(chain, max(0, (j - 1) / 26))
        ).normalized()
        ring(p, 0.031 * d, 0.016 * (Z if j % 2 else r), 0.005, B, gold, 10, 4)
    for j in range(3):
        c = V((s * 0.287, -0.213 - 0.091 * j, 1.432 - 0.079 * j))
        oval(c, 0.016 * X, 0.052 * Y, 0.052 * Z, hoof, B)
        ring(c + 0.013 * r, 0.052 * Y, 0.052 * Z, 0.007, B, gold)
        arc([c + 0.016 * r - 0.036 * Z, c + 0.016 * r + 0.039 * Z], 0.007, B, gold)
    train(
        V((s * 0.062, -0.837, 1.384)),
        group("Train"),
        V((s * 0.047, 0.026, -0.867)),
        X,
        0.175,
        s,
    )
W = group("Bell")
tube(
    lambda t: bell - 0.243 * Z * t,
    lambda t: 0.021 + 0.043 * sin(pi * t) ** 2 + 0.041 * t * t,
    W,
    gold,
    18,
    16,
)
ring(bell - 0.219 * Z, 0.074 * X, 0.074 * Y, 0.012, W, hoof)
bead(bell - 0.243 * Z, 0.032, W, hoof)
# Weathered braid covers the nape and splits around the bells on the withers.
for j in range(97):
    t = rand(0.384, 0.92)
    v = rand(0.133, 0.368)
    p = throat(t, v)[0]
    u = V((rand(-0.061, 0.061), rand(0.086, 0.179), -rand(0.17, 0.447)))
    arc(
        [p - 0.015 * Y, p + 0.016 * Y, u * 0.41 + p + 0.044 * Y, u + p],
        lambda t: 0.011 * taper(t),
        N,
        rng.choice((fur, hair, pale, hair)),
        8,
        4,
    )
for s in sides:
    for j in range(4):

        def braid(t):
            phase = t * tau * 11 + pi * j / 2
            p = path(
                [
                    V((0.021 * s, 0.171, 1.61)),
                    V((0.162 * s, 0.351, 1.542)),
                    V((0.282 * s, 0.541, 1.401)),
                    V((0.296 * s, 0.673, 1.309)),
                    V((0.184 * s, 0.891, 1.148)),
                ],
                t,
            )
            return p + 0.008 * cos(phase) * X + 0.009 * sin(phase) * Z

        tube(braid, 0.007, B, gold if j == 0 else hair, 99, 5)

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
            uv((394 if fore else 168) + 22 * sin(a0), 389 + 103 * t),
        )

    grid(24, 21, upper, panel, True)
    oval(k, 0.067 * X, 0.076 * Y, 0.09 * Z, panel, shin, 14, 10, uv(390, 502))
    tube(
        lambda t: k.lerp(h, t) + 0.019 * F * sin(pi * t),
        lambda t: 0.044 + 0.021 * cos(t * tau) - 0.009 * sin(t * tau),
        shin,
        panel,
        21,
        15,
        patch(380, 547, 12, 18),
    )
    tube(
        lambda t: k.lerp(h, t) + 0.018 * Y + 0.026 * s * X,
        lambda t: 0.016 + 0.005 * cos(tau * t),
        shin,
        fur,
        13,
        6,
    )
    oval(h, 0.069 * X, 0.074 * Y, 0.084 * Z, panel, foot, 14, 8, uv(391, 592))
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

for s in sides:
    side = s * X
    A = tags[0:8] if s < 0 else tags[8:]

    def bough(points, r):
        arc(
            points,
            lambda t: r
            * (0.118 + 0.882 * (1 - t) ** 0.496)
            * (1 + 0.067 * sin(47 * t)),
            H,
            gold,
            22,
            11,
        )
        for j in range(6):
            a = j * tau / 6
            d = 0.981 * r * (Y * cos(a) + Z * sin(a))
            tube(
                lambda t: path(points, t) + d * taper(t),
                lambda t: 0.007 * taper(t),
                H,
                wood,
                17,
                4,
            )

    bough(
        [
            base - 0.051 * Z,
            base + 0.186 * side,
            A[0],
            A[1],
            A[3],
            A[4],
            A[5],
            A[5] + 0.074 * side + 0.174 * Z,
        ],
        0.046,
    )
    bough(
        [
            A[0],
            A[0] + 0.057 * Z,
            A[0] + 0.129 * Z - 0.043 * side,
            A[0] + 0.231 * Z - 0.028 * side,
        ],
        0.026,
    )
    bough([A[1], A[2], A[2] + 0.136 * Z - 0.03 * side], 0.036)
    bough(
        [A[3], A[3] + 0.186 * Z + 0.091 * side, A[3] + 0.242 * Z + 0.079 * side], 0.029
    )
    bough([A[4], A[4] + 0.094 * Z, A[4] + 0.181 * Z - 0.087 * side], 0.024)
    bough([A[0], A[6], A[7], A[7] + 0.123 * side + 0.076 * Z], 0.029)
    bough([A[6], A[6] + 0.087 * Z + 0.021 * F, A[6] + 0.158 * Z - 0.043 * side], 0.019)
for j, c in enumerate(tags):
    w = group(f"Tag.{j}")
    ring(c, 0.029 * Y, 0.041 * Z, 0.009, H, hoof)
    ring(c - 0.029 * Z, 0.021 * X, 0.026 * Z, 0.005, w, gold, 13, 5)
    l = rand(0.149, 0.211)

    def tag(t, v):
        p = (
            c
            - (0.047 + l * t) * Z
            + X * 0.021 * cos(tau * v)
            + 0.006 * sin(tau * v) * Y
            + 0.011 * t * t * Y
        )
        return p, w, uv(309 + 4 * cos(tau * v), 118 + 31 * t)

    grid(9, 8, tag, bone, True)
    for k in range(5):
        q = tag(0.151 + 0.17 * k, 0.75)[0]
        for s in sides:
            bead(q + s * 0.004 * Y, 0.004, w, ink)
    for s in sides:
        tube(lambda t: tag(t, s * 0.25 + 0.25)[0], 0.0028, w, gold, 9, 4)

# Each tag gives up an arc of light when the prayer bell rings.
for j in range(len(tags)):
    w = group(f"Chime.{j}")
    arc(
        [bell - 0.113 * X + 0.013 * Y, bell, bell + 0.113 * X + 0.013 * Y],
        0.008,
        w,
        chime,
        9,
        6,
    )
    arc(
        [bell - 0.111 * X + 0.128 * Z, bell + 0.216 * Z, bell + 0.111 * X + 0.128 * Z],
        0.007,
        w,
        chime,
        13,
        6,
    )
    arc([bell, bell + 0.348 * Z], 0.009, w, chime, 7, 6)
    bead(bell + 0.349 * Z, 0.017, w, chime)
mesh.finish("Litany of Patients")
counts = dict(Idle=116, Move=48, Attack=114, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    walk = float(name == "Move")
    listen = beat("Idle", 0.09, 0.242, 0.389, 0.709)
    query = beat("Idle", 0.452, 0.619, 0.731, 0.916)
    brace = cue(1, 19, 25, 43)
    cry = cue(17, 37, 51, 72)
    toll = cue(44, 59, 68, 82)
    recoil = cue(61, 79, 91, 111)
    hit = beat("Hit", 0, 0.206, 0.264, 0.529)
    answer = beat("Hit", 0.233, 0.511, 0.598, 0.906)
    sing = beat("Victory", 0.061, 0.286, 0.721, 0.911)
    toss = beat("Victory", 0.243, 0.461, 0.501, 0.671)
    kneel = beat("Yield", 0.061, 0.708)
    bow = beat("Yield", 0.359, 0.91)
    shift = V(
        (
            0.021 * sin(p) + 0.034 * walk * cos(p) - 0.033 * brace + 0.059 * hit,
            0.017 * cos(p) + 0.083 * brace - 0.063 * toll + 0.076 * hit + 0.193 * kneel,
            -0.016
            + 0.011 * cos(p)
            - 0.027 * walk * (1 + cos(2 * p))
            - 0.046 * brace
            - 0.042 * toll
            - 0.057 * hit
            + 0.028 * sing
            - 0.279 * kneel,
        )
    )
    body = Q(
        X,
        -0.019 * sin(p)
        + 0.052 * walk * sin(2 * p)
        + 0.082 * brace
        - 0.067 * cry
        + 0.115 * toll
        + 0.076 * answer
        - 0.091 * sing
        + 0.471 * kneel,
    )
    key("Root", body, shift)
    bend = Q(
        Z,
        0.044 * sin(p)
        - 0.226 * listen
        + 0.114 * query
        + 0.104 * brace
        - 0.091 * toll
        - 0.186 * hit
        + 0.179 * answer
        + 0.126 * sing,
    ) @ Q(
        X,
        0.017 * cos(p)
        + 0.074 * walk * cos(2 * p)
        + 0.111 * brace
        - 0.227 * cry
        + 0.178 * toll
        - 0.062 * recoil
        + 0.124 * hit
        - 0.191 * sing
        + 0.176 * bow,
    )
    key("Neck", bend)
    gaze = (
        Q(
            Z,
            0.036 * sin(p)
            - 0.236 * listen
            + 0.144 * query
            - 0.083 * brace
            + 0.049 * cry
            - 0.212 * hit
            + 0.16 * sing * sin(2 * p),
        )
        @ Q(Y, 0.026 * cos(p) - 0.13 * listen + 0.106 * hit + 0.086 * toss)
        @ Q(
            X,
            -0.237
            + 0.043 * sin(2 * p)
            + 0.078 * walk
            + 0.251 * brace
            - 0.24 * cry
            + 0.276 * toll
            + 0.231 * answer
            - 0.191 * sing
            + 0.132 * toss
            + 0.417 * bow,
        )
    )
    key("Head", gaze)
    key(
        "Jaw",
        Q(
            X,
            0.119
            + 0.036 * sin(3 * p)
            + 0.089 * query
            + 0.052 * walk
            + 0.358 * cry
            + 0.137 * toll
            + 0.13 * hit
            + 0.341 * sing
            - 0.079 * bow,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.238 * sin(2 * p)
            + 0.121 * walk
            - 0.216 * brace
            + 0.261 * toll
            + 0.351 * hit
            - 0.221 * bow,
        ),
    )
    pendulum = Q(
        X,
        0.091 * sin(p)
        + 0.232 * walk * sin(2 * p)
        - 0.391 * brace
        + 0.566 * cry
        - 0.87 * toll
        + 0.393 * recoil
        - 0.346 * hit
        + 0.214 * answer
        + 0.196 * toss
        + 0.471 * kneel,
    )
    key("Bell", body.inverted() @ pendulum)
    key(
        "Train",
        body.inverted()
        @ Q(
            X,
            0.039 * sin(p) - 0.153 * walk + 0.143 * brace - 0.211 * toll - 0.99 * kneel,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.171 * sin(p + s)
                    + 0.198 * walk
                    - 0.294 * listen
                    + 0.241 * query
                    + 0.347 * cry
                    + 0.424 * hit
                    + 0.116 * sing
                    - 0.294 * bow
                ),
            ),
        )
    total = body @ bend @ gaze
    for j, q in enumerate(tags):
        drift = Q(
            X,
            0.087 * sin(2 * p + 0.717 * j)
            + 0.264 * walk * cos(2 * p)
            - 0.24 * brace
            + 0.246 * cry
            - 0.399 * toll
            + 0.18 * recoil
            + 0.196 * hit
            - 0.143 * bow,
        ) @ Q(Y, 0.048 * cos(p + j) + 0.147 * hit + 0.108 * toss)
        key(f"Tag.{j}", total.inverted() @ drift)
        out = cue(37 + j * 0.74, 64, 69, 91 - j * 0.41)
        a = tau * j / len(tags)
        source = root + body @ (bell - root) + shift - 0.219 * (pendulum @ Z)
        end = V((0.673 * sin(a), -2.381 - 0.673 * cos(a), 0.069))
        loc = source.lerp(end, out) + 0.309 * sin(pi * out) * Z
        n = f"Chime.{j}"
        key(
            n,
            body.inverted() @ Q(Z, a),
            body.inverted() @ (loc - shift - root) + root - bell,
        )
        rig.pose.bones[n].scale = (0.008 + 0.992 * out,) * 3
        rig.pose.bones[n].keyframe_insert("scale", frame=round(t * counts[name]))
    for id, (a, k, h, s, fore) in legs.items():
        phase = p + pi * ((s > 0) + fore)
        target = h + walk * (
            0.273 * cos(phase) * Y + 0.184 * max(0, sin(phase)) ** 2 * Z
        )
        if fore:
            target += 0.437 * kneel * Y
        uq, lq, delta = solve(
            a,
            k,
            h,
            root + shift + body @ (a - root),
            target,
            (F if fore else Y) + 0.033 * s * X,
        )
        key("Leg" + id, body.inverted() @ uq, body.inverted() @ delta)
        key("Shin" + id, uq.inverted() @ lq)
        key("Hoof" + id, lq.inverted())


bake(rig, tuple(counts.values()), pose)
