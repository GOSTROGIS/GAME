"""Trench Waif • March into mud. Blender 4.3 -- model.glb."""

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
    "Trench Waif", bpy.data.armatures.new("March into mud")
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
rng = random.Random(774140)
rand = rng.uniform
root = V((0, 0, 0.885))
chest = V((0, 0, 1.027))
head = V((0, -0.011, 1.847))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.262, 0, 0.862))
    knee = V((s * 0.318, -0.142, 0.529))
    ankle = V((s * 0.357, 0.029 + s * 0.084, 0.198))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.352, 0, 1.616))
    elbow = V((-0.567, -0.118, 1.344)) if s < 0 else V((0.582, -0.069, 1.319))
    wrist = V((-0.601, -0.351, 0.981)) if s < 0 else V((0.622, -0.217, 0.923))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    if s > 0:
        for j in range(4):
            p = wrist + 0.044 * X - 0.069 * Z + (0.081 - 0.056 * j) * F
            joint(f"Fist.{j}", p, p - 0.101 * Z, "Hand.1")
grip = arms[-1][2] + 0.048 * F - 0.026 * X
axis = Q(X, -0.223) @ (-Z)
flat = Q(X, -0.223) @ F
edge = grip + 0.808 * axis
joint("Shovel", grip, edge, "Hand.-1")
joint("Toe", edge, edge + 0.132 * axis, "Shovel")
joint("Havoc", edge, edge + 0.218 * Z, "Root")
for j in range(5):
    p = chest + 0.098 * Z + (0.171 - 0.067 * j) * F + (-0.057 if j % 2 else 0.041) * X
    joint(f"Recruit.{j}", p, p + 0.102 * Z, "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Clotted clay",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/march-deserters/trench-waif-v1.png",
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
iron = finish("Tarnish", (0.067, 0.038, 0.022), 0.732, 0.437)
steel = finish("Worn steel", (0.211, 0.169, 0.139), 0.804, 0.319)
cloth = finish("Weathered linen", (0.171, 0.124, 0.077), 0.063, 0.789)
rivet = finish("Rust", (0.151, 0.047, 0.016), 0.612, 0.452)
wood = finish("Split rail", (0.086, 0.046, 0.026), 0.09, 0.737)
black = finish("Soot", (0.011, 0.008, 0.006), 0.359, 0.612)
mud = finish("Earth", (0.068, 0.044, 0.029), 0.114, 0.677)
sun = finish("Camp lantern", (0.901, 0.472, 0.166), 0.086, 0.462, 0.716)
sun.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.901,
    0.472,
    0.166,
    1,
)
shader.inputs["Metallic"].default_value = 0.223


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
                    uv(362 + 17 * v, 355 + 43 * u),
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


# A deep battered lid with an overlapping rain gutter and a chain of field repairs.
def cap(o, x, y, z, w):
    def cover(a, t):
        d = radial(a, x, y)
        return (
            o
            + d * (1.001 - 0.238 * t - 0.698 * t**8) * (1 + 0.016 * sin(a * 17 + 7 * t))
            + (1.439 * t - 0.439) * z
        )

    grid(
        18,
        48,
        lambda t, v: (cover(v * tau, t), w, uv(237 + 38 * cos(tau * v), 187 - 57 * t)),
        panel,
    )
    for t in [0, 0.436, 0.581]:
        tube(lambda v: cover(tau * v, t), 0.012, w, iron, 48, 6)
        for j in range(16):
            p = cover(tau * j / 16, t)
            bead(p, 0.014, w, rivet)
    for j in range(8):
        tube(lambda t: cover(tau * j / 8, t), 0.006, w, steel, 14, 5)
    oval(o + 0.593 * z, 0.682 * x, 0.682 * y, 0.407 * z, iron, w, 19, 9)
    oval(o - 0.421 * z, x, y, 0.123 * z, iron, w, 23, 9)


cap(head, 0.327 * X, 0.319 * Y, 0.202 * Z, H)
for j in range(32):
    a = tau * j / 32
    p = head + 0.301 * radial(a) + (0.029 + 0.022 * cos(3 * a)) * Z
    ring(
        p,
        0.041 * radial(a + pi / 2),
        0.018 * (radial(a) if j % 2 else Z),
        0.007,
        H,
        iron,
        10,
        5,
    )

