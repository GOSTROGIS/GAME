"""Smoke Notary • Certificate of cremation. Blender 4.3 -- model.glb."""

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
    "Smoke Notary",
    bpy.data.armatures.new("Nine missing signatures"),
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
    shoulder = V((s * 0.229, 0, 1.607))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.377, -0.226, 1.122)) if s < 0 else V((0.364, -0.203, 1.112))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
barrel = V((0, -0.061, 1.892))
axis = V((0, 0.826, 0.564))
joint("Flue", barrel, barrel + 0.34 * axis, "Head")
seal = V((0, -0.337, 1.397))
joint("Verdict", seal, seal + 0.121 * Z, "Root")
for s in sides:
    h = arms[s][2]
    joint(f"Die.{s}", h, h - 0.119 * Z, f"Hand.{s}")
    joint(
        f"Lapels.{s}",
        chest + 0.145 * F + s * 0.17 * X,
        chest + 0.145 * F + s * 0.17 * X - Z * 0.578,
        "Root",
    )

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
pall = finish("Tarnished tin", (0.165, 0.174, 0.145), 0.36, 0.48)
ivory = finish("Fire clay", (0.402, 0.334, 0.224), 0.18, 0.42)
rust = finish("Guilloche", (0.158, 0.094, 0.035), 0.721, 0.39)
lace = finish("Old gold", (0.474, 0.315, 0.126), 0.83, 0.32)
kohl = finish("Void", (0.004, 0.006, 0.008))
peat = mesh.front = finish("Pitch felt", (0.046, 0.038, 0.019), 0.149, 0.62)
bog = finish("Charred leather", (0.012, 0.024, 0.019), 0.17, 0.41)


def orb(p, x, y, z, m, w):
    oval(p, X * x, Y * y, Z * z, m, w, 23, 14)


ash = finish("Ash flecks", (0.139, 0.12, 0.096), 0.031, 0.946)
stove = finish("Tin oxide", (0.086, 0.069, 0.061), 0.624, 0.589)
wax = finish("Vermilion wax", (0.343, 0.022, 0.009), 0.28, 0.419)
ember = finish("Live coals", (0.818, 0.077, 0.023), 0.19, 0.472, 1.33)


def pipe(t, v):
    a = tau * v
    r = 0.117 + 0.002 * sin(a * 21 + t * 8) + 0.009 * cos(t * 3 * pi)
    return (
        barrel + axis * (0.396 * t - 0.109) + (X * cos(a) + axis.cross(X) * sin(a)) * r
    )


grid(39, 71, lambda t, v: (pipe(t, v), group("Flue"), (v, t)), stove)
grid(
    16,
    62,
    lambda t, v: (
        pipe(t, v).lerp(barrel + axis * (0.396 * t - 0.109), 0.089),
        group("Flue"),
        (v, t),
    ),
    kohl,
    True,
)
for t in (0, 0.042, 0.081, 0.912, 0.941, 1):
    tube(
        lambda v: pipe(t, v),
        0.007 if t in (0, 1) else 0.004,
        "Flue",
        lace if t in (0.081, 0.912) else rust,
        71,
        7,
    )
for j in range(16):
    v = j / 16
    tube(lambda t: pipe(t, v), 0.0015, "Flue", pall if j % 4 == 0 else rust, 37, 4)
    for k in range(3):
        orb(pipe((0.057, 0.935, 0.334)[k], v), 0.004, 0.004, 0.005, lace, "Flue")
# A tilted inner damper and a separate domed cap leave the bore open.
oval(
    barrel + 0.061 * axis, X * 0.114, axis.cross(X) * 0.114, axis * 0.013, kohl, "Flue"
)
oval(
    barrel + 0.285 * axis, X * 0.125, axis.cross(X) * 0.125, axis * 0.019, pall, "Flue"
)
ring(barrel + 0.302 * axis, X * 0.093, axis.cross(X) * 0.093, 0.006, "Flue", rust)
for j in range(38):
    p = (
        barrel
        + X * rand(-0.08, 0.08)
        + axis.cross(X) * rand(-0.068, 0.068)
        + 0.037 * axis
    )
    bead(p, rand(0.002, 0.006), group("Flue"), ember if j % 6 == 0 else ash)
orb(head - 0.127 * Z, 0.092, 0.094, 0.105, bog, H)
for j in range(4):
    ring(
        head - 0.176 * Z - j * 0.021 * Z,
        X * (0.143 + j * 0.013),
        Y * (0.15 + j * 0.013),
        0.014,
        H,
        stove if j % 2 else rust,
    )


# Each felt panel has its own turned seam, lining and frayed hem.
def frock(t, a):
    w = 0.192 + 0.076 * t**3 + 0.114 * (1 - t) ** 3 + 0.012 * sin(17 * a + 3 * t)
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
        gap = 0.41 * max(0, 1 - t * 2) ** 2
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
        orb(p, 0.019, 0.011, 0.021, rust, bind(t, s))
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


