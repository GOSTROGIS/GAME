"""Dusk-Toll Collector • Dusk peal. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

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
    "Dusk-Toll Collector", bpy.data.armatures.new("Dusk peal")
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
rng = random.Random(774139)
rand = rng.uniform
root = V((0, 0, 1.763))
chest = V((0, 0, 1.922))
head = V((0, -0.011, 2.947))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.152, 0, 1.738))
    knee = V((s * 0.193, -0.147, 0.917))
    ankle = V((s * 0.233, 0.031 + s * 0.158, 0.174))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.306, 0, 2.563))
    elbow = V((-0.581, -0.069, 2.194)) if s < 0 else V((0.537, -0.034, 2.179))
    wrist = V((-0.716, -0.211, 1.689)) if s < 0 else V((0.746, -0.191, 1.681))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    if s < 0:
        for j in range(4):
            p = wrist - 0.047 * X - 0.108 * Z + (0.089 - 0.053 * j) * F
            joint(f"Finger.{j}", p, p - 0.168 * Z, "Hand.-1")
grip = arms[1][2] + 0.023 * X + 0.026 * F - 0.116 * Z
bell = grip - 0.417 * Z
tongue = grip - 0.741 * Z
joint("Handle", grip, bell, "Hand.1")
joint("Clapper", bell, tongue, "Handle")
joint("Toll", tongue, tongue - 0.131 * Z, "Clapper")
joint("Pendulum", head + 0.161 * Z, head - 0.206 * Z, "Head")
joint("Heart", chest + 0.337 * Z, chest + 0.337 * Z + 0.152 * F, "Chest")
memory = chest + 0.337 * Z + 0.042 * F
joint("Memory", memory, memory + 0.169 * Z, "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Weathered bellmetal",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/bell-revenants/dusk-toll-collector-v2.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.720
shader.inputs["Specular IOR Level"].default_value = 0.145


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


H = group("Head")
B = group("Root")
C = group("Chest")


def lit(name, col, amount):
    m = finish(name, col, 0.14, 0.381, amount)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


steel = finish("Old bronze", (0.198, 0.132, 0.066), 0.782, 0.317)
iron = finish("Corroded brass", (0.072, 0.064, 0.046), 0.741, 0.459)
green = finish("Verdigris", (0.081, 0.159, 0.147), 0.62, 0.482)
rivet = finish("Worn rim", (0.387, 0.259, 0.126), 0.726, 0.35)
black = finish("Black iron", (0.012, 0.009, 0.007), 0.482, 0.521)
ember = lit("Cavity", (0.693, 0.236, 0.014), 0.826)
hot = lit("Chime", (0.977, 0.567, 0.074), 1.817)
shader.inputs["Metallic"].default_value = 0.441


def uv(x, y):
    return (x / 480, 1 - y / 720)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


def block(p, x, y, z, w, m):
    for a, b, d in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda u, v: (
                    p + s * d + (2 * v - 1) * a + (2 * u - 1) * b,
                    w,
                    uv(219 + 8 * v, 221 + 14 * u),
                ),
                m,
                (a.cross(b).dot(d) * s) < 0,
            )


def drum(p, x, y, z, w, m, n=24):
    tube(
        lambda t: p + (2 * t - 1) * z,
        x.length,
        w,
        m,
        3,
        n,
        lambda t, v: uv(224 + 14 * sin(v * tau), 189 + 34 * t),
    )
    for s in sides:
        grid(
            2,
            n,
            lambda t, v: (
                p + s * z + t * (x * cos(v * tau) + y * sin(v * tau)),
                w,
                uv(222 + 9 * sin(tau * v), 192 + 17 * t),
            ),
            m,
            s * x.cross(y).dot(z) > 0,
        )


def radial(a, x=X, y=Y):
    return x * cos(a) + y * sin(a)


# The cap is an openwork bell. Both the inner wall and the rolled edges of each slit are present.
def carillon(c, r, h, w, N=9):
    for j in range(N):
        ang = tau * j / N - pi / 2

        def shell(t, v, s=1):
            cut = 0.05 + 0.201 * min(0.91, 5.1 * min(t, 1 - t))
            phi = ang + (cut + v * (1 - 2 * cut)) * tau / N
            q = r * (0.816 + 0.191 * (1 - t) ** 4 - 0.114 * t**5 + 0.057 * s)
            return c + radial(phi) * q + (2 * t - 1) * h * Z

        for s in sides:
            grid(
                12,
                6,
                lambda t, v: (shell(t, v, s), w, uv(218 + v * 13, 116 - t * 44)),
                panel if s > 0 else green,
                s < 0,
            )
            i = (s + 1) / 2
            grid(
                12,
                1,
                lambda t, v: (shell(t, i, 2 * v - 1), w, uv(236, 132)),
                steel,
                s > 0,
            )
            tube(lambda t: shell(t, i, 1), 0.006, w, rivet, 16, 5)
        for t in [0.071, 0.931]:
            bead(shell(t, 0.5, 1), 0.011, w, steel)
        d = radial(ang + pi / N)
        arc(
            [shell(1, 0.5), c + 1.271 * h * Z + 0.578 * r * d, c + 1.416 * h * Z],
            0.011,
            w,
            steel,
            10,
            6,
        )
    oval(
        c + 0.947 * h * Z,
        0.791 * r * X,
        0.791 * r * Y,
        0.464 * h * Z,
        panel,
        w,
        26,
        10,
        uv(226, 78),
    )
    for z, q in [(-1.029, 1.078), (-0.924, 1.042), (0.916, 0.777)]:
        ring(c + z * h * Z, r * q * X, r * q * Y, 0.011, w, steel, 32, 7)
    bead(c + 1.44 * h * Z, 0.029, w, rivet)


carillon(head, 0.161, 0.183, H)


def plumb(p, q, w, r):
    arc([p, q], 0.011, w, steel)
    bead(q, r, w, rivet)
    ring(q, r * X, r * Y, 0.006, w, iron)


plumb(head + 0.167 * Z, head - 0.214 * Z, group("Pendulum"), 0.058)


def chain(p, q, w, n=9):
    d = (q - p) / n
    x = d.orthogonal().normalized() * 0.268 * d.length
    y = d.cross(x).normalized() * x.length
    for j in range(n):
        ring(
            p + d * (j + 0.5),
            0.637 * d,
            x if j % 2 else y,
            0.101 * d.length,
            w,
            steel,
            9,
            4,
        )


def pendant(p, h, w, r=0.041):
    q = p - h * Z
    chain(p, q, w, max(3, int(h / 0.039)))
    tube(
        lambda t: q - 0.065 * t * Z,
        lambda t: r * (0.551 + 0.449 * t**3),
        w,
        iron,
        6,
        10,
    )
    ring(q - 0.065 * Z, r * X, r * Y, 0.005, w, rivet, 12, 5)
    bead(q - 0.071 * Z, 0.012, w, steel)


for s in sides:
    pendant(head + 0.118 * s * X + 0.142 * Z, 0.201 if s < 0 else 0.101, H, 0.023)
    chain(head - 0.169 * Z + 0.113 * s * X, head - 0.327 * Z + 0.169 * s * X, H, 6)

# The carapace turns into a concave sounding board. Concentric filigree follows its actual depth.
heart = chest + 0.337 * Z


def bowl(a, t):
    x = 0.251 + 0.039 * sin(a) + 0.034 * cos(4 * a)
    return (
        heart + (x * cos(a) * X + 0.346 * sin(a) * Z) * t + F * (0.289 * t * t - 0.137)
    )


def casing(a, t):
    return (
        bowl(a, 1)
        + 0.043 * radial(a, X, Z)
        + 0.042 * sin(pi * t) * radial(a, X, Z)
        - 0.509 * t * Y * -1
    )


grid(
    19,
    52,
    lambda t, v: (
        bowl(tau * v, t),
        C,
        uv(243 + 88 * t * cos(tau * v), 232 - 89 * t * sin(tau * v)),
    ),
    panel,
    True,
)
grid(
    10,
    52,
    lambda t, v: (casing(tau * v, t), C, uv(216 + v * 23, 159 + 41 * t)),
    panel,
    True,
)
for t in [0, 1]:
    tube(lambda v: casing(tau * v, t), 0.023, C, green, 52, 7)
    tube(lambda v: casing(tau * v, t) + 0.014 * F, 0.008, C, rivet, 52, 6)
    for j in range(26):
        bead(casing(tau * j / 26, t) + 0.028 * F * (1 - 2 * t), 0.009, C, steel)
grid(
    3,
    52,
    lambda t, v: (bowl(tau * v, 1).lerp(casing(tau * v, 0), t), C, uv(214, 152)),
    iron,
)
tube(lambda v: bowl(tau * v, 1), 0.014, C, steel, 52, 8)


def song(v, t):
    return bowl(tau * v, t) + 0.014 * F


for j in range(24):
    tube(
        lambda t: song(j / 24 + 0.014 * sin(4 * t), 0.174 + 0.747 * t),
        0.003,
        C,
        ember,
        12,
        5,
    )
    if not j % 2:
        tube(lambda t: casing(tau * j / 24, t), 0.011, C, steel, 9, 6)
for i in range(6):
    tube(
        lambda v: song(v, 0.283 + 0.109 * i + 0.025 * cos(12 * tau * v)),
        0.003,
        C,
        ember,
        84,
        5,
    )
bead(heart - 0.093 * F, 0.069, group("Heart"), hot)
for j in range(7):
    p = heart - 0.082 * F + 0.099 * radial(tau * j / 7, X, Z)
    bead(p, 0.012, group("Heart"), hot)
# Riveted rear grille and counterweight
oval(heart + 0.343 * Y, 0.283 * X, 0.106 * Y, 0.389 * Z, panel, C, 25, 18, uv(205, 231))
for j in range(-3, 4):
    x = 0.065 * j
    p = heart + 0.419 * Y + x * X
    h = 0.309 - 0.017 * j * j
    arc([p - h * Z - 0.092 * Y, p, p + h * Z - 0.092 * Y], 0.016, C, green, 16, 7)
for i in range(3):
    ring(heart + 0.413 * Y, 0.097 * (i + 1) * X, 0.121 * (i + 1) * Z, 0.012, C, steel)
pendant(heart + 0.448 * Y, 0.506, C, 0.066)
# Separate neck stem, forged ribs and belt.
drum(head - 0.316 * Z, 0.054 * X, 0.054 * Y, 0.129 * Z, C, black)
for j in range(4):
    ring(head - (0.222 + 0.044 * j) * Z, 0.067 * X, 0.067 * Y, 0.01, C, green)
oval(root, 0.256 * X, 0.151 * Y, 0.153 * Z, panel, B, 22, 14, uv(199, 311))
for i in range(3):
    ring(
        root + (0.139 - 0.076 * i) * Z,
        (0.286 - 0.014 * i) * X,
        0.182 * Y,
        0.021,
        B,
        steel,
        28,
        6,
    )
for s in sides:
    arc(
        [
            root + 0.241 * s * X,
            root + 0.186 * F + 0.126 * s * X - 0.063 * Z,
            root + 0.183 * F - 0.091 * Z,
        ],
        0.023,
        B,
        green,
    )
    pendant(root + 0.213 * s * X + 0.101 * F, 0.158, B, 0.064)
pendant(root + 0.191 * F - 0.057 * Z, 0.127, B, 0.067)
# The last lit window in Hearthmere flickers in the bowl during Collect Memory.
m = group("Memory")
block(memory, 0.127 * X, 0.014 * Y, 0.023 * Z, m, iron)
for j in range(3):
    p = memory + (0.078 * j - 0.078) * X + (0.027 if j != 1 else 0.076) * Z
    block(p, 0.042 * X, 0.016 * Y, 0.053 * Z, m, black)
    for s in sides:
        q = p + s * 0.018 * X + 0.026 * F
        block(q, 0.009 * X, 0.006 * Y, 0.016 * Z, m, ember if j != 1 else hot)
    arc(
        [p - 0.053 * X + 0.039 * Z, p + 0.081 * Z, p + 0.053 * X + 0.039 * Z],
        0.011,
        m,
        rivet,
    )
for j in range(2):
    p = memory - 0.083 * Z + (0.047 - 0.085 * j) * X + 0.019 * F
    bead(p + 0.035 * Z, 0.018, m, black)
    block(p, 0.017 * X, 0.012 * Y, 0.024 * Z, m, black)
    for s in sides:
        arc([p, p + 0.046 * s * X + 0.016 * Z], 0.007, m, black)
        arc([p, p + 0.017 * s * X - 0.052 * Z], 0.009, m, black)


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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def strut(a, b, w, r):
    d = b - a
    x = d.orthogonal().normalized() * r
    y = d.cross(x).normalized() * r
    tube(lambda t: a + d * t, 0.417 * r, w, iron, 4, 10)
    tube(
        lambda t: a + d * (0.119 + 0.762 * t),
        lambda t: r * (0.926 + 0.127 * cos(t * tau)),
        w,
        panel,
        12,
        16,
        lambda t, v: uv(103 + 14 * v, 335 - 48 * t),
    )
    for i in range(8):
        q = radial(tau * i / 8, x, y)
        tube(
            lambda t: a + d * (0.119 + 0.762 * t) + q * (0.936 + 0.127 * cos(t * tau)),
            0.007,
            w,
            green if i % 2 else steel,
            12,
            5,
        )
        for t in [0.164, 0.833]:
            bead(a + d * t + q * 1.101, 0.008, w, rivet)
    for i in [0.101, 0.163, 0.817, 0.876]:
        ring(a + d * i, 1.117 * x, 1.117 * y, 0.013, w, steel, 16, 6)


for s in sides:
    a, k, h = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    strut(a, k, thigh, 0.097)
    strut(k, h, shin, 0.104)
    for p, w in [(k, shin), (a, thigh), (h, foot)]:
        bead(p, 0.098, w, iron)
        drum(p, 0.058 * F, 0.058 * Z, 0.119 * X, w, steel)
        bead(p + 0.118 * X * s, 0.034, w, rivet)
    pendant(k + 0.166 * s * X - 0.091 * Z, 0.231, shin)
    # Upturned prow, split raised toe ridge.
    D = (F + 0.316 * s * X).normalized()
    A = Z.cross(D)

    def sole(t):
        return h + (0.441 * t - 0.084) * D - (0.029 + 0.042 * sin(t * pi)) * Z

    tube(
        sole,
        lambda t: 0.079 * (1 - 0.957 * t**4),
        foot,
        panel,
        18,
        14,
        lambda t, v: uv(145 + 19 * v, 646 + 24 * t),
    )
    oval(
        h + 0.109 * D - 0.131 * Z, 0.074 * A, 0.202 * D, 0.043 * Z, black, foot, 22, 12
    )
    for j in [0.119, 0.281, 0.454, 0.621, 0.814]:
        r = 0.079 * (1 - 0.957 * j**4)
        ring(sole(j), r * A, r * Z, 0.009, foot, steel, 18, 5)
    for u in sides:
        tube(
            lambda t: sole(t) + (0.026 * u * A + 0.071 * Z) * (1 - t**4),
            0.008,
            foot,
            green,
            16,
            5,
        )
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    v = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    bead(a, 0.112, u, iron)
    oval(a + 0.021 * Z, 0.143 * X, 0.173 * Y, 0.119 * Z, panel, u, 22, 12, uv(179, 174))
    for i in range(3):
        ring(a + (0.046 - 0.059 * i) * Z, 0.136 * X, 0.167 * Y, 0.013, u, steel)
    strut(a, k, u, 0.066)
    strut(k, h, v, 0.076)
    bead(k, 0.082, v, steel)
    pendant(k + 0.081 * X * s, 0.226, v, 0.031)
    pendant(a + 0.116 * X * s, 0.303, u, 0.024)
    oval(h - 0.039 * Z, 0.063 * X, 0.112 * Y, 0.094 * Z, panel, w, 18, 12, uv(94, 357))
    for j in range(4):
        if s < 0:
            p = h - 0.047 * X - 0.108 * Z + (0.089 - 0.053 * j) * F
            g = group(f"Finger.{j}")
            arc([p + 0.073 * Z, p], 0.021, w, steel)
            q = p - 0.142 * Z - 0.017 * X
            bead(p, 0.026, g, rivet)
            strut(p, q, g, 0.016)
            bead(q, 0.022, g, steel)
            arc(
                [q, q + 0.009 * X - 0.071 * Z, q + 0.073 * X - 0.127 * Z],
                lambda t: 0.021 * (1 - 0.967 * t),
                g,
                steel,
            )
        else:
            p = grip + (0.069 - 0.047 * j) * F
            arc(
                [
                    p + 0.071 * Z + 0.021 * X,
                    p + 0.041 * X,
                    p - 0.036 * Z,
                    p - 0.034 * X,
                    p + 0.023 * Z - 0.014 * X,
                ],
                0.021,
                w,
                steel,
            )
    arc(
        [
            h + 0.099 * F,
            h + 0.139 * F - 0.077 * Z - 0.067 * s * X,
            h + 0.118 * F - 0.164 * Z - 0.113 * s * X,
        ],
        lambda t: 0.029 * (1 - 0.761 * t),
        w,
        rivet,
    )

W = group("Handle")
ring(grip - 0.131 * Z, 0.106 * Y, 0.131 * Z, 0.019, W, iron)
arc([grip - 0.096 * Y, grip + 0.096 * Y], 0.018, W, steel)
chain(grip - 0.259 * Z, grip - 0.331 * Z, W, 3)
carillon(grip - 0.513 * Z, 0.162, 0.166, W)
plumb(bell, tongue, group("Clapper"), 0.068)
bead(tongue, 0.048, group("Toll"), hot)
ring(tongue, 0.071 * X, 0.071 * Y, 0.008, group("Toll"), hot)
mesh.finish("One coin for each peal")
counts = dict(Idle=116, Move=48, Attack=94, Hit=32, Victory=112, Yield=97)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    peer = beat("Idle", 0.073, 0.273, 0.478, 0.819)
    draw = cue(4, 19, 24, 47)
    peak = cue(16, 31, 34, 47)
    slam = cue(26, 47, 49, 76)
    recoil = cue(49, 66, 71, 91)
    hit = beat("Hit", 0.017, 0.168, 0.262, 0.594)
    back = beat("Hit", 0.237, 0.521, 0.617, 0.948)
    roar = beat("Victory", 0.049, 0.331, 0.611, 0.977)
    salute = beat("Victory", 0.213, 0.419, 0.516, 0.843)
    sink = beat("Yield", 0.039, 0.675)
    drop = beat("Yield", 0.333, 0.954)
    shift = V(
        (
            0.021 * sin(p)
            + 0.061 * walk * cos(p)
            - 0.113 * draw
            + 0.113 * slam
            - 0.096 * hit,
            0.016 * cos(p) + 0.086 * draw - 0.379 * slam + 0.079 * hit - 0.09 * sink,
            -0.016
            + 0.014 * sin(p)
            - 0.041 * walk
            - 0.029 * walk * cos(2 * p)
            - 0.124 * draw
            + 0.081 * peak
            - 0.216 * slam
            - 0.102 * hit
            - 0.316 * sink,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.301 * cos(phase) * Y + 0.196 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.296 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
    turn = Q(
        Z,
        0.049 * sin(p)
        + 0.103 * walk * cos(p)
        + 0.443 * draw
        - 0.611 * slam
        + 0.122 * recoil
        - 0.247 * hit
        + 0.137 * peer,
    ) @ Q(
        X,
        0.041 * cos(p)
        + 0.071 * walk
        - 0.161 * draw
        + 0.504 * slam
        - 0.176 * hit
        + 0.149 * back
        + 0.471 * sink
        - 0.169 * roar,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.091 * sin(p)
            + 0.227 * peer
            - 0.357 * draw
            + 0.571 * slam
            - 0.167 * back
            + 0.278 * roar,
        )
        @ Q(
            X,
            0.061
            + 0.045 * cos(2 * p)
            + 0.186 * draw
            - 0.296 * slam
            + 0.186 * hit
            - 0.119 * roar
            + 0.369 * drop,
        ),
    )
    key(
        "Pendulum",
        Q(Y, 0.193 * sin(3 * p) - 0.237 * hit + 0.217 * recoil)
        @ Q(X, 0.11 * cos(2 * p) + 0.231 * peak - 0.201 * slam - 0.215 * sink),
    )
    key(
        "Heart",
        Q(Y, 0.881 * sin(p) + 0.741 * draw - 2.384 * slam + 1.314 * roar + 0.847 * hit),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            pos = (
                h
                + V((0.086, 0.112, 0.156)) * hit
                + V((-0.038, 0.356 * cos(p), 0.063)) * walk
                + V((0.329, -0.514, 0.598)) * draw
                + V((-0.173, 0.216, 0.361)) * slam
                + V((0.211, -0.158, 0.558)) * roar
                + V((0.146, -0.303, -0.144)) * sink
            )
            rot = Q(
                X, -0.088 - 0.883 * draw - 0.706 * roar + 0.203 * hit - 0.328 * sink
            )
        else:
            base = Q(Y, -0.118 + 0.113 * sin(p) - 0.169 * peak) @ Q(
                X,
                0.137 * cos(2 * p)
                + 0.347 * walk * cos(p)
                + 0.479 * draw
                + 0.838 * peak
                - 0.681 * recoil
                + 0.274 * hit
                - 0.551 * salute,
            )
            rot = base.slerp(Q(X, -pi / 2), slam)
            loc = (
                grip
                + V((0.071 * sin(p), -0.284 * cos(p), 0.066)) * walk
                + V((0.152, 0.491, 0.381)) * draw
                + V((0.228, 0.023, 0.273)) * peak
                + V((-0.067, -0.419, 0.102)) * recoil
                + V((0.168, 0.034, 0.141)) * hit
                + V((0.061, -0.451, 0.914)) * roar
                + V((-0.137, -0.152, -0.253)) * sink
            )
            loc = loc.lerp(V((0, -1.377, 1.967)) - shift, slam)
            pos = loc - rot @ (grip - h)
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.691 + Y * 0.671 - Z * 0.369
        )
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    for j in range(4):
        key(
            f"Finger.{j}",
            Q(
                Y,
                0.066
                + 0.047 * j
                + 0.136 * cos(2 * p + j)
                - 0.267 * draw
                + 0.338 * slam
                + 0.121 * hit,
            ),
        )
    key("Handle", Q())
    key(
        "Clapper",
        Q(
            X,
            (1 - slam)
            * (
                0.161 * sin(4 * p)
                + 0.096 * walk * cos(p)
                + 0.164 * draw
                + 0.162 * recoil
                - 0.115 * hit
                - 0.123 * sink
            ),
        ),
    )
    key("Toll", Q())
    key("Memory", Q())
    window = rig.pose.bones["Memory"]
    window.scale = (0.002 + cue(6, 16, 39, 49) * (0.901 + 0.087 * sin(7 * p)),) * 3
    window.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
