"""Bootlace Leveret • Graven March. Blender 4.3 -- model.glb."""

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
    "Bootlace Leveret", bpy.data.armatures.new("Muster knot")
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
rng = random.Random(470073)
rand = rng.uniform
root = Z * 0.711
bones["Root"].head = root
bones["Root"].tail = root + 0.231 * F
neck = 0.363 * F + 0.838 * Z
head = 0.543 * F + 1.081 * Z
tail = 0.617 * Y + 0.821 * Z
joint("Neck", neck, head, "Root")
joint("Head", head, head + 0.181 * F, "Neck")
joint("Tail", tail, tail + 0.137 * Y, "Root")
legs = {}
for i in range(4):
    front = i < 2
    s = 1 if i % 2 else -1
    a = V((s * 0.138, -0.326, 0.743)) if front else V((s * 0.157, 0.343, 0.766))
    b = V((s * 0.163, -0.227, 0.486)) if front else V((s * 0.186, 0.171, 0.518))
    c = V((s * 0.182, -0.411, 0.276)) if front else V((s * 0.198, 0.517, 0.313))
    h = (
        V((s * 0.194, -0.539, 0.047))
        if front
        else V((s * 0.216, 0.32 + 0.094 * s, 0.047))
    )
    legs[i] = front, s, a, b, c, h
    joint(f"Leg.{i}", a, b, "Root")
    joint(f"Shin.{i}", b, c, f"Leg.{i}")
    joint(f"Hock.{i}", c, h, f"Shin.{i}")
    joint(f"Paw.{i}", h, h + 0.124 * F, f"Hock.{i}")
for s in sides:
    p = head + 0.064 * s * X + 0.098 * Z
    joint(f"Ear.{s}", p, p + 0.319 * Y, "Head")
    joint(f"Lace.{s}", p + 0.371 * Y + 0.121 * Z, p + 0.729 * Y + 0.121 * Z, f"Ear.{s}")
    joint(f"End.{s}", p + 0.831 * Y + 0.116 * Z, p + 1.096 * Y + 0.112 * Z, f"Lace.{s}")
    joint(
        f"Blink.{s}",
        head + 0.136 * s * X + 0.041 * F + 0.029 * Z,
        head + 0.136 * s * X + 0.041 * F - 0.091 * Z,
        "Head",
    )
