"""Ridgecock • Hearthmere. Blender 4.3 -- model.glb."""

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
    "Ridgecock",
    bpy.data.armatures.new("Weather eye"),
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

c = Z * 0.716
bones["Root"].head = c
bones["Root"].tail = c + Z * 0.173
h = F * 0.508 + Z * 1.372
tail = Y * 0.39 + Z * 0.882
vane = tail + Y * 0.303 + Z * 0.786
joint("Breast", c, c + 0.19 * Z, "Root")
joint("Head", h, h + 0.152 * Z, "Breast")
joint("Jaw", h + 0.103 * F, h + 0.238 * F, "Head")
joint("Comb", h + 0.097 * Z, h + 0.233 * Z, "Head")
for s in sides:
    joint(f"Arc.{s}", h + 0.1 * Z, h + 0.18 * Z, "Comb")
joint("Tail", tail, tail + 0.167 * Z, "Breast")
joint("Vane", vane, vane + 0.224 * Z, "Tail")
legs = {}
for s in sides:
    a = c + X * s * 0.139
    b = X * s * 0.184 + Y * (0.139 + s * 0.067) + 0.368 * Z
    ankle = X * s * 0.191 + Y * (s * 0.148 - 0.029) + Z * 0.076
    n = f"Leg.{s}"
    legs[n] = (a, b, ankle, ankle + F * 0.185)
    joint(n, a, b, "Root")
    joint(n + ".Lower", b, ankle, n)
    joint(n + ".Foot", ankle, ankle + F * 0.185, n + ".Lower")
    start = X * s * 0.181 + F * 0.241 + Z * 1.041
    joint(f"Wing.{s}", start, start + Y * 0.347, "Breast")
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


copper = mesh.front = finish("Storm copper", (0.308, 0.107, 0.044), 0.664, 0.513)
patina = finish("Verdigris", (0.057, 0.161, 0.144), 0.423, 0.673)
iron = finish("Slag", (0.043, 0.023, 0.014), 0.54, 0.434)
brass = finish("Brass vanes", (0.501, 0.251, 0.088), 0.741, 0.326)
rust = finish("Scar", (0.261, 0.036, 0.013), 0.352, 0.537)
spark = finish("Cloud spark", (1, 0.368, 0.073), 0.23, 0.259, 2.061)
B, H, T = map(group, ("Breast", "Head", "Tail"))


def feather(line, width, w, side, m, tip=0.123):
    # Peened centre rib and isolated patina islands follow the convex sheet.
    def surface(t, v):
        a = line(t)
        d = (line(t + 0.0001) - line(t - 0.0001)).normalized()
        u = d.cross(side).normalized()
        normal = u.cross(d)
        k = 2 * v - 1
        r = width * (0.286 + 0.747 * sin(t * pi * 0.795)) * (1 - (1 - tip) * t**6)
        return a + r * (u * k + normal * 0.261 * (1 - k * k))

    grid(10, 4, lambda t, v: (surface(t, v), w, (t, v)), m, True)
    tube(lambda t: surface(t, 0.5), 0.004, w, brass if m == copper else iron, 14, 4)
    for v in (0, 1):
        tube(lambda t: surface(t, v), 0.005, w, iron, 10, 4)
    for i in range(6):
        t, v = rand(0.29, 0.899), rand(0.13, 0.851)
        r = rand(0.002, 0.007)
        oval(surface(t, v), X * r, Y * r, Z * r * 0.739, patina, w, 5, 3)


oval(c + Z * 0.159, X * 0.276, Y * 0.524, Z * 0.359, iron, B, 18, 13)
# Scalloped breast and rump, with shorter rows down by the thighs.
for ring in range(5):
    for j in range(16):
        a = tau * (j + 0.5 * (ring % 2)) / 16
        z = 0.176 - 0.078 * ring
        d = (X * cos(a) * 0.269 + Y * sin(a) * 0.481) * sqrt(1 - (z / 0.378) ** 2)
        origin = c + Z * (0.154 + z) + d
        feather(
            lambda t: origin
            + d.normalized() * 0.043 * sin(t * pi)
            + Y * 0.063 * t
            - Z * 0.133 * t,
            0.065,
            B,
            d,
            copper if (j + ring) % 9 else patina,
        )