# Records case, two securing straps, and the exposed edges of rolled writs.
def backstrap(t):
    return V((0.196 - 0.381 * t, 0.193 + 0.043 * sin(pi * t), 1.628 - 0.602 * t))


tube(backstrap, 0.026, T, bog, 37)
for s in sides:
    tube(lambda t: backstrap(t) + 0.021 * X * s + 0.011 * Y, 0.003, T, rust, 38)
for j in range(23):
    bead(backstrap(j / 23) + 0.027 * Y, 0.0035, group(T), lace)
case = V((-0.082, 0.249, 1.13))
orb(case, 0.176, 0.076, 0.109, bog, "Root")
for j in range(3):
    p = case + Z * (0.058 * j - 0.036)
    oval(p, X * 0.223, Y * 0.037, Z * 0.033, ash, "Root")
    for s in sides:
        for k in range(4):
            ring(
                p + X * 0.22 * s,
                Y * (0.009 + k * 0.006),
                Z * (0.009 + k * 0.006),
                0.002,
                "Root",
                peat,
            )
for s in sides:
    ring(case + 0.097 * X * s, Y * 0.079, Z * 0.112, 0.016, "Root", rust)
    orb(case + 0.097 * X * s + 0.087 * Y, 0.023, 0.011, 0.024, lace, "Root")
for j in range(11):
    p = case + X * (0.033 * j - 0.157)
    arc([p, p - 0.123 * Z, p - 0.192 * Z - 0.041 * Y], 0.003, "Root", peat)
    orb(p - 0.192 * Z - 0.041 * Y, 0.008, 0.009, 0.014, rust, "Root")

for s, (a, k, h) in arms.items():
    for u, v, b in [(a, k, f"Arm.{s}"), (k, h, f"Forearm.{s}")]:
        orb(v, 0.066, 0.066, 0.062, rust, b)
        tube(
            lambda t: u.lerp(v, t),
            lambda t: 0.068 + 0.016 * cos(pi * t) ** 4,
            b,
            bog,
            16,
            12,
        )
        for j in range(9):

            def coil(t):
                q = t * 4 + j * tau / 9
                return u.lerp(v, t) + (0.069 + 0.018 * cos(pi * t) ** 4) * (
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
                lambda t: 0.012 * (1 - 0.87 * t * (j == 2)),
                b,
                bog if j != 2 else rust,
                7,
            )
            p = q
    # Brass seals on the wrist turn to expose engraved faces.
    for j in range(3):
        a = -0.79 + 0.791 * j
        d = X * s * cos(a) + F * sin(a)
        cross = d.cross(Z)
        w = f"Die.{s}"
        p = h + Z * 0.029
        arc([p, p + 0.128 * d], 0.021, w, stove)
        for k in range(3):
            ring(
                p + d * (0.089 + 0.017 * k),
                cross * 0.035,
                Z * 0.035,
                0.009,
                w,
                lace if k == 1 else rust,
            )
        oval(p + d * 0.131, cross * 0.033, Z * 0.033, d * 0.009, stove, w)
        for i in range(j + 1):
            q = p + d * 0.142 + Z * 0.01 * (i - j / 2)
            arc([q - 0.021 * cross, q + 0.021 * cross], 0.002, w, lace)
    for i in range(3):
        p = h.lerp(arms[s][1], 0.194 + i * 0.219)
        ring(p, 0.081 * X, 0.083 * Y, 0.013, f"Forearm.{s}", rust)
        q = p + X * s * 0.088
        oval(q, X * 0.019, Y * 0.043, Z * 0.041, stove, f"Forearm.{s}")
        ring(q + s * 0.019 * X, Y * 0.041, Z * 0.041, 0.006, f"Forearm.{s}", lace)
# Wax sigil turns from edge-on to face-down over the mark.
for j in range(4):
    ring(
        seal,
        X * (0.113 + 0.013 * j),
        Y * (0.113 + 0.013 * j),
        0.005,
        "Verdict",
        wax if j != 1 else ember,
    )
for i in range(6):
    d = X * cos(tau * i / 6) + Y * sin(tau * i / 6)
    arc(
        [seal + d * 0.042, seal + 0.094 * d + d.cross(Z) * 0.031, seal + 0.122 * d],
        0.006,
        "Verdict",
        wax,
    )
    orb(seal + 0.132 * d, 0.012, 0.012, 0.009, ember, "Verdict")

mesh.finish("Countersign")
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
    key("Flue", Q(Y, 0.085 * breath + 0.122 * step + 0.247 * surge + 0.169 * hit))
    key(
        "Verdict",
        Q(X, 1.416 * (1 - surge)) @ Q(Z, 0.11 * breath + 2.87 * surge),
        F * (0.029 * breath + 1.011 * surge)
        + Z * (0.282 * lift - 1.011 * surge + 0.16 * salute),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Die.{s}",
            Q(
                Z,
                s
                * (
                    0.14 * breath
                    + 0.218 * step
                    + 0.651 * brace
                    - 1.116 * surge
                    + 0.18 * hit
                ),
            ),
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
