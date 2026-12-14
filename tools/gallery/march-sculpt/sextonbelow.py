"""The Sexton Below • A parish under water. Blender 4.3 -- model.glb."""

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
    "The Sexton Below",
    bpy.data.armatures.new("Empty lungs"),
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
    ankle = V((s * 0.113, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.622))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.377, -0.226, 1.122)) if s < 0 else V((0.364, -0.203, 1.112))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
joint("Veil", head - 0.04 * Z, head - 0.132 * Z, "Head")
joint("Nimbus", head + 0.125 * Y, head + 0.125 * Y + 0.18 * Z, "Head")
pit = V((0.561, 0.41, 0.291))
joint("Grave", pit, pit + 0.33 * Y, "Root")
for s in sides:
    p = pit + X * s * 0.212
    joint(f"Rake.{s}", p, p + 0.23 * Z, "Grave")
    joint(f"Train.{s}", arms[s][0], arms[s][0] + 0.612 * Y, "Chest")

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
pall = finish("Pewter skin", (0.165, 0.174, 0.145), 0.36, 0.48)
ivory = finish("Drowned enamel", (0.402, 0.334, 0.224), 0.18, 0.42)
rust = finish("Green bronze", (0.158, 0.094, 0.035), 0.721, 0.39)
lace = finish("Old gold", (0.474, 0.315, 0.126), 0.83, 0.32)
kohl = finish("Void", (0.004, 0.006, 0.008))
peat = mesh.front = finish("Funeral linen", (0.046, 0.038, 0.019), 0.149, 0.62)
bog = finish("Wet pleats", (0.012, 0.024, 0.019), 0.17, 0.41)
cyan = finish("Borrowed light", (0.312, 0.855, 0.947), 0.28, 0.22, 3.6)
foam = finish("Ripple", (0.053, 0.227, 0.284), 0.62, 0.19, 0.63)
brine = finish("Undertow", (0.019, 0.076, 0.089), 0.562, 0.24)


def orb(p, x, y, z, m, w):
    oval(p, X * x, Y * y, Z * z, m, w, 23, 14)


orb(head + 0.021 * Z, 0.096, 0.104, 0.113, pall, H)
for j in range(3):
    axis = X * cos(0.14 * j) + Y * sin(0.14 * j)
    c = head + 0.142 * Y + 0.033 * Z

    def crown(t):
        a = t * tau
        return c + (0.199 + 0.018 * j + 0.004 * sin(29 * a)) * (
            axis * cos(a) + Z * sin(a)
        )

    tube(crown, 0.0032, "Nimbus", lace if j == 0 else rust, 188)
    for i in range(35):
        p = crown(i / 35)
        bead(p, 0.005, group("Nimbus"), lace)
for j in range(23):
    z = 1.109 + j * 0.031
    orb(V((0, 0.025, z)), 0.054, 0.063, 0.021, pall, T)
    orb(V((0, 0.084, z)), 0.018, 0.027, 0.013, rust, T)


# Worn silver burial shroud chased with fine radial grooves
def plate(t, v):
    a = (v - 0.5) * pi * 1.164
    w = 0.091 * (sin(t * pi) ** 0.52) * (0.52 + 0.738 * t)
    return head + V(
        (
            w * sin(a),
            -(0.011 + 0.112 * (sin(pi * t) ** 0.573)) * cos(a) - 0.025 * (1 - t),
            -0.144 + t * 0.289,
        )
    )


grid(47, 69, lambda t, v: (plate(t, v), group(H), (v, t)), pall)
for j in range(53):
    v = j / 52
    tube(
        lambda t: plate(0.027 + 0.92 * t, v) + F * 0.001,
        0.00131,
        H,
        rust if j % 7 == 0 else pall,
        34,
        5,
    )
for s in sides:
    arc(
        [
            head + s * 0.071 * X,
            head + s * 0.055 * X - 0.122 * Z + 0.043 * F,
            head + s * 0.126 * X - 0.271 * Z,
        ],
        0.016,
        T,
        bog,
    )

    def socket(t):
        return plate(0.428 + 0.114 * t, 0.5 + s * (0.071 + 0.203 * t)) + 0.003 * F

    tube(socket, lambda t: 0.011 * sin(t * pi), H, kohl, 17)
    tube(lambda t: socket(t) + F * 0.009, lambda t: 0.0019 * sin(pi * t), H, lace, 17)
    for j in range(13):
        p = plate(0.463 + j * 0.018, 0.5 + s * 0.351)

        def shred(t):
            return p + V(
                (
                    s * 0.027 * sin(t * 6 + j),
                    0.063 * t - 0.023 * cos(t * 4 + j),
                    -t * (0.173 + 0.087 * sin(j)),
                )
            )

        tube(
            shred,
            lambda t: 0.003 * (1 - t**3),
            lambda t: mix("Head", "Veil", t),
            bog,
            22,
            5,
        )
