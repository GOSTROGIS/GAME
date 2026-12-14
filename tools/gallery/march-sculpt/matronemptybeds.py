"""Matron of Empty Beds • Twelve discharges. Blender 4.3 -- model.glb."""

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
    "Matron of Empty Beds",
    bpy.data.armatures.new("Ward of the missing"),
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
head = V((0, -0.138, 1.921))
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
    shoulder = V((s * 0.229, 0, 1.607))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.377, -0.327, 1.24)) if s < 0 else V((0.364, -0.309, 1.21))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
for s in sides:
    joint(
        f"Lapels.{s}",
        chest + 0.145 * F + s * 0.17 * X,
        chest + 0.145 * F + s * 0.17 * X - Z * 0.578,
        "Root",
    )
joint("Cowl", head, head - 0.207 * Z, "Head")
beds = {}
for s in sides:
    for j in range(6):
        angle = (j - 2.5) * 0.402
        center = V(
            (
                s * 1.012 * cos(angle),
                0.34 + 0.119 * (j % 2) + 0.091 * abs(angle),
                1.294 + 0.933 * sin(angle),
            )
        )
        spoke = V((s * 0.129, 0.21, 1.356 + 0.072 * (j - 2.5)))
        u = V((s * 0.809 * cos(angle), 0.583, 0.809 * sin(angle))).normalized()
        v = V((-s * sin(angle), 0, cos(angle)))
        normal = u.cross(v) * s
        b = f"Cot.{s}.{j}"
        joint(b, spoke, center, "Chest")
        pillow = center + 0.154 * u + 0.046 * normal
        joint(f"Linen.{s}.{j}", pillow, pillow + 0.08 * normal, b)
        beds[s, j] = spoke, center, u, v, normal, pillow
joint("Thread", V((0, -0.238, 1.397)), V((0, -0.338, 1.397)), "Root")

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
pall = finish("Unbleached linen", (0.306, 0.23, 0.135), 0.013, 0.84)
ivory = finish("Fire clay", (0.402, 0.334, 0.224), 0.18, 0.42)
rust = finish("Guilloche", (0.158, 0.094, 0.035), 0.721, 0.39)
lace = finish("Old gold", (0.474, 0.315, 0.126), 0.83, 0.32)
kohl = finish("Void", (0.004, 0.006, 0.008))
peat = mesh.front = finish("Old sacking", (0.168, 0.119, 0.074), 0.149, 0.62)
bog = finish("Grave cloth", (0.081, 0.051, 0.034), 0.17, 0.41)


def orb(p, x, y, z, m, w):
    oval(p, X * x, Y * y, Z * z, m, w, 23, 14)


ash = finish("Ash flecks", (0.139, 0.12, 0.096), 0.031, 0.946)
stove = finish("Oxidised iron", (0.043, 0.038, 0.031), 0.712, 0.438)
wax = finish("Tallow", (0.564, 0.439, 0.288), 0.061, 0.684)
silk = finish("Thread of mercy", (0.471, 0.322, 0.176), 0.384, 0.344, 1.03)


def veil(t, v):
    a = (v - 0.5) * (tau - 1.356 * (1 - t**6))
    r = (0.144 + 0.066 * (1 - t) ** 3 + 0.008 * sin(19 * a + 3 * t)) * sqrt(
        max(0, 1 - t**3)
    )
    return head + V(
        (
            r * sin(a),
            0.041 + r * cos(a) + 0.078 * (1 - t),
            -0.279 + 0.453 * t - 0.072 * cos(a) * (1 - t),
        )
    )


grid(48, 84, lambda t, v: (veil(t, v), group("Cowl"), (t, v)), pall, True)
for j in range(77):
    v = j / 76
    tube(
        lambda t: veil(t, v),
        0.0014 if j % 76 else 0.008,
        "Cowl",
        ash if j % 4 else wax,
        36,
        4,
    )
orb(head + 0.061 * Y - 0.057 * Z, 0.112, 0.113, 0.154, kohl, H)
for j in range(5):
    ring(
        head + 0.053 * Y - Z * (0.14 + 0.023 * j),
        X * (0.119 + j * 0.023),
        Y * (0.115 + j * 0.023),
        0.018,
        H,
        peat,
    )


# Each felt panel has its own turned seam, lining and frayed hem.
def frock(t, a):
    w = 0.192 + 0.076 * t**3 + 0.199 * (1 - t) ** 3 + 0.021 * sin(29 * a + 3 * t)
    h = 0.174 + 0.047 * t**3 + 0.119 * (1 - t) ** 2 + 0.009 * sin(23 * a)
    return V(
        (
            w * sin(a),
            -h * cos(a),
            0.204
            + 1.511 * t
            + 0.026 * (1 - t) ** 5 * sin(24 * a)
            - 0.054 * t**6 * cos(a),
        )
    )


def bind(t, s):
    if t < 0.417:
        return mix(f"Lapels.{s}", "Root", ease(t / 0.417))
    return mix("Root", "Chest", ease((t - 0.417) * 3.82))


