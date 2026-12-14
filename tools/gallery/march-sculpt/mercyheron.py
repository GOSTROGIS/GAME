"""Mercy Heron • Hearthmere. Blender 4.3 -- model.glb."""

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
    "Mercy Heron",
    bpy.data.armatures.new("Basin of names"),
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
neck = F * 0.328 + Z * 1.749
joint("Neck", neck, neck + 0.416 * Z, "Breast")
joint("Head", h, h + Z * 0.135, "Neck")
joint("Jaw", h + F * 0.107, h + F * 0.337, "Head")
bowl = h + 0.607 * F - 0.329 * Z
joint("Rain", bowl, bowl - 0.32 * Z, "Jaw")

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


paper = mesh.front = finish("Reed plumes", (0.519, 0.386, 0.239), 0.241, 0.476)
red = finish("Dried amber", (0.303, 0.032, 0.011), 0.392, 0.442)
iron = finish("Tarnished ribs", (0.067, 0.047, 0.038), 0.69, 0.361)
brown = finish("Silt", (0.265, 0.153, 0.081), 0.257, 0.564)
golden = finish("Guild gilt", (0.673, 0.347, 0.088), 0.768, 0.308)
page = finish("Opal mantle", (0.696, 0.654, 0.599), 0.469, 0.303)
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


dew = finish("Liquid amber", (0.991, 0.649, 0.194), 0.338, 0.194, 0.381)
N = group("Neck")
jaws = group("Jaw")
rain = group("Rain")


def spine(t):
    return V(
        (
            0.024 * sin(t * pi),
            -0.257 - 0.207 * sin(t * tau) - 0.245 * t,
            1.55 + 0.872 * t,
        )
    )


def weight(t):
    return mix("Breast", "Neck", ease((t - 0.125) / 0.22))


tube(spine, lambda t: 0.069 + 0.089 * (1 - t) ** 2, weight, brown, 52, 14)
for j in range(21):
    a = j * tau / 21
    d = X * cos(a) + Y * sin(a)
    for k in range(12):
        t = 0.071 + k * 0.078 + rand(-0.023, 0.023)
        width = 0.083 + 0.084 * (1 - t) ** 2

        def tuft(u):
            q = t - u * 0.129
            return (
                spine(q)
                + d * (width + 0.024 * sin(pi * u) + 0.021 * u)
                + X * 0.006 * sin(u * 6 + a)
            )

        tube(
            tuft,
            lambda u: 0.016 * (1 - u**3) + 0.001,
            weight(t),
            paper if (j + k) % 4 else brown,
            13,
            6,
        )
        tube(
            lambda u: tuft(u) + d * 0.015,
            lambda u: 0.0029 * (1 - u**3),
            weight(t),
            page if j % 4 else golden,
            9,
            4,
        )
oval(c + 0.252 * Z, 0.256 * X, 0.459 * Y, 0.301 * Z, brown, B, 24, 15)
for j in range(39):
    a = j * tau / 39
    d = X * cos(a) + Y * sin(a)
    q = c + 0.311 * Z + 0.221 * X * cos(a) + 0.381 * Y * sin(a)
    length = rand(0.46, 0.813)
    leaf(
        lambda u: q + Y * 0.157 * u - length * Z * u + d * 0.073 * sin(pi * u),
        0.044,
        d,
        B,
        paper if j % 3 else brown,
    )
    if sin(a) < -0.17:
        tube(
            lambda u: q
            + Y * 0.273 * u
            - (length + 0.16) * Z * u
            + d * (0.092 * sin(pi * u) + 0.033),
            lambda u: 0.01 * (1 - u),
            B,
            paper,
            23,
            5,
        )
oval(h, 0.094 * X, 0.168 * Y, 0.103 * Z, brown, H, 22, 14)
for j in range(33):
    a = j * tau / 33
    d = X * sin(a) + Z * cos(a)
    p = h + d * 0.074 + F * 0.103
    q = rand(0.19, 0.316)
    tube(
        lambda u: p + Y * q * u + d * (0.038 * sin(pi * u) + 0.011) + Z * 0.019 * u,
        lambda u: 0.014 * (1 - u**3),
        H,
        paper if j % 4 else brown,
        16,
        6,
    )
for s in sides:
    a = h + s * X * 0.081 + F * 0.053 + 0.014 * Z
    pinhead(a, 0.033, H, iron)
    pinhead(a + s * X * 0.021, 0.02, H, dew)
    pinhead(a + s * X * 0.036, 0.014, H, jet)
    pinhead(a + s * X * 0.045 + F * 0.005 + 0.006 * Z, 0.005, H, page)
    tube(
        lambda t: a
        + s * X * 0.02
        + Z * (0.014 + 0.029 * sin(t * pi))
        + Y * (0.174 * t - 0.06),
        lambda t: 0.013 * (1 - 0.87 * t),
        H,
        brown,
        16,
        6,
    )
    for j in range(11):
        p = h + 0.061 * Z + 0.038 * X * s + Y * (0.011 * j - 0.046)
        leaf(
            lambda u: p
            + Y * u * (0.341 + 0.018 * j)
            + X * s * (0.007 * j + 0.042) * u
            + Z * (0.112 * sin(pi * u) - 0.003 * u * j),
            0.019,
            X * s,
            H,
            page if j % 3 else golden,
        )