# A cutaway dugout with miniature marchers silhouetted against a dusty lantern.
block(chest + 0.398 * Z + 0.251 * Y, 0.281 * X, 0.048 * Y, 0.408 * Z, C, black)
block(chest + 0.023 * Z, 0.318 * X, 0.297 * Y, 0.069 * Z, C, panel)
oval(chest + 0.199 * Y + 0.181 * Z, 0.151 * X, 0.017 * Y, 0.16 * Z, sun, C, 21, 14)
for i in range(14):
    a = tau * i / 14
    p = chest + 0.176 * Y + 0.181 * Z
    arc([p, p + 0.146 * radial(a, X, Z)], 0.006, C, wood)
for j in range(5):
    p = chest + 0.098 * Z + (0.171 - 0.067 * j) * F + (-0.057 if j % 2 else 0.041) * X
    g = group(f"Recruit.{j}")
    h = p + 0.131 * Z
    bead(h, 0.022, g, black)
    oval(h + 0.017 * Z, 0.034 * X, 0.029 * Y, 0.011 * Z, iron, g, 12, 7)
    oval(p + 0.081 * Z, 0.024 * X, 0.019 * Y, 0.039 * Z, black, g, 12, 7)
    for s in sides:
        arc(
            [
                p + 0.061 * Z,
                p + 0.014 * s * X + 0.037 * Z + 0.021 * F,
                p + 0.024 * s * X + 0.029 * s * F,
            ],
            0.009,
            g,
            black,
            6,
            5,
        )
        arc(
            [
                p + 0.104 * Z,
                p + 0.031 * s * X + 0.081 * Z,
                p + 0.039 * s * X + 0.073 * Z + 0.031 * s * F,
            ],
            0.009,
            g,
            black,
            7,
            5,
        )
    arc([p - 0.04 * X + 0.036 * Z, p - 0.036 * X + 0.19 * Z], 0.005, g, wood)
    bead(p - 0.036 * X + 0.191 * Z, 0.007, g, sun)
for s in sides:
    block(chest + 0.253 * s * X + 0.427 * Z, 0.051 * X, 0.221 * Y, 0.379 * Z, C, panel)
    for j in range(7):
        o = chest + 0.192 * s * X + 0.063 * j * Z + 0.133 * Z
        q = 0.053 + 0.016 * sin(3 * j)
        block(o, 0.049 * X, (0.222 - 0.007 * j) * Y, 0.03 * Z, C, wood)
        for k in range(4):
            bead(o + 0.22 * F + q * 0.644 * radial(tau * k / 4, X, Z), 0.009, C, steel)
    for i in [-1, 1]:
        p = chest + 0.287 * s * X + 0.237 * i * F
        arc([p, p + 0.811 * Z - 0.109 * i * F], 0.041, C, wood)
        for j in range(4):
            ring(
                p + (0.062 + 0.196 * j) * (Z - 0.133 * i * F),
                0.046 * X,
                0.046 * Y,
                0.008,
                C,
                rivet,
                14,
                6,
            )
        for j in range(13):
            q = chest + 0.311 * s * X + rand(0.128, 0.68) * Z + rand(-0.161, 0.161) * Y
            oval(q, 0.036 * X, 0.072 * Y, 0.076 * Z, panel, C, 11, 7, uv(316, 278))
# Bedroll and rear lashings
o = chest + 0.415 * Y + 0.266 * Z
drum(o, 0.139 * F, 0.139 * Z, 0.463 * X, C, cloth)
for s in sides:
    tube(
        lambda t: o + 0.471 * s * X + (0.008 + 0.128 * t) * radial(6 * pi * t, Y, Z),
        0.016,
        C,
        wood,
        51,
        6,
    )
    for x in [0.231, 0.279, 0.414]:
        ring(o + s * x * X, 0.142 * Y, 0.142 * Z, 0.016, C, iron)
    arc(
        [
            chest + 0.196 * s * X + 0.313 * Y + 0.74 * Z,
            o + 0.231 * s * X + 0.154 * Y,
            chest + 0.214 * s * X + 0.323 * Y,
        ],
        0.023,
        C,
        wood,
    )
