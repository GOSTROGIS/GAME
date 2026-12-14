"""Hinge Widow • Lower the Braces. Blender 4.3 -- hinge_widow/model.glb."""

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
rng = random.Random(646517)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Hinge Widow", bpy.data.armatures.new("Hearthmere"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 1.573))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.159 * Z
joint("Shell", root, root + 0.313 * Z, "Root")
head = V((0, -0.355, 1.581))
joint("Head", head, head + 0.315 * F, "Shell")
gate = root - 0.489 * Y
joint("Gate", gate, gate + 0.517 * Z, "Shell")
joint("Spandrel", gate + 0.916 * Y, gate + 0.916 * Y + 0.491 * Z, "Shell")
for s in sides:
    p = gate + 0.382 * s * X
    joint(f"Brace.{s}", p, p - 0.414 * s * X, "Gate")
keys = []
for i in range(7):
    p = root + 0.119 * (i - 3) * X + 0.216 * F - 0.107 * Z + 0.113 * (i % 3) * Y
    keys.append(p)
    joint(f"Key.{i}", p, p - 0.543 * Z, "Shell")
legs = {}
for i in range(8):
    a = (i + 0.428) * tau / 8
    d = X * sin(a) + F * cos(a)
    n = f"Stilt.{i}"
    u = root + 0.349 * d
    k = root + 0.793 * d + (0.063 + 0.166 * (i % 2)) * Z
    b = 1.204 * d + 0.041 * Z
    legs[n] = (u, k, b, d, i)
    joint(n, u, k, "Root")
    joint(n + ".Pin", k, b, n)
    joint(n + ".Foot", b, b - 0.041 * Z, n + ".Pin")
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


h.front = green = patina("Gate patina", (0.074, 0.111, 0.078), 0.523, 0.477, 0.147)
moss = patina("Door moss", (0.126, 0.117, 0.027), 0.816, 0.019, 0.062)
gold = patina("Seven keys", (0.397, 0.201, 0.069), 0.344, 0.716, 0.193)
ivory = patina("Serrations", (0.326, 0.214, 0.121), 0.512, 0.338, 0.071)
clasp = patina("Escutcheon", (0.197, 0.081, 0.037), 0.389, 0.697, 0.131)
rust = patina("Rust hinge", (0.112, 0.066, 0.037), 0.668, 0.392, 0.119)
oak = patina("Door core", (0.066, 0.039, 0.017), 0.821, 0.064, 0.071)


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


def timber(q, x, y, z, w, m):
    # Flat boards with grain in the longest direction.
    for s in sides:
        for u, v, n in [(x, y, z * s), (x, z, -y * s), (y, z, x * s)]:
            grid(
                1,
                1,
                lambda a, b: (q + n + u * (2 * a - 1) + v * (2 * b - 1), w, (a, b)),
                m,
                u.cross(v).dot(n) > 0,
            )


def fringe(p, w, size):
    for i in range(6):
        d = rf(-0.049, 0.049) * X + rf(-0.026, 0.026) * Y
        n = rf(0.516, 1.257) * size
        arc(
            [p, p + d, p + d * 1.431 - n * 0.517 * Z, p + d * 1.754 - n * Z],
            lambda t: 0.009 - 0.008 * t,
            w,
            moss,
            9,
            4,
        )


w = group("Shell")
oval(root, 0.516 * X, 0.571 * Y, 0.183 * Z, oak, w, 27, 19)
for i in range(7):
    q = root + 0.051 * Y * (i - 3)
    ring(q, 0.514 * X, 0.19 * Z, 0.019, w, clasp, 23, 5)
w = group("Head")
q = root + 0.431 * F
oval(q, 0.347 * X, 0.196 * Y, 0.117 * Z, green, w, 22, 12)
for s in sides:
    p = q + s * 0.141 * X + 0.174 * F
    oval(p, 0.084 * X, 0.047 * Y, 0.054 * Z, rust, w, 14, 8)
    bead(p + 0.043 * F, 0.031, w, clasp)
    arc(
        [
            q + 0.183 * F,
            p + 0.049 * F - 0.031 * Z,
            p + 0.083 * F - 0.097 * Z,
            q + 0.36 * F - 0.107 * Z,
        ],
        lambda t: 0.021 - 0.017 * t,
        w,
        ivory,
        12,
        6,
    )
