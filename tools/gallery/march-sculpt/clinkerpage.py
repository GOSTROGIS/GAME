"""Clinker Page • Absent spur. Blender 4.3 -- model.glb."""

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
    "Clinker Page", bpy.data.armatures.new("Absent spur")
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
rng = random.Random(774141)
rand = rng.uniform
root = V((0, 0, 0.837))
chest = V((0, 0, 1.185))
head = V((0, -0.011, 2.214))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.168, 0, 0.797))
    knee = V((s * 0.221, -0.103, 0.459))
    ankle = V((s * 0.267, 0.037 + s * 0.071, 0.138))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.344, 0, 1.934))
    elbow = V((-0.501, -0.091, 1.543)) if s < 0 else V((0.529, -0.051, 1.524))
    wrist = V((-0.547, -0.221, 1.069)) if s < 0 else V((0.556, -0.209, 1.086))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    grip = wrist + 0.061 * F - 0.046 * Z
    joint(f"Shaft.{s}", grip, grip - 0.461 * Z, f"Hand.{s}")
    joint(f"Grip.{s}", grip - 0.733 * Z, grip - 0.815 * Z, f"Shaft.{s}")
shadow = V((-0.126, 0.397, 0.532))
shade = shadow - 0.266 * X + 1.113 * Z
joint("Shadow", shadow, shadow + 0.693 * Z, "Root")
joint("Echo", shade, shade - 0.621 * Z, "Shadow")
joint("Spur", shade - 1.347 * Z, shade - 1.417 * Z, "Echo")

