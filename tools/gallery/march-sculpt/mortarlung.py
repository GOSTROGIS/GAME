"""Mortar Lung • Cinderward. Blender 4.3 -- model.glb."""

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
    "Mortar Lung", bpy.data.armatures.new("Hot breath")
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
rng = random.Random(482717)
rand = rng.uniform
root = Z * 0.613
bones["Root"].head = root
bones["Root"].tail = root + 0.164 * F
head = 0.573 * F + 0.667 * Z
jaw = head + 0.119 * F - 0.056 * Z
joint("Head", head, head + 0.199 * F, "Root")
joint("Jaw", jaw, jaw + 0.217 * F, "Head")
for i in range(3):
    p = root + (i - 1) * 0.216 * Y
    joint(f"Seam.{i}", p, p + 0.189 * Z, "Root")
legs = {}
for i in range(4):
    j = 1 if i < 2 else -1
    s = 1 if i % 2 else -1
    a = 0.255 * s * X + 0.411 * j * F + 0.578 * Z
    b = 0.561 * s * X + 0.357 * j * F + 0.354 * Z
    c = 0.637 * s * X + 0.539 * j * F + 0.081 * Z
    legs[i] = (s, j, a, b, c)
    joint(f"Leg.{i}", a, b, "Root")
    joint(f"Shin.{i}", b, c, f"Leg.{i}")
    joint(f"Paw.{i}", c, c + 0.146 * F, f"Shin.{i}")
tail = [
    root + 0.491 * Y,
    root + 0.803 * Y - 0.119 * Z,
    root + 1.061 * Y - 0.091 * X - 0.137 * Z,
    root + 1.269 * Y - 0.314 * X - 0.062 * Z,
    root + 1.279 * Y - 0.583 * X + 0.019 * Z,
    root + 1.097 * Y - 0.743 * X + 0.159 * Z,
]
for i in range(5):
    joint(f"Tail.{i}", tail[i], tail[i + 1], "Root" if i == 0 else f"Tail.{i-1}")
tip = V((0, -2.496, 0.652))
joint("Breath", tip, tip + 0.164 * Y, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Fired clay",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/breathing_brick/mortar-lung-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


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


B = group("Root")
H = group("Head")
J = group("Jaw")
mortar = finish("Mortar", (0.439, 0.322, 0.211), 0.081, 0.817)
rust = finish("Iron oxide", (0.263, 0.059, 0.028), 0.061, 0.796)
brick = finish("Slip", (0.117, 0.034, 0.018), 0.049, 0.811)
amber = finish("Amber", (0.371, 0.132, 0.017), 0.244, 0.283)
pupil = finish("Pupil", (0.009, 0.006, 0.003), 0.083, 0.172)
nail = finish("Talon", (0.233, 0.172, 0.109), 0.246, 0.484)
white = finish("Glint", (0.817, 0.696, 0.357), 0.046, 0.213)
hot = finish("Fired heart", (0.979, 0.136, 0.009), 0.084, 0.311, 1.433)
hot.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.979,
    0.136,
    0.009,
    1,
)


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


def radial(a, x=X, y=Y):
    return x * cos(a) + y * sin(a)