# Two open oak and copper arches, with genuine depth between them.
# Each jaw is lined with staggered incisors and hooked tracery.
for k in range(2):
    w = group("Gate" if k == 0 else "Spandrel")
    q = gate + 0.916 * k * Y
    for s in sides:

        def arch(t):
            x, z = profile(
                [
                    (0.447, 0),
                    (0.454, 0.166),
                    (0.407, 0.484),
                    (0.317, 0.696),
                    (0.147, 0.857),
                    (0, 0.95),
                ],
                t,
            )
            return q + x * s * X + z * Z

        def blade(t, v):
            n = (arch(min(1, t + 0.001)) - arch(max(0, t - 0.001))).normalized().cross(
                Y
            ) * (-s)
            return (
                arch(t) + n * 0.069 * cos(v * tau) + Y * 0.081 * sin(v * tau),
                w,
                (v, t),
            )

        grid(36, 12, blade, green, s > 0)
        for j in [0, 0.125, 0.248, 0.374, 0.488, 0.669, 0.847]:
            tube(lambda t: blade(t, j)[0], 0.011, w, clasp if j < 0.4 else oak, 26, 5)
        for j in range(17):
            t = (j + 0.251 + 0.5 * k) / 18
            b = blade(t, 0.491)[0]
            bead(b, 0.016, w, gold)
            a = blade(t, 0.136)[0]
            post(a, b, 0.009, w, rust, 7)
            if j % 4 == 0:
                fringe(arch(t) + 0.066 * s * X, w, 0.166)
            if j > 4:
                v = (b - arch(t)).normalized()
                post(b, b + v * rf(0.037, 0.108) - 0.031 * Z, 0.021, w, ivory, 6, 0.001)
        # The smaller arch links into the apex rather than crossing a
        # flat rectangle. Four small Gothic circles close the spandrel.
        arc(
            [
                q + 0.359 * s * X + 0.267 * Z,
                q + 0.254 * s * X + 0.571 * Z,
                q + 0.129 * s * X + 0.694 * Z,
                q + 0.721 * Z,
            ],
            0.019,
            w,
            clasp,
            21,
            6,
        )
        for i in range(4):
            p = q + (0.214 - i * 0.057) * s * X + (0.648 + i * 0.044) * Z
            ring(p, 0.046 * X, 0.049 * Z, 0.006, w, gold, 13, 5)
        p = q + 0.961 * Z
        arc(
            [
                p,
                p + s * 0.089 * X + 0.061 * Z,
                p + s * 0.051 * X + 0.079 * Z,
                p + 0.021 * s * X + 0.039 * Z,
            ],
            0.011,
            w,
            gold,
            11,
        )
        if not k:
            w = group(f"Brace.{s}")
            p = q + s * 0.382 * X + 0.079 * F + 0.058 * s * Z
            post(p - 0.086 * Y, p + 0.079 * Y, 0.064, w, clasp, 12)
            d = -s * X - 0.186 * s * Z
            for u in sides:
                arc(
                    [p + 0.057 * u * Z, p + 0.259 * d + 0.038 * u * Z, p + 0.449 * d],
                    0.019,
                    w,
                    green,
                    8,
                    6,
                )
            for j in range(6):
                b = p + d * (0.084 + j * 0.059)
                ring(b, 0.024 * X, 0.029 * Z, 0.006, w, gold, 9, 4)
                post(b, b - 0.071 * Z, 0.014, w, ivory, 5, 0.001)
            arc(
                [
                    p + 0.428 * d,
                    p + 0.49 * d + 0.031 * F,
                    p + 0.537 * d - 0.041 * s * Z,
                    p + 0.508 * d - 0.063 * s * Z,
                ],
                lambda t: 0.023 - 0.016 * t,
                w,
                clasp,
                12,
                6,
            )
            w = group("Gate")
    w = group("Gate" if not k else "Spandrel")
    post(q + 0.947 * Z, q + 1.071 * Z, 0.029, w, gold, 7, 0.001)