# Two hollow curved mandibles, wider toward the lip.
for side, w in ((-1, jaws), (1, H)):

    def shell(t, v):
        r = 0.018 + 0.054 * exp(-(((t - 0.882) / 0.111) ** 2)) + 0.025 * (1 - t) ** 3
        return (
            h
            + F * (0.089 + 0.559 * t)
            + X * r * cos(v * pi)
            - Z * (0.025 + 0.314 * t - 0.017 * sin(pi * t))
            + side * Z * (0.008 + r * 0.573 * sin(v * pi))
        )

    grid(42, 17, lambda t, v: (shell(t, v), w, (t, v)), golden, side < 0)
    for v in (0.001, 0.999):
        tube(lambda t: shell(t, v), 0.005, w, brown, 31)
    tube(lambda t: shell(1, t), 0.006, w, golden, 18)
for j in range(22):
    a = tau * j / 22
    pinhead(
        bowl
        + X * 0.061 * cos(a)
        + F * (0.053 * sin(a) - 0.019)
        + Z * (0.019 - 0.031 * sin(a)),
        0.006,
        H,
        dew,
    )
for j in range(15):
    p = bowl + X * rand(-0.049, 0.049) + Y * rand(-0.025, 0.06)
    length = rand(0.107, 0.543)
    tube(
        lambda u: p - Z * length * u + X * 0.007 * sin(u * 7),
        lambda u: 0.0035 - 0.002 * u,
        rain,
        dew,
        13,
        5,
    )
    oval(p - Z * length, X * 0.008, Y * 0.008, Z * 0.016, dew, rain, 8, 6)
for s in sides:
    w = group(f"Wing.{s}")
    socket = c + Z * 0.376 + Y * 0.042 + X * s * 0.226
    oval(socket, X * 0.051, Y * 0.329, Z * 0.183, iron, w, 19, 12)
    for j in range(13):
        pos = socket + Y * (0.042 * j - 0.251) + Z * (0.155 - 0.049 * cos(j * 0.5))
        leaf(
            lambda t: pos
            + X * s * 0.059 * sin(pi * t)
            + Y * 0.316 * t
            - Z * 0.123 * t * t,
            0.045,
            X * s,
            w,
            page if j % 2 else paper,
        )
    for j in range(8):
        p = socket + Y * (j * 0.053 - 0.18)
        tube(
            lambda t: p
            + X * s * (0.054 + 0.056 * sin(pi * t))
            + Y * 0.132 * t
            + Z * (0.166 - 0.338 * t),
            0.011,
            w,
            golden,
            19,
            7,
        )
    for j in range(4):
        for i in range(8):
            a = (
                c
                + Z * (0.194 + 0.057 * j - 0.026 * i)
                + Y * (0.087 * i - 0.207)
                + X * s * (0.242 + 0.018 * j)
            )
            leaf(
                lambda t: a
                + Y * (0.445 + 0.021 * i) * t
                + Z * (0.157 * sin(t * pi) - (0.591 - 0.111 * j + 0.031 * i) * t)
                + X * s * (0.139 * sin(t * pi) + 0.047 * t),
                0.064,
                X * s,
                w,
                paper if (i + 2 * j) % 3 else page,
            )
    for j in range(9):
        q = tail + X * s * 0.024 * j
        length = rand(0.955, 1.263)
        leaf(
            lambda t: q
            + Y * (0.341 + 0.037 * j) * t
            - Z * length * t
            + Z * 0.147 * sin(t * pi)
            + X * s * 0.041 * sin(6 * t),
            0.051,
            X * s,
            T,
            page if j % 3 else paper,
        )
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
mesh.finish("Basin of names")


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
            + 0.424 * cast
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
            - 0.226 * cast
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
            - 0.215 * cast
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
            - 0.521 * cast
            + 0.091 * hit
            + 0.221 * win
            - 0.189 * end,
        ),
    )
    key(
        "Neck",
        Q(
            X,
            0.051 * cos(p)
            - 0.182 * ink
            + 0.684 * cast
            + 0.171 * hit
            - 0.213 * win
            - 0.095 * end
            + 0.073 * walk,
        ),
    )
    key(
        "Rain",
        Q(
            X,
            -0.126 * sin(2 * p)
            + 0.182 * walk
            + 0.358 * ink
            - 1.046 * cast
            - 0.249 * hit
            + 0.276 * win
            - 0.611 * end,
        )
        @ Q(Y, 0.105 * cos(p) - 0.142 * hit),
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
                    + 0.719 * cast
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
