"""Echo Sutler • The Yard in miniature. Blender 4.3 -- model.glb."""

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
    "Echo Sutler",
    bpy.data.armatures.new("Seller of recollections"),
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
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.921))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.261, 0.084, 1.617))
    elbow = V((s * 0.337, 0.002, 1.285))
    wrist = V((-0.377, -0.226, 1.122)) if s < 0 else V((0.463, -0.165, 1.183))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
bells = [
    V((s * 0.126, -0.072, 1.631 - j * 0.192))
    for j in range(3)
    for s in (-1, 0, 1)
    if (s, j) != (0, 1)
]
for i, p in enumerate(bells):
    joint(f"Peal.{i}", p, p - 0.128 * Z, "Chest")
    joint(f"Tongue.{i}", p - 0.059 * Z, p - 0.151 * Z, f"Peal.{i}")
joint("Oracle", head + 0.065 * Z, head - 0.112 * Z, "Head")
shade = V((0.0, -0.101, 1.334))
joint("Exchange", shade, shade + 0.11 * F, "Root")
for s in sides:
    joint(f"Leaf.{s}", shade, shade + s * 0.052 * X, "Exchange")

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


def weight(w):
    return group(w) if isinstance(w, str) else w


def oval(p, x, y, z, m, w, *args):
    mesh.oval(p, x, y, z, m, weight(w), *args)


def tube(fn, r, w, m, *args):
    mesh.tube(fn, r, weight(w), m, *args)


H = "Head"
T = "Chest"
pall = finish("Patina", (0.083, 0.062, 0.049), 0.71, 0.46)
ivory = finish("Burnished edge", (0.402, 0.334, 0.224), 0.18, 0.42)
rust = finish("Green bronze", (0.158, 0.094, 0.035), 0.721, 0.39)
lace = finish("Old gold", (0.474, 0.315, 0.126), 0.83, 0.32)
kohl = finish("Void", (0.004, 0.006, 0.008))
peat = mesh.front = finish("Votive gauze", (0.046, 0.038, 0.019), 0.149, 0.62)
bog = finish("Tarred plait", (0.012, 0.024, 0.019), 0.17, 0.41)


def orb(p, x, y, z, m, w):
    oval(p, X * x, Y * y, Z * z, m, w, 23, 14)


silver = finish("Verdigris", (0.163, 0.131, 0.079), 0.811, 0.354)
moon = finish("Last resonance", (0.997, 0.487, 0.162), 0.21, 0.172, 1.62)


def carillon(p, w, h, r, metal, tilt, n):
    # Both surfaces share the flared opening. No disk closes the mouth.
    def lip(a, t):
        radius = r * (
            0.499 + 0.288 * t**1.67 + 0.213 * t**9 + 0.016 * sin(13 * a) * sin(pi * t)
        )
        return p + tilt @ (radius * (X * cos(a) + Y * sin(a)) - Z * t * h)

    for inside in (False, True):

        def lathe(t, v):
            a = tau * v
            point = lip(a, t) - float(inside) * r * 0.069 * (X * cos(a) + Y * sin(a))
            return point, group(w), (v, t)

        grid(21, 41, lathe, kohl if inside else metal, inside)
    for t in (0, 0.102, 0.158, 0.766, 0.799, 0.939, 1):
        tube(
            lambda v: lip(tau * v, t),
            r * (0.057 if t == 1 else 0.019),
            w,
            lace if t in (0.102, 1, 0.766) else rust,
            49,
            6,
        )
    for j in range(n):
        a = tau * j / n
        tube(
            lambda t: lip(a + 0.082 * sin(t * tau), 0.2 + 0.543 * t),
            0.012 * r,
            w,
            lace,
            19,
            5,
        )
        tube(
            lambda t: lip(a + 0.121 * cos(t * tau), 0.492 + 0.151 * sin(t * tau)),
            0.016 * r,
            w,
            rust,
            22,
            5,
        )
        bead(lip(a, 0.871), 0.041 * r, group(w), ivory)
    orb(p, r * 0.266, r * 0.266, 0.055 * h, rust, w)


carillon(head + 0.178 * Z, H, 0.291, 0.155, pall, Q(X, -0.261), 18)
for j in range(4):
    orb(
        head + Z * (0.183 + 0.019 * j),
        0.039 - 0.008 * j,
        0.039 - 0.008 * j,
        0.019,
        lace if j % 2 else rust,
        H,
    )