w = group("Shell")
for s in sides:
    for k in range(3):
        a = root + s * (0.419 + 0.033 * k) * X + 0.137 * Z
        arc(
            [
                a + 0.451 * F,
                a + 0.388 * F + 0.161 * Z,
                a + 0.091 * Z,
                a + 0.331 * Y + 0.183 * Z,
                a + 0.437 * Y,
            ],
            0.019,
            w,
            green,
            14,
            6,
        )
    fringe(root + 0.436 * s * X + 0.173 * Z, w, 0.18)
for i, a in enumerate(keys):
    w = group(f"Key.{i}")
    n = 9 + (i * 5) % 7
    for j in range(n):
        ring(
            a - j * 0.024 * Z,
            0.011 * (X if j % 2 else Y),
            0.016 * Z,
            0.003,
            w,
            clasp,
            8,
            4,
        )
    p = a - (n * 0.024 + 0.029) * Z
    if i % 3 == 0:
        ring(p, 0.043 * X, 0.041 * Z, 0.007, w, gold, 18)
    else:
        q = 3 + i % 4
        for j in range(q):
            v = p + 0.026 * (X * cos(tau * j / q) + Z * sin(tau * j / q))
            ring(v, 0.021 * X, 0.023 * Z, 0.004, w, gold, 11, 5)
    post(p - 0.037 * Z, p - 0.249 * Z, 0.011, w, gold, 8)
    for j in range(4):
        ring(p - (0.047 + 0.014 * j) * Z, 0.014 * X, 0.014 * Y, 0.004, w, gold, 10, 4)
    for j in range(4):
        b = p - (0.189 + 0.016 * j) * Z
        t = 0.019 + 0.009 * ((i + j) % 3)
        timber(b + t * X, X * t, 0.009 * Y, 0.007 * Z, w, gold)
for n, (a, k, b, d, i) in legs.items():
    w = group(n)
    oval(a, 0.071 * X, 0.071 * Y, 0.079 * Z, green, w, 11, 7)
    arc(
        [a, a.lerp(k, 0.5) + 0.031 * Z, k],
        lambda t: 0.046 + 0.019 * cos(t * 17),
        w,
        oak,
        16,
        9,
    )
    v = d.cross(Z)
    for j in sides:
        arc(
            [
                a,
                k.lerp(a, 0.67) + 0.037 * j * v + 0.019 * Z,
                k.lerp(a, 0.33) + 0.021 * j * v + 0.031 * Z,
                k,
            ],
            0.013,
            w,
            clasp,
            12,
        )
    w = group(n + ".Pin")
    oval(k, 0.073 * X, 0.073 * Y, 0.069 * Z, clasp, w, 12, 8)
    ring(k, 0.074 * v, 0.086 * Z, 0.009, w, gold, 13, 5)
    line = [k, k.lerp(b, 0.41) + 0.167 * d, k.lerp(b, 0.723) + 0.113 * d, b]
    arc(line, lambda t: 0.053 * (1 - t) + 0.013, w, oak, 24, 8)
    for j in sides:
        arc(
            [
                line[0] + 0.044 * j * v,
                line[1] + 0.043 * j * v,
                line[2] + 0.026 * j * v,
                b,
            ],
            lambda t: 0.017 - 0.014 * t,
            w,
            green,
            21,
        )
    for j in range(5):
        q = path(line, 0.081 + 0.074 * j)
        p = path(line, 0.281 + 0.081 * j)
        post(q, p, 0.053 - 0.004 * j, w, green, 6, 0.077 - 0.004 * j)
        bead(q + 0.054 * d, 0.011, w, gold)
        if j % 2 == 0:
            fringe(q + 0.037 * d, w, 0.119)
    post(b, b - 0.041 * Z, 0.013, group(n + ".Foot"), clasp, 8, 0.001)
