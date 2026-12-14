"""Fleet of One Shadow • Veil Coast Frontier. Blender 4.3 -- model.glb."""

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
    "Fleet of One Shadow",
    bpy.data.armatures.new("The last anchorage"),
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
c = 1.555 * Z
bones["Root"].head = c
bones["Root"].tail = c + 0.152 * Z
joint("Head", c, c + 0.155 * Z, "Root")
joint("Bell", c + 0.215 * F, c + 0.215 * F + 0.25 * Z, "Head")


def rail(s, u):
    return (
        Z * (0.426 + 0.723 * u + 0.588 * u**7)
        + X * s * (0.102 + 1.511 * sin(u * 1.43))
        + Y * (0.491 * sin(u * 3.8) + s * 0.208 * u)
    )


def prow(s):
    return rail(s, 1)


for s in sides:
    a = rail(s, 0)
    joint(f"Arm.{s}", a, prow(s), "Head")
    joint(f"Fluke.{s}", prow(s), prow(s) + Z * 0.348, f"Arm.{s}")
    for j in range(3):
        p = rail(s, 0.356 + j * 0.231)
        joint(f"Sound.{s}.{j}", p, p - 0.326 * Z, f"Arm.{s}")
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


iron = mesh.front = finish("Drowned links", (0.061, 0.073, 0.081), 0.626, 0.374)
wood = finish("Black caulking", (0.023, 0.019, 0.021), 0.367, 0.61)
chain = finish("Deadlights", (0.306, 0.131, 0.064), 0.785, 0.333)
edge = finish("Scoured iron", (0.197, 0.201, 0.217), 0.722, 0.331)
wake = finish("Ghostwake", (0.574, 0.815, 0.924), 0.491, 0.193, 1.263)
rope = finish("Hawser", (0.239, 0.184, 0.144), 0.106, 0.69)
H = group("Head")
B = group("Bell")


def nail(a, r, w, m):
    oval(a, r * X, r * Y, r * Z, m, w, 7, 4)


def shank(u):
    return Z * (0.341 + 2.147 * u) + Y * (0.162 * sin(5 * u))


def cable(a, b, h, w, m=rope, r=0.006):
    tube(lambda t: a.lerp(b, t) - 4 * h * t * (1 - t) * Z, r, w, m, 18, 5)


tube(
    shank,
    lambda t: 0.119 + 0.094 * (1 - t) ** 4 + 0.033 * cos(7 * pi * t) ** 8,
    H,
    iron,
    46,
    14,
)
for j in range(13):
    a = shank(j / 12)
    r = 0.139 + 0.076 * (1 - j / 12) ** 4
    rim(a, X * r, Y * r, 0.019, H, edge, 14)
    for s in sides:
        nail(a + s * X * r, 0.024, H, chain)
for s in sides:
    for j in range(4):
        a = j * pi / 4
        tube(
            lambda t: shank(t)
            + s * (0.126 + 0.082 * (1 - t) ** 4) * (X * cos(a) + Y * sin(a)),
            0.012,
            H,
            wood,
            24,
            6,
        )

    def stock(t):
        return (
            shank(0.859)
            + s * X * t * 0.633
            + F * t * t * 0.122
            + Z * 0.053 * sin(pi * t)
        )

    tube(stock, lambda t: 0.116 - 0.038 * t, H, iron, 14, 9)
    for j in range(1, 8):
        a = stock(j / 7)
        rim(a, Y * 0.103, Z * 0.094, 0.011, H, edge, 10)
    cable(stock(1), shank(0.724), 0.054, H, iron, 0.019)
    cable(stock(1), shank(1) + 0.364 * Z, 0.103, H)
for v in (-1, 1):
    rim(shank(1) + Z * 0.147 + v * 0.055 * Y, X * 0.337, Z * 0.234, 0.05, H, iron, 34)
    rim(shank(1) + Z * 0.147 + v * 0.09 * Y, X * 0.344, Z * 0.239, 0.013, H, edge, 34)
for j in range(16):
    a = (
        shank(1)
        + 0.147 * Z
        + X * 0.337 * cos(tau * j / 16)
        + Z * 0.234 * sin(tau * j / 16)
    )
    rod(a - Y * 0.104, a + Y * 0.104, 0.018, H, chain)