arc([head + 0.076 * Z, head + 0.051 * F - 0.094 * Z], 0.014, "Oracle", kohl)
orb(head + 0.051 * F - 0.094 * Z, 0.034, 0.029, 0.047, rust, "Oracle")
ring(head + 0.051 * F - 0.098 * Z, X * 0.035, Y * 0.033, 0.003, "Oracle", moon)
for i, p in enumerate(bells):
    b = f"Peal.{i}"
    c = f"Tongue.{i}"
    carillon(p - 0.026 * Z, b, 0.112, 0.051, silver if i % 2 else pall, Q(), 9 + i)
    ring(p - 0.013 * Z, 0.015 * X, 0.017 * Z, 0.004, b, lace)
    ring(p, 0.011 * Y, 0.012 * Z, 0.003, T, rust)
    arc([p - 0.066 * Z, p - 0.148 * Z], 0.004, c, rust)
    orb(p - 0.146 * Z, 0.012, 0.012, 0.013, moon if i == 5 else lace, c)

for z in (1.635, 1.443, 1.251, 1.037):
    arc([V((-0.213, 0, z)), V((0.213, 0, z))], 0.011, T, rust)
    for s in sides:
        arc([V((s * 0.209, -0.124, z)), V((s * 0.209, 0.124, z))], 0.014, T, pall)
        orb(V((s * 0.209, -0.127, z)), 0.014, 0.012, 0.014, lace, T)
for s in sides:
    for y in (-0.122, 0.068):

        def frame(t):
            return path(
                [
                    V((0, y, 1.758)),
                    V((s * 0.215, y, 1.668)),
                    V((s * 0.216, y, 1.376)),
                    V((s * 0.216, y, 1.049)),
                    V((0, y, 0.985)),
                ],
                t,
            )

        tube(frame, 0.023, T, pall, 57, 9)
        for j in sides:
            tube(
                lambda t: frame(t) + j * 0.019 * Y + 0.006 * s * X,
                0.004,
                T,
                lace,
                52,
                5,
            )
        for j in range(22):
            p = frame((j + 0.5) / 22)
            ring(p, 0.017 * X, 0.014 * Z, 0.003, T, rust, 14, 4)

    # Crossed hide straps stand off the rear frame. Gilt studs follow the leather.
    def sling(t):
        return V(
            (
                s * 0.21 * (1 - 2 * t),
                0.131 + 0.026 * sin(pi * t) + s * 0.012,
                1.068 + 0.598 * t,
            )
        )

    tube(sling, 0.019, T, peat, 21, 7)
    for j in sides:
        tube(lambda t: sling(t) + 0.016 * j * X, 0.003, T, rust, 20)
    for j in range(13):
        bead(sling((j + 0.5) / 13) + 0.019 * Y, 0.005, group(T), lace)
    shoulder = arms[s][0]
    orb(shoulder, 0.077, 0.067, 0.077, pall, T)
    ring(shoulder + 0.052 * F, 0.054 * X, 0.052 * Z, 0.008, T, lace)
    arc([head - 0.056 * Z + 0.055 * Y, shoulder + 0.064 * Z, shoulder], 0.021, T, rust)
for i in range(3):
    ring(
        V((0, 0, 1.032 - 0.022 * i)),
        X * 0.192,
        Y * 0.112,
        0.017,
        T,
        lace if i == 1 else rust,
    )
for s, (hip, knee, ankle) in legs.items():
    for a, b, w in [(hip, knee, f"Thigh.{s}"), (knee, ankle, f"Shin.{s}")]:
        orb(a, 0.067, 0.069, 0.061, pall, w)
        tube(lambda t: a.lerp(b, t), lambda t: 0.034 + 0.029 * t**6, w, pall, 18, 13)
        for j in range(9):
            d = 0.035 * (X * cos(tau * j / 9) + Y * sin(tau * j / 9))
            tube(
                lambda t: a.lerp(b, t) + d * (1 + 0.848 * t**6),
                0.003,
                w,
                lace if j % 3 == 0 else rust,
                16,
                4,
            )
        for t in (0.068, 0.132, 0.731, 0.788, 0.94):
            r = 0.04 + 0.029 * t**6
            ring(a.lerp(b, t), r * X, r * Y, 0.006, w, rust)
    w = f"Foot.{s}"
    orb(ankle, 0.052, 0.057, 0.061, rust, w)
    orb(ankle - 0.064 * Z + 0.054 * F, 0.071, 0.132, 0.047, pall, w)
    ring(ankle - 0.072 * Z + 0.054 * F, 0.071 * X, 0.131 * Y, 0.006, w, lace)
    for i in range(-3, 4):
        arc(
            [
                ankle,
                ankle + X * 0.013 * i + 0.121 * F - 0.028 * Z,
                ankle + 0.175 * F - 0.072 * Z + X * i * 0.012,
            ],
            0.006,
            w,
            silver,
        )