h.finish("Hinge Widow • Lower the Braces")
counts = dict(Idle=137, Move=38, Attack=106, Hit=31, Victory=138, Yield=109)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    gait = float(name == "Move")
    lower = cue(0, 23, 41, 62)
    open1 = cue(15, 39, 42, 57)
    grip = cue(42, 57, 61, 82)
    ring = cue(59, 78, 86, 104)
    hit = beat("Hit", 0, 0.171, 0.251, 0.687)
    shock = beat("Hit", 0.241, 0.549, 0.617, 0.994)
    rise = beat("Victory", 0.04, 0.353, 0.584, 0.964)
    bow = beat("Victory", 0.247, 0.597, 0.723, 0.997)
    fall = beat("Yield", 0.057, 0.897)
    close = beat("Yield", 0.377, 0.973)
    wave = sin(p)
    shift = V(
        (
            0.037 * wave
            + 0.079 * gait * cos(p)
            + 0.161 * lower
            - 0.151 * grip
            + 0.149 * hit,
            0.041 * wave + 0.157 * open1 - 0.721 * grip + 0.196 * hit,
            0.039 * wave
            + 0.063 * gait * cos(2 * p)
            - 0.113 * lower
            + 0.139 * open1
            - 0.279 * grip
            + 0.061 * ring
            - 0.131 * hit
            + 0.169 * rise
            - 0.431 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b, d, i) in legs.items():
        phase = p + pi * (i % 2)
        stride = cue(23, 42, 61, 79) if i % 2 else cue(42, 57, 79, 98)
        target = (
            b + (0.233 * cos(phase) * F + 0.197 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += (
            stride * (0.66 * F + 0.047 * d)
            + 0.211 * sin(pi * stride) * Z
            + 0.339 * fall * d
        )
        top, bottom, slide = solve(a, k, b, a + shift, target, d + 0.391 * Z)
        key(n, top, slide)
        key(n + ".Pin", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
    key(
        "Shell",
        Q(
            Z,
            0.04 * wave
            + 0.12 * gait * cos(p)
            + 0.213 * lower
            - 0.278 * open1
            + 0.197 * grip
            - 0.23 * hit
            + 0.337 * rise
            - 0.191 * bow,
        )
        @ Q(
            X,
            0.031 * wave
            + 0.068 * gait
            - 0.206 * open1
            + 0.286 * grip
            - 0.166 * hit
            + 0.098 * shock
            + 0.116 * fall,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.068 * wave
            + 0.041 * gait
            + 0.241 * lower
            - 0.317 * grip
            + 0.126 * ring
            + 0.219 * hit
            - 0.171 * rise
            + 0.128 * close,
        ),
    )
    key(
        "Gate",
        Q(
            X,
            0.084 * wave
            + 0.078 * gait
            + 0.223 * lower
            - 0.551 * open1
            + 0.736 * grip
            - 0.221 * ring
            + 0.427 * hit
            - 0.618 * rise
            + 0.833 * close,
        ),
    )
    key(
        "Spandrel",
        Q(
            X,
            -0.063 * wave
            - 0.081 * gait
            - 0.123 * lower
            + 0.396 * open1
            - 0.301 * grip
            + 0.119 * ring
            - 0.312 * hit
            + 0.512 * rise
            - 0.791 * close,
        ),
    )
    for s in sides:
        key(
            f"Brace.{s}",
            Q(
                Y,
                s
                * (
                    0.357
                    + 0.081 * wave
                    + 0.119 * gait
                    - 0.489 * lower
                    + 0.21 * open1
                    - 0.47 * grip
                    + 0.29 * ring
                    + 0.316 * hit
                    + 0.741 * rise
                    - 0.37 * close
                ),
            ),
        )
    for i in range(7):
        j = cue(21 + i, 39 + i, 61 + i, 82 + i)
        key(
            f"Key.{i}",
            Q(
                X,
                0.211 * sin(p + i)
                + 0.266 * gait * sin(2 * p + i)
                + 0.687 * open1
                - 0.471 * grip
                + 0.347 * ring
                + 0.467 * hit
                - 0.562 * rise
                + 0.284 * close,
            )
            @ Q(Y, 0.131 * cos(p + i) + 0.141 * j - 0.279 * shock + 0.247 * bow),
            -0.271 * j * Z,
        )


bake(rig, tuple(counts.values()), pose)