# A strip of phosphor caught in the long central chain.
for i in range(21):
    p = Z * (0.536 + i * 0.109) + F * 0.238
    rim(p, Q(Z, (-1) ** i * 0.743) @ X * 0.056, Z * 0.087, 0.019, B, chain, 14)
    if i % 5 == 0:
        nail(p, 0.042, B, wake)
for s in sides:
    n = f"Arm.{s}"
    w = group(n)

    def band(u, k):
        return rail(s, u) + Z * (0.086 + 0.299 * k) * (1 - 0.21 * u) + s * X * 0.041 * k

    for k in range(4):
        last = 1 - k * 0.216

        def deck(t):
            return band(t * last, k) + Z * (0.129 * k * t**4)

        def attach(t):
            return mix("Head", n, min(t * 6, 1))

        tube(deck, lambda t: (0.077 - 0.013 * k) * (1 - 0.38 * t), attach, iron, 28, 9)
        for j in sides:
            tube(
                lambda t: deck(t) + Y * j * (0.058 - 0.01 * k) * (1 - 0.38 * t),
                0.012,
                attach,
                edge,
                26,
                5,
            )
        for j in range(14 - 2 * k):
            t = (j + 0.5) / (14 - 2 * k)
            a = deck(t)
            nail(a + 0.051 * F, 0.018, attach(t), chain)
            if k and j % 2 == 0:
                b = (
                    band(t * last, k - 1)
                    + Z * 0.129 * (k - 1) * (t * last / (last + 0.216)) ** 4
                )
                tube(
                    lambda v: b.lerp(a, v) + X * s * 0.043 * sin(v * pi),
                    lambda v: 0.019 + 0.02 * v**5,
                    attach(t),
                    iron,
                    9,
                    6,
                )
        if k:
            d = deck(1)
            tube(
                lambda t: d + Z * (0.104 * t - 0.043),
                lambda t: 0.038 * (1 - t) ** 1.3 + 0.001,
                attach(1),
                chain,
                8,
                6,
            )
            cable(d, deck(0.59), 0.154, attach(1), rope, 0.004)
            for r in range(1, 4):
                end = deck(1 - r * 0.057)
                tube(
                    lambda t: end
                    - Z * t * (0.221 - 0.031 * r)
                    + X * s * 0.04 * sin(t * pi),
                    lambda t: 0.019 * (1 - t) + 0.002,
                    attach(1),
                    iron,
                    7,
                    5,
                )
            cable(rail(s, 1), deck(1), 0.292, lambda u: group(n))
            cable(deck(1), shank(0.877), 0.184, lambda u: mix(n, "Head", u))
        else:
            for j in range(13):
                a = deck((j + 0.281) / 13)
                tube(
                    lambda t: a - Z * t * 0.118 + F * 0.047 * sin(5 * t + j),
                    lambda t: 0.012 * (1 - t),
                    w,
                    wood,
                    6,
                    4,
                )
    for j in range(3):
        a = rail(s, 0.356 + j * 0.231)
        length = (0.389, 0.549, 0.476)[j]
        v = group(f"Sound.{s}.{j}")
        for i in range(6):
            rim(
                a - Z * length * i / 6,
                (X if i % 2 else F) * 0.027,
                Z * length * 0.115,
                0.009,
                v,
                chain,
                10,
            )
        b = a - Z * length
        nail(b, 0.074, v, iron)
        rim(b, X * 0.074, Y * 0.074, 0.012, v, edge, 12)
        nail(b + F * 0.064, 0.021, v, wake)
    # A hooked, hollow fluke with separate trailing barbs.
    v = group(f"Fluke.{s}")
    p = prow(s)

    def barb(t):
        return (
            p
            + Z * (0.807 * t - 0.299)
            + X * s * (0.229 - 0.579 * t * t)
            - F * (0.384 * t - 0.129)
        )

    for j in sides:
        tube(
            lambda t: barb(t) + j * Y * 0.063 * sin(t * pi),
            lambda t: 0.114 * sin(t * pi) ** 1.13 + 0.003,
            v,
            iron,
            21,
            9,
        )
        tube(
            lambda t: barb(t) + X * s * j * 0.094 * sin(t * pi),
            lambda t: 0.019 * sin(t * pi) + 0.002,
            v,
            edge,
            21,
            5,
        )
    for j in range(7):
        tube(
            lambda t: barb(0.44 + j * 0.057).lerp(p - X * s * 0.281 - Z * 0.091, t)
            + Z * 0.049 * sin(t * pi),
            lambda t: 0.043 * (1 - t) ** 0.77 + 0.003,
            v,
            iron,
            9,
            6,
        )
        a = barb(0.166 + j * 0.067)
        tube(
            lambda t: a.lerp(p - X * s * 0.225 + Z * 0.038 * j, t)
            + Z * 0.049 * sin(t * pi),
            lambda t: 0.042 * (1 - t) ** 0.8 + 0.003,
            v,
            iron,
            9,
            7,
        )
    for k in range(4):
        a = shank(0.811 if s == 1 else 0.19) + F * 0.241
        b = shank(0.516) + F * 0.261 + X * s * 0.667
        tube(
            lambda t: a.lerp(b, t)
            + sin(t * pi)
            * (
                0.021 * sin(t * 33 + k) * Z
                + 0.029 * cos(31 * t + k) * F
                + 0.023 * X * cos(41 * t)
            ),
            lambda t: 0.009 * sin(t * pi) ** 0.55 + 0.002,
            H,
            wake,
            33,
            5,
        )