# Oak shelves stand proud of the narrower back harness.
for z in (1.635, 1.443, 1.251, 1.037):
    grid(
        2,
        22,
        lambda t, v: (V(((v - 0.5) * 0.428, -0.136 + 0.193 * t, z)), group(T), (v, t)),
        peat,
    )
    for y in (-0.128, 0.058):
        arc([V((-0.217, y, z)), V((0.217, y, z))], 0.009, T, lace)
        for j in range(13):
            bead(V(((j - 6) * 0.032, y - 0.009, z)), 0.003, group(T), rust)
for s in sides:
    arc(
        [head - 0.074 * Z, head + X * s * 0.111 + Y * 0.091 - Z * 0.162, arms[s][0]],
        0.037,
        T,
        bog,
    )
    for j in range(9):
        p = V((s * (0.136 + 0.058 * sin(0.42 * j)), 0.133, 1.476 + 0.017 * j))
        ring(p, X * 0.029, Y * 0.021, 0.005, T, rust)
for j in range(3):
    p = V(((j - 1) * 0.086, -0.059, 1.021))
    dz = (0.268, 0.438, 0.333)[j]
    b = "Hem"
    for k in range(round(dz / 0.018)):
        ring(
            p - k * 0.018 * Z,
            0.009 * (X if k % 2 else Y),
            0.013 * Z,
            0.002,
            b,
            lace,
            12,
            4,
        )
    carillon(p - dz * Z, b, 0.091, 0.04, pall, Q(), 5)

for s, (a, k, h) in arms.items():
    for u, v, b in [(a, k, f"Arm.{s}"), (k, h, f"Forearm.{s}")]:
        orb(v, 0.047, 0.041, 0.043, rust, b)
        tube(
            lambda t: u.lerp(v, t),
            lambda t: 0.031 + 0.024 * cos(pi * t) ** 4,
            b,
            pall,
            16,
            12,
        )
        for j in range(9):

            def coil(t):
                q = t * 4 + j * tau / 9
                return u.lerp(v, t) + (0.034 + 0.024 * cos(pi * t) ** 4) * (
                    X * cos(q) + Y * sin(q)
                )

            tube(coil, 0.006, b, lace if j % 4 == 0 else bog, 19, 6)
    b = f"Hand.{s}"
    orb(h - 0.041 * Z + 0.031 * F, 0.046, 0.039, 0.064, pall, b)
    for i in range(-2, 3):
        p = h + F * 0.046 + X * i * 0.024 * s - Z * 0.072
        d = V((i * 0.026 * s, -0.045, -0.100 + 0.011 * i * i))
        for j in range(3):
            q = p + d
            orb(p, 0.011, 0.012, 0.013, ivory, b)
            tube(
                lambda t: p.lerp(q, t),
                lambda t: 0.0095 * (1 - 0.87 * t * (j == 2)),
                b,
                pall if j != 2 else rust,
                7,
            )
            p = q
# An open gate carries a tiny memory of the ring where the fight began.
for s in sides:
    p = shade + s * 0.045 * X
    w = f"Leaf.{s}"
    for j in range(4):
        arc(
            [
                p - s * 0.01 * j * X - 0.052 * Z,
                p - s * 0.01 * j * X + (0.047 + 0.005 * j) * Z,
            ],
            0.005,
            w,
            rust,
        )
    ring(p - s * 0.021 * X, X * 0.016, Z * 0.036, 0.003, w, lace)
    arc(
        [
            shade + s * 0.055 * X - 0.056 * Z,
            shade + s * 0.055 * X + 0.074 * Z,
            shade + 0.101 * Z,
        ],
        0.006,
        "Exchange",
        lace,
    )
    orb(shade + s * 0.054 * X + 0.055 * Z, 0.008, 0.008, 0.016, moon, "Exchange")
