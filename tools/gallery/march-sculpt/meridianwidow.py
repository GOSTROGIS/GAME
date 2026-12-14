"""Meridian Widow • Salt Waste Frontier. Blender 4.3 -- model.glb."""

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
    "Meridian Widow", bpy.data.armatures.new("Divided Noon")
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
rng = random.Random(154694)
rand = rng.uniform
root = 0.201 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.863 * Z
head = 2.367 * Z
joint("Head", head, head + 0.356 * Z, "Root")
for s in sides:
    joint(f"Half.{s}", root + 0.024 * s * X, head + 0.024 * s * X, "Root")
    joint(f"Face.{s}", head + 0.027 * s * X, head + 0.027 * s * X + 0.311 * Z, "Head")
    joint(
        f"Arc.{s}",
        root + 0.062 * Z + s * 0.021 * F,
        root + 0.492 * Z + 0.392 * s * X,
        "Root",
    )
noon = V((0, -1.986, 0.083))
joint("Noon", noon, noon + 0.192 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Dead salt",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/white-ague/meridian-widow-v3.png",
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


B = group("Root")
H = group("Head")
night = finish("Incision", (0.006, 0.005, 0.009), 0.049, 0.863)
cold = finish("Midnight arc", (0.067, 0.046, 0.123), 0.418, 0.319)
lip = finish("Violet steel", (0.231, 0.171, 0.322), 0.867, 0.312)
pearl = finish("Rose quartz", (0.519, 0.451, 0.434), 0.171, 0.415)
ash = finish("Old salt", (0.218, 0.194, 0.177), 0.073, 0.876)
glint = finish("Last light", (0.563, 0.379, 0.891), 0.091, 0.273, 1.087)
glint.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.563,
    0.379,
    0.891,
    1,
)


def uv(x, y):
    return (x / 480, 1 - y / 720)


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


profile_row = [
    (0.121, 0.027, 0.023, 0.011),
    (0.289, 0.097, 0.081, 0.014),
    (0.496, 0.063, 0.076, 0.016),
    (0.711, 0.089, 0.103, 0.017),
    (0.997, 0.137, 0.127, 0.017),
    (1.193, 0.121, 0.115, 0.017),
    (1.456, 0.176, 0.139, 0.021),
    (1.676, 0.228, 0.173, 0.022),
    (1.792, 0.271, 0.194, 0.024),
    (1.893, 0.166, 0.142, 0.018),
    (2.024, 0.109, 0.116, 0.016),
    (2.166, 0.171, 0.138, 0.024),
    (2.329, 0.276, 0.186, 0.021),
    (2.386, 0.151, 0.124, 0.018),
    (2.441, 0.079, 0.079, 0.017),
    (2.527, 0.089, 0.096, 0.017),
    (2.637, 0.117, 0.123, 0.017),
    (2.728, 0.097, 0.107, 0.013),
    (2.791, 0.022, 0.041, 0.009),
]


def shape(t, v, s):
    z, x, y, g = profile(profile_row, t)
    a = pi * v
    dent = 0.123 * exp(-(((z - 0.871) / 0.619) ** 4))
    d = (1 - dent) * cos(a)
    seam = 0.037 * sin(z * 13.86) * min(1, max(0, (z - 1.321) * 3)) - 0.014
    wing = exp(-(((z - 1.784) / 0.052) ** 2)) + exp(-(((z - 2.329) / 0.036) ** 2))
    return (
        (s * (g + (x - g) * sin(a)) + seam * d) * X
        + y * d * F
        + (z + 0.041 * wing * sin(a) ** 4) * Z
    )


def bind(t):
    return mix(f"Half.{s}", f"Face.{s}", ease((t - 0.703) / 0.113))