def slab(o, x, y, z, w, painted=panel):
    # Eight corners and a bevelled top. Broken edges vary from course to course.
    top = [
        o + 0.891 * z + i * x * rand(0.774, 0.943) + j * y * rand(0.729, 0.964)
        for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    bottom = [
        o - 0.941 * z + i * x + j * y for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    rev = x.cross(y).dot(z) < 0

    def side(points, mat, flip=False):
        a, b, c, d = points
        grid(
            1,
            1,
            lambda t, v: (
                a.lerp(b, v).lerp(d.lerp(c, v), t),
                w,
                uv(207 + 23 * v, 134 + 25 * t),
            ),
            mat,
            rev ^ flip,
        )

    side(top, painted)
    side(bottom, brick, True)
    for i in range(4):
        side([bottom[i - 1], bottom[i], top[i], top[i - 1]], rust if i == 0 else brick)


def clay(t, v):
    f, r, z, h = profile(
        [
            (-0.139, 0.213, 0.017, 0.199),
            (0.031, 0.227, 0.056, 0.211),
            (0.221, 0.201, 0.107, 0.181),
            (0.376, 0.168, 0.111, 0.157),
            (0.472, 0.09, 0.114, 0.087),
            (0.489, 0.0001, 0.137, 0.0001),
        ],
        t,
    )
    return head + f * F + r * cos(tau * v) * X + (z + h * sin(tau * v)) * Z


grid(
    27,
    27,
    lambda t, v: (clay(t, v), H, uv(383 + 34 * t, 221 - 17 * sin(tau * v))),
    panel,
)
for s in sides:
    o = head + 0.186 * s * X + 0.237 * F + 0.139 * Z
    D = (0.83 * s * X + 0.526 * F).normalized()
    A = Z.cross(D)
    oval(o, 0.074 * A, 0.027 * D, 0.091 * Z, pupil, H, 17, 12)
    oval(o + 0.018 * D, 0.061 * A, 0.037 * D, 0.079 * Z, amber, H, 19, 14)
    oval(o + 0.042 * D, 0.017 * A, 0.021 * D, 0.067 * Z, pupil, H, 16, 11)
    bead(o + 0.062 * D + 0.023 * Z - 0.012 * A, 0.008, H, white)
    ring(o + 0.021 * D, 0.072 * A, 0.089 * Z, 0.013, H, nail, 26, 7)
    tube(
        lambda t: o + 0.078 * cos(t * pi) * A + 0.101 * sin(t * pi) * Z + 0.02 * D,
        0.026,
        H,
        panel,
        16,
        7,
        lambda t, v: uv(387 + 13 * t, 216 + 9 * v),
    )
    for j in range(3):
        p = head + 0.123 * s * X + (0.113 + 0.096 * j) * F + 0.243 * Z
        slab(p, 0.063 * X, 0.054 * Y, 0.047 * Z, H)
    q = head + 0.072 * s * X + 0.437 * F + 0.172 * Z
    oval(q, 0.019 * X, 0.013 * Y, 0.023 * Z, pupil, H, 11, 8)
    ring(q, 0.022 * X, 0.026 * Z, 0.006, H, brick)
    arc(
        [
            head + 0.171 * s * X + 0.097 * F - 0.029 * Z,
            head + 0.18 * s * X + 0.244 * F + 0.014 * Z,
            head + 0.117 * s * X + 0.406 * F + 0.059 * Z,
            head + 0.44 * F + 0.071 * Z,
        ],
        0.011,
        H,
        pupil,
    )
for j in range(4):
    slab(head + (0.021 + 0.087 * j) * F + 0.277 * Z, 0.071 * X, 0.044 * Y, 0.036 * Z, H)
oval(
    jaw + 0.173 * F + 0.051 * Z,
    0.174 * X,
    0.196 * F,
    0.083 * Z,
    panel,
    J,
    21,
    13,
    uv(362, 343),
)
arc([jaw, jaw + 0.227 * F + 0.043 * Z, jaw + 0.303 * F + 0.087 * Z], 0.044, J, mortar)
for s in sides:
    for j in range(4):
        p = jaw + 0.139 * s * X + (0.063 * j + 0.077) * F + 0.083 * Z
        tube(lambda t: p + 0.064 * t * Z, lambda t: 0.017 * (1.031 - t), J, nail, 7, 7)
# Close the muzzle under the moving lower hinge and paint the two cut lip edges.
oval(jaw + 0.186 * F + 0.087 * Z, 0.171 * X, 0.19 * F, 0.041 * Z, mortar, J, 26, 11)
for s in sides:
    arc(
        [
            head + 0.157 * s * X + 0.133 * F - 0.029 * Z,
            head + 0.181 * s * X + 0.249 * F - 0.021 * Z,
            head + 0.137 * s * X + 0.39 * F + 0.018 * Z,
            head + 0.451 * F + 0.047 * Z,
        ],
        0.012,
        H,
        mortar,
    )
    for i in range(5):
        t = 0.217 + i * 0.063
        p = clay(t, 0.054 if s == 1 else 0.446)
        oval(p, 0.016 * X, 0.024 * Y, 0.012 * Z, panel, H, 9, 6, uv(369, 237))

# Broken roofing bricks deliberately overlap, leaving three exposed bands of lime.
oval(root, 0.373 * X, 0.729 * Y, 0.372 * Z, panel, B, 28, 19, uv(212, 282))
for j in range(3):
    w = group(f"Seam.{j}")
    p = root + (j - 1) * 0.216 * Y
    rx = 0.392 - 0.044 * abs(j - 1)
    rz = 0.383 - 0.037 * abs(j - 1)
    ring(p, rx * X, rz * Z, 0.047, w, mortar, 32, 9)
    for k in range(17):
        a = k * tau / 17
        d = radial(a, X, Z)
        e = radial(a + pi / 2, X, Z)
        bead(p + (rx + 0.043) * d, rand(0.005, 0.018), w, nail)
        if k <= 10 or k >= 15:
            q = p + 0.104 * Y + (rx + 0.021) * d
            slab(q, 0.084 * e, 0.076 * Y, 0.041 * d, w)
for n in range(3):
    for s in sides:
        p = root + (0.336 + 0.121 * n) * s * Y
        r = 0.319 - 0.041 * n
        for j in range(15):
            a = tau * (j + 0.41 * n) / 15
            d = radial(a, X, Z)
            e = radial(a + pi / 2, X, Z)
            q = p + r * d
            slab(
                q,
                0.202 * r * e,
                0.073 * Y,
                0.054 * d,
                B,
                brick if j % 7 == 1 else panel,
            )
            if j < 8:
                bead(q + 0.047 * d, 0.011, B, mortar)
for i in range(5):
    w = group(f"Tail.{i}")
    a, b = tail[i : i + 2]
    x = (b - a).orthogonal().normalized()
    y = (b - a).cross(x).normalized()
    r = 0.211 - 0.036 * i
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (1 - 0.23 * t) if i < 4 else r * (1 - 0.931 * t),
        w,
        panel,
        12,
        16,
        lambda t, v: uv(72 + 11 * v, 229 + 79 * t),
    )
    for j in range(3):
        t = (j + 0.56) / 3
        u = r * (1 - 0.23 * t) if i < 4 else r * (1 - 0.861 * t)
        ring(a.lerp(b, t), u * x, u * y, 0.008, w, mortar, 15, 6)
        for k in range(8):
            v = tau * (k + 0.413 * j) / 8
            d = radial(v, x, y)
            e = radial(v + pi / 2, x, y)
            p = a.lerp(b, t) + u * d
            slab(p, 0.391 * u * e, 0.163 * (b - a), 0.168 * u * d, w)
for i, (s, j, a, b, c) in legs.items():
    u = group(f"Leg.{i}")
    v = group(f"Shin.{i}")
    w = group(f"Paw.{i}")
    for p, q, g, r in [(a, b, u, 0.139), (b, c, v, 0.101)]:
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1 - 0.186 * t),
            g,
            panel,
            13,
            14,
            lambda t, v: uv(229 + 37 * v, 428 + 54 * t),
        )
        oval(p, r * X, r * Y, r * Z, brick, g, 11, 8)
        x = (q - p).orthogonal().normalized()
        y = (q - p).cross(x).normalized()
        for t in [0.143, 0.483, 0.813]:
            z = r * (1 - 0.187 * t)
            h = p.lerp(q, t)
            ring(h, z * x, z * y, 0.011, g, mortar)
            for k in range(6):
                d = radial(k * tau / 6, x, y)
                e = radial(k * tau / 6 + pi / 2, x, y)
                slab(h + z * d, 0.49 * z * e, 0.158 * (q - p), 0.136 * z * d, g)
    oval(c, 0.111 * X, 0.119 * Y, 0.079 * Z, panel, w, 19, 12, uv(247, 543))
    D = (0.711 * s * X + F).normalized()
    A = Z.cross(D)
    for n in range(5):
        d = radial(0.473 * (n - 2), D, A)
        h = c + (0.247 - 0.047 * abs(n - 2)) * d - 0.047 * Z
        arc(
            [c, c.lerp(h, 0.53) + 0.033 * Z, h],
            lambda t: 0.039 * (1 - 0.346 * t),
            w,
            panel,
            10,
            8,
            lambda t, v: uv(246 + 23 * v, 541 + 23 * t),
        )
        oval(h, 0.037 * A, 0.036 * D, 0.0338 * Z, brick, w, 11, 8)
        arc(
            [h, h + 0.034 * d + 0.018 * Z, h + 0.081 * d - 0.026 * Z],
            lambda t: 0.024 * (1 - 0.97 * t),
            w,
            nail,
            9,
            7,
        )