def neck(t):
    return c + Z * (0.173 + 0.491 * t) + F * (0.183 + 0.323 * t**0.607)


tube(neck, lambda t: 0.124 + 0.156 * (1 - t) ** 1.21, B, copper, 16, 14)
for i in range(4):
    t = 0.319 + 0.202 * i
    for j in range(13):
        q = j * tau / 13 + i * 0.281
        d = F * cos(q) + X * sin(q)
        a = neck(t) + d * (0.126 + 0.147 * (1 - t) ** 1.18)
        feather(
            lambda u: a + d * 0.108 * u + Y * (0.066 * u * u) - Z * 0.244 * u,
            0.046,
            B,
            d,
            copper if (i + j) % 7 else patina,
        )
for s in sides:
    w = group(f"Wing.{s}")
    oval(X * s * 0.211 + Z * 0.904, X * s * 0.091, Y * 0.329, Z * 0.196, iron, w, 14, 8)
    for j in range(4):
        for i in range(5 - j):
            a = V(
                (
                    s * (0.243 + 0.028 * j),
                    -0.322 + i * 0.104 + j * 0.013,
                    0.919 + j * 0.064 - i * 0.051,
                )
            )

            def quill(t):
                return (
                    a
                    + Y * t * (0.353 + i * 0.039)
                    + Z * (0.061 * sin(t * pi) - 0.237 * t)
                    + s * X * (0.077 * sin(t * pi) - 0.086 * t**3)
                )

            feather(quill, 0.081, w, s * X, copper, 0.64 if j > 1 else 0.235)
    for i in range(11):
        a = V((s * rand(0.039, 0.199), rand(-0.158, 0.232), rand(0.951, 1.137)))
        feather(
            lambda t: a + Y * t * 0.359 + Z * (0.036 * sin(pi * t) - 0.169 * t),
            0.059,
            B,
            X * s + Z,
            copper,
        )
    n = f"Leg.{s}"
    a, b, g, f = legs[n]
    tube(lambda t: a.lerp(b, t), lambda t: 0.102 - 0.063 * t, group(n), copper, 13, 9)
    rod(b, g, 0.031, group(n + ".Lower"), iron)
    for j in range(10):
        rim(
            b.lerp(g, j / 10),
            X * 0.034,
            Y * 0.034,
            0.008,
            group(n + ".Lower"),
            brass if j % 4 else patina,
            9,
        )
    w = group(n + ".Foot")
    for j in range(4):
        t = (
            g
            + F * (0.225 if j == 1 else 0.162 if j != 3 else -0.114)
            + X * ((j - 1) * 0.107 if j < 3 else 0)
            - Z * 0.055
        )
        tube(
            lambda u: g.lerp(t, u) - 0.021 * sin(u * pi) * Z,
            lambda u: 0.027 - 0.011 * u,
            w,
            copper,
            9,
            7,
        )
        oval(t, X * 0.018, Y * 0.026, Z * 0.021, iron, w, 8, 6)
        tube(
            lambda u: t + (t - g) * 0.257 * u + Z * 0.021 * sin(u * pi),
            lambda u: 0.014 * (1 - u) + 0.001,
            w,
            brass,
            7,
            6,
        )