oval(root, 0.374 * X, 0.296 * Y, 0.213 * Z, panel, B, 24, 14, uv(211, 389))
for i in range(13):
    a = tau * i / 13
    p = root + radial(a, 0.383 * X, 0.305 * Y) + 0.077 * Z
    q = p - (0.228 + rand(-0.038, 0.014)) * Z
    arc([p, q], 0.051, B, wood)
    for t in [0.211, 0.711]:
        ring(p.lerp(q, t), 0.055 * X, 0.055 * Y, 0.009, B, iron, 14, 6)
    if i % 2 == 0:
        block(
            p + 0.031 * radial(a) - 0.113 * Z,
            0.039 * radial(a),
            0.089 * radial(a + pi / 2),
            0.121 * Z,
            B,
            panel,
        )
        bead(p + 0.074 * radial(a) - 0.049 * Z, 0.014, B, steel)
for j in range(69):
    d = rand(0.011, 0.031)
    p = chest + rand(-0.303, 0.303) * X + rand(0.229, 0.306) * F + 0.093 * Z
    oval(p, d * X, d * Y, d * Z, mud, C, 8, 5)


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


def cuff(a, b, w, r, u, v):
    d = b - a
    x = d.orthogonal().normalized() * r
    y = d.cross(x).normalized() * r
    tube(
        lambda t: a + d * t,
        lambda t: r * (0.967 + 0.077 * sin(13 * t) + 0.026 * sin(44 * t)),
        w,
        panel,
        17,
        14,
        lambda t, v: uv(371 + 16 * v, 402 - 74 * t),
    )
    c = a.lerp(b, u)
    h = a.lerp(b, v)
    tube(lambda t: c.lerp(h, t), lambda t: r * (1.02 + 0.149 * t * t), w, iron, 6, 14)
    for j in range(3):
        t = j / 2
        f = 1.03 + 0.148 * t * t
        ring(c.lerp(h, t), f * x, f * y, 0.013, w, steel if j == 1 else rivet, 18, 6)
    for j in range(8):
        q = radial(tau * j / 8, x, y)
        bead(c + 0.992 * q, 0.011, w, rivet)
        bead(h + 1.139 * q, 0.011, w, steel)


for s in sides:
    a, k, h = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    cuff(a, k, thigh, 0.138, 0.21, 0.52)
    bead(k, 0.119, shin, cloth)
    cuff(k, h, shin, 0.131, 0.33, 0.89)
    # Separate rounded hobnail boot and broad worn tread.
    oval(h + 0.072 * F - 0.062 * Z, 0.173 * X, 0.268 * Y, 0.109 * Z, iron, foot, 21, 13)
    oval(
        h + 0.194 * F - 0.033 * Z,
        0.166 * X,
        0.196 * Y,
        0.138 * Z,
        panel,
        foot,
        23,
        15,
        uv(313, 588),
    )
    oval(
        h + 0.089 * F - 0.139 * Z, 0.178 * X, 0.311 * Y, 0.039 * Z, black, foot, 24, 12
    )
    for j in range(7):
        for i in sides:
            p = h + (0.079 * j - 0.153) * F - 0.173 * Z + i * 0.065 * X
            block(p, (0.061 - 0.003 * abs(3 - j)) * X, 0.031 * Y, 0.0247 * Z, foot, mud)
            bead(p + 0.052 * i * X, 0.012, foot, steel)
    for t in [0.063, 0.145, 0.239]:
        ring(
            h + 0.188 * F - 0.029 * Z + (t - 0.16) * Y,
            0.16 * X,
            0.131 * Z,
            0.011,
            foot,
            iron,
            21,
            6,
        )
    ring(h + 0.09 * F - 0.122 * Z, 0.179 * X, 0.303 * Y, 0.012, foot, steel)
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    v = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    cap(a + 0.044 * Z, 0.178 * X, 0.211 * Y, 0.142 * Z, u)
    cap(a + 0.113 * Z + 0.016 * s * X, 0.136 * X, 0.179 * Y, 0.101 * Z, u)
    cuff(a, k, u, 0.101, 0.403, 0.811)
    cuff(k, h, v, 0.104, 0.196, 0.842)
    bead(k, 0.109, v, cloth)
    oval(h - 0.043 * Z, 0.071 * X, 0.117 * Y, 0.089 * Z, panel, w, 19, 13, uv(346, 452))
    if s > 0:
        for j in range(4):
            p = h + 0.044 * X - 0.069 * Z + (0.081 - 0.056 * j) * F
            g = group(f"Fist.{j}")
            q = p + 0.014 * X - 0.089 * Z
            bead(p, 0.024, g, wood)
            arc(
                [
                    p + 0.041 * Z,
                    p,
                    q,
                    q - 0.069 * X - 0.057 * Z,
                    q - 0.093 * X - 0.026 * Z,
                ],
                0.026,
                g,
                wood,
                11,
                7,
            )
            ring(q, 0.027 * X, 0.027 * Y, 0.006, g, iron, 9, 4)
        arc(
            [
                h + 0.093 * F,
                h + 0.124 * F - 0.062 * X - 0.081 * Z,
                h + 0.084 * F - 0.114 * X - 0.128 * Z,
            ],
            0.029,
            w,
            cloth,
        )
    else:
        for j in range(4):
            p = grip + axis * (0.046 * j - 0.078)
            arc(
                [
                    p - 0.041 * X,
                    p - 0.043 * X + 0.054 * F,
                    p + 0.061 * F,
                    p + 0.047 * X + 0.031 * F,
                    p + 0.039 * X,
                ],
                0.025,
                w,
                wood,
            )
            bead(p + 0.059 * F, 0.014, w, steel)
        arc(
            [
                h + 0.046 * X,
                h + 0.059 * X + 0.058 * F - 0.053 * Z,
                h + 0.032 * X + 0.086 * F - 0.084 * Z,
            ],
            0.031,
            w,
            cloth,
        )

