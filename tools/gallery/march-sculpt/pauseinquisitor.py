"""Pause Inquisitor • The final omission. Blender 4.3 -- model.glb."""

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
    "Pause Inquisitor",
    bpy.data.armatures.new("An end to testimony"),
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
    ankle = V((s * 0.217, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.622))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((0.156 * s, -0.241 - 0.108 * s, 1.365 + 0.045 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
joint("Cord", V((0, -0.303, 0.151)), V((0, -0.303, 0.241)), "Root")
mark = V((0, -0.071, 0.796))
joint("Pause", mark, mark + 0.163 * Z, "Root")
for s in sides:
    joint(f"Half.{s}", mark + 0.078 * s * X, mark + 0.19 * s * X, "Pause")
    p = arms[s][2] + Z * 0.112
    joint(f"Digits.{s}", p, p + 0.13 * Z, f"Hand.{s}")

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
pall = finish("Waxed linen", (0.165, 0.174, 0.145), 0.36, 0.48)
ivory = finish("Ground bone", (0.402, 0.334, 0.224), 0.18, 0.42)
rust = finish("Antique ferrule", (0.158, 0.094, 0.035), 0.721, 0.39)
lace = finish("Old gold", (0.474, 0.315, 0.126), 0.83, 0.32)
kohl = finish("Void", (0.004, 0.006, 0.008))
peat = mesh.front = finish("Funeral linen", (0.046, 0.038, 0.019), 0.149, 0.62)
bog = finish("Oiled twine", (0.012, 0.024, 0.019), 0.17, 0.41)


def orb(p, x, y, z, m, w):
    oval(p, X * x, Y * y, Z * z, m, w, 23, 14)


flax = finish("Flax", (0.293, 0.208, 0.127), 0.04, 0.87)
reed = finish("Birch", (0.195, 0.11, 0.056), 0.037, 0.84)
dust = finish("Crypt dust", (0.764, 0.638, 0.438), 0.074, 0.79, 0.42)


# The opening is cut through a cowl of fluted cloth.
def cowl(t, v):
    a = (v - 0.5) * (tau - 1.217 * (1 - t**5))
    w = (0.128 + 0.054 * (1 - t) ** 3 + 0.006 * cos(14 * a)) * sqrt(max(0, 1 - t**4))
    return head + V(
        (w * sin(a), 0.037 + w * cos(a), -0.143 + 0.337 * t - 0.117 * cos(a) * (1 - t))
    )


grid(41, 62, lambda t, v: (cowl(t, v), group(H), (v, t)), peat, True)
for v in (0.001, 0.018, 0.982, 0.999):
    tube(lambda t: cowl(t, v), 0.005, H, flax, 41)
for i in range(45):
    v = rand(0.03, 0.97)
    tube(lambda t: cowl(t, v), 0.0014, H, peat, 35, 4)
orb(head + 0.069 * Y - 0.035 * Z, 0.101, 0.063, 0.156, kohl, H)


def rope(fn, bind, width, turns):
    n = turns * 7
    tube(fn, width * 0.671, bind, peat, n, 8)
    for i in range(3):

        def strand(t, j=0):
            a = t * tau * turns + i * tau / 3
            axis = (fn(min(1, t + 0.001)) - fn(max(0, t - 0.001))).normalized()
            x = axis.cross(Y if abs(axis.y) < 0.96 else X).normalized()
            y = axis.cross(x)
            return fn(t) + width * (
                (0.569 + 0.538 * cos(j)) * (x * cos(a) + y * sin(a))
                + 0.41 * sin(j) * (y * cos(a) - x * sin(a))
            )

        tube(
            lambda t: strand(t, pi / 2).lerp(strand(t, -pi / 2), 0.5),
            width * 0.637,
            bind,
            flax if i != 2 else reed,
            n,
            8,
        )
        for j in (-0.44, 0.49):
            tube(
                lambda t: strand(t, j),
                width * 0.077,
                bind,
                ivory if j > 0 else peat,
                2 * n,
                4,
            )


# The hood is gathered under a continuous flax binding.
for v in (0.005, 0.995):
    rope(lambda t: cowl(0.014 + 0.968 * t, v) + F * 0.006, group(H), 0.014, 10)
for j in range(14):
    v = 0.17 + 0.046 * j
    tube(lambda t: cowl(t, v + 0.04 * sin(3 * t)), 0.0021, H, flax, 27, 5)
for j in range(9):
    a = j * pi / 8
    bead(
        head + V((0.078 * cos(a), -0.041, 0.143 + 0.038 * sin(a))),
        0.006,
        group(H),
        rust,
    )

for s, (shoulder, elbow, wrist) in arms.items():
    hip, knee, ankle = legs[s]
    rope(
        lambda t: head
        + X * s * (0.081 + 0.213 * t)
        + Y * (0.077 - 0.148 * t)
        + Z * (0.048 - 0.339 * t + 0.031 * sin(pi * t)),
        lambda t: mix("Head", "Chest", ease(t)),
        0.033,
        7,
    )
    rope(
        lambda t: path(
            [
                head + s * 0.29 * X - Y * 0.071 - Z * 0.29,
                shoulder + s * 0.175 * X - 0.088 * Y,
                elbow + 0.101 * s * X - 0.128 * Y,
                wrist,
            ],
            t,
        ),
        lambda t: mix("Chest", f"Hand.{s}", ease(t)),
        0.037,
        10,
    )
    if s > 0:
        for i in range(3):
            ring(
                shoulder + X * 0.083 - Y * 0.092 + Z * 0.024 * i,
                X * 0.066,
                Y * 0.063,
                0.016,
                T,
                reed,
            )
    # The lower loop passes behind the split interruption.
    rope(
        lambda t: path(
            [
                wrist,
                wrist + X * 0.146 * s + 0.112 * Y - 0.142 * Z,
                knee + X * s * 0.242 + Z * 0.242 + Y * 0.121,
                knee + X * s * 0.203 + Y * 0.088 - Z * 0.119,
                ankle,
            ],
            t,
        ),
        lambda t: mix(f"Hand.{s}", f"Shin.{s}", ease(t * 1.44)),
        0.037,
        17,
    )
    rope(
        lambda t: ankle
        + V(
            (
                s * (0.307 * cos(t * pi / 2) - 0.217) * t,
                -0.319 * sin(t * pi / 2) - t * ankle.y,
                -0.028 * sin(t * pi) + 0.04 * t,
            )
        ),
        lambda t: mix(f"Foot.{s}", "Cord", ease(t)),
        0.027,
        8,
    )
    w = f"Foot.{s}"
    orb(ankle, 0.041, 0.051, 0.054, pall, w)
    orb(ankle - 0.064 * Z + 0.054 * F, 0.053, 0.119, 0.047, pall, w)
    for i in range(5):
        q = ankle + s * (i - 2) * 0.019 * X + 0.137 * F - 0.085 * Z
        orb(q, 0.011, 0.036 - 0.002 * i, 0.026, ivory, w)
        arc([q, ankle + 0.07 * F - 0.021 * Z, ankle], 0.004, w, pall)
    for j in range(3):
        ring(ankle + Z * (0.049 + 0.016 * j), X * 0.051, Y * 0.049, 0.012, w, flax)
    w = f"Hand.{s}"
    f = f"Digits.{s}"
    palm = wrist - 0.041 * s * X + 0.066 * Z
    orb(palm, 0.032, 0.067, 0.082, pall, w)
    arc([wrist + 0.044 * X * s, wrist, palm], 0.034, w, pall)
    for j in range(4):
        p = palm + 0.041 * Z + Y * (j - 1.5) * 0.027
        q = p + Z * (0.066 - 0.006 * j) + X * s * 0.012
        end = q + Z * (0.062 - 0.008 * abs(j - 2)) + X * s * (0.012 - 0.042 * (s > 0))
        arc([p, q, end], lambda t: 0.014 * (1 - 0.29 * t), f, pall, 17, 8)
        orb(q, 0.013, 0.014, 0.015, ivory, f)
        oval(end - s * 0.011 * X, 0.003 * X, 0.009 * Y, 0.012 * Z, ivory, f)
        tube(lambda t: p.lerp(wrist, t) + 0.023 * X * s, 0.004, w, ivory, 8)
    arc(
        [
            palm - 0.051 * Y,
            wrist - 0.062 * Y - 0.055 * s * X + 0.048 * Z,
            wrist - 0.061 * Y - 0.106 * s * X + 0.079 * Z,
        ],
        0.018,
        w,
        pall,
    )
    # Torn cuffs over the elbow turn
    for j in range(4):
        p = shoulder + s * 0.066 * X - 0.062 * Y + X * s * 0.022 * j
        arc(
            [p + 0.05 * Z, p + 0.073 * F, p + 0.069 * F - Z * (0.076 + 0.02 * sin(j))],
            lambda t: 0.022 * (1 - t**3),
            T,
            pall,
        )

inkblack = finish("Lamp black", (0.003, 0.002, 0.004), 0.123, 0.86)
silver = finish("Silverpoint", (0.498, 0.425, 0.315), 0.46, 0.391, 0.19)
for s in sides:
    w = f"Half.{s}"
    for i in range(31):
        z = (i - 15) * 0.0049
        dx = 0.051 - z * 0.427 + rand(-0.008, 0.005)
        width = 0.238 + rand(-0.041, 0.046)

        def stroke(t):
            return mark + V(
                (
                    s * (dx + width * t),
                    0.018 * sin(8 * t + 0.21 * i) + s * 0.053 * t,
                    z + 0.006 * sin(13 * t + i * 0.04),
                )
            )

        tube(stroke, 0.005, w, inkblack, 21, 6)
        if i in (0, 30):
            tube(lambda t: stroke(t) + F * 0.005, 0.0022, w, silver, 24, 5)
        for j in range(4):
            bead(
                stroke(rand(0.73, 1)) + X * s * rand(0.012, 0.057),
                rand(0.002, 0.005),
                group(w),
                inkblack,
            )

mesh.finish("Intervening Mark")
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
    press = cue(18, 41, 47, 67)
    close = cue(37, 51, 51.01, 74)
    key(
        "Cord",
        Q(Z, 0.093 * breath + 0.19 * step + 0.22 * hit),
        Z * (0.028 * brace + 0.15 * kneel + 0.059 * step + 0.072 * hit),
    )
    key(
        "Pause",
        Q(Z, 0.098 * breath + 0.225 * brace - 0.163 * close + 0.411 * hit),
        Z * (0.048 * breath + 0.312 * press + 0.094 * kneel)
        + F * (1.327 * close + 0.017 * breath),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Half.{s}",
            Q(Y, s * (0.057 * cos(p + s) + 0.19 * brace - 1.112 * close + 0.213 * hit)),
            s * X * (0.012 * sin(p) + 0.111 * brace - 0.035 * close),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.11 * sin(p)
                    - 0.231 * press
                    + 0.491 * brace
                    + 0.496 * hit
                    - 0.21 * salute
                ),
            ),
            V(
                (
                    s * (0.029 * breath + 0.067 * brace - 0.041 * press + 0.161 * hit),
                    -0.381 * press + 0.071 * s * step * cos(p),
                    0.051 * sin(p + s) + 0.142 * lift + 0.163 * salute - 0.221 * kneel,
                )
            ),
        )
        key(
            f"Digits.{s}",
            Q(
                Y,
                s * (0.117 * cos(p + s) + 0.332 * brace - 0.481 * close + 0.086 * hit),
            ),
        )


bake(rig, tuple(counts.values()), pose)
