"""Rusk, the Kiln Knight • Furnace wheel. Blender 4.3 -- model.glb."""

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
    "Rusk, the Kiln Knight", bpy.data.armatures.new("Furnace wheel")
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
rng = random.Random(774137)
rand = rng.uniform
root = V((0, 0, 1.261))
chest = V((0, 0, 1.506))
head = V((0, -0.011, 2.245))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.211, 0, 1.231))
    knee = V((s * 0.389, -0.196, 0.671))
    ankle = V((s * 0.516, 0.041 + s * 0.158, 0.174))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.419, 0, 1.949))
    elbow = V((-0.729, -0.207, 1.812)) if s < 0 else V((0.637, -0.156, 1.526))
    wrist = V((-0.59, -0.359, 2.187)) if s < 0 else V((0.778, -0.201, 1.113))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.231 * s * X, chest + 0.406 * s * X - 0.623 * Z, "Root"
    )
    if s > 0:
        for j in range(4):
            p = wrist + 0.056 * X - 0.134 * Z + (0.083 - 0.055 * j) * F
            joint(f"Finger.{j}", p, p - 0.132 * Z, "Hand.1")
wheel = V((0.463, 0.364, 2.196))
grip = arms[-1][2] - 0.027 * X + 0.056 * F
incline = 0.634
axis = Q(X, -incline) @ Z
anvil = grip + 1.147 * axis
edge = anvil + 0.347 * axis + 0.346 * (Q(X, -incline) @ F)
joint("Wheel", wheel, wheel + 0.178 * Y, "Chest")
joint("Hammer", grip, anvil, "Hand.-1")
joint("Face", anvil, edge, "Hammer")
joint("Brand", edge, edge + 0.086 * Z, "Face")
joint("Burst", edge, edge + 0.139 * Z, "Root")
joint("Chain", grip, grip - 0.636 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Cinder scale",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/kilnforged/kiln-knight-rusk-v2.png",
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
iron = finish("Clinker", (0.061, 0.042, 0.031), 0.72, 0.389)
steel = finish("Hammered iron", (0.119, 0.091, 0.072), 0.817, 0.341)
rust = finish("Iron bloom", (0.196, 0.068, 0.021), 0.619, 0.541)
rivet = finish("Bronze rivets", (0.287, 0.149, 0.059), 0.776, 0.311)
black = finish("Charcoal", (0.016, 0.011, 0.008), 0.413, 0.637)
red = finish("Red commission", (0.284, 0.019, 0.009), 0.481, 0.39)


def lit(name, col, amount):
    m = finish(name, col, 0.14, 0.381, amount)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


flame = lit("Kiln heart", (0.996, 0.147, 0.009), 1.946)
coals = lit("Banked furnace", (0.639, 0.053, 0.002), 0.373)
blue = lit("Witness glass", (0.486, 0.776, 0.951), 1.374)
rim = finish("Enamel", (0.079, 0.127, 0.164), 0.476, 0.281)
shader.inputs["Metallic"].default_value = 0.316
shader.inputs["Roughness"].default_value = 0.581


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


def cage(c, x, y, z, w, m, n=16):
    drum(c, x * 0.91, y * 0.91, z * 0.95, w, m, n)
    for s in sides:
        ring(c + s * z, x, y, 0.017, w, steel, 32, 7)
    for j in range(n):
        a = tau * j / n
        d = radial(a, x, y)
        q = radial(a + pi / 2, x, y)
        block(c + d, 0.082 * d, 0.143 * q, z, w, iron if j % 2 else panel)
        for s in sides:
            bead(c + d * 1.08 + s * 0.784 * z, 0.012, w, rivet)


# The helm closes over the face. Light comes only through the vertical grate.
cage(head, 0.174 * X, 0.174 * Y, 0.201 * Z, H, coals, 18)
for j in range(19):
    q = radial(tau * j / 19)
    a = rand(0.039, 0.137)
    tube(lambda t: head + 0.164 * q + Z * (a * t - 0.087), 0.011, H, flame, 5, 5)
drum(head + 0.19 * Z, 0.179 * X, 0.179 * Y, 0.026 * Z, H, panel)
for t in [-0.196, -0.141, 0.051, 0.124]:
    ring(head + t * Z, 0.191 * X, 0.191 * Y, 0.012, H, steel)
for i in range(10):
    q = radial(tau * i / 10)
    arc(
        [head + 0.154 * q + 0.172 * Z, head + 0.175 * q + 0.23 * Z],
        lambda t: 0.023 * (1.027 - t),
        H,
        steel,
        6,
        6,
    )

# Riveted barrel with the front vents protected by crossed rings
oval(chest + 0.183 * Z, 0.427 * X, 0.324 * Y, 0.458 * Z, panel, C, 34, 23, uv(257, 321))
cage(chest - 0.096 * Z, 0.311 * X, 0.311 * Y, 0.174 * Z, C, coals, 22)
for i in range(6):
    t = i / 5
    r = 0.342 + 0.109 * sin(pi * t)
    ring(
        chest + (0.025 + 0.477 * t) * Z,
        r * X,
        0.79 * r * Y,
        0.023,
        C,
        steel if i in (0, 5) else iron,
        44,
        8,
    )
    for j in range(19):
        a = tau * j / 19
        bead(
            chest + (0.025 + 0.477 * t) * Z + (r + 0.014) * radial(a, X, 0.79 * Y),
            0.015,
            C,
            rivet,
        )
p = chest + 0.196 * Z + 0.35 * F
oval(p, 0.117 * X, 0.061 * Y, 0.14 * Z, coals, C)
for i in range(8):
    a = tau * i / 8
    arc([p + 0.05 * F, p + 0.101 * radial(a, X, Z) + 0.034 * F], 0.009, C, iron)
q = p + 0.159 * Z
drum(q, 0.091 * X, 0.091 * Z, 0.043 * F, C, red)
ring(q + 0.049 * F, 0.088 * X, 0.088 * Z, 0.009, C, rivet)
for i in range(9):
    a = tau * i / 9
    arc([q + 0.051 * F, q + 0.073 * radial(a, X, Z) + 0.051 * F], 0.008, C, rust)
for s in sides:
    p = chest + 0.228 * s * X + 0.286 * F + 0.247 * Z
    oval(p, 0.108 * X, 0.104 * Y, 0.14 * Z, rim, C, 21, 13)
    oval(p + 0.069 * F, 0.082 * X, 0.063 * Y, 0.108 * Z, blue, C, 19, 12)
    ring(p + 0.11 * F, 0.078 * X, 0.103 * Z, 0.011, C, steel)
    for j in [-1, 0, 1]:
        arc(
            [
                p - 0.072 * X + 0.046 * j * Z + 0.11 * F,
                p + 0.136 * F + 0.046 * j * Z,
                p + 0.072 * X + 0.046 * j * Z + 0.11 * F,
            ],
            0.005,
            C,
            steel,
        )
    for j in range(3):

        def plate(u, v):
            a = s * (0.31 + j * 0.541 + 0.663 * v + 0.092 * u)
            return (
                root
                + V(
                    (
                        (0.346 + 0.329 * u) * sin(a),
                        -(0.31 + 0.11 * u) * cos(a),
                        0.087 - u * (0.479 + 0.063 * j),
                    )
                ),
                group(f"Apron.{s}"),
                uv(157 + 12 * v, 419 + 32 * u),
            )

        grid(12, 11, plate, panel, s > 0)
        for k in [0, 1]:
            tube(lambda t: plate(t, k)[0], 0.015, plate(0, 0)[1], iron, 9, 6)
    ring(
        chest + 0.27 * s * X - 0.265 * Y - 0.092 * Z,
        0.056 * X,
        0.061 * Z,
        0.014,
        C,
        steel,
    )
cage(root - 0.117 * Z, 0.164 * X, 0.164 * Y, 0.196 * Z, B, coals, 11)
drum(root + 0.037 * Z, 0.323 * X, 0.323 * Y, 0.073 * Z, B, panel)
ring(root + 0.066 * Z, 0.336 * X, 0.336 * Y, 0.026, B, iron)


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


def articulated(a, b, w, r):
    p = a.lerp(b, 0.5)
    z = (b - a) * 0.39
    x = z.orthogonal().normalized() * r
    y = z.cross(x).normalized() * r
    cage(p, x, y, z, w, panel, 13)
    for j in range(4):
        t = j / 3
        ring(p + z * (1.746 * t - 0.873), x * 1.029, y * 1.029, 0.016, w, steel, 24, 6)
    for j in range(5):
        a = tau * j / 5
        d = radial(a, x, y)
        q = radial(a + pi / 2, x, y)
        block(p + 1.047 * d, 0.112 * d, 0.219 * q, z * 0.771, w, iron)


for s in sides:
    a, k, h = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    articulated(a, k, thigh, 0.154)
    articulated(k, h, shin, 0.169)
    oval(k, 0.182 * X, 0.224 * Y, 0.187 * Z, panel, shin, 22, 17, uv(311, 502))
    p = k + 0.189 * F
    drum(p, 0.105 * X, 0.105 * Z, 0.036 * F, shin, coals)
    ring(p + 0.039 * F, 0.122 * X, 0.124 * Z, 0.022, shin, steel)
    for j in range(-2, 3):
        arc(
            [
                p + 0.044 * j * X + 0.051 * F - 0.088 * Z,
                p + 0.044 * j * X + 0.051 * F + 0.088 * Z,
            ],
            0.009,
            shin,
            iron,
        )
    oval(h, 0.177 * X, 0.241 * Y, 0.155 * Z, panel, foot, 23, 14, uv(312, 614))
    block(h - 0.128 * Z + 0.041 * F, 0.157 * X, 0.219 * F, 0.0457 * Z, foot, black)
    for j in sides:
        q = h + 0.087 * j * X + 0.219 * F - 0.047 * Z
        block(q - 0.084 * Z, 0.078 * X, 0.139 * Y, 0.0426 * Z, foot, steel)
        oval(q, 0.084 * X, 0.142 * Y, 0.104 * Z, panel, foot, 18, 11, uv(124, 613))
        for t in [-0.061, 0.011, 0.076]:
            ring(q + t * Y, 0.084 * X, 0.089 * Z, 0.009, foot, iron)
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    v = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    oval(a, 0.199 * X, 0.223 * Y, 0.209 * Z, panel, u, 24, 15, uv(311, 259))
    for j in range(3):
        ring(a + (0.063 * j - 0.079) * Z, 0.207 * X, 0.221 * Y, 0.013, u, iron, 32, 6)
    articulated(a, k, u, 0.133)
    oval(k, 0.146 * X, 0.159 * Y, 0.136 * Z, steel, v)
    articulated(k, h, v, 0.136)
    oval(h, 0.114 * X, 0.126 * Y, 0.123 * Z, panel, w, 19, 14, uv(387, 437))
    if s < 0:
        for j in range(4):
            p = grip + axis * (0.072 - 0.05 * j)
            arc(
                [
                    p - 0.088 * X,
                    p - 0.084 * X + 0.074 * F,
                    p + 0.092 * F,
                    p + 0.065 * X + 0.073 * F,
                ],
                0.028,
                w,
                steel,
                11,
                8,
            )
    else:
        for j in range(4):
            p = h + 0.056 * X - 0.134 * Z + (0.083 - 0.055 * j) * F
            arc(
                [
                    p + 0.086 * Z,
                    p,
                    p - 0.058 * Z,
                    p - 0.108 * X - 0.082 * Z,
                    p - 0.134 * X - 0.026 * Z,
                ],
                0.027,
                group(f"Finger.{j}"),
                iron,
                13,
                7,
            )
        arc(
            [h + 0.023 * Z, h + 0.124 * F, h + 0.101 * F - 0.096 * X - 0.166 * Z],
            0.041,
            w,
            steel,
        )

# A paired ring gear, with a thick bronze bearing clear of the shoulder
w = group("Wheel")
drum(wheel, 0.159 * X, 0.159 * Z, 0.16 * Y, w, steel)
drum(wheel, 0.106 * X, 0.106 * Z, 0.192 * Y, w, coals)
for j in sides:
    c = wheel + 0.071 * j * Y
    for r in [0.157, 0.308, 0.453]:
        ring(c, r * X, r * Z, 0.034, w, iron, 52, 9)
for j in range(12):
    a = tau * j / 12
    d = radial(a, X, Z)
    q = radial(a + pi / 2, X, Z)
    block(wheel + 0.299 * d, 0.169 * d, 0.061 * Y, 0.031 * q, w, panel)
    block(wheel + 0.459 * d, 0.047 * d, 0.086 * Y, 0.062 * q, w, steel)
    for s in sides:
        bead(wheel + 0.453 * d + 0.092 * s * Y, 0.022, w, rivet)
    if j % 2 == 0:
        arc(
            [wheel + 0.46 * d, wheel + 0.597 * d],
            lambda t: 0.057 * (1.026 - t),
            w,
            steel,
            6,
            6,
        )
    arc([wheel + 0.18 * d, wheel + 0.236 * d], 0.024, w, flame)
# Embossed furnace head and independently draped chain
w = group("Hammer")
d = Q(X, -incline) @ F
tube(
    lambda t: grip + axis * (-0.461 + 1.609 * t),
    0.061,
    w,
    panel,
    26,
    13,
    lambda t, v: uv(135 + 9 * v, 186 - 51 * t),
)
for j in range(18):
    ring(grip + axis * (-0.448 + 0.086 * j), 0.066 * X, 0.066 * d, 0.009, w, steel)
p = grip - 0.456 * axis
oval(p, 0.094 * X, 0.097 * d, 0.104 * axis, steel, w, 15, 11)
w = group("Face")
drum(anvil, 0.319 * X, 0.319 * axis, 0.321 * d, w, panel, 34)
for s in sides:
    p = anvil + 0.321 * s * d
    drum(p, 0.268 * X, 0.268 * axis, 0.021 * d, w, iron)
    ring(p, 0.318 * X, 0.318 * axis, 0.023, w, steel, 38, 8)
    for j in range(16):
        a = tau * j / 16
        r = radial(a, X, axis)
        bead(p + 0.292 * r + 0.022 * s * d, 0.017, w, rivet)
        arc(
            [p + 0.051 * r + 0.021 * s * d, p + 0.243 * r + 0.021 * s * d],
            0.009,
            w,
            flame if j % 2 == 0 else coals,
        )
for j in range(18):
    a = tau * j / 18
    r = radial(a, X, axis)
    block(
        anvil + 0.322 * r,
        0.016 * r,
        0.029 * radial(a + pi / 2, X, axis),
        0.286 * d,
        w,
        iron,
    )
    for k in [-1, 0, 1]:
        p = anvil + 0.342 * r + 0.188 * k * d
        arc([p, p + 0.058 * r], lambda t: 0.031 * (1.018 - t), w, iron, 4, 6)
for j in range(17):
    p = grip - 0.039 * j * Z
    ring(p, 0.024 * Z, 0.016 * (X if j % 2 else Y), 0.007, group("Chain"), iron, 13, 5)
for s in sides:

    def hanging(t):
        return V(
            (
                s * (0.248 + 0.174 * t),
                -0.192 - 0.131 * sin(pi * t),
                1.373 + 0.562 * t - 0.357 * sin(pi * t),
            )
        )

    for j in range(23):
        t = j / 22
        d = (hanging(t + 0.001) - hanging(t)).normalized()
        ring(hanging(t), 0.032 * d, 0.021 * (X if j % 2 else Y), 0.007, C, steel, 12, 5)
w = group("Burst")
for r in [0.491, 0.716]:
    ring(edge, r * X, r * Y, 0.017, w, flame, 56, 6)
for i in range(37):
    a = tau * i / 37
    r = radial(a)
    c = edge + r * rand(0.428, 0.693)
    arc(
        [c, c + 0.051 * r + 0.133 * Z, c + 0.079 * r + rand(0.171, 0.486) * Z],
        lambda t: 0.029 * (1.026 - t),
        w,
        flame if i % 3 else coals,
        7,
        6,
    )
mesh.finish("Furnace wheel")
counts = dict(Idle=132, Move=54, Attack=126, Hit=34, Victory=126, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 126, b / 126, c / 126, d / 126)

    walk = float(name == "Move")
    peer = beat("Idle", 0.073, 0.273, 0.478, 0.819)
    draw = cue(3, 26, 34, 60)
    peak = cue(21, 43, 49, 61)
    slam = cue(41, 61, 69, 105)
    recoil = cue(68, 89, 101, 121)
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
            0.016 * cos(p) + 0.086 * draw - 0.276 * slam + 0.079 * hit - 0.09 * sink,
            -0.016
            + 0.014 * sin(p)
            - 0.041 * walk
            - 0.029 * walk * cos(2 * p)
            - 0.124 * draw
            + 0.081 * peak
            - 0.252 * slam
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
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.096
                + 0.086 * cos(phase)
                - 0.176 * walk
                - 0.319 * slam
                - 0.247 * sink,
            )
            @ Q(Y, -s * (0.061 + 0.172 * walk + 0.094 * hit + 0.151 * sink)),
            0.073 * sink * Z,
        )
    turn = Q(
        Z,
        0.049 * sin(p)
        + 0.103 * walk * cos(p)
        - 0.426 * draw
        + 0.426 * slam
        - 0.097 * recoil
        - 0.247 * hit
        + 0.137 * peer,
    ) @ Q(
        X,
        0.037 * cos(p)
        + 0.071 * walk
        - 0.147 * draw
        + 0.648 * slam
        - 0.176 * hit
        + 0.149 * back
        + 0.297 * sink
        - 0.169 * roar,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.071
            + 0.091 * sin(p)
            + 0.264 * peer
            + 0.303 * draw
            - 0.387 * slam
            - 0.167 * back
            + 0.294 * roar,
        )
        @ Q(
            X,
            0.043
            + 0.049 * cos(2 * p)
            + 0.153 * draw
            - 0.186 * slam
            + 0.186 * hit
            - 0.111 * roar
            + 0.261 * drop,
        ),
    )
    key(
        "Wheel",
        Q(
            Y,
            0.096 * sin(2 * p)
            + 0.313 * walk * sin(p)
            - 1.711 * draw
            + 2.879 * slam
            - 0.571 * recoil
            - 0.426 * hit
            + 2.411 * roar
            + 0.652 * drop,
        ),
    )
    for s, (a, k, h) in arms.items():
        if s > 0:
            pos = (
                h
                + V((0.086, 0.112, 0.156)) * hit
                + V((0.064, 0.277 * cos(p), 0.131)) * walk
                + V((-0.193, -0.421, 0.466)) * draw
                + V((0.143, 0.196, 0.264)) * slam
                + V((0.139, -0.158, 0.558)) * roar
                + V((-0.102, -0.147, 0.068)) * sink
            )
            rot = Q(X, -0.14 - 0.74 * draw - 0.84 * roar + 0.203 * hit - 0.221 * sink)
        else:
            wind = Q(
                Y,
                -0.091
                + 0.071 * cos(p)
                - 0.257 * draw
                - 0.211 * peak
                + 0.103 * recoil
                - 0.113 * hit
                - 0.193 * roar,
            ) @ Q(
                X,
                0.072 * sin(p)
                - 0.093 * walk
                + 0.129 * draw
                + 0.473 * peak
                + 0.294 * recoil
                - 0.226 * hit
                + 0.316 * salute
                + 0.814 * drop,
            )
            rot = wind.slerp(Q(X, pi / 2 + incline + 0.479), slam)
            loc = (
                grip
                + V((-0.054, -0.118 * cos(p), 0.089)) * walk
                + V((-0.116, 0.046, 0.181)) * draw
                + V((-0.051, -0.201, 0.239)) * peak
                + V((-0.091, 0.051, 0.146)) * hit
                + V((-0.167, -0.074, 0.211)) * roar
                + V((-0.141, -0.102, -0.418)) * sink
            )
            goal = V((0, -2.181, 0.054)) - shift - rot @ (edge - grip)
            loc = loc.lerp(goal, slam)
            center = loc + shift + rot @ (anvil - grip)
            low = 0.352 * abs((rot @ (Q(X, -incline) @ F)).z) + 0.407 * sqrt(
                max(0, 1 - (rot @ (Q(X, -incline) @ F)).z ** 2)
            )
            loc.z += max(0, 0.009 + low - center.z)
            centerhand = chest + turn @ (a - chest) + rot @ (grip - h)
            reach = (loc - centerhand).length
            if reach > 0.815:
                loc = centerhand + (loc - centerhand) * (0.815 / reach)
            pos = loc - rot @ (grip - h)
            key(
                "Chain",
                Q(
                    X,
                    0.177 * sin(p)
                    - 0.293 * draw
                    + 0.336 * slam
                    - 0.324 * recoil
                    + 0.184 * hit,
                ),
                loc - grip,
            )
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(a, k, h, start, pos, X * s * 0.611 + Y * 0.43 - Z * 0.56)
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    for j in range(4):
        key(
            f"Finger.{j}",
            Q(
                Y,
                0.092
                + 0.062 * j
                + 0.144 * cos(2 * p + j)
                + 0.437 * draw
                - 0.286 * slam
                + 0.164 * hit,
            ),
        )
    for n in ["Hammer", "Face", "Brand"]:
        key(n, Q())
    key("Burst", Q(), V((0, -2.181, 0.054)) - shift - edge)
    mark = rig.pose.bones["Burst"]
    mark.scale = (0.002 + 0.998 * cue(58, 61, 67, 81),) * 3
    mark.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