W = group("Shovel")
arc([grip - 0.23 * axis, grip + 0.618 * axis], 0.034, W, wood, 14, 14)
for t in [-0.221, -0.17, 0.132, 0.423, 0.498, 0.572]:
    ring(grip + axis * t, 0.037 * X, 0.037 * flat, 0.011, W, iron)


def spade(t, v, s):
    z = 0.484 + 0.324 * t
    x = 0.159 * (v * 2 - 1) * (1 - 0.984 * t**4)
    return (
        grip
        + z * axis
        + x * X
        + flat * (0.009 * s + 0.026 * (2 * v - 1) ** 2 * (1 - t))
    )


for s in sides:
    grid(
        15,
        18,
        lambda t, v: (spade(t, v, s), W, uv(42 + 42 * v, 529 + 59 * t)),
        panel,
        s > 0,
    )
    tube(lambda t: spade(t, 0.5 + 0.5 * s, 0), 0.009, W, steel, 18, 6)
    tube(lambda v: spade(0, v, s), 0.009, W, iron, 14, 6)
arc(
    [grip + 0.414 * axis, grip + 0.607 * axis, grip + 0.699 * axis],
    lambda t: 0.042 * (1 - 0.89 * t),
    W,
    iron,
)
# Earthwork Advance uses real shards of wet clay on a running front.
g = group("Havoc")
for i in range(35):
    p = edge + rand(-0.356, 0.356) * X - rand(0.021, 0.289) * F
    r = rand(0.029, 0.071)
    oval(p + r * Z, r * X, r * Y, r * Z, mud if i % 2 else iron, g, 8, 5)
    q = p + 0.07 * X + rand(0.113, 0.298) * Z
    arc([p + 0.94 * r * Z, q], lambda t: r * (1 - 0.991 * t), g, wood, 5, 5)
    bead(q + 0.061 * Z, 0.023, g, mud)