for j in range(43):
    a = tau * j / 43
    d = X * sin(a) + Z * cos(a)
    p = head + 0.142 * Y + 0.033 * Z
    tube(
        lambda t: p + d * (0.207 + 0.049 * t),
        lambda t: 0.004 * (1 - t),
        "Nimbus",
        lace,
        5,
        5,
    )
    tube(
        lambda t: p + d * 0.22 - Z * t * (0.074 + 0.255 * abs(sin(a))),
        0.00092,
        "Nimbus",
        rust,
    )

for s in sides:
    for j in range(9):

        def rib(t):
            a = t * pi
            w = 0.113 + 0.071 * sin(pi * j / 9)
            return V(
                (
                    s * (w * sin(a) + 0.019),
                    0.06 * cos(a) - 0.117 * t,
                    1.195 + 0.061 * j - 0.042 * sin(a) + 0.018 * t,
                )
            )

        tube(rib, 0.012, T, pall, 34, 9)
        tube(lambda t: rib(t) + Z * 0.009, 0.004, T, ivory, 33, 6)
        orb(rib(0.969), 0.018, 0.017, 0.019, rust, T)
    arc(
        [
            head - 0.137 * Z,
            chest + s * 0.027 * X + 0.182 * F + 0.337 * Z,
            chest + s * 0.019 * X + 0.163 * F - 0.016 * Z,
        ],
        0.016,
        T,
        bog,
        19,
    )
    a, k, h = arms[s]
    orb(a, 0.085, 0.089, 0.081, peat, T)
    for i in range(3):
        ring(
            a - Z * 0.024 * i, 0.093 * X, 0.095 * Y, 0.006, T, lace if i == 0 else rust
        )
    for j in range(7):

        def streamer(t, v):
            return a + V(
                (
                    s * (0.044 * sin(11 * t + j) + 0.078 * v + 0.165 * t)
                    + 0.263 * t * t,
                    (0.81 + 0.262 * sin(j * 4)) * t + 0.047 * sin(v * 6),
                    0.032
                    - 0.152 * j * t
                    + 0.038 * sin(t * 13 + j)
                    - v * (0.084 + 0.021 * sin(13 * t)) * (1 - t**3),
                )
            )

        train = lambda t: mix("Chest", f"Train.{s}", ease(3 * t))
        grid(
            49,
            9,
            lambda t, v: (streamer(t, v), train(t), (t, v)),
            peat if j % 3 == 0 else bog,
            s < 0,
        )
        for v in (0.078, 0.2, 0.96):
            tube(
                lambda t: streamer(t, v),
                lambda t: 0.0026 * (1 - t**3),
                train,
                rust if v == 0.078 else peat,
                46,
                5,
            )
for j in range(18):
    a = j * tau / 18
    s = 1 if j <= 9 else -1

    def drape(t, v):
        b = a + v * 0.513 + 0.47 * t + 0.104 * sin(t * 7 + a)
        w = 0.183 + 0.052 * sin(b * 34 + t) * 0.43 + 0.081 * sin(t * pi)
        return V(
            (
                w * sin(b) + 0.056 * t * t,
                -w * cos(b) + 0.196 * t**3,
                1.315
                - t * (0.816 + 0.109 * sin(a * 3) + 0.057 * sin(7 * v + j))
                - 0.238 * max(0, cos(b)) * (1 - t)
                + 0.028 * sin(9 * t + v * 6),
            )
        )

    hem = lambda t: mix("Chest", f"Tail.{s}" if j % 3 else "Hem", ease(t * 2.38))
    grid(43, 12, lambda t, v: (drape(t, v), hem(t), (t, v)), bog if j % 2 else peat)
    for v in (0.01, 0.036, 0.156, 0.6, 0.941):
        tube(
            lambda t: drape(t, v),
            lambda t: 0.003 * (1 - 0.93 * t**4),
            hem,
            rust if v == 0.036 else peat,
            38,
            5,
        )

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
        p = h + F * 0.046 + X * i * 0.021 * s - Z * 0.072
        d = V((i * 0.019 * s, -0.041, -0.081 + 0.008 * i * i))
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
            d = Q(X, -0.455) @ d * 0.807
    hip, knee, ankle = legs[s]
    arc([hip, knee], 0.038, f"Thigh.{s}", bog)
    for dx in (-0.019, 0.019):
        arc([knee + X * dx, ankle + X * dx], 0.019, f"Shin.{s}", pall)
    w = f"Foot.{s}"
    orb(ankle, 0.041, 0.051, 0.054, pall, w)
    orb(ankle - 0.064 * Z + 0.054 * F, 0.053, 0.119, 0.047, pall, w)
    for i in range(5):
        q = ankle + s * (i - 2) * 0.019 * X + 0.137 * F - 0.085 * Z
        orb(q, 0.011, 0.036 - 0.002 * i, 0.026, ivory, w)
        arc([q, ankle + 0.07 * F - 0.021 * Z, ankle], 0.004, w, pall)