for s in sides:

    def coat(t, v):
        gap = 0.19 * max(0, 1 - t * 2) ** 2
        return frock(t, s * (gap + v * (pi - gap)))

    grid(47, 81, lambda t, v: (coat(t, v), bind(t, s), (v, t)), peat, s < 0)
    for j in range(6):

        def facing(t, v):
            u = (j + v) * 0.007
            return coat(t, u) + F * (0.019 + 0.005 * sin(pi * v))

        grid(
            36,
            5,
            lambda t, v: (facing(t, v), bind(t, s), (v, t)),
            bog if j > 0 else rust,
            s < 0,
        )
    for i in range(7):
        v = (i + 0.19) * 0.135
        tube(lambda t: coat(t, v), 0.004, lambda t: bind(t, s), bog, 39, 5)
    for j in range(89):
        v = (j + 0.5) / 89
        p = coat(0, v)
        d = V((rand(-0.02, 0.02), rand(-0.018, 0.018), rand(-0.079, -0.012)))
        tube(
            lambda t: p + t * d,
            lambda t: 0.003 * (1 - t),
            f"Lapels.{s}",
            ash if j % 4 == 0 else peat,
            6,
            4,
        )
    for i in range(7):
        t = 0.398 + i * 0.073
        p = coat(t, 0.056) + F * 0.009
        orb(p, 0.009, 0.007, 0.012, rust, bind(t, s))
        ring(p + 0.011 * F, X * 0.014, Z * 0.015, 0.002, bind(t, s), lace)
    for j in range(3):

        def cape(t, v):
            a = s * (0.142 + v * 3)
            r = 0.162 + 0.196 * t - 0.026 * j + 0.012 * sin(a * 21 + t)
            return V(
                (
                    r * sin(a),
                    -r * cos(a) * 0.823,
                    1.771
                    - (0.219 + 0.095 * cos(a) - 0.036 * j) * t
                    + 0.019 * t**3 * sin(27 * a),
                )
            )

        grid(
            14,
            75,
            lambda t, v: (cape(t, v), group(T), (v, t)),
            bog if j != 1 else peat,
            s < 0,
        )
        tube(lambda v: cape(1, v), 0.005, T, rust if j == 1 else stove, 92)
        for i in range(9):
            bead(cape(0.935, (i + 0.3) / 9), 0.008, group(T), lace)
    a, k, h = legs[s]
    tube(lambda t: a.lerp(k, t), 0.097, f"Thigh.{s}", bog, 21, 13)
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.074 + 0.019 * sin(4 * t),
        f"Shin.{s}",
        peat,
        27,
        13,
    )
    for i in range(6):
        ring(
            k.lerp(h, 0.181 + i * 0.135),
            X * 0.086,
            Y * 0.086,
            0.009,
            f"Shin.{s}",
            stove,
        )
    w = f"Foot.{s}"
    orb(h, 0.073, 0.081, 0.084, bog, w)
    orb(h - 0.047 * Z + 0.068 * F, 0.079, 0.143, 0.063, bog, w)
    orb(h - 0.092 * Z + 0.069 * F, 0.081, 0.144, 0.019, kohl, w)
    ring(h - 0.081 * Z + 0.069 * F, 0.078 * X, 0.142 * Y, 0.005, w, rust)
# The spokes alternate in depth so that all twelve footboards clear the sleeves.
for (s, j), (origin, c, u, v, n, pillow) in beds.items():
    b = f"Cot.{s}.{j}"
    l = f"Linen.{s}.{j}"
    for side in sides:
        a = origin + v * side * 0.016
        z = c - 0.249 * u + 0.068 * side * v
        tube(lambda t: a.lerp(z, t), 0.009, b, stove, 8, 6)
        tube(lambda t: a.lerp(z, t) + n * 0.007, 0.002, b, rust, 9, 4)
        for i in range(13):
            bead(a.lerp(z, i / 13), 0.01, group(b), rust)
        start = c - 0.249 * u + side * 0.128 * v
        arc([start, start + 0.498 * u], 0.011, b, stove)
        end = c + side * 0.249 * u
        arc([end - 0.128 * v, end + 0.128 * v], 0.01, b, rust)
        for h in sides:
            p = end + 0.128 * h * v
            arc([p - 0.044 * n, p + 0.107 * n], 0.009, b, rust)
            bead(p + 0.107 * n, 0.015, group(b), lace)
        for i in range(6):
            p = end + 0.045 * (i - 2.5) * v
            arc([p, p + 0.082 * n], 0.004, b, stove)
        for height in (0.061, 0.082):
            arc(
                [end - 0.128 * v + n * height, end + 0.128 * v + n * height],
                0.005,
                b,
                lace,
            )

    # Piped mattresses over an iron lattice. Only the pillow travels with the indentation.
    def quilt(t, a):
        x = t * 2 - 1
        y = a * 2 - 1
        return (
            c
            + 0.232 * u * x
            + 0.113 * v * y
            + n * (0.018 + 0.014 * (1 - y**4) + 0.003 * cos(18 * x + 4 * y))
        )

    grid(21, 14, lambda t, a: (quilt(t, a), group(b), (t, a)), pall, s < 0)
    for side in (0, 1):
        tube(lambda t: quilt(t, side), 0.009, b, ivory, 22)
        tube(lambda t: quilt(side, t), 0.008, b, ivory, 14)
    for i in range(8):
        p = c + 0.057 * u * (i - 3.5)
        arc([p - 0.119 * v, p + 0.119 * v], 0.005, b, bog, 5)
    oval(pillow, 0.063 * u, 0.098 * v, 0.029 * n, wax, l, 17, 8)
    ring(pillow, 0.064 * u, 0.098 * v, 0.003, l, ash)
    for i in range(4):
        bead(c + u * (i - 2) * 0.059 + n * 0.033, 0.005, group(b), peat)
    if j == 2:
        tube(lambda t: pillow - 0.036 * u + v * 0.067 * (2 * t - 1), 0.003, l, silk)