oval(h, X * 0.139, Y * 0.176, Z * 0.137, copper, H, 18, 12)
for s in sides:
    a = h + X * s * 0.117 + F * 0.067 + Z * 0.019
    oval(a, X * 0.038, Y * 0.052, Z * 0.041, iron, H, 14, 8)
    oval(a + X * s * 0.031, X * 0.016, Y * 0.031, Z * 0.029, brass, H, 14, 7)
    oval(a + X * s * 0.046 + F * 0.006, X * 0.007, Y * 0.013, Z * 0.019, iron, H, 12, 7)
    oval(
        a + X * s * 0.052 + F * 0.01 + Z * 0.007,
        X * 0.004,
        Y * 0.005,
        Z * 0.005,
        spark,
        H,
        7,
        4,
    )
    tube(
        lambda t: a
        + s * X * 0.024
        + F * (t - 0.5) * 0.151
        + Z * (0.046 - 0.026 * t + 0.019 * sin(t * pi)),
        lambda t: 0.006 + 0.019 * sin(t * pi),
        H,
        copper,
        10,
        7,
    )
    oval(
        h + X * s * 0.046 + F * 0.155 - Z * 0.168,
        X * 0.041,
        Y * 0.063,
        Z * 0.117,
        rust,
        H,
        10,
        8,
    )
    for i in range(4):
        tube(
            lambda t: h
            + X * s * 0.064
            + F * (0.122 + 0.016 * i + 0.022 * sin(t * pi))
            - Z * (0.106 + t * 0.143),
            0.005,
            H,
            copper,
            8,
            4,
        )
for s in sides:
    w = H if s > 0 else group("Jaw")
    tube(
        lambda t: h
        + F * (0.104 + t * 0.188)
        + Z * (-0.016 + s * (0.027 + 0.009 * sin(t * pi)) - 0.049 * t**3),
        lambda t: 0.051 * (1 - t) ** 0.72 + 0.002,
        w,
        brass if s > 0 else iron,
        15,
        10,
    )
C = group("Comb")
for j in range(7):
    a = h + Y * (j * 0.051 - 0.108) + Z * (0.089 - 0.064 * (j / 6) ** 3)
    d = Z * (0.131 + 0.106 * abs(sin(5 * j)) - 0.11 * (j / 6) ** 3) + Y * 0.087
    tube(
        lambda t: a + d * t + Y * 0.114 * t**2,
        lambda t: 0.046 * (1 - t) ** 1.182 + 0.001,
        C,
        rust,
        12,
        8,
    )
    for s in sides:

        def crack(t):
            u = 0.041 + 0.76 * t
            offset = 0.046 * (1 - u) ** 1.182 + 0.002
            return (
                a
                + d * u
                + Y * (0.114 * u * u + offset * 0.241 * sin(t * 19 + j))
                + X * s * offset
            )

        tube(crack, 0.0024, C, brass, 18, 4)
        tube(
            crack,
            lambda u: 0.0038 + 0.0013 * sin(u * 6),
            group(f"Arc.{s}"),
            spark,
            18,
            4,
        )
rod(tail, vane, 0.048, T, brass)
for i in range(7):
    p = tail.lerp(vane, i / 14)
    rim(p, 0.079 * X, 0.078 * Y, 0.018, T, copper, 12)
    for s in sides:
        q = Y * (0.122 + 0.037 * i) + X * s * 0.103

        def crescent(t):
            return (
                p
                + q * (1 - cos(t * 4.33))
                + Z * (0.114 + 0.02 * i) * sin(t * 4.33)
                + X * s * 0.074 * t
            )

        feather(crescent, 0.047, T, X * s, copper if i % 3 else patina)
Vn = group("Vane")
rod(vane - 0.04 * Z, vane + 0.164 * Z, 0.022, Vn, brass)
rod(vane - Y * 0.284, vane + Y * 0.387, 0.014, Vn, brass)
oval(vane, X * 0.047, Y * 0.047, Z * 0.047, brass, Vn, 12, 6)
tube(
    lambda t: vane - Z * 0.003 + F * (0.201 + 0.169 * t),
    lambda t: 0.065 * (1 - t) + 0.001,
    Vn,
    brass,
    8,
    4,
)
for s in sides:

    def plate(u, v):
        return (
            vane + Y * (0.142 + 0.212 * u + v * 0.084) + Z * s * v * (0.066 + 0.026 * u)
        )

    grid(4, 3, lambda u, v: (plate(u, v), Vn, (u, v)), copper, s < 0)
    tube(lambda u: plate(u, 1), 0.007, Vn, brass, 9, 5)
    for j in range(5):
        tube(lambda v: plate(j / 5, v), 0.004, Vn, patina, 6, 5)
