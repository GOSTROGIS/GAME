"""Pelvis Paladin • Hollow Abbey. Blender 4.3 -- model.glb."""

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
    "Pelvis Paladin", bpy.data.armatures.new("Girdle Bastion")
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
rng = random.Random(942107)
rand = rng.uniform
root = V((0, 0, 1.323))
bones["Root"].head = root
bones["Root"].tail = root + 0.139 * Z
head = root + 0.327 * Z + 0.354 * F
joint("Head", head, head + 0.18 * F, "Root")
levels = [
    (1.261, 0.881, -0.227),
    (0.933, 0.589, -0.031),
    (0.645, 0.397, 0.164),
    (0.441, 0.232, 0.348),
]
for i, (rz, rx, d) in enumerate(levels):
    joint(f"Girdle.{i}", root + d * F, root + (d + 0.14) * F, "Root")
base = head - 0.069 * Z
link = 0.118
for i in range(11):
    p = base + i * link * F
    joint(f"Spine.{i}", p, p + link * F, "Head" if i == 0 else f"Spine.{i-1}")
tip = base + 11 * link * F
joint("Needle", tip, tip + 0.112 * F, "Spine.10")

mesh.sculpt()
panel = mesh.front = paint(
    "Polished ilium",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/ossuary-vermin/pelvis-paladin-v1.png",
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


cord = finish("Cord", (0.103, 0.086, 0.049), 0.193, 0.761)
green = finish("Patina", (0.131, 0.163, 0.121), 0.361, 0.583)
pore = finish("Pore", (0.027, 0.019, 0.011), 0.321, 0.664)
chalk = finish("Chalk spur", (0.612, 0.497, 0.338), 0.079, 0.553)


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


def wrap(p, x, y, w, r=0.006):
    a = x.cross(y).normalized()
    for k in [-1, 0, 1]:
        ring(p + 1.833 * k * r * a, x, y, r, w, green if k else cord, 15, 5)


def arch(points, w, r):
    arc(
        points,
        lambda t: r * (0.954 + 0.249 * cos(4 * pi * t)),
        w,
        panel,
        16,
        9,
        lambda t, v: uv(213 + 12 * v, 99 + 43 * t),
    )


def socket(p, x, z, depth, w, large=False):
    # A real through-hole: lip, rolled inner wall and flared back edge.
    def at(t, v):
        a = tau * v
        d = x * cos(a) + z * sin(a)
        return (
            p
            + (1.147 + 0.191 * cos(tau * t)) * d
            + depth * (2 * t - 1) * F
            + 0.011 * Z * cos(5 * a)
        )

    grid(
        8,
        28,
        lambda t, v: (at(t, v), w, uv(184 + 14 * sin(tau * v), 102 + 17 * t)),
        panel,
        x.cross(z).dot(F) > 0,
    )
    grid(
        8,
        28,
        lambda t, v: (
            at(t, v) + 0.618 * sin(pi * t) * (x * cos(tau * v) + z * sin(tau * v)),
            w,
            uv(184 + 14 * sin(tau * v), 102 + 17 * t),
        ),
        panel,
        x.cross(z).dot(F) < 0,
    )
    for t in [0, 1]:
        tube(
            lambda v: at(t, v),
            depth * 0.261,
            w,
            panel,
            28,
            7,
            lambda t, v: uv(191 + 17 * cos(tau * t), 93 + 16 * v),
        )
    if large:
        for j in range(19):
            a = tau * j / 19
            p0 = at(1, j / 19) + F * depth * 0.246
            bead(p0, rand(0.003, 0.008), w, pore)


def wing(p, x, z, r, w, reverse):
    # Concave iliac crest, worn outer ridge and scattered foramina.
    def shell(t, v, s):
        a = tau * v
        return (
            p
            + t * (x * cos(a) + z * sin(a)) * (1 + 0.119 * cos(3 * a))
            + (r * (0.791 * t * t + 0.204 * s) + 0.011 * sin(a * 7) * t) * F
        )

    for s in sides:
        grid(
            8,
            22,
            lambda t, v: (
                shell(t, v, s),
                w,
                uv(209 + 11 * cos(tau * v) * t, 81 - 29 * sin(tau * v) * t),
            ),
            panel,
            (s == 1) ^ reverse,
        )
    tube(
        lambda v: shell(1, v, 0),
        r * 0.227,
        w,
        panel,
        27,
        7,
        lambda t, v: uv(211 + 14 * sin(tau * t), 71 + 27 * v),
    )
    for j in range(11):
        bead(shell(rand(0.414, 0.946), rand(0, 1), 1), rand(0.003, 0.009), w, pore)


for i, (rz, rx, d) in enumerate(levels):
    w = group(f"Girdle.{i}")
    c = root + d * F
    x = rx * X
    z = rz * Z
    r = 0.048 - 0.006 * i
    for k in sides:
        middle = c + 0.838 * k * z
        arch([middle - 0.377 * x, middle, middle + 0.377 * x], w, r)
        wrap(middle, 0.064 * Z, 0.064 * F, w, 0.009)
        bead(middle + 0.068 * F, 0.016, w, cord)
        for j in sides:
            a = c + 0.304 * j * x + 0.796 * k * z
            b = c + 0.614 * j * x + 0.631 * k * z
            e = c + 0.837 * j * x + 0.437 * k * z
            wing(
                a + 1.172 * r * F, 0.186 * j * x, 0.208 * k * z, r * 1.647, w, j * k < 0
            )
            wing(
                e + 0.916 * r * F, 0.162 * j * x, 0.268 * k * z, r * 1.437, w, j * k < 0
            )
            socket(b, 0.094 * j * x, 0.103 * k * z, r, w)
            for u in [-1, 1]:
                arch([a, b + 0.119 * u * (j * x + k * z), e], w, r * 0.612)
            if i < 2:
                for u in sides:
                    q = e + 0.004 * F
                    target = c + j * x + k * 0.161 * z
                    p = q.lerp(target, 0.542) + 0.063 * u * j * x
                    arch([q, p, target], w, r * 0.533)
                    wrap(p, 0.684 * r * X, 0.704 * r * F, w, 0.005)
    for j in sides:
        socket(c + j * x, 0.131 * j * x, 0.146 * z, r * 1.597, w, True)
        for k in sides:
            wrap(c + j * x + k * 0.174 * z, 0.062 * X, 0.059 * F, w, 0.007)
    if i > 0:
        for k in sides:
            joint1 = c + 0.838 * k * z
            joint2 = root + levels[i - 1][2] * F + 0.838 * levels[i - 1][0] * k * Z
            arc(
                [joint1, joint2],
                r,
                lambda t: mix(f"Girdle.{i}", f"Girdle.{i-1}", t),
                panel,
                9,
                10,
            )
H = group("Head")
oval(head, 0.071 * X, 0.087 * Y, 0.081 * Z, panel, H, 15, 12, uv(197, 202))
wrap(head, 0.071 * X, 0.081 * Z, H)
for s in sides:
    bead(head + 0.046 * s * X + 0.072 * F, 0.014, H, pore)
    arch([head, head + 0.111 * s * X + 0.083 * Z], H, 0.021)

for i in range(11):
    p = base + i * link * F
    w = group(f"Spine.{i}")
    r = 0.038 - 0.001 * i
    arc(
        [p, p + link * F],
        lambda t: r
        * (0.736 + 0.214 * cos(2 * pi * t))
        * (1 if i != 10 else 1 - 0.991 * t),
        w,
        panel,
        6,
        10,
    )
    wrap(p + 0.037 * F, r * X, r * Z, w, 0.006)
    for s in sides:
        q = p + 0.043 * F + 0.026 * s * X
        arc(
            [q, q + 0.035 * s * X - 0.021 * F],
            lambda t: 0.014 * (1 - 0.92 * t),
            w,
            chalk,
            5,
            6,
        )
    bead(p + 0.082 * F + 0.019 * Z, 0.009, w, pore)
tube(
    lambda t: tip - 0.153 * F + 0.153 * t * F,
    lambda t: 0.03 * (1 - 0.984 * t),
    group("Needle"),
    chalk,
    9,
    9,
)
mesh.finish("Girdle Bastion")
counts = dict(Idle=128, Move=58, Attack=96, Hit=36, Victory=112, Yield=92)

# Use the exported exterior ring's vertices as a rotating tread.
import numpy as np

tread = np.array(
    [
        v - root + 0.227 * F
        for v, w in zip(mesh.verts, mesh.weights)
        if w == group("Girdle.0")
    ]
)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    focus = beat("Idle", 0.12, 0.413, 0.519, 0.884)
    draw = cue(3, 21, 28, 47)
    spin = cue(18, 33, 41, 47)
    thrust = cue(34, 47, 53, 77)
    recoil = cue(51, 69, 74, 91)
    hit = beat("Hit", 0.019, 0.177, 0.237, 0.563)
    reset = beat("Hit", 0.206, 0.492, 0.591, 0.954)
    wreath = beat("Victory", 0.049, 0.317, 0.612, 0.977)
    offer = beat("Victory", 0.243, 0.416, 0.579, 0.863)
    sink = beat("Yield", 0.039, 0.759)
    drop = beat("Yield", 0.296, 0.954)
    # A counter-rotating family of paired pelvic arches. Every ring faces forward together for the thrust.
    heel = 0
    for i, (rz, rx, d) in enumerate(levels):
        s = 1 - 2 * (i % 2)
        roll = s * (
            0.096 * sin(p + 0.511 * i)
            + 0.116 * focus
            - 0.681 * draw
            + 0.791 * spin
            - 0.337 * recoil
            + 0.431 * hit
            - 0.163 * reset
            + 0.694 * wreath
            - 0.463 * offer
            + 0.891 * drop
        )
        q = Q(Y, (-walk * p * s + roll) * (1 - thrust)) @ Q(
            Z,
            s
            * (
                0.132 * cos(p + i)
                + 0.102 * walk * sin(p)
                + 0.181 * draw
                - 0.132 * spin
                + 0.098 * hit
                + 0.193 * wreath
                - 0.272 * drop
            )
            * (1 - thrust),
        )
        key(f"Girdle.{i}", q)
        if not i:
            u = q.inverted() @ Z
            heel = (
                -float(
                    (tread[:, 0] * u.x + tread[:, 1] * u.y + tread[:, 2] * u.z).min()
                )
                - root.z
            )
    shift = V(
        (
            (0.071 * sin(p) + 0.214 * walk * cos(p) - 0.127 * draw + 0.093 * hit)
            * (1 - thrust),
            (0.033 * cos(p) + 0.131 * draw + 0.154 * hit - 0.116 * drop) * (1 - thrust)
            - 0.544 * thrust,
            heel,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            (
                0.124 * sin(p)
                + 0.271 * focus
                + 0.181 * draw
                - 0.311 * hit
                + 0.247 * wreath
                - 0.246 * sink
            )
            * (1 - thrust),
        )
        @ Q(
            X,
            (
                0.113 * cos(p)
                - 0.174 * walk
                + 0.078 * spin
                - 0.077 * wreath
                + 0.166 * drop
            )
            * (1 - thrust),
        ),
    )
    for i in range(11):
        pitch = (
            0.533
            + 0.073 * sin(p)
            + 0.092 * draw
            - 0.113 * walk
            + 0.047 * hit
            - 0.141 * wreath
            + 0.181 * drop
            if not i
            else 0.078 * sin(2 * p - 0.429 * i)
            + 0.071 * draw
            - 0.121 * spin
            + 0.138 * hit
            - 0.073 * reset
            - 0.093 * offer
            + 0.097 * drop
        )
        key(
            f"Spine.{i}",
            Q(X, pitch * (1 - thrust))
            @ Q(
                Z,
                (
                    0.074 * sin(2 * p - 0.319 * i)
                    + 0.053 * draw
                    - 0.086 * spin
                    + 0.063 * hit
                    + 0.143 * wreath
                    - 0.111 * drop
                )
                * (1 - thrust),
            ),
        )
    key("Needle", Q())


bake(rig, tuple(counts.values()), pose)