for s in sides:
    grid(
        89,
        25,
        lambda t, v: (
            shape(t, v, s),
            bind(t),
            uv(199 + 17 * cos(pi * v), 336 - 73 * t),
        ),
        panel,
        s < 0,
    )
    grid(
        89,
        8,
        lambda t, v: (shape(t, 0, s).lerp(shape(t, 1, s), v), bind(t), uv(227, 214)),
        night,
        s > 0,
    )
    for k in [0, 1]:
        tube(lambda t: shape(t, k, s), 0.009, bind, night, 112, 6)
        grid(
            5,
            21,
            lambda t, v: (
                shape(k, v, s).lerp(shape(k, 0, s).lerp(shape(k, 1, s), v), t),
                bind(k),
                uv(202, 293),
            ),
            ash,
            (s < 0) != (k == 0),
        )
    for i in range(62):
        t = (i + 0.916) / 63
        z, x, y, g = profile(profile_row, t)
        n = max(6, round((x + y) * 43))
        for j in range(n):
            v = (j + 0.527 + 0.203 * (-1) ** i) / n
            if s == 1 and t > 0.841 and t < 0.947 and v < 0.346:
                continue
            a = pi * v
            d = cos(a) * F + sin(a) * X * s
            w = d.cross(Z)
            p = shape(t, v, s)
            length = rand(0.041, 0.082)
            radius = (x + y) * 0.934 / n
            if z > 1.733 and z < 1.831 or z > 2.293 and z < 2.372:
                length *= 1.43

            def scale(u, k):
                f = 2 * k - 1
                b = radius * f * (0.941 - 0.816 * u**4)
                return (
                    p
                    + w * b
                    + Z * (0.027 - u * length)
                    + d * (0.007 + 0.018 * u * u - 0.004 * f * f),
                    bind(t),
                    uv(191 + 23 * k, 288 + 27 * u),
                )

            grid(3, 4, scale, panel if (j + i) % 7 else pearl if i % 3 else ash)
    # Blunt icicles below the shoulder and hip cornices.
    for t in [8 / 18, 12 / 18]:
        for j in range(13):
            v = 0.117 + 0.773 * (j / 13)
            a = shape(t, v, s)
            arc(
                [a, a - rand(0.056, 0.166) * Z],
                lambda u: 0.0047 * (1 - 0.939 * u),
                bind(t),
                pearl,
                5,
                4,
            )


# One smooth cheek of salt, irregular as a naturally cleaved crystal.
def cheek(t, v):
    h = 0.828 + 0.139 * t
    k = 0.023 + 0.313 * v * sin(t * pi) ** 0.37
    p = shape(h, k, 1)
    d = cos(pi * k) * F + sin(pi * k) * X
    return (
        p + d * (0.017 + 0.024 * sin(t * pi) * sin(pi * v) ** 2),
        group("Face.1"),
        uv(246 + 16 * v, 57 + 21 * t),
    )


grid(12, 10, cheek, ash)
for s in sides:
    w = group(f"Arc.{s}")

    def crescent(t, v=0):
        q = [
            -0.341 * s * X - 0.091 * Z,
            -0.014 * s * X,
            0.314 * s * X + 0.154 * Z,
            0.521 * s * X + 0.403 * Z,
            0.556 * s * X + 0.719 * Z,
            0.463 * s * X + (0.927 - 0.076 * s) * Z,
        ]
        return (
            root
            + 0.066 * Z
            + 0.021 * s * F
            + path(q, t)
            + sin(pi * t) * (0.017 * v * F + 0.015 * v * X)
        )

    tube(
        lambda t: crescent(t),
        lambda t: 0.032 * sin(pi * t) ** 0.88 + 0.0004,
        w,
        cold,
        44,
        8,
    )
    for j in sides:
        tube(
            lambda t: crescent(t, j * 1.217),
            lambda t: 0.005 * sin(pi * t) ** 0.51 + 0.0002,
            w,
            lip,
            43,
            6,
        )
N = group("Noon")
for s in sides:
    arc(
        [
            noon + 0.136 * s * X - 0.932 * F,
            noon + 0.343 * s * X - 0.267 * F,
            noon,
            noon + 0.427 * F - 0.186 * s * X,
        ],
        lambda t: 0.012 * sin(pi * t) + 0.0001,
        N,
        glint,
        29,
        6,
    )
    ring(noon + 0.014 * s * Z, 0.427 * X, 0.427 * F, 0.009, N, cold, 42, 6)
