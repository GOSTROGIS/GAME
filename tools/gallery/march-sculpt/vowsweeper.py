"""Vow Sweeper • Spiral in the nave. Blender 4.3 -- model.glb."""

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
    "Vow Sweeper",
    bpy.data.armatures.new("Two ropes and a vow"),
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
    wrist = V((0.236 * s, -0.344, 1.199 - 0.212 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
mid = V((0, -0.344, 1.199))
direction = (arms[1][2] - mid).normalized()
joint("Broom", mid, mid + direction * 0.681, "Root")
joint("Dust", V((0, 0, 0.24)), V((0, 0, 0.51)), "Root")
joint("Bristle", mid + direction * 1.088, mid + direction * 1.406, "Broom")
joint("Cord", V((0, -0.303, 0.151)), V((0, -0.303, 0.241)), "Root")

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
    a = (v - 0.5) * (tau - 1.452 * (1 - t**5))
    w = (0.139 + 0.109 * (1 - t) ** 3 + 0.006 * cos(14 * a)) * sqrt(max(0, 1 - t**4))
    return head + V(
        (w * sin(a), 0.037 + w * cos(a), -0.182 + 0.338 * t - 0.056 * cos(a) * (1 - t))
    )


grid(41, 62, lambda t, v: (cowl(t, v), group(H), (v, t)), pall, True)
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
                shoulder + s * 0.131 * X - 0.17 * Y,
                elbow - 0.066 * Y,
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
    # Cross behind the lowest hand and take separate arcs to the floor.
    rope(
        lambda t: path(
            [
                wrist,
                wrist + X * 0.053 * s + 0.112 * Y - 0.142 * Z,
                knee - X * s * 0.121 + Z * 0.138,
                knee - X * s * 0.044 + Y * 0.088 - Z * 0.112,
                ankle,
            ],
            t,
        ),
        lambda t: mix(f"Hand.{s}", f"Shin.{s}", ease(t * 1.44)),
        0.032,
        13,
    )
    rope(
        lambda t: ankle
        + V(
            (
                s * (0.307 * cos(t * pi / 2) - 0.217) * t,
                -0.319 * sin(t * pi / 2) - t * ankle.y,
                -0.039 * sin(t * pi) + 0.04 * t,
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
    w = f"Hand.{s}"
    orb(wrist + 0.054 * Y, 0.059, 0.041, 0.06, pall, w)
    for j in range(4):
        p = wrist + direction * (j - 1.5) * 0.024
        normal = direction.cross(Y)
        tube(
            lambda t: p + 0.041 * (Y * cos(5 * t) + normal * sin(5 * t)),
            0.012,
            w,
            pall,
            22,
            7,
        )
        orb(p + 0.041 * normal, 0.013, 0.012, 0.013, ivory, w)
    arc(
        [
            wrist + 0.064 * Y,
            wrist - 0.049 * direction - 0.048 * normal,
            wrist - 0.047 * Y - 0.029 * direction,
        ],
        0.015,
        w,
        pall,
    )

tube(lambda t: mid + direction * (-0.449 + 1.567 * t), 0.026, "Broom", reed, 22, 14)
for j in range(4):
    p = mid + direction * (1.004 + 0.026 * j)
    ring(p, Y * 0.053, direction.cross(Y) * 0.053, 0.013, "Broom", flax)
for i in range(85):
    a = tau * i / 85
    k = rand(0.062, 0.156)
    n = rand(0.248, 0.356)
    tube(
        lambda t: mid
        + direction * (0.982 + n * t)
        + (Y * cos(a) + direction.cross(Y) * sin(a))
        * (0.032 + k * t**2 + 0.006 * sin(t * 13 + a)),
        lambda t: 0.007 * (1 - 0.93 * t**4),
        lambda t: mix("Broom", "Bristle", ease(t * 3)),
        flax if i % 4 == 0 else reed,
        19,
        5,
    )


def spiral(t):
    a = t * tau * 1.64
    return V((0.666 * sin(a), -0.426 * cos(a) - 0.087, 0.324 + 1.031 * t))


for j in range(4):
    tube(
        lambda t: spiral(t) + Z * 0.009 * j,
        lambda t: 0.0025 * sin(pi * t),
        "Dust",
        ivory if j == 2 else flax,
        138,
        4,
    )
for i in range(802):
    t = rand(0.01, 0.99)
    bead(
        spiral(t) + V((rand(-0.029, 0.029), rand(-0.029, 0.029), rand(-0.022, 0.057))),
        rand(0.001, 0.006),
        group("Dust"),
        dust,
    )

mesh.finish("Dust Litany")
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
    stroke = cue(23, 51, 51.01, 78)
    q = Q(
        Z, 0.107 * breath + 0.233 * brace - 1.319 * stroke + 0.12 * step + 0.216 * hit
    ) @ Q(Y, 0.047 * sin(p * 2) - 0.263 * lift - 0.377 * salute - 0.163 * kneel)
    delta = V(
        (
            -0.064 * stroke,
            0.042 * sin(p) - 0.259 * stroke + 0.068 * hit,
            0.035 * breath
            + 0.118 * lift
            + 0.184 * salute
            + 0.217 * kneel
            + 0.133 * hit
            + 0.09 * step
            + 0.078 * stroke,
        )
    )
    key("Broom", q, delta)
    key("Bristle", Q(Y, -0.068 + 0.051 * breath - 0.168 * stroke + 0.126 * lift))
    key(
        "Cord",
        Q(Z, 0.093 * breath + 0.19 * step + 0.22 * hit),
        Z * (0.022 * brace + 0.151 * kneel + 0.059 * step + 0.072 * hit),
    )
    key(
        "Dust",
        Q(
            Z,
            0.39 * breath + 0.461 * lift - 4.34 * stroke + 0.329 * hit - 0.812 * salute,
        ),
        0.04 * Z * breath + 0.623 * F * stroke,
    )
    for s, (a, k, h) in arms.items():
        target = mid + delta + q @ (h - mid)
        key(f"Hand.{s}", q, target - h)


bake(rig, tuple(counts.values()), pose)