for j in range(11):
    a = tau * (j + 0.013) / 11
    d = radial(a, X, Z)
    e = radial(a + pi / 2, X, Z)
    c = root + 0.633 * Y + 0.194 * d
    slab(c, 0.056 * e, 0.067 * Y, 0.062 * d, B)
    bead(c + 0.046 * Y, 0.017, B, mortar)

g = group("Breath")
for i in range(19):
    v = tau * i / 19
    tube(
        lambda t: tip
        + 1.203 * t * Y
        + (0.062 + 0.174 * sin(t * pi)) * radial(v + 3 * t, X, Z),
        lambda t: 0.021 + 0.011 * sin(11 * t + v),
        g,
        hot if i % 3 == 0 else amber,
        16,
        6,
    )
for i in range(57):
    p = tip + rand(0.017, 0.746) * Y + rand(0.131, 0.292) * radial(rand(0, tau), X, Z)
    bead(p, rand(0.006, 0.014), g, hot)
mesh.finish("Kiln breath")
counts = dict(Idle=114, Move=54, Attack=96, Hit=32, Victory=106, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    peer = beat("Idle", 0.068, 0.29, 0.476, 0.857)
    inhale = cue(3, 23, 36, 48)
    spit = cue(31, 48, 53, 72)
    recover = cue(53, 68, 73, 93)
    hit = beat("Hit", 0.011, 0.133, 0.268, 0.532)
    back = beat("Hit", 0.216, 0.432, 0.519, 0.924)
    cheer = beat("Victory", 0.041, 0.323, 0.661, 0.937)
    salute = beat("Victory", 0.213, 0.477, 0.561, 0.797)
    sink = beat("Yield", 0.076, 0.691)
    drop = beat("Yield", 0.311, 0.962)
    shift = V(
        (
            0.019 * sin(p) + 0.061 * walk * cos(p) - 0.087 * hit,
            0.017 * cos(p) + 0.079 * inhale + 0.073 * hit,
            -0.016
            + 0.014 * cos(2 * p)
            - 0.039 * walk
            - 0.021 * walk * cos(2 * p)
            - 0.039 * inhale
            - 0.019 * hit
            - 0.091 * sink,
        )
    ).lerp(V((0, -0.207, -0.033)), spit)
    turn = Q(
        Z,
        0.046 * cos(p)
        + 0.193 * walk * cos(p)
        - 0.163 * inhale
        - 0.177 * hit
        + 0.164 * peer
        + 0.183 * cheer,
    ) @ Q(
        X,
        0.034 * sin(p)
        + 0.054 * walk * sin(p)
        - 0.109 * inhale
        - 0.127 * hit
        + 0.087 * back
        - 0.171 * salute
        + 0.093 * drop,
    )
    turn = turn.slerp(Q(), spit)
    key("Root", turn, shift)
    key(
        "Head",
        Q(
            Z,
            (
                0.089 * sin(p)
                + 0.214 * peer
                + 0.143 * inhale
                - 0.231 * hit
                + 0.319 * cheer
            )
            * (1 - spit),
        )
        @ Q(
            X,
            0.074 * cos(p)
            - 0.129 * inhale
            + 0.048 * spit
            - 0.189 * hit
            - 0.193 * salute
            + 0.173 * drop,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.059
            + 0.034 * sin(2 * p)
            + 0.174 * inhale
            + 0.451 * spit
            + 0.261 * hit
            + 0.381 * cheer
            + 0.11 * sink,
        ),
    )
    for j in range(3):
        key(f"Seam.{j}", Q(Y, 0.028 * sin(2 * p + j) + 0.079 * hit))
        breath = (
            0.032 * sin(p + 0.947 * j)
            + 0.076 * cheer
            - 0.051 * hit
            + 0.047 * back
            - 0.058 * drop
            + 0.031 * sink
            + 0.186 * cue(3 + j * 4, 23 + j * 4, 36 + j * 2, 48 + j * 4)
            - 0.039 * spit
        )
        rib = rig.pose.bones[f"Seam.{j}"]
        rib.scale = (1 + breath, 1 + breath * 0.434, 1 + 2.416 * breath)
        rib.keyframe_insert("scale", frame=round(t * counts[name]))
    for i in range(5):
        key(
            f"Tail.{i}",
            Q(
                X,
                0.067 * cos(p - i * 0.644)
                + 0.041 * walk
                + 0.047 * inhale
                - 0.051 * hit
                + 0.079 * cheer
                + 0.057 * drop,
            )
            @ Q(
                Z,
                0.137 * sin(p - 0.377 * i)
                + 0.167 * inhale
                - 0.143 * spit
                + 0.086 * recover
                - 0.173 * hit
                + 0.136 * salute
                - 0.114 * drop,
            ),
        )
    for i, (s, j, a, b, h) in legs.items():
        phase = p + pi * (s * j > 0)
        target = h + walk * (
            0.154 * cos(phase) * Y + 0.117 * max(0, sin(phase)) ** 2 * Z
        )
        u, v, slide = solve(
            a, b, h, root + shift + turn @ (a - root), target, s * X - 0.133 * j * F
        )
        key(f"Leg.{i}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{i}", u.inverted() @ v)
        key(f"Paw.{i}", v.inverted())
    key(
        "Breath", turn.inverted(), turn.inverted() @ (tip - root - shift) - (tip - root)
    )
    cloud = rig.pose.bones["Breath"]
    cloud.scale = (0.002 + 0.998 * cue(42, 48, 52, 67),) * 3
    cloud.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