mesh.finish("Trench and lantern")
counts = dict(Idle=108, Move=42, Attack=88, Hit=34, Victory=112, Yield=94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    peer = beat("Idle", 0.061, 0.271, 0.519, 0.831)
    draw = cue(3, 16, 21, 34)
    slam = cue(18, 36, 41, 57)
    rake = cue(39, 56, 61, 82)
    hit = beat("Hit", 0.011, 0.193, 0.304, 0.636)
    back = beat("Hit", 0.237, 0.521, 0.617, 0.948)
    cheer = beat("Victory", 0.049, 0.371, 0.602, 0.977)
    dip = beat("Victory", 0.163, 0.329, 0.416, 0.631)
    sink = beat("Yield", 0.039, 0.675)
    drop = beat("Yield", 0.333, 0.954)
    shift = V(
        (
            0.018 * sin(p)
            + 0.084 * walk * cos(p)
            + 0.064 * draw
            - 0.049 * slam
            - 0.096 * hit,
            0.012 * cos(p) + 0.069 * draw - 0.243 * slam + 0.079 * hit - 0.14 * sink,
            -0.019
            + 0.011 * sin(p)
            - 0.081 * walk
            - 0.039 * walk * cos(2 * p)
            - 0.066 * draw
            - 0.179 * slam
            - 0.078 * hit
            - 0.261 * sink,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.173 * cos(phase) * Y + 0.137 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.286 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
    turn = Q(
        Z,
        0.047 * sin(p)
        + 0.114 * walk * cos(p)
        - 0.377 * draw
        + 0.431 * slam
        - 0.093 * rake
        - 0.247 * hit
        + 0.137 * peer,
    ) @ Q(
        X,
        0.041 * cos(p)
        + 0.192 * walk
        - 0.156 * draw
        + 0.557 * slam
        - 0.143 * rake
        - 0.176 * hit
        + 0.149 * back
        + 0.436 * sink
        - 0.164 * cheer,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.231 * sin(p)
            + 0.321 * peer
            + 0.303 * draw
            - 0.387 * slam
            - 0.167 * back
            + 0.294 * cheer,
        )
        @ Q(
            X,
            0.043
            + 0.049 * cos(2 * p)
            + 0.112 * draw
            - 0.118 * slam
            + 0.171 * hit
            - 0.116 * cheer
            + 0.213 * drop,
        ),
    )
    for j in range(5):
        march = sin((4 if walk else 3) * p + 1.669 * j)
        key(
            f"Recruit.{j}",
            Q(Y, 0.139 * march + 0.098 * hit - 0.117 * slam),
            (0.011 * march + 0.008) * Z + 0.019 * march * F,
        )
    for s, (a, k, h) in arms.items():
        if s > 0:
            pos = (
                h
                + V((0.086, 0.112, 0.156)) * hit
                + V((0.064, 0.221 * cos(p), 0.131)) * walk
                + V((-0.207, -0.314, 0.426)) * draw
                + V((0.147, 0.132, 0.122)) * slam
                + V((0.059, -0.358, 0.558)) * cheer
                + V((-0.102, -0.147, 0.068)) * sink
            )
            rot = Q(X, -0.14 - 0.74 * draw - 0.84 * cheer + 0.203 * hit - 0.221 * sink)
        else:
            base = Q(
                Y, 0.061 + 0.085 * cos(p) + 0.521 * draw + 0.087 * rake + 0.177 * hit
            ) @ Q(
                X,
                0.129 * sin(p)
                - 0.119 * walk
                - 0.599 * draw
                + 0.139 * rake
                - 0.226 * hit
                - 0.597 * cheer
                + 0.364 * drop,
            )
            rot = base.slerp(Q(X, -0.389), slam)
            loc = (
                grip
                + V((-0.084, -0.128 * cos(p), 0.124)) * walk
                + V((-0.142, -0.029, 0.762)) * draw
                + V((-0.148, 0.117, 0.091)) * rake
                + V((-0.091, 0.051, 0.146)) * hit
                + V((-0.146, -0.074, 0.737)) * cheer
                + V((-0.141, -0.102, 0.061)) * sink
            )
            goal = V((-0.314, -1.146, 0.016)) - shift - rot @ (edge - grip)
            loc = loc.lerp(goal, slam)
            loc.z += max(0, 0.016 - (loc + shift + rot @ (edge - grip)).z)
            pos = loc - rot @ (grip - h)
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(a, k, h, start, pos, X * s * 0.711 + Y * 0.331 - Z * 0.51)
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    for j in range(4):
        key(
            f"Fist.{j}",
            Q(
                Y,
                0.052
                + 0.059 * j
                + 0.133 * cos(2 * p + j)
                + 0.391 * draw
                - 0.241 * slam
                + 0.221 * hit,
            ),
        )
    for n in ["Shovel", "Toe"]:
        key(n, Q())
    surge = cue(36, 51, 65, 77)
    key(
        "Havoc",
        Q(),
        V((-0.314 * (1 - surge), -1.146 - 0.986 * surge, 0.007)) - shift - edge,
    )
    front = rig.pose.bones["Havoc"]
    front.scale = (0.002 + 0.998 * cue(34, 42, 53, 64),) * 3
    front.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