mark = V((0, -0.743, 0.027))
joint("Landing", mark, mark + 0.071 * F, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Field hare",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/furlough_hares/bootlace-leveret-v1.png",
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
T = group("Tail")
N = group("Neck")
cream = finish("Beech", (0.454, 0.308, 0.165), 0.039, 0.719)
dun = finish("Down", (0.201, 0.123, 0.059), 0.04, 0.794)
ash = finish("Undercoat", (0.084, 0.049, 0.027), 0.056, 0.78)
hide = finish("Velvet", (0.129, 0.047, 0.029), 0.124, 0.661)
toe = finish("Aglet", (0.149, 0.109, 0.069), 0.247, 0.529)
pupil = finish("Pupil", (0.006, 0.004, 0.003), 0.107, 0.146)
white = finish("Glint", (0.833, 0.801, 0.741), 0.02, 0.162)
rust = finish("Copper", (0.366, 0.211, 0.086), 0.721, 0.318)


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


def tuft(p, d, r, w, m=panel):
    arc(
        [p, p + 0.52 * d, p + d],
        lambda t: r * (1.036 - t),
        w,
        m,
        4,
        4,
        lambda t, v: uv(271 + 19 * v, 264 + 51 * t),
    )


# A narrow nasal bridge, broad malar arch and soft muzzle are one surface.
def skull(t, v):
    y, z, x, h = profile(
        [
            (-0.119, 0.011, 0.0001, 0.0001),
            (-0.069, 0.024, 0.118, 0.117),
            (0.019, 0.013, 0.149, 0.132),
            (0.089, -0.012, 0.129, 0.119),
            (0.157, -0.051, 0.092, 0.096),
            (0.227, -0.083, 0.071, 0.069),
            (0.266, -0.086, 0.0001, 0.0001),
        ],
        t,
    )
    return head + y * F + Z * (z + h * sin(tau * v)) + x * cos(tau * v) * X


grid(
    22,
    32,
    lambda t, v: (
        skull(t, v),
        H,
        uv(152 - 49 * t + 9 * cos(tau * v), 169 + 68 * t - 26 * sin(tau * v)),
    ),
    panel,
)
for s in sides:
    center = head + 0.136 * s * X + 0.063 * F + 0.018 * Z
    out = (0.839 * s * X + 0.546 * F).normalized()
    A = Z.cross(out)

    def eyed(a, r=1):
        return center + r * (0.032 * A * cos(a) + 0.046 * Z * sin(a)) + 0.018 * out

    oval(center, 0.036 * A, 0.024 * out, 0.052 * Z, ash, H, 22, 12)
    oval(center + 0.011 * out, 0.027 * A, 0.021 * out, 0.039 * Z, rust, H, 22, 14)
    oval(center + 0.017 * out, 0.023 * A, 0.017 * out, 0.034 * Z, pupil, H, 24, 15)
    bead(center + 0.034 * out + 0.016 * Z - 0.004 * A, 0.005, H, white)
    bead(center + 0.033 * out + 0.009 * Z + 0.007 * A, 0.002, H, white)
    for i in sides:
        tube(lambda t: eyed(i * pi * t), 0.006, H, ash, 17, 6)
        tube(
            lambda t: eyed(i * pi * t, 1.218), 0.006, H, dun if i > 0 else cream, 17, 6
        )
    tuft(eyed(0.396), 0.043 * Y + 0.026 * Z, 0.006, H, dun)
    q = head + 0.039 * s * X + 0.212 * F - 0.114 * Z
    oval(q, 0.054 * X, 0.051 * F, 0.047 * Z, panel, H, 17, 12, uv(109, 235))
    for j in range(8):
        h = q + 0.031 * F + rand(-0.014, 0.011) * Z + 0.017 * s * X
        bead(h, 0.0029, H, ash)
        f = (
            h
            + rand(0.119, 0.224) * s * X
            + rand(0.033, 0.119) * F
            + rand(-0.098, 0.081) * Z
        )
        arc(
            [h, h.lerp(f, 0.456) + 0.026 * Z, f],
            lambda t: 0.0016 * (1 - 0.947 * t),
            H,
            cream,
            9,
            4,
        )
    for j in range(46):
        p = skull(rand(0.119, 0.383), rand(0.01, 0.25) if s > 0 else rand(0.25, 0.49))
        tuft(p, 0.031 * Y + 0.019 * Z + 0.009 * s * X, 0.007, H, dun if j % 3 else ash)
    # A separate thin lid falls over the eye when hit.
    grid(
        5,
        14,
        lambda t, v: (
            eyed(pi * v) + (0.012 + 0.006 * sin(pi * v)) * out - 0.019 * t * Z,
            group(f"Blink.{s}"),
            uv(118 + 14 * v, 157 + 11 * t),
        ),
        panel,
        s < 0,
    )
nose = head + 0.261 * F - 0.086 * Z
for s in sides:
    p = nose + 0.013 * s * X
    oval(p, 0.018 * X, 0.016 * F, 0.016 * Z, ash, H, 16, 7)
    arc([nose + 0.007 * F, p + 0.011 * s * X + 0.014 * Z], 0.003, H, pupil)
    arc([nose, nose - 0.043 * Z, nose + 0.037 * s * X - 0.063 * Z], 0.002, H, ash)
for s in sides:
    o = head + 0.064 * s * X + 0.098 * Z

    def leather(t, v):
        d = 0.083 * s * (1 + 0.926 * sin(pi * t)) + 0.037 * cos(11 * t)
        h = (
            0.17 * sin(pi * t)
            + 0.109 * sin(3.133 * pi * t)
            - 0.196 * t**4
            + 0.086 * s * sin(pi * t)
        )
        tangent = (
            Y + Z * (0.556 * cos(pi * t) + 1.061 * cos(3.133 * pi * t) - 0.784 * t**3)
        ).normalized()
        A = X * cos(t * 2.88 + s * 0.33) + X.cross(tangent) * sin(t * 2.88 + s * 0.33)
        return (
            o
            + 1.378 * t * Y
            + Z * h
            + X * d * t
            + (0.063 + 0.019 * sin(7 * t)) * (1 - 0.972 * t**2) * (2 * v - 1) * A
        )

    def lace(t):
        return (
            mix(f"Ear.{s}", f"Lace.{s}", ease((t - 0.211) / 0.198))
            if t < 0.483
            else mix(f"Lace.{s}", f"End.{s}", ease((t - 0.506) / 0.239))
        )

    for k in sides:
        grid(
            43,
            7,
            lambda t, v: (
                leather(t, v) + 0.004 * k * Z,
                lace(t),
                uv(211 + 17 * v, 110 + 91 * t),
            ),
            panel if k > 0 else hide,
            k < 0,
        )
        tube(
            lambda t: leather(t, 0.5 + 0.5 * k),
            lambda t: 0.009 * (1 - 0.813 * t),
            lace,
            ash,
            42,
            5,
        )
    arc(
        [leather(0.971, 0.5), leather(1, 0.5) + 0.026 * Y - 0.037 * Z],
        0.006,
        group(f"End.{s}"),
        toe,
    )


def body(t, v):
    y, z, r, h = profile(
        [
            (-0.559, 0.687, 0.0001, 0.0001),
            (-0.413, 0.698, 0.179, 0.231),
            (-0.238, 0.667, 0.213, 0.261),
            (0.061, 0.68, 0.18, 0.192),
            (0.314, 0.724, 0.233, 0.238),
            (0.503, 0.781, 0.206, 0.224),
            (0.627, 0.774, 0.0001, 0.0001),
        ],
        t,
    )
    return y * Y + r * cos(tau * v) * X + (z + h * sin(tau * v)) * Z


grid(
    26,
    26,
    lambda t, v: (body(t, v), B, uv(229 + 89 * t, 286 - 34 * sin(tau * v))),
    panel,
    True,
)
for j in range(347):
    t = rand(0.027, 0.964)
    v = rand(0, 1)
    d = cos(tau * v) * X + sin(tau * v) * Z
    q = body(t, v) - 0.013 * d
    tuft(
        q,
        rand(0.028, 0.082) * Y + rand(0.021, 0.041) * d,
        0.008,
        B,
        dun if j % 7 == 1 else ash if j % 9 == 1 else panel,
    )
oval(neck, 0.143 * X, 0.226 * Y, 0.219 * Z, panel, N, 23, 14, uv(148, 311))
arc(
    [neck - 0.143 * Z + 0.06 * Y, neck + 0.086 * F, head],
    lambda t: 0.156 - 0.051 * t,
    N,
    panel,
    16,
    16,
    lambda t, v: uv(154 + 21 * v, 332 - 136 * t),
)
for i in range(76):
    v = rand(-0.156, 0.156)
    p = neck + v * X + (0.201 - 0.531 * abs(v)) * F + rand(-0.136, 0.046) * Z
    tuft(p, 0.026 * F - 0.081 * Z, 0.011, N, cream if i % 6 == 0 else panel)
ring(neck + 0.236 * F - 0.106 * Z, 0.049 * X, 0.066 * Z, 0.014, N, toe, 28, 8)
ring(neck + 0.247 * F - 0.106 * Z, 0.046 * X, 0.061 * Z, 0.004, N, rust, 28, 5)
oval(tail + 0.071 * Y, 0.079 * X, 0.147 * Y, 0.087 * Z, panel, T, 17, 11, uv(371, 311))
for i in range(37):
    q = tail + 0.104 * Y + rand(-0.061, 0.061) * X + rand(-0.063, 0.063) * Z
    tuft(q, 0.136 * Y + 0.064 * Z, 0.014, T, cream if i % 3 == 0 else dun)
for i, (front, s, a, b, c, h) in legs.items():
    u = group(f"Leg.{i}")
    v = group(f"Shin.{i}")
    g = group(f"Hock.{i}")
    w = group(f"Paw.{i}")
    if not front:
        oval(
            a.lerp(b, 0.512),
            0.116 * X,
            0.172 * Y,
            0.201 * Z,
            panel,
            u,
            18,
            12,
            uv(306, 344),
        )
    for x, y, m, r in [
        (a, b, u, 0.084 if front else 0.113),
        (b, c, v, 0.047 if front else 0.083),
        (c, h, g, 0.038),
    ]:
        d = y - x
        tube(
            lambda t: x + d * t,
            lambda t: r * (1.071 - 0.367 * t + 0.063 * cos(t * tau)),
            m,
            panel,
            14,
            13,
            lambda t, v: uv(146 + 21 * v, 383 + 91 * t),
        )
        oval(
            y,
            0.813 * r * X,
            0.869 * r * Y,
            0.811 * r * Z,
            panel,
            m,
            11,
            7,
            uv(168, 373),
        )
        for j in range(24):
            p = x.lerp(y, rand(0.091, 0.847)) + 0.727 * r * s * X
            tuft(p, 0.013 * s * X + 0.034 * Y - 0.026 * Z, 0.008, m)
    oval(h + 0.047 * F, 0.047 * X, 0.092 * Y, 0.042 * Z, panel, w, 15, 11, uv(159, 616))
    oval(h + 0.033 * F - 0.032 * Z, 0.034 * X, 0.042 * Y, 0.0148 * Z, hide, w, 12, 8)
    for j in range(4):
        q = h + 0.023 * (1.5 - j) * X + (0.113 - 0.011 * abs(j - 1.5)) * F - 0.021 * Z
        oval(q, 0.014 * X, 0.039 * Y, 0.021 * Z, dun, w, 13, 8)
        oval(q - 0.014 * Z, 0.011 * X, 0.022 * Y, 0.0118 * Z, hide, w, 11, 6)
        arc(
            [q + 0.027 * F, q + 0.041 * F - 0.004 * Z, q + 0.056 * F - 0.019 * Z],
            lambda t: 0.008 * (1.059 - t),
            w,
            toe,
            7,
            6,
        )
for j in range(136):
    t = rand(0.193, 0.793)
    v = rand(0.081, 0.451)
    d = X * cos(tau * v) + Z * sin(tau * v)
    tuft(
        skull(t, v) - 0.004 * d,
        0.015 * d + 0.029 * Y,
        0.004,
        H,
        dun if j % 3 == 0 else panel,
    )
for j in range(149):
    a = rand(-1.18, 1.18)
    p = neck + 0.133 * sin(a) * X + 0.184 * cos(a) * F + rand(-0.127, 0.073) * Z
    tuft(
        p,
        sin(a) * 0.036 * X + 0.043 * cos(a) * F - 0.047 * Z,
        0.008,
        N,
        panel if j % 3 else dun,
    )
for i, (front, s, a, b, c, h) in legs.items():
    if not front:
        u = group(f"Leg.{i}")
        for j in range(131):
            v = rand(-pi, pi)
            z = rand(-0.86, 0.83)
            d = sin(v) * Y + cos(v) * X
            q = (
                a.lerp(b, 0.512)
                + 0.194 * z * Z
                + sqrt(1 - z * z) * (0.109 * cos(v) * X + 0.167 * sin(v) * Y)
            )
            tuft(
                q,
                0.022 * d + 0.037 * Y - 0.038 * Z,
                rand(0.006, 0.011),
                u,
                panel if j % 7 else dun,
            )

# A low puff of dust on the forepaw line is visible only during landing.
g = group("Landing")
for j in range(28):
    p = mark + rand(-0.297, 0.297) * X + rand(0.028, 0.124) * Y
    q = p + rand(0.007, 0.077) * Z + rand(-0.043, 0.043) * X
    arc([p, q], lambda t: 0.009 * (1.037 - t), g, dun, 4, 4)
    bead(q, 0.006, g, cream)
mesh.finish("Muster knot")
counts = dict(Idle=96, Move=38, Attack=82, Hit=29, Victory=98, Yield=79)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    walk = float(name == "Move")
    perk = beat("Idle", 0.063, 0.218, 0.411, 0.764)
    knot = cue(2, 17, 24, 36)
    crouch = cue(12, 23, 26, 31)
    land = cue(28, 40, 46, 76)
    skid = cue(37, 42, 45, 54)
    air = sin(pi * max(0, min(1, (82 * t - 28) / 12))) if name == "Attack" else 0
    hit = beat("Hit", 0.021, 0.184, 0.269, 0.622)
    recover = beat("Hit", 0.187, 0.468, 0.531, 0.921)
    joy = beat("Victory", 0.079, 0.273, 0.583, 0.931)
    sniff = beat("Victory", 0.317, 0.469, 0.563, 0.818)
    sink = beat("Yield", 0.039, 0.733)
    drop = beat("Yield", 0.261, 0.891)
    offset = V((0.314 * land, -1.191 * land, 0.344 * air))
    shift = offset + V(
        (
            0.011 * sin(p) + 0.041 * walk * cos(p) - 0.138 * crouch - 0.133 * hit,
            0.026 * cos(p) + 0.049 * crouch + 0.094 * hit - 0.071 * sink,
            -0.036
            + 0.012 * cos(2 * p)
            - 0.033 * walk
            - 0.027 * walk * cos(2 * p)
            - 0.132 * crouch
            - 0.108 * skid
            - 0.084 * hit
            - 0.181 * sink,
        )
    )
    turn = Q(Z, 0.089 * sin(p) - 0.321 * crouch + 0.217 * air - 0.123 * hit) @ Q(
        X,
        0.029 * cos(p)
        + 0.073 * walk * cos(2 * p)
        + 0.164 * crouch
        + 0.106 * skid
        - 0.173 * hit
        - 0.289 * joy
        + 0.202 * drop,
    )
    key("Root", turn, shift)
    key(
        "Neck",
        Q(Z, 0.069 * sin(p) + 0.233 * perk + 0.117 * hit - 0.123 * drop)
        @ Q(
            X,
            0.069 * sin(p) + 0.191 * crouch - 0.196 * air - 0.141 * joy + 0.247 * drop,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.083 * cos(p) + 0.197 * perk + 0.173 * knot - 0.161 * crouch + 0.097 * hit,
        )
        @ Q(
            X,
            -0.074 * sin(p)
            - 0.099 * crouch
            + 0.063 * air
            - 0.123 * hit
            + 0.207 * sniff
            + 0.261 * sink,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.207
            + 0.266 * sin(2 * p)
            + 0.239 * crouch
            - 0.331 * air
            - 0.143 * hit
            + 0.461 * joy
            - 0.287 * drop,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(Z, -s * (0.153 + 0.061 * sin(p + s) - 0.157 * knot + 0.118 * hit))
            @ Q(
                X,
                0.133
                + 0.079 * cos(2 * p + s)
                + 0.139 * knot
                + 0.199 * joy
                - 0.069 * drop,
            ),
        )
        key(
            f"Lace.{s}",
            Q(
                Z,
                s
                * (
                    0.067
                    + 0.047 * cos(p + s)
                    + 0.479 * knot
                    - 0.142 * air
                    + 0.156 * hit
                ),
            )
            @ Q(
                X,
                0.071 * cos(2 * p + s) + 0.129 * s * knot - 0.074 * hit + 0.084 * sniff,
            ),
        )
        key(
            f"End.{s}",
            Q(Z, s * (0.073 * sin(2 * p) - 0.671 * knot + 0.144 * air))
            @ Q(X, 0.074 * sin(3 * p + s) + 0.147 * crouch - 0.161 * air + 0.086 * hit),
        )
        key(
            f"Blink.{s}",
            Q(X, 0.067 * cos(3 * p) + 0.177 * hit),
            -(
                0.002
                + 0.026 * hit
                + 0.022 * drop
                + 0.019 * beat("Idle", 0.61, 0.67, 0.689, 0.743)
            )
            * Z,
        )
    for i, (front, s, a, b, c, h) in legs.items():
        phase = p + pi * (s > 0) + 0.241 * (not front)
        lift = walk * max(0, sin(phase)) ** 2
        retreat = cue(46 + 7 * i, 49 + 7 * i, 51 + 7 * i, 55 + 7 * i)
        foot = (
            h
            + offset
            + V(
                (
                    0.021 * s * lift + 0.077 * s * sink,
                    0.149 * walk * cos(phase)
                    + (0.088 if front else -0.021) * air
                    + 0.063 * retreat,
                    (
                        0.116 * lift
                        + 0.079 * air
                        + 0.096 * retreat
                        + 0.207 * joy * front
                    ),
                )
            )
        )
        bend = Q(X, 0.131 * air - 0.092 * lift + 0.219 * joy * front + 0.184 * sink)
        goal = foot + bend @ (c - h)
        socket = root + shift + turn @ (a - root)
        top, bottom, extra = solve(
            a, b, c, socket, goal, (Y if front else F) + 0.199 * s * X
        )
        key(f"Leg.{i}", turn.inverted() @ top, turn.inverted() @ extra)
        key(f"Shin.{i}", top.inverted() @ bottom)
        key(f"Hock.{i}", bottom.inverted() @ bend)
        key(f"Paw.{i}", bend.inverted())
    point = mark + offset
    key(
        "Landing",
        turn.inverted(),
        turn.inverted() @ (point - root - shift) - (mark - root),
    )
    puff = rig.pose.bones["Landing"]
    puff.scale = (0.002 + 0.998 * cue(39, 42, 44, 51),) * 3
    puff.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