# A dragged, dry patch of grave dirt inside a root-bound iron bier.
for i in range(64):
    x = rand(-0.201, 0.201)
    y = rand(-0.353, 0.353)
    orb(pit + X * x + Y * y, 0.021, 0.028, 0.009, peat, "Grave")
grid(
    24,
    19,
    lambda t, v: (
        pit + X * (v - 0.5) * 0.434 + Y * (t - 0.5) * 0.719 - Z * 0.005,
        group("Grave"),
        (t, v),
    ),
    peat,
)
for s in sides:
    for ax, ay, r, d in [(X, Y, 0.217, 0.362), (Y, X, 0.362, 0.217)]:

        def rail(t):
            return pit + ax * s * r + ay * d * (2 * t - 1)

        tube(rail, 0.021, "Grave", rust, 19, 9)
        for i in range(5):
            tube(
                lambda t: rail(t)
                + 0.022 * (ax * cos(66 * t + i) + Z * sin(66 * t + i)),
                0.003,
                "Grave",
                lace if i == 0 else bog,
                112,
                5,
            )
    b = f"Rake.{s}"
    for j in range(3):
        p = pit + Y * (j - 1) * 0.226 + X * 0.212 * s
        wrist = p + Z * 0.077 + s * 0.073 * X
        arc([p, wrist], 0.022, b, pall)
        orb(wrist, 0.022, 0.043, 0.038, pall, b)
        for k in range(-2, 3):
            q = wrist + Y * k * 0.018
            d = 0.056 * X * s + Z * (0.086 - 0.008 * k * k) + Y * 0.013 * k
            for i in range(3):
                tube(lambda t: q + d * t, 0.008, b, ivory)
                orb(q, 0.011, 0.01, 0.009, rust, b)
                q += d
                d = Q(Y, -s * 0.641) @ d * 0.764
    # Paired catenaries from the trailing wrist to the near corners
    tip = arms[1][2] - 0.084 * Z + F * 0.046

    def cable(t):
        return tip.lerp(pit + X * s * 0.217 - Y * 0.36, t) - Z * 0.124 * sin(t * pi)

    tube(cable, 0.005, lambda t: mix("Hand.1", "Grave", t), rust, 45, 6)
    for i in range(24):
        t = i / 24
        ring(
            cable(t),
            0.011 * (X if i % 2 else Y),
            0.022 * Z,
            0.002,
            mix("Hand.1", "Grave", t),
            lace,
            14,
            5,
        )

mesh.finish("Grave Underfoot")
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
        + 0.325 * show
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
    key("Veil", Q(X, 0.119 + 0.085 * breath + 0.542 * surge + 0.327 * hit))
    key("Nimbus", Q(Y, 0.172 * cos(p) + 0.717 * surge + 0.194 * hit))
    key(
        "Grave",
        Q(Z, 0.044 * breath + 0.161 * brace)
        @ Q(X, -0.341 * (1 - surge) + 0.025 * breath),
        -X * 0.561 * surge**5
        + F * (0.018 * breath + 1.825 * surge - 0.12 * brace)
        + Z * (0.089 * brace - 0.139 * surge + 0.072 * kneel),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Rake.{s}",
            Q(
                Y,
                s * (0.095 * sin(p + s) + 0.211 * brace - 1.147 * cue(43, 51, 56, 68)),
            ),
        )
        key(
            f"Train.{s}",
            Q(X, 0.168 * sin(p + s) + 0.224 * step + 0.414 * surge + 0.196 * hit),
        )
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
                    -0.081 * surge,
                    -0.49 * surge - 0.043 * lift,
                    0.281 * lift + 0.151 * surge + 0.261 * salute,
                )
            )
        else:
            target += V((0.142 * brace, 0.064 * show, 0.176 * brace + 0.384 * show))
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