oval(noon + 0.289 * Z, 0.067 * X, 0.067 * Y, 0.346 * Z, glint, N)

mesh.finish("Divided Noon")
counts = dict(Idle=136, Move=62, Attack=98, Hit=31, Victory=122, Yield=97)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    survey = beat("Idle", 0.062, 0.318, 0.559, 0.824)
    turn = cue(2, 29, 33, 51)
    meet = cue(34, 52, 54, 73)
    release = cue(54, 72, 77, 91)
    hit = beat("Hit", 0.018, 0.154, 0.237, 0.629)
    brace = beat("Hit", 0.231, 0.463, 0.532, 0.871)
    pray = beat("Victory", 0.073, 0.268, 0.647, 0.981)
    moon = beat("Victory", 0.239, 0.421, 0.616, 0.842)
    drift = beat("Yield", 0.063, 0.713)
    mourn = beat("Yield", 0.276, 0.933)
    shift = V(
        (
            0.017 * sin(p) + 0.176 * walk * cos(p) - 0.094 * hit,
            0.026 * cos(p)
            + 0.151 * walk * sin(p)
            + 0.119 * turn
            - 0.287 * meet
            + 0.164 * hit,
            0.074
            + 0.037 * sin(p)
            + 0.079 * walk * (1 + cos(2 * p))
            + 0.191 * turn
            - 0.033 * meet
            + 0.077 * hit
            + 0.247 * pray
            - 0.082 * drift,
        )
    )
    base = Q(
        Z,
        0.077 * sin(p)
        + 0.241 * walk * sin(p)
        + 0.219 * survey
        - 0.271 * hit
        + 0.167 * pray
        - 0.163 * mourn,
    ) @ Q(
        X,
        0.014 * cos(p)
        + 0.126 * walk
        + 0.072 * turn
        + 0.139 * meet
        - 0.201 * hit
        + 0.088 * brace
        - 0.134 * moon
        + 0.46 * mourn,
    )
    key("Root", base, shift)
    look = Q(
        Z,
        0.136 * sin(p)
        + 0.373 * survey
        - 0.189 * turn
        + 0.134 * meet
        - 0.416 * hit
        + 0.164 * pray,
    ) @ Q(
        X,
        0.039 * cos(2 * p)
        - 0.196 * turn
        + 0.169 * meet
        + 0.089 * brace
        - 0.186 * moon
        + 0.227 * mourn,
    )
    key("Head", look)
    for s in sides:
        half = Q(
            Y,
            s
            * (
                0.009
                + 0.004 * sin(p)
                + 0.022 * walk
                + 0.123 * turn
                + 0.017 * meet
                + 0.041 * release
                + 0.057 * hit
                + 0.077 * pray
                + 0.116 * drift
            ),
        ) @ Q(
            Z,
            s
            * (
                0.016
                + 0.009 * sin(2 * p)
                + 0.164 * turn
                - 0.016 * meet
                + 0.064 * brace
                + 0.181 * moon
            ),
        )
        key(f"Half.{s}", half)
        key(f"Face.{s}", half, look.inverted() @ (half @ (head - root) - (head - root)))
        shadow = s * (
            0.076 * sin(p + s)
            + 0.374 * walk * sin(p + s)
            - 0.179 * survey
            + 0.811 * turn
            - 1.571 * meet
            + 0.463 * release
            - 0.421 * hit
            + 0.196 * brace
            + 1.374 * pray
            - 0.872 * moon
            - 0.511 * drift
        )
        key(
            f"Arc.{s}",
            Q(Z, shadow)
            @ Q(
                Y,
                s
                * (
                    0.056 * cos(p)
                    + 0.131 * turn
                    - 0.107 * meet
                    + 0.073 * release
                    + 0.129 * hit
                    + 0.227 * pray
                    - 0.096 * drift
                ),
            ),
        )
    key(
        "Noon", base.inverted(), base.inverted() @ (noon - root - shift) - (noon - root)
    )
    b = rig.pose.bones["Noon"]
    b.scale = (0.002 + 0.998 * cue(38, 52, 55, 68),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
