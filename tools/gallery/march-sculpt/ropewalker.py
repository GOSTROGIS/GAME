"""Ropewalker Revenant • Hearthmere. Blender 4.3 -- model.glb."""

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
    "Ropewalker Revenant", bpy.data.armatures.new("Pendulum Pass")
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
rng = random.Random(153623)
rand = rng.uniform
root = 3.413 * Z
bones["Root"].head = root
bones["Root"].tail = root - 0.421 * Z
head = 1.893 * Z
joint("Head", head, head - 0.279 * Z, "Root")
bell = head - 0.174 * X - 0.297 * Z + 0.112 * F
joint("Bell", bell, bell - 0.41 * Z, "Head")
pivot = bell - 0.119 * Z
joint("Clapper", pivot, pivot - 0.319 * Z, "Bell")
knots = [
    head + 0.164 * X - 0.167 * Z,
    head + 0.439 * X - 0.645 * Z,
    head + 0.284 * X - 1.116 * Z,
    head - 0.214 * X - 1.007 * Z,
]
for i in range(3):
    joint(f"Turn.{i}", knots[i], knots[i + 1], "Head" if i == 0 else f"Turn.{i-1}")
weights = []
for j, u in enumerate([0.169, 0.487, 0.773]):
    c = path(knots, (2 + u) / 3) - 0.038 * Z
    weights.append(c)
    joint(f"Weight.{j}", c, c - 0.241 * Z, "Turn.2")
impact = pivot - 0.334 * Z
joint("Peal", impact, impact - 0.073 * Z, "Clapper")