mesh.finish("The last anchorage")


def pose(name, t, p, key, beat):
    step = float(name == "Move")
    draw = beat("Attack", 0.012, 0.283, 0.313, 0.481)
    cast = beat("Attack", 0.309, 0.5, 0.5, 0.803)
    echo = beat("Attack", 0.537, 0.721, 0.747, 0.951)
    hit = beat("Hit", 0.01, 0.22, 0.26, 0.84)
    win = beat("Victory", 0.04, 0.411, 0.602, 0.99)
    fall = beat("Yield", 0.02, 0.94)
    key(
        "Root",
        Q(
            Z,
            0.097 * sin(p) * (1 - cast)
            + 0.126 * step * sin(2 * p)
            - 0.201 * draw
            + 0.276 * hit
            + tau * win,
        )
        @ Q(
            X,
            0.034 * cos(p) * (1 - cast)
            - 0.097 * draw
            + 0.127 * hit
            + 0.071 * step
            + 0.567 * fall,
        ),
        V(
            (
                0.044 * sin(p),
                0.257 * draw - 0.813 * cast + 0.154 * hit,
                0.047 * cos(p)
                + 0.086 * step
                + 0.156 * draw
                + 0.097 * cast
                + 0.168 * win
                + 0.132 * fall,
            )
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.033 * sin(p)
            + 0.051 * step * sin(2 * p)
            - 0.045 * hit
            + 0.041 * win
            + 0.088 * fall,
        ),
    )
    key(
        "Bell",
        Q(
            Z,
            0.241 * sin(p)
            + 0.21 * step
            + 0.314 * hit
            + tau * cast
            + 0.187 * win
            - 0.564 * fall,
        ),
        Z
        * (
            0.036 * sin(p)
            + 0.043 * step
            + 0.026 * draw
            - 0.104 * cast
            + 0.061 * hit
            + 0.083 * win
            - 0.067 * fall
        ),
    )
    for s in sides:
        key(
            f"Arm.{s}",
            Q(
                Z,
                -s
                * (
                    0.117
                    + 0.088 * sin(p + s) * (1 - cast)
                    + 0.197 * step
                    - 0.39 * draw
                    + 1.013 * cast
                    - 0.183 * echo
                    - 0.214 * hit
                    + 0.518 * win
                    + 1.032 * fall
                ),
            ),
        )
        key(
            f"Fluke.{s}",
            Q(
                X,
                -0.074
                + 0.13 * sin(p + s)
                + 0.207 * step
                - 0.296 * draw
                + 0.765 * cast
                - 0.368 * hit
                + 0.306 * win
                + 0.416 * fall,
            ),
        )
        for j in range(3):
            key(
                f"Sound.{s}.{j}",
                Q(
                    X,
                    0.18 * sin(p + 0.71 * j + s)
                    + 0.19 * step * sin(2 * p + j)
                    + 0.432 * draw
                    - 0.873 * cast
                    + 0.355 * echo
                    + 0.276 * hit
                    + 0.478 * win
                    + 0.196 * fall,
                ),
            )


bake(rig, (134, 62, 104, 38, 126, 94), pose)
