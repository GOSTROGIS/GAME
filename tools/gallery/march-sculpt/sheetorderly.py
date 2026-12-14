"""Sheet Orderly • Hearthmere. Blender 4.3 -- model.glb."""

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
    "Sheet Orderly", bpy.data.armatures.new("Bed Length")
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
rng = random.Random(488047)
rand = rng.uniform
root = V((0, 0, 1.471))
bones["Root"].head = root
bones["Root"].tail = root + 0.187 * Z
head = root + 0.561 * F
joint("Head", head, head + 0.217 * F, "Root")
arms = {}
for i in range(4):
    s = 1 if i % 2 else -1
    j = 1 if i < 2 else -1
    shoulder = 0.376 * s * X + 0.689 * j * F + 1.465 * Z
    elbow = 0.616 * s * X + 0.842 * j * F + 0.849 * Z
    wrist = 0.641 * s * X + 0.897 * j * F + 0.151 * Z
    p = shoulder + 0.117 * j * F
    arms[i] = (s, j, shoulder, elbow, wrist, p)
    joint(f"Leg.{i}", shoulder, elbow, "Root")
    joint(f"Shin.{i}", elbow, wrist, f"Leg.{i}")
    joint(f"Hand.{i}", wrist, wrist + 0.176 * j * F, f"Shin.{i}")
    joint(f"Lamp.{i}", p, p - 0.661 * Z, "Root")