mesh.finish("Weather eye")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    warn = beat("Attack", 0.052, 0.226, 0.329, 0.501)
    peak = beat("Attack", 0.326, 0.5, 0.5, 0.757)
    recoil = beat("Attack", 0.524, 0.656, 0.69, 0.966)
    hit = beat("Hit", 0.01, 0.194, 0.241, 0.832)
    win = beat("Victory", 0.062, 0.371, 0.649, 0.992)
    fall = beat("Yield", 0.134, 0.94)
    offset = V(
        (
            0.013 * sin(p) + 0.039 * walk * sin(p),
            0.067 * warn - 0.144 * peak + 0.063 * hit,
            -0.039
            + 0.017 * cos(2 * p)
            - 0.083 * walk
            - 0.091 * warn
            - 0.076 * peak
            - 0.056 * hit
            - 0.172 * fall,
        )
    )
    key("Root", Q(), offset)
    key(
        "Breast",
        Q(
            X,
            0.036 * cos(p) * (1 - peak)
            + 0.091 * walk
            - 0.161 * warn
            + 0.537 * peak
            - 0.163 * hit
            - 0.181 * win
            + 0.372 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.128 * sin(2 * p) * (1 - peak) + 0.157 * walk - 0.203 * warn + 0.297 * hit,
        )
        @ Q(
            X,
            0.098 * cos(p) * (1 - peak)
            + 0.139 * walk
            - 0.181 * warn
            + 0.275 * peak
            + 0.166 * recoil
            + 0.476 * fall,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.066
            + 0.051 * sin(2 * p)
            + 0.156 * walk
            + 0.366 * peak
            + 0.171 * hit
            + 0.414 * win,
        ),
    )
    key(
        "Comb",
        Q(
            X,
            0.071 * sin(p)
            + 0.133 * walk
            - 0.136 * warn
            + 0.282 * peak
            - 0.131 * hit
            + 0.187 * win
            + 0.266 * fall,
        ),
    )
    flash = beat("Attack", 0.261, 0.35, 0.527, 0.594)
    for s in sides:
        key(
            f"Arc.{s}",
            Q(),
            X
            * s
            * (
                -0.008
                + 0.001 * cos(p)
                + 0.002 * walk
                + 0.011 * flash
                + 0.009 * win
                + 0.008 * hit
            ),
        )
    key(
        "Tail",
        Q(
            X,
            0.047 * cos(p)
            + 0.131 * walk
            + 0.139 * warn
            - 0.393 * peak
            + 0.175 * hit
            + 0.188 * win
            - 0.817 * fall,
        ),
    )
    key(
        "Vane",
        Q(
            Z,
            0.223 * sin(p) * (1 - warn) * (1 - peak)
            + 0.308 * walk
            + tau * beat("Attack", 0.01, 0.251)
            + 0.621 * hit
            + tau * win
            + 0.918 * fall,
        ),
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.078
                    + 0.061 * sin(2 * p)
                    + 0.164 * walk
                    + 0.371 * warn
                    + 0.861 * peak
                    + 0.326 * hit
                    + win * (1 + 0.427 * sin(5 * p))
                    + 0.149 * fall
                ),
            )
            @ Q(
                Z,
                -s
                * (
                    0.114
                    + 0.046 * cos(p)
                    + 0.177 * walk
                    + 0.644 * peak
                    + 0.336 * hit
                    + 0.772 * win
                ),
            ),
        )
        target = Z * 0.097 * max(0, s * sin(p)) ** 2 + F * s * 0.141 * cos(p)
        plant(legs, key, f"Leg.{s}", target * walk - offset)


bake(rig, (112, 48, 92, 34, 116, 88), pose)