mesh.sculpt()
panel = mesh.front = paint(
    "Glazed clinker",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/kilnforged/clinker-page-v6.png",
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


flame = lit("Visor script", (0.996, 0.147, 0.009), 1.946)
coals = lit("Coke", (0.639, 0.053, 0.002), 0.656)
blue = lit("Witness glass", (0.486, 0.776, 0.951), 1.374)
rim = finish("Enamel", (0.079, 0.127, 0.164), 0.476, 0.281)
shader.inputs["Metallic"].default_value = 0.316
shader.inputs["Roughness"].default_value = 0.581
ash = finish("Cold coke", (0.009, 0.007, 0.006), 0.037, 0.986)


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


# The cylindrical brick course leaves a slot for the knight's name.
def masonry(c, r, h, w, n, rows, gap=False):
    for i in range(rows):
        for j in range(n):
            a = tau * (j + 0.5 * (i % 2)) / n
            d = radial(a)
            q = radial(a + pi / 2)
            if gap and i in (rows // 2, rows // 2 + 1) and d.y < -0.56:
                continue
            p = c + (2 * (i + 0.5) / rows - 1) * h * Z + (r + rand(-0.003, 0.003)) * d
            block(
                p,
                0.011 * d,
                r * 2.931 / n * q,
                0.963 * h / rows * Z,
                w,
                iron if rand(0, 1) < 0.31 else panel,
            )
            if i % 2 == 0 and j % 2 == 1:
                bead(p + 0.009 * d, 0.006, w, steel)


masonry(head, 0.105, 0.151, H, 16, 9, True)
drum(head, 0.093 * X, 0.093 * Y, 0.151 * Z, H, black)
for t in [-0.148, 0.142]:
    ring(head + t * Z, 0.11 * X, 0.11 * Y, 0.009, H, steel)


def rune(t):
    a = t * 1.931 - 0.965
    return (
        head
        + 0.101 * radial(a, F, X)
        + (0.026 + 0.016 * sin(8 * pi * t) + 0.007 * cos(5 * pi * t)) * Z
    )


tube(rune, 0.006, H, flame, 62, 6)
for k in [4, 9, 17]:
    p = rune(k / 20)
    arc([p - 0.019 * Z - 0.007 * X, p + 0.021 * Z + 0.006 * X], 0.004, H, flame)
drum(head - 0.167 * Z, 0.144 * X, 0.144 * Y, 0.031 * Z, H, panel)
for j in range(24):
    a = tau * j / 24
    d = radial(a)
    q = radial(a + pi / 2)
    p = head - 0.184 * Z + 0.151 * d
    v = 0.172 * d - 0.128 * Z
    block(p + 0.5 * v, 0.026 * q, 0.5 * v, 0.012 * (0.761 * d + Z), C, panel)
    bead(p + 0.927 * v + 0.014 * Z, 0.009, C, rivet)
for t in [0, 0.57, 1]:
    r = 0.146 + 0.174 * t
    ring(head - (0.181 + 0.122 * t) * Z, r * X, r * Y, 0.011, C, iron)

# Three independent hot cages, each with its own hanging chain course.
levels = [(0.927, 0.217, B), (1.341, 0.209, C), (1.759, 0.238, C)]
for i, (z, r, w) in enumerate(levels):
    p = z * Z
    oval(p, 0.791 * r * X, 0.791 * r * Y, 0.103 * Z, coals, w, 26, 15)
    for j in range(21):
        d = radial(j * tau / 21)
        bead(p + 0.732 * r * d + rand(-0.041, 0.041) * Z, rand(0.013, 0.037), w, flame)
    for s in sides:
        q = p + s * 0.099 * Z
        drum(q, 0.981 * r * X, 0.981 * r * Y, 0.017 * Z, w, panel)
        ring(q, r * X, r * Y, 0.011, w, steel, 32, 6)
        for j in range(16):
            a = tau * j / 16
            bead(q + (r + 0.009) * radial(a), 0.007, w, rivet)
            tube(
                lambda t: p + r * radial(a + 0.445 * s * t) + (0.178 * t - 0.089) * Z,
                0.005,
                w,
                iron,
                9,
                5,
            )
    for j in range(10):
        d = radial(tau * j / 10)
        arc(
            [p + (r + 0.016) * d - 0.116 * Z, p + (r + 0.016) * d + 0.116 * Z],
            0.008,
            w,
            steel,
        )
        if i < 2 and j % 2:
            a = p + 0.109 * Z + r * d
            b = levels[i + 1][0] * Z - 0.109 * Z + levels[i + 1][1] * d
            for k in range(8):
                t = (k + 0.5) / 8
                ring(
                    a.lerp(b, t),
                    0.016 * Z,
                    0.011 * (d if k % 2 else Z.cross(d)),
                    0.004,
                    mix("Root", "Chest", t) if i == 0 else C,
                    iron,
                    9,
                    4,
                )
        if d.y > 0.23:
            arc(
                [p + r * d - 0.098 * Z, p + (r + 0.024) * d, p + r * d + 0.098 * Z],
                0.014,
                w,
                panel,
            )
for s in sides:
    arc([Z * 1.827 + 0.179 * s * X, arms[s][0]], 0.067, C, iron)
    arc([Z * 0.831, legs[s][0]], 0.076, B, iron)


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


def sleeve(a, b, r, w):
    d = b - a
    x = d.orthogonal().normalized() * r
    y = d.cross(x).normalized() * r
    tube(
        lambda t: a + t * d,
        r,
        w,
        panel,
        7,
        15,
        lambda t, v: uv(351 + v * 19, 162 + 47 * t),
    )
    for j in range(5):
        t = 0.063 + 0.218 * j
        ring(a + t * d, x, y, 0.009, w, steel if j % 2 else iron)
    for j in range(7):
        q = radial(j * tau / 7, x, y)
        arc([a + q + 0.041 * d, a + q + 0.944 * d], 0.006, w, iron)
        for t in [0.116, 0.564, 0.874]:
            bead(a + q + t * d, 0.008, w, rivet)


for s in sides:
    a, k, h = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    sleeve(a, k, 0.117, thigh)
    sleeve(k, h, 0.126, shin)
    bead(k, 0.123, shin, iron)
    bead(a, 0.123, thigh, panel)
    drum(h, 0.141 * X, 0.141 * Y, 0.128 * Z, foot, panel)
    for j in [-1, 0, 1]:
        o = h + 0.102 * j * X + 0.193 * F - 0.036 * Z
        block(o - 0.073 * Z, 0.05 * X, 0.168 * Y, 0.0287 * Z, foot, black)
        for i in [-1, 0, 1]:
            q = o + i * 0.108 * Y
            block(q, 0.048 * X, 0.052 * Y, 0.061 * Z, foot, panel)
            bead(q + 0.06 * Z, 0.008, foot, steel)
    for t in [0.079, 0.151]:
        ring(h + 0.078 * F - t * F, 0.143 * X, 0.145 * Y, 0.016, foot, iron)
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    v = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    oval(a, 0.148 * X, 0.166 * Y, 0.133 * Z, panel, u, 22, 14, uv(352, 192))
    for t in [-0.041, 0.016, 0.071]:
        ring(a + t * Z, 0.144 * X, 0.162 * Y, 0.009, u, iron)
    sleeve(a, k, 0.078, u)
    sleeve(k, h, 0.096, v)
    bead(k, 0.086, v, iron)
    grip = h + 0.061 * F - 0.046 * Z
    oval(h, 0.071 * X, 0.077 * Y, 0.091 * Z, panel, w, 15, 12, uv(115, 408))
    for j in range(4):
        c = grip + (0.062 - 0.04 * j) * Z
        arc(
            [
                c + 0.053 * s * X,
                c + 0.053 * s * X + 0.039 * F,
                c + 0.061 * F,
                c - 0.046 * s * X + 0.041 * F,
                c - 0.037 * s * X,
            ],
            0.021,
            w,
            iron,
        )
    g = group(f"Shaft.{s}")
    arc([grip + 0.124 * Z, grip - 0.521 * Z], 0.036, g, panel, 17, 11)
    ring(grip - 0.401 * Z, 0.036 * X, 0.036 * Y, 0.011, g, steel)
    ring(grip - 0.169 * Z, 0.036 * X, 0.036 * Y, 0.011, g, steel)
    for k in sides:
        p = grip - 0.427 * Z
        if s < 0:
            arc(
                [
                    p,
                    p + 0.066 * k * X - 0.051 * Z,
                    p - 0.021 * k * X - 0.117 * Z,
                    p - 0.059 * k * X - 0.219 * Z,
                    p - 0.011 * k * X - 0.306 * Z,
                ],
                lambda t: 0.021 * (1 - 0.709 * t),
                g,
                panel,
                17,
                7,
            )
        else:
            arc([p, p + 0.132 * k * X - 0.082 * Z], 0.017, g, steel)
    if s > 0:
        block(grip - 0.523 * Z, 0.143 * X, 0.016 * Y, 0.026 * Z, g, panel)
        for j in range(4):
            p = grip - 0.522 * Z + 0.079 * (j - 1.5) * X
            block(p - 0.098 * Z, 0.019 * X, 0.014 * Y, 0.113 * Z, g, panel)
            bead(p + 0.017 * F, 0.011, g, rivet)

# The absent knight is a posed volume of soot, sketched with a barely lit rust edge.
g = group("Shadow")
e = group("Echo")
oval(shadow + 0.723 * Z, 0.329 * X, 0.067 * Y, 0.547 * Z, ash, g, 16, 11)
block(shadow + 1.346 * Z, 0.132 * X, 0.069 * Y, 0.167 * Z, g, ash)
for s in sides:
    bead(shadow + 0.263 * s * X + 1.067 * Z, 0.141, g, ash)
    arc(
        [shadow + 0.126 * s * X + 0.49 * Z, shadow + 0.196 * s * X + 0.038 * Z],
        0.106,
        g,
        ash,
    )
    q = shadow + 0.318 * s * X + 0.516 * Z
    arc([q, q - 0.165 * s * X + 0.377 * Z, q + 0.472 * Z], 0.007, g, rust)
arc([shade, shade - 0.653 * Z], 0.087, e, ash)
fork = shade - 0.661 * Z
bead(fork, 0.114, e, ash)
arc([fork + 0.274 * Z, fork - 0.479 * Z], 0.041, e, ash)
for s in sides:
    p = fork - 0.431 * Z
    arc(
        [p, p + 0.121 * s * X - 0.082 * Z, p + 0.121 * s * X - 0.306 * Z], 0.042, e, ash
    )
    arc(
        [p, p + 0.154 * s * X - 0.082 * Z, p + 0.154 * s * X - 0.306 * Z],
        0.006,
        e,
        rust,
    )
arc(
    [
        shadow + 0.266 * X + 1.113 * Z,
        shadow + 0.373 * X + 0.746 * Z,
        shadow + 0.211 * X + 0.55 * Z,
    ],
    0.071,
    g,
    ash,
)
mesh.finish("Absent spur")
counts = dict(Idle=116, Move=42, Attack=96, Hit=32, Victory=102, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    peer = beat("Idle", 0.061, 0.271, 0.519, 0.831)
    draw = cue(17, 33, 35, 52)
    slam = cue(34, 52, 55, 78)
    rake = cue(53, 69, 76, 91)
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
            0.012 * cos(p) + 0.069 * draw - 0.324 * slam + 0.079 * hit - 0.14 * sink,
            -0.019
            + 0.011 * sin(p)
            - 0.081 * walk
            - 0.039 * walk * cos(2 * p)
            - 0.066 * draw
            - 0.143 * slam
            - 0.078 * hit
            - 0.204 * sink,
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
        0.064 * sin(p)
        + 0.123 * walk * cos(p)
        + 0.382 * draw
        - 0.471 * slam
        + 0.233 * rake
        - 0.247 * hit
        + 0.123 * peer,
    ) @ Q(
        X,
        0.037 * cos(p)
        + 0.083 * walk
        - 0.118 * draw
        + 0.423 * slam
        - 0.091 * rake
        - 0.172 * hit
        + 0.086 * back
        + 0.216 * sink
        - 0.151 * cheer,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.167 * sin(p)
            + 0.346 * peer
            - 0.313 * draw
            + 0.415 * slam
            - 0.143 * back
            + 0.299 * cheer,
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
        )
        @ Q(Y, -0.131 + 0.079 * sin(p) + 0.081 * draw + 0.131 * slam - 0.227 * hit),
    )
    for s, (a, k, h) in arms.items():
        grip = h + 0.061 * F - 0.046 * Z
        if s < 0:
            pos = (
                h
                + V((-0.086, 0.112, 0.156)) * hit
                + V((-0.049, 0.243 * cos(p), 0.164)) * walk
                + V((-0.113, -0.341, 0.374)) * draw
                + V((-0.164, 0.166, 0.161)) * slam
                + V((-0.091, -0.241, 0.664)) * cheer
                + V((-0.132, -0.147, 0.131)) * sink
            )
            rot = Q(
                X, -0.171 - 0.697 * draw - 0.818 * cheer + 0.183 * hit - 0.273 * sink
            )
        else:
            base = Q(
                Y, -0.057 - 0.084 * cos(p) - 0.218 * draw - 0.133 * rake - 0.194 * hit
            ) @ Q(
                X,
                0.104 * sin(p)
                - 0.234 * walk
                - 0.946 * draw
                + 0.192 * rake
                - 0.246 * hit
                - 1.012 * cheer
                + 0.323 * drop,
            )
            rot = base.slerp(Q(X, -pi / 2), slam)
            loc = (
                grip
                + V((0.084, -0.171 * cos(p), 0.133)) * walk
                + V((0.163, 0.129, 0.786)) * draw
                + V((0.137, 0.118, 0.094)) * rake
                + V((0.082, 0.064, 0.141)) * hit
                + V((0.211, -0.114, 0.837)) * cheer
                + V((0.137, -0.126, 0.083)) * sink
            )
            goal = V((0, -2.091, 1.286)) - shift + rot @ (0.733 * Z)
            loc = loc.lerp(goal, slam)
            pos = loc - rot @ (grip - h)
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.783 + Y * 0.463 - Z * 0.417
        )
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
        key(f"Shaft.{s}", Q())
        key(f"Grip.{s}", Q())
    appear = cue(1, 13, 29, 45)
    warning = cue(1, 16, 19, 37)
    key("Shadow", Q(Y, -0.127 * warning), -0.517 * X * appear + 0.121 * appear * Y)
    key("Echo", Q(Y, 0.077 * sin(p) + 2.567 * warning))
    key("Spur", Q())
    spectre = rig.pose.bones["Shadow"]
    spectre.scale = (0.002 + 1.236 * appear,) * 3
    spectre.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
