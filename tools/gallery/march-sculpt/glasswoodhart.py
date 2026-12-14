"""Glasswood Hart • Canopy of living glass. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Glasswood Hart", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(8102)
rand = rng.uniform
root = V((0, 0.501, 1.237))
chest = V((0, -0.191, 1.272))
neck = V((0, -0.577, 1.331))
head = V((0, -0.948, 1.444))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.261 * F - 0.091 * Z, "Neck")
legs = {}
for s in sides:
    for e in sides:
        if e > 0:
            a = V((s * 0.219, -0.374, 1.315))
            k = V((s * 0.264, -0.188, 0.784))
            h = V((s * 0.259, -0.714 + s * 0.201, 0.314))
            p = h + 0.114 * F - 0.248 * Z
        else:
            a = V((s * 0.176, 0.479, 1.267))
            k = V((s * 0.217, 0.329, 0.818))
            h = V((s * 0.271, 0.916 + s * 0.139, 0.646))
            p = h + 0.039 * F - 0.58 * Z
        l = f"{e}.{s}"
        legs[e, s] = a, k, h, p
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Hock.{l}", h, p, f"Lower.{l}")
        joint(f"Paw.{l}", p, p + 0.129 * F, f"Hock.{l}")
crowns = {}


def branch(s, j, t):
    c = crowns[s]
    return c + V(
        (
            s * (0.181 * t + 0.203 * t * t + 0.091 * j * t),
            t * (0.019 + 0.287 * j) - 0.176 * sin(pi * t),
            t * (0.981 - 0.17 * j) + 0.197 * sin(pi * t),
        )
    )


for s in sides:
    c = crowns[s] = head + 0.088 * s * X + 0.076 * Z
    joint(f"Crown.{s}", c, c + 0.294 * Z, "Head")
    for j in range(3):
        a = branch(s, j + 1, 0.74)
        joint(f"Lance.{s}.{j}", a, a + 0.451 * Y, f"Crown.{s}")
    p = V((s * 0.203, -0.361, 1.314))
    joint(f"Stern.{s}", p, p - 0.473 * Z, "Chest")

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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


H = group("Head")
torso = group("Chest")
waist = group("Root")
panel = mesh.front = finish("Glasswood", (0.102, 0.097, 0.108), 0.867, 0.347)
gold = finish("Ossuary bronze", (0.316, 0.177, 0.062), 0.779, 0.311)
pane = finish("Violet pane", (0.179, 0.124, 0.193), 0.784, 0.224)
dark = finish("Thorns", (0.031, 0.027, 0.031), 0.66, 0.414)
core = finish("Core amber", (0.334, 0.126, 0.019), 0.761, 0.261)
red = finish("Dark garnet", (0.076, 0.023, 0.012), 0.513, 0.273)
glow = finish("Living sap", (0.977, 0.441, 0.083), glow=2.141)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.797,
    0.354,
    0.067,
    1,
)


def shard(p, d, r, w, m=panel, n=6):
    dx = d.normalized().orthogonal().normalized()
    dy = d.normalized().cross(dx)
    base = len(mesh.faces)

    def point(t, v):
        a = tau * v + 0.273 * t
        rr = mesh.smooth([0.08, 1, 0.74, 0.13, 0.002], 4 * t) * r
        return p + d * t + rr * (dx * cos(a) + dy * sin(a))

    grid(4, n, lambda t, v: (point(t, v), w, (v, t)), m)
    mesh.flat.update(range(base, len(mesh.faces)))
    for i in range(2):
        arc(
            [
                point(0, i * 0.5),
                point(0.25, i * 0.5),
                point(0.5, i * 0.5),
                point(0.75, i * 0.5),
                point(1, i * 0.5),
            ],
            lambda t: r * 0.049 * (1.01 - t),
            w,
            gold,
            12,
            4,
        )


def marrow(fn, r, w, m=panel, n=31):
    tube(fn, r, w, m, n, 8)
    for j in range(4):
        a = j * tau / 4

        def edge(t):
            q = (fn(min(1, t + 0.001)) - fn(max(t - 0.001, 0))).normalized()
            u = q.orthogonal().normalized()
            v = q.cross(u)
            h = a + 0.103 * sin(11 * t)
            return fn(t) + r(t) * (u * sin(h) + v * cos(h))

        tube(edge, lambda t: 0.093 * r(t), w, gold if j % 2 else dark, n, 5)
        for k in range(6):
            t = (k + 0.466) / 6
            a1 = edge(t)
            arc([a1, edge(t + 0.096)], 0.0018, w, gold, 5, 4)


def rail(t):
    return path(
        [
            V((0, 0.76, 1.089)),
            V((0, 0.531, 1.234)),
            V((0, 0.189, 1.285)),
            V((0, -0.193, 1.486)),
            V((0, -0.507, 1.537)),
            V((0, -0.619, 1.414)),
        ],
        t,
    )


def spine(t):
    return mix("Root", "Chest", ease((t - 0.146) / 0.498))


marrow(rail, lambda t: 0.053 + 0.018 * sin(14 * t), spine)
for j in range(16):
    t = (j + 0.171) / 16
    p = rail(t)
    oval(p, 0.072 * X, 0.047 * Y, 0.059 * Z, dark, spine(t))
    shard(p, 0.153 * Z + 0.142 * Y, 0.041, spine(t), pane)
    for s in sides:
        shard(p, 0.126 * s * X + 0.037 * Z + 0.057 * Y, 0.024, spine(t))


def throat(t):
    return path(
        [
            V((0, -0.366, 1.186)),
            V((0, -0.553, 1.347)),
            V((0, -0.726, 1.211)),
            V((0, -0.821, 1.369)),
            head,
        ],
        t,
    )


def nw(t):
    return (
        mix("Chest", "Neck", ease(t / 0.37))
        if t < 0.5
        else mix("Neck", "Head", ease((t - 0.639) / 0.343))
    )


marrow(throat, lambda t: 0.081 - 0.021 * sin(11 * t), nw)
for i in range(7):
    t = 0.197 + i * 0.103
    p = throat(t)
    for s in sides:
        shard(p, 0.071 * s * X - 0.116 * Z + 0.061 * Y, 0.039, nw(t))

oval(head, 0.128 * X, 0.143 * Y, 0.152 * Z, dark, H, 19, 14)
shard(head + 0.116 * Z, 0.183 * F - 0.451 * Z, 0.122, H, panel, 8)
for s in sides:
    p = head + s * 0.103 * X + 0.071 * F
    shard(p + 0.083 * Z, 0.127 * F - 0.349 * Z, 0.064, H, pane)
    oval(p + 0.019 * F, 0.023 * X, 0.053 * Y, 0.039 * Z, red, H)
    oval(p + 0.023 * s * X + 0.031 * F, 0.011 * X, 0.028 * Y, 0.014 * Z, glow, H, 17, 9)
    arc(
        [
            p + 0.061 * F + 0.017 * Z,
            p + 0.041 * s * X + 0.029 * Z,
            p + 0.134 * Y + 0.051 * Z,
        ],
        0.018,
        H,
        panel,
        16,
    )
    for j in range(4):
        shard(p - 0.037 * j * Z, 0.047 * s * X + 0.103 * Y + 0.034 * Z, 0.023, H)
    w = group(f"Crown.{s}")
    for j in range(4):
        fn = lambda t: branch(s, j, t)
        r = lambda t: 0.039 * (1.017 - t) ** 0.722
        marrow(fn, r, w, panel, 28)
        for i in range(8):
            t = 0.179 + 0.092 * i
            q = fn(t)
            d = V((s * (0.097 - 0.007 * i), -0.134 + 0.053 * j, 0.168 - 0.009 * i))
            shard(q, d, 0.021 * (1 - 0.069 * i), w, pane)
            for k in [1, 2]:
                b = q + k * 0.29 * d
                shard(b, 0.044 * F + 0.027 * s * X + 0.054 * Z, 0.007, w, panel, 5)
            bead(q + r(t) * X, 0.004, w, gold)
        if j > 0:
            lw = group(f"Lance.{s}.{j-1}")
            p = fn(0.74)
            d = V((s * 0.196, 0.914 - 0.074 * j, 0.081 - 0.119 * j))
            tube(lambda t: p + t * d + Z * 0.091 * sin(pi * t), 0.003, lw, gold, 39, 6)
            shard(p + d, 0.237 * Y - 0.039 * Z, 0.038, lw, core)
            bead(p + d + 0.069 * Y, 0.026, lw, glow)
            for k in range(4):
                u = cos(k * pi / 2) * X + sin(k * pi / 2) * Z
                arc(
                    [
                        p + d - 0.047 * Y,
                        p + d + 0.061 * u + 0.041 * Y,
                        p + d + 0.231 * Y - 0.033 * Z,
                    ],
                    0.004,
                    lw,
                    gold,
                    12,
                )
        if j < 3:
            for k in range(8):
                t = 0.123 + 0.097 * k
                a = fn(t)
                b = branch(s, j + 1, t - 0.019)
                c = fn(t + 0.077)
                arc([a, a.lerp(b, 0.51) + 0.026 * Z, b], 0.0024, w, gold, 9, 5)
                arc([c, a.lerp(b, 0.51) + 0.026 * Z], 0.0018, w, pane, 7, 5)
# Slit windows peer through bronze bezels on the outer cheek shields.
for s in sides:
    p = head + 0.156 * s * X + 0.116 * F - 0.019 * Z
    axis = 0.042 * F - 0.024 * Z
    ring(p, axis, 0.021 * Z, 0.004, H, gold, 24)
    oval(p, 0.012 * X, 0.037 * F - 0.021 * Z, 0.016 * Z, red, H)
    oval(p + 0.011 * s * X, 0.005 * X, 0.031 * F - 0.016 * Z, 0.007 * Z, glow, H)
    for j in range(5):
        a = p - 0.054 * j * Z + 0.019 * j * F
        arc(
            [
                a + 0.041 * Y,
                a - 0.023 * s * X - 0.034 * Z,
                a - 0.089 * s * X - 0.045 * Z + 0.014 * F,
            ],
            0.0024,
            H,
            gold,
            12,
        )
    arc(
        [
            head + 0.046 * s * X + 0.067 * Z + 0.081 * F,
            head + 0.059 * s * X + 0.154 * F - 0.109 * Z,
            head + 0.176 * F - 0.319 * Z,
        ],
        0.005,
        H,
        gold,
        27,
    )

# Air passes between six elliptical ribs each side. The amber kernels hang from the dorsal chain.
for j in range(6):
    t = 0.169 + 0.123 * j
    p = rail(t)
    w = spine(t)
    drop = 0.356 + 0.327 * sin(j * pi / 5)
    for s in sides:

        def rib(u):
            return p + V(
                (
                    s * (0.031 + 0.28 * abs(sin(pi * u)) ** 0.78),
                    0.114 * sin(pi * u),
                    -drop * u,
                )
            )

        marrow(rib, lambda u: 0.013 + 0.023 * abs(sin(pi * u)) ** 1.36, w, panel, 21)
        for k in range(6):
            a = rib(0.136 + 0.127 * k)
            shard(a, 0.047 * s * X + 0.079 * Y - 0.013 * Z, 0.013, w, gold)
    if j in [1, 3, 4]:
        c = p - 0.267 * Z + 0.047 * Y
        arc([p, c], 0.008, w, gold)
        oval(c, 0.144 * X, 0.091 * Y, 0.164 * Z, core, w, 27, 19)
        for i in range(8):
            d = 0.157 * X * cos(i * pi / 4) + 0.093 * Y * sin(i * pi / 4)
            tube(
                lambda u: c + d * sin(pi * u) + 0.167 * cos(pi * u) * Z,
                0.005,
                w,
                gold,
                19,
                5,
            )
            bead(c + d, 0.007, w, glow)
for s in sides:
    origin = V((0.203 * s, -0.361, 1.314))
    w = group(f"Stern.{s}")
    arc(
        [
            origin,
            origin + 0.109 * s * X - 0.119 * Z,
            origin + 0.061 * s * X - 0.263 * Z,
            origin - 0.147 * s * X - 0.477 * Z,
        ],
        0.026,
        w,
        panel,
        26,
    )
    for j in range(6):
        p = origin + s * (0.088 - 0.021 * j) * X - 0.064 * j * Z
        shard(p, 0.108 * s * X + 0.126 * Y - 0.088 * Z, 0.033, w, pane)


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
            + 0.0017 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0012 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for (e, s), (a, k, h, p) in legs.items():
    l = f"{e}.{s}"
    for i, (u, v, n) in enumerate([(a, k, "Upper"), (k, h, "Lower"), (h, p, "Hock")]):
        w = group(f"{n}.{l}")
        d = v - u
        r = [0.069, 0.046, 0.036][i]

        def rod(t):
            return u + d * t + 0.014 * sin(pi * t) * X

        marrow(rod, lambda t: r * (1 - 0.487 * sin(pi * t)), w, panel, 18)
        oval(u, r * X, r * Y, r * Z, pane, w, 15, 9)
        for j in range(4):
            q = u + d * (0.043 + j * 0.074)
            shard(q, 0.056 * s * X + 0.093 * Y + 0.077 * Z, r * 0.419, w, dark)
        ring(u + r * 0.863 * s * X, r * 0.619 * Y, r * 0.619 * Z, 0.004, w, gold, 18)
        bead(u + r * s * X, 0.011, w, core)

    w = group(f"Paw.{l}")
    oval(p, 0.051 * X, 0.068 * Y, 0.048 * Z, panel, w)
    for j in [-1, 1]:
        a = p + 0.023 * j * X + 0.013 * F
        b = a + 0.111 * F + 0.011 * j * X - 0.058 * Z
        shard(a + 0.012 * Z, b - a - 0.006 * Z, 0.024, w, pane)
        arc([a + 0.015 * F, b - 0.026 * F + 0.009 * Z, b], 0.003, w, dark, 13, 7)
        oval(b + 0.018 * Y, 0.012 * X, 0.029 * Y, 0.0077 * Z, dark, w, 12, 7)
        arc([a + 0.012 * Z, a + 0.071 * F - 0.013 * Z, b], 0.002, w, gold, 11, 5)
    for i, (u, v, name) in enumerate(
        [(legs[e, s][0], k, "Upper"), (k, h, "Lower"), (h, p, "Hock")]
    ):
        w = group(f"{name}.{l}")
        for j in range(3):
            c = u.lerp(v, 0.738 + 0.057 * j)
            r = [0.052, 0.037, 0.029][i]
            d = (v - u).normalized()
            x = d.cross(F).normalized()
            y = d.cross(x)
            ring(c, r * x, r * y, 0.004, w, pane if j == 1 else gold, 18)


mesh.finish("Amber caught in a burned crown")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.036 * step * cos(p)
            + 0.054 * inhale
            - 0.071 * vent
            + 0.065 * hit,
            -0.019 * breath
            + 0.066 * inhale
            - 0.139 * vent
            + 0.039 * recover
            + 0.111 * hit,
            -0.017
            + 0.014 * breath
            - 0.028 * step * cos(2 * p)
            - 0.063 * inhale
            - 0.186 * vent
            - 0.118 * back
            - 0.211 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        0.055 * breath
        + 0.077 * step * cos(p)
        + 0.169 * inhale
        - 0.172 * vent
        - 0.139 * hit
        + 0.137 * trace,
    ) @ Q(
        X,
        0.029 * cos(p)
        + 0.037 * step * sin(2 * p)
        - 0.136 * inhale
        + 0.082 * vent
        - 0.187 * hit
        - 0.069 * trace
        + 0.121 * bow,
    )
    key("Chest", turn)
    bend = Q(
        Z, 0.137 * breath - 0.267 * inhale + 0.194 * vent - 0.229 * hit + 0.229 * trace
    ) @ Q(
        X,
        0.062 * cos(p)
        + 0.053 * step
        - 0.228 * inhale
        + 0.394 * vent
        - 0.231 * hit
        + -0.239 * trace
        + 0.044 * bow,
    )
    tilt = Q(
        Z,
        -0.084
        + 0.159 * breath
        + 0.051 * step
        - 0.113 * inhale
        + 0.039 * vent
        - 0.369 * hit
        - 0.421 * trace,
    ) @ Q(
        X,
        0.038
        + 0.066 * cos(p)
        - 0.319 * inhale
        + 0.692 * vent
        + 0.171 * hit
        + -0.176 * trace
        + 0.097 * bow,
    )
    key("Neck", bend)
    key("Head", tilt)
    for s in sides:
        key(
            f"Crown.{s}",
            Q(
                Y,
                s
                * (
                    0.058 * breath
                    + 0.079 * step * cos(2 * p + s)
                    + 0.273 * inhale
                    - 0.179 * vent
                    + 0.117 * hit
                    - 0.186 * trace
                    + 0.119 * kneel
                ),
            )
            @ Q(Z, s * 0.109 * sin(p + s)),
        )
        for j in range(3):
            flare = cue(9 + 4 * j, 31 + 4 * j, 49, 68 + 4 * j)
            key(
                f"Lance.{s}.{j}",
                Q(
                    X,
                    0.043 * sin(p + j)
                    + 0.091 * step
                    + 0.073 * flare
                    - 0.091 * vent
                    - 0.147 * hit
                    + 0.078 * trace
                    - 0.056 * bow,
                )
                @ Q(Z, s * (0.029 * breath - 0.122 * flare + 0.143 * vent)),
            )
        key(
            f"Stern.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.039 * sin(p + s)
                    + 0.252 * inhale
                    + 0.072 * vent
                    + 0.106 * trace
                ),
            )
            @ Q(X, -0.013 + 0.047 * step * cos(p) * s - 0.049 * hit),
        )
    for (e, s), (a, k, h, foot) in legs.items():
        phase = p + pi * (s * e < 0)
        lift = step * max(0, sin(phase)) ** 2
        to = (
            foot
            + 0.319 * step * cos(phase) * F
            + 0.231 * lift * Z
            + (0.201 * trace * Z - 0.106 * trace * Y if s == e == 1 else V((0, 0, 0)))
        )
        hock = Q(
            X,
            e
            * (
                0.316 * lift
                + 0.182 * kneel
                + 0.123 * inhale
                - 0.134 * vent
                + 0.041 * back
            ),
        )
        target = to - hock @ (foot - h)
        origin = chest + turn @ (a - chest) if e > 0 else a
        upper, lower, slide = solve(
            a, k, h, origin + offset, target, e * Y + 0.154 * s * X
        )
        base = turn if e > 0 else Q()
        key(f"Upper.{e}.{s}", base.inverted() @ upper, base.inverted() @ slide)
        key(f"Lower.{e}.{s}", upper.inverted() @ lower)
        key(f"Hock.{e}.{s}", lower.inverted() @ hock)
        key(f"Paw.{e}.{s}", hock.inverted())


bake(rig, tuple(counts.values()), pose)