edge = V((0, -2.316, 0.011))
joint("Line", edge, edge + 0.139 * F, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Hospital linen",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/shuttered-ward/sheet-orderly-v2.png",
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


tin = finish("Tin", (0.163, 0.106, 0.068), 0.731, 0.347)
strap = finish("Leather", (0.071, 0.046, 0.029), 0.376, 0.617)
nail = finish("Nail", (0.187, 0.127, 0.084), 0.413, 0.543)
wick = finish("Wick", (0.419, 0.352, 0.229), 0.16, 0.611)
cloth = finish("Hem", (0.237, 0.166, 0.101), 0.126, 0.762)
glass = finish("Lamp glass", (0.449, 0.218, 0.071), 0.471, 0.271, 0.148)
flame = finish("Old flame", (0.986, 0.536, 0.218), 0.031, 0.341, 1.169)
for m, c in [(glass, (0.449, 0.218, 0.071)), (flame, (0.986, 0.536, 0.218))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
B = group("Root")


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


# Eight long layers with a broad folded lip. The triangular hem drapes between two corner seams.
def weight(t):
    return mix("Root", "Head", ease((t - 0.679) / 0.321))


def blanket(j, t, v):
    u = 2 * v - 1
    sag = 0.197 * (1 - abs(u)) * (0.17 + 0.83 * t**5)
    length = 1.046 - 0.063 * j
    ripple = 0.017 * sin(u * 17 + 2.1 * j + t * 8) * (
        0.362 + 0.638 * u * u
    ) + 0.004 * sin(31 * u - 12 * t)
    return (
        root
        + (0.421 + 0.012 * sin(13 * t + 3 * j)) * u * X
        + length * (2 * t - 1) * F
        + (
            0.279
            - 0.079 * j
            + 0.009 * cos(19 * t)
            + ripple
            - (0.199 + 0.181 * j) * sag
            - 0.041 * sin(t * pi)
        )
        * Z
    )


for j in range(7):
    for s in sides:
        grid(
            27,
            22,
            lambda t, v: (
                blanket(j, t, v) + s * 0.032 * Z,
                weight(t),
                uv(122 + 71 * v, 118 + t * 51),
            ),
            panel,
            s < 0,
        )
        i = (s + 1) / 2
        grid(
            31,
            5,
            lambda t, v: (
                blanket(j, t, i) + 0.034 * (s * sin(pi * v) * X + cos(pi * v) * Z),
                weight(t),
                uv(172 + 13 * v, 118 + t * 69),
            ),
            panel,
            s < 0,
        )
        grid(
            5,
            24,
            lambda t, v: (
                blanket(j, i, v) + 0.035 * (s * sin(pi * t) * F + cos(pi * t) * Z),
                weight(i),
                uv(136 + 76 * v, 138 + 22 * t),
            ),
            panel,
            s < 0,
        )
        tube(lambda t: blanket(j, t, i) + 0.036 * s * X, 0.004, weight, cloth, 34, 5)
for i in [0, 1]:

    def loose(t, v):
        a = blanket(6, i, v)
        return (
            a
            - 0.463 * (1 - abs(2 * v - 1)) * t * Z
            + (0.017 * sin(13 * pi * v + 3 * t) + 0.01 * t) * (2 * i - 1) * F
        )

    for s in sides:
        grid(
            9,
            38,
            lambda t, v: (
                loose(t, v) + 0.004 * s * F,
                weight(i),
                uv(259 + 59 * v, 311 + 19 * t),
            ),
            panel,
            s < 0,
        )
    tube(lambda v: loose(1, v), 0.013, weight(i), cloth, 44, 5)
for t in [0.196, 0.481, 0.779]:
    m = weight(t)
    grid(
        4,
        34,
        lambda u, v: (
            blanket(0, t + 0.014 * (u - 0.5), v) + 0.038 * Z,
            m,
            uv(159, 132),
        ),
        strap,
    )
    for s in sides:
        i = (s + 1) / 2
        arc(
            [
                blanket(0, t, i) + 0.038 * Z,
                blanket(0, t, i) + 0.052 * s * X,
                blanket(6, t, i) + 0.051 * s * X,
                blanket(6, t, i) - 0.036 * Z,
            ],
            0.016,
            m,
            strap,
            12,
            7,
        )
        for j in [0.014, 0.091, 0.168]:
            bead(blanket(0, t, i) + 0.061 * s * X - j * Z, 0.011, m, tin)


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
            tin,
            9,
            4,
        )


def lantern(p, w):
    q = p - 0.487 * Z
    chain(p, q, w, 11)
    for i in range(6):
        d = 0.059 * (cos(i * tau / 6) * X + sin(i * tau / 6) * Y)
        arc([q, q + d - 0.089 * Z, q + d - 0.324 * Z, q - 0.353 * Z], 0.005, w, tin)
    for h in [0.093, 0.306]:
        ring(q - h * Z, 0.063 * X, 0.063 * Y, 0.009, w, tin)
        oval(q - h * Z, 0.061 * X, 0.061 * Y, 0.012 * Z, tin, w, 14, 6)
    oval(q - 0.229 * Z, 0.041 * X, 0.041 * Y, 0.079 * Z, glass, w, 12, 9)
    oval(q - 0.147 * Z, 0.021 * X, 0.021 * Y, 0.046 * Z, flame, w, 12, 7)
    bead(q - 0.361 * Z, 0.011, w, wick)


def wrap(a, b, r, w):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.cross(x).normalized()

    def linen(t, v):
        a = tau * v
        u = x * cos(a) + y * sin(a)
        return (
            b
            - d * t
            + u
            * r
            * (
                0.977
                + 0.089 * cos(11 * a + t * 3.7)
                + 0.056 * sin(37 * t + 3 * a)
                + 0.111 * t
            )
            + d * 0.021 * cos(17 * a) * (1 - t) ** 7
        )

    grid(
        16,
        31,
        lambda t, v: (linen(t, v), w, uv(227 + 22 * v, 551 - 85 * t)),
        panel,
        True,
    )
    tube(lambda v: linen(0.021, v), 0.006, w, cloth, 41, 5)
    for j in [0.109, 0.941]:
        c = b - d * j
        tube(lambda t: c + d * (t - 0.5) * 0.104, r * 1.161, w, strap, 4, 14)
        for s in sides:
            ring(c + 0.052 * s * d, r * 1.171 * x, r * 1.171 * y, 0.009, w, tin, 20, 6)
        for i in range(8):
            p = c + 1.169 * r * (x * cos(tau * i / 8) + y * sin(tau * i / 8))
            bead(p, 0.011, w, tin)


for i, (s, j, a, k, h, p) in arms.items():
    u = group(f"Leg.{i}")
    v = group(f"Shin.{i}")
    w = group(f"Hand.{i}")
    lantern(p, group(f"Lamp.{i}"))
    oval(a, 0.119 * X, 0.128 * Y, 0.131 * Z, strap, u, 16, 11)
    for t in [-0.069, 0.064]:
        ring(a + t * Y, 0.112 * X, 0.114 * Z, 0.009, u, tin, 20, 6)
    wrap(a, k, 0.094, u)
    bead(k, 0.091, v, strap)
    wrap(k, h, 0.086, v)
    D = (0.51 * s * X + j * F).normalized()
    A = Z.cross(D)
    # Five rays, staggered interphalangeal joints, individual nail beds and planted pads.
    palm = h + 0.071 * D - 0.096 * Z
    oval(h - 0.031 * Z, 0.054 * A, 0.068 * D, 0.082 * Z, strap, w, 17, 11)
    oval(palm, 0.098 * A, 0.118 * D, 0.0547 * Z, strap, w, 18, 12)
    for n in range(5):
        thumb = n == 4
        c = -0.111 * s * j if thumb else (1.5 - n) * 0.046
        a0 = palm + 0.501 * c * A + 0.031 * D + 0.024 * Z
        b0 = palm + c * A + (0.042 if thumb else 0.092) * D + 0.014 * Z
        f0 = (
            palm
            + 1.31 * c * A
            + (0.088 if thumb else 0.174 - 0.009 * abs(n - 1)) * D
            - 0.011 * Z
        )
        d0 = (
            palm
            + 1.622 * c * A
            + (0.152 if thumb else 0.243 - 0.022 * abs(n - 1)) * D
            - 0.039 * Z
        )
        for q, r in [(a0, b0), (b0, f0), (f0, d0)]:
            arc([q, r], 0.015, w, strap, 4, 8)
            bead(q, 0.022, w, nail)
            arc([q + 0.019 * Z, r + 0.014 * Z], 0.004, w, nail, 4, 5)
        oval(d0, 0.018 * A, 0.027 * D, 0.0158 * Z, strap, w, 12, 6)
        oval(d0 + 0.014 * Z, 0.013 * A, 0.021 * D, 0.005 * Z, nail, w, 11, 6)

g = group("Line")
for s in sides:
    arc([edge + 0.541 * s * X, edge + 0.541 * s * X + 1.589 * Y], 0.009, g, wick, 9, 6)
    for t in range(9):
        p = edge + 0.541 * s * X + t * 0.198625 * Y
        arc([p, p - 0.046 * s * X], 0.009, g, flame, 3, 5)
for t in [0, 1.589]:
    arc([edge - 0.541 * X + t * Y, edge + 0.541 * X + t * Y], 0.009, g, wick, 9, 6)
mesh.finish("Hospital corners")
counts = dict(Idle=102, Move=48, Attack=94, Hit=31, Victory=98, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    tuck = beat("Idle", 0.112, 0.331, 0.457, 0.887)
    mark = cue(2, 28, 54, 71)
    draw = cue(7, 25, 32, 48)
    slam = cue(31, 48, 54, 79)
    reach = cue(21, 48, 59, 82)
    rise = cue(9, 27, 33, 48) + cue(54, 66, 72, 87)
    recoil = cue(54, 71, 74, 91)
    hit = beat("Hit", 0.013, 0.171, 0.232, 0.571)
    reset = beat("Hit", 0.206, 0.481, 0.601, 0.937)
    lift = beat("Victory", 0.051, 0.326, 0.628, 0.961)
    wave = beat("Victory", 0.137, 0.419, 0.579, 0.862)
    sink = beat("Yield", 0.067, 0.726)
    fall = beat("Yield", 0.271, 0.943)
    shift = V(
        (
            0.048 * sin(p) + 0.031 * walk * cos(p) - 0.114 * hit + 0.053 * lift,
            0.021 * cos(p) + 0.072 * draw - 0.453 * slam + 0.116 * hit,
            -0.061
            + 0.031 * cos(2 * p)
            - 0.067 * walk
            - 0.126 * draw
            - 0.393 * slam
            - 0.111 * hit
            - 0.422 * sink,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            X,
            0.063 * sin(p)
            + 0.077 * tuck
            + 0.092 * walk * cos(p)
            - 0.321 * draw
            + 0.287 * slam
            - 0.092 * recoil
            - 0.261 * hit
            + 0.174 * reset
            - 0.288 * lift
            + 0.281 * fall,
        ),
    )
    for i, (s, j, a, k, h, o) in arms.items():
        phase = p + pi * (s * j > 0)
        lead = 1 if i < 2 else 0
        pos = h + walk * (0.291 * cos(phase) * F + 0.164 * max(0, sin(phase)) ** 2 * Z)
        pos += lead * (
            (1.127 * reach - 0.069 * draw) * F
            + 0.436 * rise * Z
            - 0.146 * s * reach * X
        )
        pos += (0.363 * lift * Z + s * 0.129 * wave * X) if i < 2 else V((0, 0, 0))
        u, v, extra = solve(a, k, h, a + shift, pos, 0.847 * s * X + 0.293 * j * F)
        key(f"Leg.{i}", u, extra)
        key(f"Shin.{i}", u.inverted() @ v)
        key(f"Hand.{i}", v.inverted())
        key(
            f"Lamp.{i}",
            Q(
                X,
                0.139 * sin(2 * p + 0.441 * i)
                + 0.211 * walk * cos(phase)
                + 0.417 * draw
                - 0.474 * slam
                + 0.261 * recoil
                - 0.229 * hit
                + 0.273 * lift
                - 0.182 * fall,
            )
            @ Q(Y, 0.074 * s * cos(p) - 0.137 * s * hit),
        )
    key("Line", Q(), -shift)
    omen = rig.pose.bones["Line"]
    omen.scale = (0.002 + 0.998 * mark,) * 3
    omen.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