for j in range(3):
    ring(
        shade - 0.061 * Z,
        X * (0.061 - j * 0.013),
        Y * (0.051 - j * 0.01),
        0.002,
        "Exchange",
        moon,
    )
orb(shade, 0.012, 0.009, 0.014, moon, "Exchange")
arc([shade - Z * 0.016, shade - 0.046 * Z], 0.008, "Exchange", rust)
for s in sides:
    arc([shade - 0.041 * Z, shade - 0.064 * Z + s * 0.013 * X], 0.005, "Exchange", lace)
    arc([shade - 0.019 * Z, shade - 0.029 * Z + s * 0.025 * X], 0.004, "Exchange", lace)
# Three hanging chains distinguish the offering hand.
for j in range(3):
    p = arms[-1][2] + F * 0.048 - X * 0.029 * j - Z * 0.048
    for i in range(15 - j * 3):
        ring(
            p - i * 0.016 * Z,
            0.007 * (Y if i % 2 else X),
            0.012 * Z,
            0.002,
            "Hand.-1",
            lace,
            12,
            4,
        )
    orb(p - (15 - j * 3) * 0.016 * Z, 0.013, 0.009, 0.021, rust, "Hand.-1")

mesh.finish("Memory Price")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    brace = cue(3, 19, 24, 53)
    lift = cue(9, 26, 34, 56)
    show = cue(32, 51, 51.01, 84)
    settle = cue(57, 70, 83, 98)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.017 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.116 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    turn = Q(
        Z,
        0.129 * breath
        + 0.126 * step * sin(p)
        + 0.374 * brace
        + -0.549 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.246 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.026
            - 0.092 * breath
            - 0.233 * brace
            + 0.242 * show
            + -0.209 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.096
            + 0.061 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    surge = cue(24, 51, 51.01, 80)
    key("Oracle", Q(X, 0.316 * sin(p) + 0.301 * step - 0.514 * surge + 0.31 * hit))
    for i in range(8):
        frame = 9 + 6 * i
        note = cue(frame - 8, frame, frame + 0.1, frame + 17)
        key(
            f"Peal.{i}",
            Q(
                X,
                0.107 * sin(p + i)
                + 0.161 * step * cos(p * 2 + i)
                - 0.726 * note
                + 0.27 * hit
                + 0.204 * kneel,
            ),
        )
        key(
            f"Tongue.{i}",
            Q(X, 0.214 * cos(p + i) + 0.151 * step - 0.502 * note + 0.24 * hit),
        )
    drive = cue(38, 51, 51.01, 72)
    key(
        "Exchange",
        Q(X, 0.131 * (1 - drive) + 0.045 * sin(p)),
        F * (1.274 * drive + 0.022 * breath) + Z * 0.063 * lift,
    )
    for s, (a, k, h) in arms.items():
        key(f"Leaf.{s}", Q(Z, s * (0.171 + 0.051 * sin(p + s) - 1.269 * drive)))
        key(
            f"Tail.{s}",
            Q(Y, -s * (0.044 + 0.039 * sin(p + s) + 0.114 * step + 0.094 * kneel))
            @ Q(
                X,
                -0.066
                + 0.046 * cos(p + s)
                - 0.101 * step
                - 0.092 * show
                + 0.118 * kneel,
            ),
        )
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s * (0.056 + 0.015 * breath + 0.172 * brace - 0.154 * surge),
                -0.024 + 0.123 * s * step * cos(p) - 0.043 * brace,
                0.048 + 0.035 * breath + 0.119 * hit + 0.141 * salute,
            )
        )
        if s > 0:
            target += V(
                (
                    -0.193 * surge,
                    -0.421 * surge - 0.043 * lift,
                    0.281 * lift + 0.151 * surge + 0.261 * salute,
                )
            )
        else:
            target += V((0.142 * brace, 0.064 * show, 0.176 * brace + 0.216 * show))
        rotation = Q(
            X,
            -0.078
            + 0.021 * breath
            - 0.112 * step
            + 0.138 * surge
            - 0.217 * hit
            - 0.266 * salute,
        ) @ Q(Y, -s * (0.112 + 0.063 * breath + 0.19 * brace))
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.41 + Y * 0.41 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)


bake(rig, tuple(counts.values()), pose)
