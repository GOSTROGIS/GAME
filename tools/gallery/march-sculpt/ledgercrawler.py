"""Ledger Crawler • Margin Crawl. Blender 4.3 -- ledger_crawler/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(562901)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Ledger Crawler", bpy.data.armatures.new("Hearthmere")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 0.862))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.161 * Z
joint("Ledger", root, root + 0.237 * Z, "Root")
joint("Head", root + 0.534 * Z, root + 0.534 * Z + 0.49 * F, "Ledger")
legs = {}
for i in range(8):
    a = pi * (0.125 + i * 0.25)
    d = sin(a) * X + cos(a) * F
    n = f"Cuff.{i}"
    top = 0.504 * d + 0.843 * Z
    k = 0.841 * d + 0.622 * Z
    b = 1.067 * d + 0.128 * Z
    legs[n] = (top, k, b, d, i)
    joint(n, top, k, "Root")
    joint(n + ".Shin", k, b, n)
    joint(n + ".Foot", b, b + 0.167 * d - 0.073 * Z, n + ".Shin")
    p = 0.826 * d + 1.154 * Z
    joint(f"Tag.{i}", p, p - 0.251 * Z, "Ledger")
joint("Index", V((0, -0.697, 1.288)), V((0, -0.897, 1.296)), "Ledger")
h.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.497, 0.287, 0.121])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


h.front = cover = patina("Soot hide", (0.047, 0.029, 0.021), 0.797, 0.076, 0.06)
tape = patina("Tape", (0.076, 0.054, 0.037), 0.781, 0.064, 0.091)
links = patina("Oiled chain", (0.121, 0.089, 0.071), 0.31, 0.751, 0.091)
gold = patina("Broken brass", (0.286, 0.134, 0.071), 0.369, 0.602, 0.271)
paper = patina("Paper edges", (0.316, 0.247, 0.176), 0.772, 0.013, 0.224)
seam = patina("Groove", (0.022, 0.014, 0.009), 0.811)
clasp = patina("Clasp", (0.473, 0.241, 0.113), 0.457, 0.512, 0.146)
glyph = patina("Glyph", (0.764, 0.391, 0.124), 0.39, 0.261, 0, 0.524)


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.873), (-0.899, 1), (0.899, 1), (1, 0.873), (1, 0.001)],
            t,
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.218
        return (
            q + max(-1, min(1, l)) * z + r * (x * square(u) + y * square(a)),
            w,
            (v, t),
        )

    grid(10, 24, edge, m, x.cross(y).dot(z) < 0)


def bind(q, d, n, w, i):
    u = d.cross(n)
    b = (n if i % 2 else u).normalized()

    def link(t):
        a = t * tau
        return (
            q + 0.072 * d * cos(a) + 0.028 * b * sin(a) * (0.912 + 0.689 * abs(cos(a)))
        )

    tube(link, 0.011, w, links, 19, 6)


w = group("Ledger")
top = group("Head")
# Two separate leather boards around uneven stitched signatures.
for high in [False, True]:
    z = 1.38 if high else 0.886
    weight = top if high else w
    block(z * Z, 0.814 * X, 0.734 * Y, 0.041 * Z, weight, cover)
    for s in sides:
        for v in sides:
            q = V((s * 0.711, v * 0.633, z))
            block(q, 0.111 * X, 0.108 * Y, 0.048 * Z, weight, gold)
            for d, b in [(s * X, v * Y), (v * Y, s * X)]:
                block(
                    q - 0.104 * d + 0.091 * b,
                    0.091 * d,
                    0.023 * b,
                    0.046 * Z,
                    weight,
                    gold,
                )
                for i in range(3):
                    a = q + 0.114 * b + (0.071 - 0.103 * i) * d
                    bead(a, 0.013, weight, clasp)
                    arc(
                        [
                            a + 0.018 * d + Z * 0.047,
                            a + 0.026 * d + 0.026 * Z,
                            a + 0.021 * d,
                            a + 0.034 * d - 0.032 * Z,
                        ],
                        0.0023,
                        weight,
                        seam,
                        5,
                        3,
                    )
                p = q + 0.046 * Z
                arc(
                    [
                        p + 0.093 * d + 0.043 * b,
                        p + 0.033 * d + 0.024 * b,
                        p + 0.021 * d - 0.012 * b,
                        p + 0.006 * d - 0.041 * b,
                    ],
                    0.003,
                    weight,
                    seam,
                    6,
                    3,
                )
    block(z * Z + 0.717 * Y, 0.719 * X, 0.039 * Y, 0.049 * Z, weight, cover)
block(1.132 * Z + 0.68 * Y, 0.743 * X, 0.057 * Y, 0.212 * Z, w, tape)
for i in range(23):
    p = (0.93 + 0.0181 * i) * Z + rf(-0.004, 0.005) * Y
    block(
        p,
        rf(0.76, 0.784) * X,
        rf(0.667, 0.696) * Y,
        0.0086 * Z,
        w,
        paper if i % 4 else tape,
    )
    if i % 4 == 1:
        arc(
            [
                p - 0.713 * X + 0.695 * F,
                p - 0.413 * X + 0.691 * F,
                p + 0.702 * X + 0.688 * F,
            ],
            0.0016,
            w,
            seam,
            7,
            4,
        )
for i in [-2, -1, 0, 1, 2]:
    q = V((i * 0.249, 0.732, 1.131))
    block(q, 0.029 * X, 0.018 * Y, 0.23 * Z, w, gold)
    for k in [-1, 0, 1]:
        bead(q + 0.019 * Y + 0.173 * k * Z, 0.012, w, clasp)
# Interlaced iron chain. Tag pivots are at the chain height.
for s in sides:
    for i in range(17):
        q = V(((i - 8) * 0.098, 0.744 * s, 1.154 + 0.012 * cos(i * 0.721)))
        bind(q, X, Z, w, i)
    for i in range(15):
        q = V((s * 0.823, (i - 7) * 0.099, 1.154 + 0.012 * cos(i * 0.72)))
        bind(q, Y, Z, w, i + 1)
    for i in range(5):
        q = V((0, s * 0.761, 0.957 + 0.113 * i))
        bind(q, Z, X, mix("Ledger", "Head", ease((i - 2) / 2)), i)
for i in range(15):
    q = V((0, (i - 7) * 0.099, 1.448 + 0.007 * cos(i * 0.71)))
    bind(q, Y, X, top, i)
for i in range(8):
    a = pi * (0.125 + i * 0.25)
    d = sin(a) * X + cos(a) * F
    n = (1 if d.x > 0 else -1) * X if abs(d.x) > 0.5 else (1 if d.y > 0 else -1) * Y
    x = n.cross(Z)
    q = d * 0.826 + 0.053 * n + 1.154 * Z
    t = group(f"Tag.{i}")
    ring(q, 0.044 * n, 0.066 * Z, 0.011, t, links, 17, 5)
    p = q + 0.029 * n - 0.17 * Z
    block(p, 0.084 * x, 0.021 * n, 0.121 * Z, t, gold)
    block(p + 0.018 * n, 0.068 * x, 0.007 * n, 0.099 * Z, t, clasp)
    ring(p + 0.108 * Z + 0.021 * n, 0.031 * x, 0.029 * Z, 0.008, t, gold, 15, 5)
    for j in range(3):
        r = p + (j - 1) * 0.041 * Z + 0.026 * n
        post(r - 0.043 * x, r + 0.033 * x, 0.003, t, seam, 6)
# A loose entry points to the floor before the book bites.
p = V((0, -0.701, 1.287))
w = group("Index")
for i in range(5):
    q = p + 0.061 * (i - 2) * X
    block(q, 0.029 * X, 0.061 * Y, 0.006 * Z, w, paper)
    post(q + 0.007 * Z, q + 0.061 * F + 0.007 * Z, 0.005, w, glyph, 6)
    post(
        q + 0.043 * F + 0.007 * Z,
        q + 0.059 * F + 0.017 * X + 0.007 * Z,
        0.004,
        w,
        glyph,
        6,
    )
for name, (a, k, b, d, i) in legs.items():
    u = group(name)
    v = group(name + ".Shin")
    f = group(name + ".Foot")
    x = Z.cross(d)
    for p, q, r, w in [(a, k, 0.091, u), (k, b, 0.084, v)]:
        axis = (q - p).normalized()
        y = axis.cross(x)
        post(p, q, r, w, tape, 15, r * 0.861)
        for j in range(7):
            q1 = p.lerp(q, 0.053 + 0.135 * j)
            tube(
                lambda t: q1
                + 0.032 * axis * sin(pi * t * 2)
                + r * (x * cos(t * tau) + y * sin(t * tau)),
                0.016,
                w,
                cover if j % 4 else tape,
                19,
                6,
            )
        for j in [0, 0.089]:
            post(p + j * axis, p + (j + 0.053) * axis, 0.104, w, gold, 13)
            for s in sides:
                bead(p + (j + 0.026) * axis + 0.102 * s * x, 0.019, w, clasp)
    # Split knee plate with square buckle and separate tang.
    oval(k, 0.111 * X, 0.111 * Y, 0.118 * Z, links, u, 19, 12)
    q = k + 0.102 * d
    block(q, 0.076 * x, 0.029 * d, 0.079 * Z, u, gold)
    for s in sides:
        post(
            q + 0.041 * d - 0.063 * x + s * 0.04 * Z,
            q + 0.041 * d + 0.063 * x + s * 0.04 * Z,
            0.008,
            u,
            clasp,
            7,
        )
        post(
            q + 0.041 * d + s * 0.063 * x - 0.04 * Z,
            q + 0.041 * d + s * 0.063 * x + 0.04 * Z,
            0.008,
            u,
            clasp,
            7,
        )
    post(q + 0.045 * d - 0.063 * x, q + 0.045 * d + 0.012 * x, 0.006, u, links, 6)
    # Heel and compressed sole meet the ground independently of the
    # shin. Each cuff rides on the boot through both halves of the gait.
    p = b + 0.053 * d
    block(p - 0.106 * Z, 0.122 * x, 0.188 * d, 0.022 * Z, f, cover)
    block(p - 0.066 * Z, 0.119 * x, 0.182 * d, 0.029 * Z, f, tape)
    block(b - 0.022 * Z, 0.112 * x, 0.11 * d, 0.076 * Z, f, cover)
    block(b + 0.148 * d - 0.042 * Z, 0.113 * x, 0.086 * d, 0.057 * Z, f, gold)
    for j in range(2):
        q = b + 0.134 * d + 0.047 * x * (2 * j - 1) + 0.016 * Z
        arc(
            [
                q - 0.031 * d,
                q + 0.013 * d + 0.009 * x,
                q + 0.042 * d - 0.007 * x,
                q + 0.079 * d,
            ],
            0.0028,
            f,
            seam,
            6,
            4,
        )
    for j in range(3):
        ring(
            b + Z * (0.018 + j * 0.033),
            0.116 * x,
            0.115 * d,
            0.017,
            f,
            tape if j == 1 else cover,
            23,
            6,
        )
    for s in sides:
        post(
            p + 0.116 * x * s - 0.077 * Z - 0.129 * d,
            p + 0.116 * x * s - 0.077 * Z + 0.129 * d,
            0.004,
            f,
            gold,
            7,
        )
h.finish("Ledger Crawler • Margin Crawl")
counts = dict(Idle=127, Move=36, Attack=84, Hit=26, Victory=109, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    gait = float(name == "Move")
    read = cue(0, 14, 19, 33)
    kneel = cue(14, 28, 31, 44)
    strike = cue(28, 43, 46, 73)
    stamp = cue(45, 57, 61, 82)
    hit = beat("Hit", 0, 0.172, 0.223, 0.716)
    back = beat("Hit", 0.216, 0.558, 0.603, 0.981)
    flare = beat("Victory", 0.034, 0.373, 0.622, 0.945)
    sweep = beat("Victory", 0.322, 0.602, 0.734, 0.997)
    fall = beat("Yield", 0.057, 0.824)
    hush = beat("Yield", 0.352, 0.996)
    breath = sin(p)
    shift = V(
        (
            0.031 * breath
            + 0.061 * gait * cos(p)
            - 0.093 * read
            + 0.099 * kneel
            - 0.083 * strike
            + 0.127 * hit,
            0.026 * breath
            + 0.067 * kneel
            - 0.672 * strike
            - 0.126 * stamp
            + 0.169 * hit,
            0.029 * breath
            + 0.052 * gait * cos(2 * p)
            - 0.183 * kneel
            - 0.069 * strike
            - 0.082 * stamp
            - 0.119 * hit
            + 0.114 * flare
            - 0.314 * fall,
        )
    )
    key("Root", Q(), shift)
    # First, third, fifth and seventh feet clear together. The second
    # rank catches the weight before the front margin digs down.
    for n, (a, k, b, d, i) in legs.items():
        phase = p + pi * (i % 2)
        stride = cue(18, 31, 51, 66) if i % 2 else cue(31, 43, 66, 80)
        target = (
            b + (0.194 * cos(phase) * F + 0.163 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += (
            stride * (0.584 * F + 0.047 * d)
            + 0.176 * sin(pi * stride) * Z
            + 0.189 * fall * d
        )
        top, bottom, slide = solve(a, k, b, a + shift, target, d + 0.41 * Z)
        key(n, top, slide)
        key(n + ".Shin", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
        lag = cue(28 + i, 43 + i, 51 + i, 73 + i)
        key(
            f"Tag.{i}",
            Q(
                d.cross(Z),
                0.144 * sin(2 * p + i)
                + 0.19 * gait
                + 0.269 * read
                + 0.223 * kneel
                + 0.493 * lag
                + 0.327 * hit
                + 0.28 * sweep
                + 0.51 * fall,
            ),
        )
    key(
        "Ledger",
        Q(
            Z,
            0.061 * breath
            + 0.123 * gait * cos(p)
            - 0.297 * read
            + 0.339 * kneel
            - 0.122 * strike
            + 0.27 * stamp
            - 0.318 * hit
            + 0.531 * flare
            - 0.391 * sweep,
        )
        @ Q(
            X,
            0.021 * sin(2 * p)
            + 0.039 * gait
            - 0.183 * read
            - 0.173 * kneel
            + 0.279 * strike
            - 0.174 * stamp
            - 0.151 * hit
            + 0.179 * back
            - 0.163 * flare
            + 0.131 * fall,
        )
        @ Q(
            Y,
            0.063 * breath
            + 0.116 * read
            - 0.129 * stamp
            + 0.179 * hit
            - 0.191 * flare
            + 0.112 * hush,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.012 * breath
            + 0.023 * sin(3 * p)
            + 0.041 * read
            - 0.058 * kneel
            + 0.043 * strike
            + 0.033 * stamp
            - 0.037 * hit
            - 0.049 * flare
            - 0.033 * hush,
        ),
    )
    key(
        "Index",
        Q(
            X,
            0.131 * sin(3 * p)
            + 0.217 * gait
            + 0.529 * read
            - 0.44 * kneel
            + 0.231 * strike
            + 0.492 * hit
            + 0.761 * flare
            + 0.619 * hush,
        ),
        (
            0.017
            + 0.023 * breath
            + 0.216 * read
            + 0.094 * kneel
            + 0.091 * stamp
            + 0.268 * sweep
        )
        * F,
    )


bake(rig, tuple(counts.values()), pose)