for s, (a, k, h) in arms.items():
    for u, v, b in [(a, k, f"Arm.{s}"), (k, h, f"Forearm.{s}")]:
        orb(v, 0.066, 0.066, 0.062, rust, b)
        tube(
            lambda t: u.lerp(v, t),
            lambda t: 0.069 + 0.024 * cos(pi * t) ** 4,
            b,
            bog,
            16,
            12,
        )
        for j in range(9):

            def coil(t):
                q = t * 4 + j * tau / 9
                return u.lerp(v, t) + (0.072 + 0.019 * cos(pi * t) ** 4) * (
                    X * cos(q) + Y * sin(q)
                )

            tube(coil, 0.006, b, lace if j % 4 == 0 else bog, 19, 6)
    b = f"Hand.{s}"
    orb(h - 0.041 * Z + 0.031 * F, 0.046, 0.039, 0.064, pall, b)
    for i in range(-2, 3):
        p = h + F * 0.046 + X * i * 0.021 * s - Z * 0.072
        d = V((i * 0.019 * s, -0.041, -0.067 + 0.007 * i * i))
        for j in range(3):
            q = p + d
            orb(p, 0.011, 0.012, 0.013, ivory, b)
            tube(
                lambda t: p.lerp(q, t),
                lambda t: 0.009 * (1 - 0.87 * t * (j == 2)),
                b,
                bog if j != 2 else rust,
                7,
            )
            p = q
    for i in range(17):
        a = tau * i / 17
        d = X * cos(a) + Y * sin(a)
        p = h + 0.091 * d
        q = p - Z * (0.174 + 0.086 * sin(3 * a)) + 0.042 * d
        tube(
            lambda t: p.lerp(q, t),
            lambda t: 0.021 * (1 - t**3),
            f"Hand.{s}",
            peat if i % 2 else pall,
            9,
            6,
        )
    for i in range(4):
        ring(
            h - Z * 0.016 * i,
            0.11 * X,
            0.109 * Y,
            0.007,
            f"Hand.{s}",
            lace if i == 0 else ash,
        )
for i in range(3):
    ring(
        V((0, -0.238, 1.397)),
        X * (0.102 + i * 0.013),
        Y * (0.066 + i * 0.012),
        0.003,
        "Thread",
        silk,
    )

mesh.finish("Mutual Pillows")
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
    key("Cowl", Q(Y, 0.054 * breath - 0.106 * hit + 0.11 * brace + 0.13 * salute))
    key(
        "Thread",
        Q(X, 0.23 * sin(p) + 1.24 * surge),
        F * (0.026 * breath + 1.323 * surge) + Z * (0.128 * brace - 0.17 * surge),
    )
    for s, (a, k, h) in arms.items():
        for j in range(6):
            gather = cue(12 + j * 3, 43 + j, 51, 71 + j * 3)
            key(
                f"Cot.{s}.{j}",
                Q(
                    Z,
                    -s
                    * (
                        0.043 * sin(p + j)
                        + 0.102 * step
                        + 0.318 * gather
                        + 0.171 * hit
                        + 0.123 * kneel
                    ),
                )
                @ Q(
                    Y,
                    s * ((j - 2.5) * 0.038 * brace + 0.03 * cos(p + j) + 0.014 * step),
                ),
            )
            dip = cue(26, 41, 53, 78) if j == 2 else 0
            key(
                f"Linen.{s}.{j}",
                Q(X, 0.053 * cos(p + j) + 0.19 * dip),
                beds[s, j][4] * (0.005 * sin(p + j + s) - 0.024 * dip),
            )
        key(
            f"Lapels.{s}",
            Q(Y, -s * (0.052 + 0.049 * sin(p + s) + 0.177 * step + 0.142 * kneel))
            @ Q(
                X,
                -0.057
                + 0.029 * cos(p + s)
                - 0.123 * step
                - 0.098 * show
                + 0.108 * kneel,
            ),
            Z
            * (
                0.182 * kneel
                + 0.071 * step
                + 0.072 * hit
                + 0.055 * brace
                + 0.053 * show
            ),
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
