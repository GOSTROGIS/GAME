"""Testament Crane • Hollow Abbey. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Testament Crane",
    bpy.data.armatures.new("A name in the margin"),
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
rng = random.Random(7721)
rand = rng.uniform
from stride import plant

c = Z * 1.267
bones["Root"].head = c
bones["Root"].tail = c + Z * 0.182
h = F * 0.502 + Z * 2.422
tail = Y * 0.409 + Z * 1.637
joint("Breast", c, c + 0.237 * Z, "Root")
joint("Head", h, h + Z * 0.135, "Breast")
joint("Jaw", h + F * 0.107, h + F * 0.337, "Head")
joint("Tail", tail, tail + 0.259 * Y, "Breast")
legs = {}
for s in sides:
    a = c + X * s * 0.096
    b = (
        X * s * 0.134
        + Y * (0.241 if s == 1 else -0.083)
        + Z * (0.658 if s == 1 else 0.71)
    )
    g = (
        X * s * 0.135
        + Z * (0.082 if s == 1 else 0.592)
        + Y * (-0.025 if s == 1 else -0.721)
    )
    n = f"Leg.{s}"
    legs[n] = (a, b, g, g + 0.181 * F)
    joint(n, a, b, "Root")
    joint(n + ".Lower", b, g, n)
    joint(n + ".Foot", g, g + 0.181 * F, n + ".Lower")
    p = Z * 1.679 + X * 0.159 * s + F * 0.126
    joint(f"Wing.{s}", p, p + Y * 0.258, "Breast")
pin = legs["Leg.-1"][2] + 0.112 * F - 0.076 * Z
joint("Script", pin, pin + 0.258 * Z, "Leg.-1.Foot")
mesh.sculpt()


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


def rod(a, b, r, w, m, k=10):
    tube(lambda t: a.lerp(b, t), r, w, m, 2, k)


def rim(c, x, y, r, w, m, k=22):
    tube(lambda t: c + x * cos(t * tau) + y * sin(t * tau), r, w, m, k, 6)


paper = mesh.front = finish("Vellum quills", (0.519, 0.386, 0.239), 0.241, 0.476)
red = finish("Red ink", (0.303, 0.032, 0.011), 0.392, 0.442)
iron = finish("Pen nib", (0.067, 0.047, 0.038), 0.69, 0.361)
brown = finish("Sepia", (0.265, 0.153, 0.081), 0.257, 0.564)
golden = finish("Guild gilt", (0.673, 0.347, 0.088), 0.768, 0.308)
page = finish("Testament leaf", (0.709, 0.587, 0.411), 0.238, 0.479)
B, H, T = map(group, ("Breast", "Head", "Tail"))


def pinhead(a, r, w, m=golden):
    oval(a, r * X, r * Y, r * Z, m, w, 8, 5)


def leaf(path, r, d, w, m):
    def pt(t, v):
        a = path(t)
        e = (path(t + 0.0001) - path(t - 0.0001)).normalized().cross(d).normalized()
        width = (
            r
            * (0.169 + 0.879 * sin(t * pi) ** 0.63)
            * (1 - 0.071 * cos(32 * t))
            * (1 - 0.976 * t**8)
        )
        return a + e * (2 * v - 1) * width + d * 0.416 * width * sin(v * pi)

    grid(12, 4, lambda t, v: (pt(t, v), w, (t, v)), m, True)
    tube(lambda t: pt(t, 0.5), lambda u: 0.007 * (1 - u) + 0.001, w, golden, 14, 5)
    tube(lambda t: pt(t, 1), 0.002, w, brown, 13, 4)
    for i in range(4):
        a = rand(0.241, 0.77)
        tube(lambda t: pt(a + 0.119 * t, 0.5 + 0.487 * t), 0.0016, w, brown, 5, 4)


def spine(t):
    return V(
        (
            0.02 * sin(t * pi),
            -0.312 - 0.264 * sin(t * tau) - 0.191 * t,
            1.592 + 0.83 * t,
        )
    )


tube(spine, lambda t: 0.087 + 0.076 * (1 - t) ** 2, B, brown, 34, 12)
for j in range(8):
    a = j * tau / 8
    d = X * cos(a) + Y * sin(a)
    for k in range(6):
        t = 0.156 + k * 0.153
        p = spine(t) + d * (0.078 + 0.063 * (1 - t) ** 2)
        leaf(
            lambda u: p
            + spine(t - 0.244 * u)
            - spine(t)
            + d * 0.052 * sin(u * pi)
            + Y * 0.044 * u,
            0.044,
            d,
            B,
            paper if j % 4 else page,
        )
oval(c + 0.252 * Z, 0.237 * X, 0.471 * Y, 0.311 * Z, paper, B, 18, 13)
for j in range(13):
    t = j * tau / 13
    d = X * cos(t) + Y * sin(t)
    a = c + 0.311 * Z + 0.213 * X * cos(t) + 0.402 * Y * sin(t)
    leaf(
        lambda u: a + Y * 0.143 * u - 0.419 * Z * u + d * 0.073 * sin(pi * u),
        0.081,
        d,
        B,
        paper if j % 3 else brown,
    )
oval(h, 0.096 * X, 0.159 * Y, 0.113 * Z, page, H, 14, 10)
for s in sides:
    a = h + s * X * 0.079 + F * 0.048
    pinhead(a, 0.031, H, iron)
    pinhead(a + s * X * 0.019, 0.018, H, golden)
    pinhead(a + s * X * 0.031, 0.012, H, iron)
    tube(
        lambda t: a
        + s * X * 0.011
        + Z * (0.016 + 0.043 * sin(t * pi))
        + Y * (0.189 * t - 0.064),
        lambda t: 0.017 * (1 - 0.89 * t),
        H,
        red,
        13,
        6,
    )
    for j in range(5):
        b = h + s * X * 0.066 + Z * (j - 2) * 0.033
        leaf(
            lambda u: b + 0.258 * Y * u + Z * 0.051 * sin(u * pi) + X * s * 0.07 * u,
            0.039,
            X * s,
            H,
            page,
        )
    w = H if s > 0 else group("Jaw")
    tube(
        lambda t: h
        + F * (0.092 + 0.379 * t)
        - Z * (0.013 + 0.512 * t)
        + s * 0.027 * (1 - t) * Z,
        lambda t: 0.035 * (1 - t) + 0.001,
        w,
        golden if s == 1 else iron,
        13,
        7,
    )
tip = h + F * 0.471 - Z * 0.525
rod(tip, tip - Z * 0.118, 0.003, H, golden, 5)
oval(tip - Z * 0.139, 0.019 * X, 0.019 * Y, 0.034 * Z, page, H, 9, 6)
rim(h + Y * 0.045, Y * 0.321, Z * 0.231, 0.007, H, golden, 40)
for j in range(19):
    a = j * tau / 19
    d = Y * 0.321 * cos(a) + Z * 0.231 * sin(a)
    rod(h + Y * 0.045 + d * 0.939, h + Y * 0.045 + d * 1.132, 0.004, H, golden, 5)
for s in sides:
    w = group(f"Wing.{s}")
    oval(
        c + Z * 0.313 + Y * 0.102 + X * s * 0.204,
        X * s * 0.103,
        Y * 0.356,
        Z * 0.214,
        brown,
        w,
        13,
        8,
    )
    for j in range(4):
        for i in range(7):
            a = (
                c
                + Z * (0.237 + 0.051 * j - 0.013 * i)
                + Y * (0.068 * i - 0.217)
                + X * s * (0.231 + 0.017 * j)
            )

            def quill(t):
                return (
                    a
                    + Y * (0.586 - 0.06 * j + 0.042 * i) * t
                    + Z * (0.121 * sin(t * pi) - (0.492 - 0.087 * j + 0.026 * i) * t)
                    + X * s * (0.111 * sin(t * pi) + 0.064 * t)
                )

            leaf(quill, 0.071, X * s, w, paper if (i + 2 * j) % 4 else page)
    for j in range(4):

        def nib(t):
            return (
                tail
                + X * s * (0.034 + 0.104 * j * t)
                + Y * (0.789 - 0.057 * j) * t
                - Z * (0.723 + 0.027 * j) * t * t
                + Z * 0.093 * sin(t * pi)
            )

        leaf(nib, 0.069, X * s, T, page if j % 2 else paper)
        a = nib(1)
        d = (a - nib(0.94)).normalized()
        rod(a, a + d * 0.107, 0.014, T, golden)
        tube(
            lambda u: a + d * (0.081 + 0.19 * u),
            lambda u: 0.038 * sin(u * pi) ** 1.2 + 0.001,
            T,
            iron,
            12,
            4,
        )
        pinhead(a + d * 0.092, 0.021, T, golden)
    n = f"Leg.{s}"
    a, b, g, f = legs[n]
    pinhead(a, 0.083, group(n), paper)
    tube(
        lambda u: a.lerp(b, u),
        lambda u: 0.019 + 0.049 * (1 - u) ** 3,
        group(n),
        brown,
        11,
        9,
    )
    pinhead(b, 0.034, group(n + ".Lower"))
    rod(b, g, 0.017, group(n + ".Lower"), iron)
    for j in range(9):
        pinhead(b.lerp(g, 0.079 + j * 0.106), 0.018, group(n + ".Lower"), brown)
    w = group(n + ".Foot")
    pinhead(g, 0.031, w, iron)
    for j in range(4):
        z = (
            g
            + X * (0.079 * (j - 1) if j < 3 else 0.001)
            + (F * 0.174 if j < 3 else Y * 0.097)
            - Z * 0.069
        )
        tube(
            lambda t: g.lerp(z, t) + Z * 0.023 * sin(t * pi),
            lambda t: 0.016 - 0.008 * t,
            w,
            iron,
            12,
            6,
        )
        pinhead(z, 0.013, w, iron)
        pinhead(g.lerp(z, 0.446) + Z * 0.023, 0.014, w)
        tube(
            lambda t: z + Z * 0.008 * t + (z - g) * 0.224 * t,
            lambda t: 0.009 * (1 - t),
            w,
            golden,
            7,
            4,
        )
P = group("Script")


def sheet(u, v):
    return (
        pin
        + X * (0.331 * (v - 0.5) + 0.033 * sin(7 * u))
        + Y * (0.411 * u + 0.022)
        + Z * (0.017 * sin(v * tau + u * 5) - 0.234 * u + 0.119 * sin(7 * u))
    )


for s in sides:
    grid(31, 9, lambda u, v: (sheet(u, v) - Z * 0.002 * s, P, (u, v)), page, s == 1)
for i in range(9):
    tube(
        lambda t: sheet(0.062 + i * 0.067 + 0.008 * sin(31 * t + i), 0.104 + t * 0.799)
        + Z * 0.003,
        0.0027,
        P,
        brown,
        21,
        4,
    )
for j in (0, 1):
    tube(lambda u: sheet(u, j), 0.005, P, red, 27, 5)
oval(sheet(0.733, 0.217), X * 0.042, Y * 0.023, Z * 0.033, red, P, 12, 7)
mesh.finish("A name in the margin")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    ink = beat("Attack", 0.013, 0.252, 0.291, 0.48)
    cast = beat("Attack", 0.308, 0.5, 0.5, 0.747)
    after = beat("Attack", 0.511, 0.704, 0.732, 0.991)
    hit = beat("Hit", 0.012, 0.171, 0.274, 0.831)
    win = beat("Victory", 0.032, 0.322, 0.653, 0.969)
    end = beat("Yield", 0.063, 0.929)
    offset = V(
        (
            0.021 * sin(p) + 0.046 * walk * sin(p),
            0.038 * ink - 0.192 * cast + 0.043 * hit,
            -0.047
            + 0.018 * cos(p)
            - 0.116 * walk
            - 0.076 * ink
            - 0.083 * cast
            - 0.332 * end,
        )
    )
    key("Root", Q(), offset)
    key(
        "Breast",
        Q(
            X,
            0.036 * cos(p) * (1 - cast)
            + 0.093 * walk
            - 0.133 * ink
            + 0.859 * cast
            - 0.122 * hit
            - 0.071 * win
            + 0.336 * end,
        ),
    )
    key(
        "Head",
        Q(Z, 0.114 * sin(p) * (1 - cast) + 0.083 * walk - 0.209 * ink + 0.223 * hit)
        @ Q(
            X,
            0.081 * cos(p) * (1 - cast)
            + 0.096 * walk
            - 0.236 * ink
            - 0.153 * cast
            + 0.118 * after
            + 0.403 * end,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.056
            - 0.036 * sin(p)
            - 0.088 * ink
            - 0.162 * win
            - 0.063 * hit
            - 0.045 * walk,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.053 * cos(p)
            + 0.096 * walk
            + 0.123 * ink
            - 0.83 * cast
            + 0.091 * hit
            + 0.221 * win
            - 0.189 * end,
        ),
    )
    key(
        "Script",
        Q(X, walk * 1.42)
        @ Q(
            Y,
            0.136 * sin(2 * p) * (1 - walk)
            + 0.009 * walk
            - 0.117 * ink
            + 0.308 * cast
            + 0.224 * hit
            + 0.481 * win
            + 0.223 * end,
        ),
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.038
                    + 0.054 * sin(2 * p)
                    + 0.126 * walk
                    + 0.313 * ink
                    + 0.456 * cast
                    + 0.233 * hit
                    + win * (0.781 + 0.36 * sin(5 * p))
                    + 0.146 * end
                ),
            )
            @ Q(
                Z,
                -s
                * (
                    0.077
                    + 0.034 * sin(p)
                    + 0.127 * walk
                    + 0.608 * cast
                    + 0.331 * hit
                    + 0.937 * win
                ),
            ),
        )
        target = Z * 0.149 * max(0, s * sin(p)) ** 2 + F * s * 0.186 * cos(p)
        lift = V()
        if s < 0:
            lift = Z * (
                0.028 * sin(p) * (1 - walk)
                - 0.51 * walk
                + 0.083 * ink
                + 0.071 * hit
                + 0.097 * win
                - 0.086 * end
            ) + Y * (0.481 * walk + 0.073 * cast)
        plant(legs, key, f"Leg.{s}", target * walk + lift - offset)


bake(rig, (128, 58, 96, 32, 130, 94), pose)