mesh.sculpt()
panel = mesh.front = paint(
    "Tarred tow",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/bell-revenants/ropewalker-v2.png",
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
brass = finish("Bell bronze", (0.249, 0.146, 0.057), 0.836, 0.311)
lip = finish("Hammered lip", (0.613, 0.374, 0.118), 0.733, 0.312)
tongue = finish("Iron tongue", (0.113, 0.117, 0.123), 0.787, 0.327)
old = finish("Patina", (0.082, 0.123, 0.116), 0.426, 0.486)
night = finish("Hemp", (0.021, 0.016, 0.011), 0.051, 0.843)
wick = finish("Common flax", (0.163, 0.123, 0.071), 0.026, 0.672)
tar = finish("Oilcloth", (0.051, 0.042, 0.031), 0.089, 0.687)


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


def cable(curve, r, weight, turns, n):
    tube(curve, lambda t: 0.693 * r(t), weight, night, n, 8)
    for j in range(4):

        def twist(t):
            a = tau * (turns * t + j * 0.25)
            d = (curve(min(1, t + 0.0001)) - curve(max(0, t - 0.0001))).normalized()
            return curve(t) + 0.551 * r(t) * (cos(a) * Y + sin(a) * d.cross(Y))

        tube(
            twist,
            lambda t: 0.487 * r(t),
            weight,
            panel,
            n,
            7,
            lambda t, v: uv(239 + 6 * cos(tau * v), 46 + 194 * t),
        )
        for k in range(2):

            def fiber(t):
                d = (curve(min(1, t + 0.0001)) - curve(max(0, t - 0.0001))).normalized()
                a = tau * (turns * t + j * 0.25 + 0.029 * k)
                return curve(t) + 1.022 * r(t) * (cos(a) * Y + sin(a) * d.cross(Y))

            tube(fiber, 0.0027, weight, tar if k else wick, n, 3)


cable(lambda t: root.lerp(head, t), lambda t: 0.042 + 0.036 * t**4, B, 6.2, 131)
for j in range(12):
    ring(
        head + (0.016 + 0.018 * j) * Z,
        (0.088 - 0.002 * j) * X,
        (0.088 - 0.002 * j) * Y,
        0.012,
        B,
        panel,
        22,
        6,
    )
for s in sides:
    o = head + 0.129 * s * X - 0.202 * Z
    cable(lambda t: head.lerp(o - 0.056 * Z, t), lambda t: 0.057, H, 0.782, 17)
    oval(o + 0.041 * Y, 0.136 * X, 0.121 * Y, 0.189 * Z, panel, H, 22, 15, uv(194, 433))
    for i in range(4):
        a = o + s * 0.133 * X + 0.043 * Y + (0.108 - 0.064 * i) * Z
        b = o + s * 0.13 * X + 0.106 * F + (0.074 - 0.063 * i) * Z
        c = o - s * 0.017 * X + 0.142 * F + (0.129 - 0.066 * i) * Z
        d = o - s * 0.064 * X + 0.081 * F + (0.103 - 0.063 * i) * Z
        arc(
            [a, b, c, d],
            lambda t: 0.033 + 0.012 * sin(pi * t),
            H,
            panel,
            16,
            9,
            lambda t, v: uv(173 + 31 * t, 404 + i * 13 + 7 * v),
        )
        for k in [b, c]:
            oval(k, 0.046 * X, 0.043 * Y, 0.041 * Z, old, H)
        ring(b + 0.011 * F, 0.042 * Y, 0.042 * Z, 0.004, H, brass)
    arc(
        [
            o - 0.063 * s * X + 0.079 * Y,
            o - 0.094 * s * X + 0.013 * F + 0.039 * Z,
            o - 0.041 * s * X + 0.131 * F + 0.019 * Z,
        ],
        lambda t: 0.051 - 0.013 * t,
        H,
        old,
        13,
        9,
    )
    for j in range(3):
        ring(
            o - (0.121 + 0.022 * j) * Z,
            0.126 * X,
            0.123 * Y,
            0.014,
            H,
            brass if j == 1 else old,
        )

C = group("Bell")


# Cast cup, open inner wall with double return beneath the turned bronze lip.
def bellform(t, v):
    r, z = profile(
        [
            (0.014, 0.029),
            (0.106, 0.023),
            (0.123, -0.041),
            (0.133, -0.179),
            (0.158, -0.309),
            (0.213, -0.389),
            (0.214, -0.417),
            (0.183, -0.417),
            (0.145, -0.336),
            (0.111, -0.177),
            (0.091, -0.049),
            (0.009, -0.013),
        ],
        t,
    )
    return (
        bell + r * (X * cos(tau * v) + Y * sin(tau * v)) + Z * z,
        C,
        uv(184 + 81 * v, 498 + 35 * t),
    )


grid(42, 61, bellform, brass, True)
for r, z, k, m in [
    (0.135, -0.121, 0.007, old),
    (0.151, -0.266, 0.009, lip),
    (0.216, -0.405, 0.013, lip),
    (0.208, -0.419, 0.009, lip),
    (0.143, -0.213, 0.006, old),
    (0.121, -0.032, 0.011, lip),
]:
    ring(bell + z * Z, r * X, r * Y, k, C, m, 53, 7)
for j in range(17):
    d = cos(tau * j / 17) * X + sin(tau * j / 17) * Y
    v = d.cross(Z)
    o = bell + 0.141 * d - 0.219 * Z
    oval(o, 0.017 * v, 0.008 * d, 0.046 * Z, lip, C, 9, 6)
    bead(o + 0.012 * d, 0.009, C, old)
arc([bell, bell - 0.142 * Z], 0.026, C, tongue)
L = group("Clapper")
arc([pivot, pivot - 0.344 * Z], 0.017, L, tongue)
oval(pivot - 0.334 * Z, 0.068 * X, 0.068 * Y, 0.073 * Z, tongue, group("Peal"), 22, 14)
ring(pivot - 0.334 * Z, 0.069 * X, 0.069 * Y, 0.004, L, lip)


def bind(t):
    if t < 0.506:
        return mix("Turn.0", "Turn.1", ease((t - 0.211) / 0.227))
    return mix("Turn.1", "Turn.2", ease((t - 0.547) / 0.244))


cable(lambda t: path(knots, t), lambda t: 0.087 + 0.019 * sin(pi * t), bind, 3.94, 149)
q = knots[-1]
oval(q, 0.083 * X, 0.081 * Y, 0.082 * Z, night, group("Turn.2"))
for i in range(49):
    v = tau * i / 49
    a = q + 0.069 * (Y * sin(v) + Z * cos(v))
    arc(
        [
            a,
            a - 0.06 * X + 0.031 * Z,
            a - rand(0.047, 0.121) * X + rand(0.011, 0.068) * Z,
        ],
        lambda t: 0.009 * (1 - 0.938 * t),
        group("Turn.2"),
        wick if i % 4 else tar,
        6,
        4,
    )
for j, c in enumerate(weights):
    w = group(f"Weight.{j}")
    l = (0.272, 0.448, 0.329)[j]
    for k in range(round(l / 0.033)):
        ring(
            c - 0.033 * k * Z,
            0.012 * (X if k % 2 == 0 else Y),
            0.022 * Z,
            0.004,
            w,
            brass,
            12,
            5,
        )
    q = c - l * Z
    oval(q, 0.038 * X, 0.038 * Y, 0.073 * Z, brass, w, 14, 9)
    ring(q - 0.029 * Z, 0.036 * X, 0.036 * Y, 0.008, w, lip)
    bead(q - 0.071 * Z, 0.016, w, lip)

mesh.finish("Pendulum Pass")
counts = dict(Idle=118, Move=48, Attack=86, Hit=26, Victory=96, Yield=78)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    walk = float(name == "Move")
    tighten = beat("Idle", 0.132, 0.331, 0.539, 0.793)
    rise = cue(4, 22, 24, 40)
    sweep = cue(23, 46, 46, 69)
    trail = cue(46, 63, 66, 84)
    recoil = beat("Hit", 0.016, 0.216, 0.247, 0.647)
    sway = beat("Hit", 0.283, 0.496, 0.563, 0.983)
    song = beat("Victory", 0.064, 0.216, 0.739, 0.947)
    fold = beat("Yield", 0.092, 0.707)
    still = beat("Yield", 0.284, 0.943)
    # Let the tongue land at the center of the strike. The top of the cable stays fixed.
    span = (impact - root).length
    center = V((0, -2.076, -sqrt(span**2 - 2.076**2)))
    down = Q(
        X,
        0.063 * sin(p)
        + 0.407 * walk * sin(p)
        + 0.493 * rise
        + 0.251 * trail
        + 0.177 * recoil
        - 0.145 * sway
        - 0.193 * song * cos(3 * p),
    ) @ Q(Y, 0.056 * cos(p) + 0.126 * walk * cos(p) + 0.157 * recoil - 0.124 * song)
    key("Root", down.slerp((impact - root).rotation_difference(center), sweep))
    key(
        "Head",
        Q(
            Z,
            (
                0.126 * sin(p)
                + 0.327 * tighten
                + 0.163 * walk * cos(p)
                - 0.336 * rise
                + 0.374 * recoil
                - 0.167 * trail
                - 0.508 * song
                + 0.218 * still
            )
            * (1 - sweep),
        )
        @ Q(
            X,
            (
                0.077 * cos(2 * p)
                + 0.216 * walk * sin(p)
                - 0.221 * rise
                - 0.279 * recoil
                + 0.468 * fold
            )
            * (1 - sweep),
        ),
    )
    key(
        "Bell",
        Q(
            X,
            (
                0.124 * sin(p)
                - 0.218 * walk * cos(p)
                - 0.249 * rise
                + 0.446 * trail
                + 0.426 * recoil
                + 0.283 * song * cos(3 * p)
                - 0.146 * fold
            )
            * (1 - sweep),
        )
        @ Q(
            Y,
            (0.119 * cos(p) + 0.212 * tighten - 0.304 * song + 0.316 * still)
            * (1 - sweep),
        ),
    )
    key(
        "Clapper",
        Q(
            X,
            (
                0.131 * cos(2 * p)
                + 0.177 * walk * sin(p)
                + 0.182 * rise
                - 0.236 * trail
                + 0.187 * recoil
                + 0.331 * song * sin(5 * p)
            )
            * (1 - sweep),
        ),
    )
    key("Peal", Q())
    for i in range(3):
        a = (
            0.071 * sin(p - i)
            + 0.169 * walk * sin(p - 0.761 * i)
            + 0.132 * tighten
            - 0.171 * rise
            + 0.331 * sweep
            - 0.253 * trail
            + 0.293 * recoil
            - 0.182 * sway
            + 0.136 * song * cos(3 * p - i)
            + 0.12 * fold
        )
        key(
            f"Turn.{i}",
            Q(X, a)
            @ Q(
                Y,
                -0.038 * cos(p + i)
                + 0.092 * sweep
                - 0.116 * recoil
                + 0.119 * song
                - 0.094 * still,
            ),
        )
    for j in range(3):
        key(
            f"Weight.{j}",
            Q(
                X,
                0.117 * cos(2 * p - j)
                + 0.371 * walk * sin(p - 1.1 * j)
                - 0.298 * rise
                + 0.63 * sweep
                - 0.63 * trail
                + 0.476 * recoil
                + 0.376 * song * sin(3 * p + j)
                - 0.269 * still,
            )
            @ Q(Y, 0.107 * sin(p + j) + 0.213 * (j - 1) * sweep),
        )


bake(rig, tuple(counts.values()), pose)
