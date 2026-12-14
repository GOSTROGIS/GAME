"""The House That Cares • Compulsory Admission. Blender 4.3 -- house_that_cares/model.glb."""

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
rng = random.Random(625103)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "The House That Cares", bpy.data.armatures.new("Hearthmere")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 0.744))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.189 * Z
joint("Ward", root, root + 0.747 * Z, "Root")
head = root + 1.226 * Z
joint("Head", head, head + 0.489 * Z, "Ward")
gate = V((-0.816, -1.271, 0.804))
joint("Porch", gate, gate + 0.759 * Z, "Ward")
joint("Ramp", gate + 0.236 * X, gate + 0.236 * X + 0.166 * F, "Ward")
lights = {}
for i in range(4):
    a = i * tau / 4
    d = F * cos(a) + X * sin(a)
    x = Y * sin(a) + X * cos(a)
    for j in range(3):
        p = (
            d * (1.581 if i % 2 else 1.536)
            + x * (j - 1) * 1.067
            + Z * (2.169 if j == 1 else 1.853)
        )
        n = i * 3 + j
        lights[n] = (p, d, x)
        joint(f"Lamp.{n}", p, p - 0.497 * Z, "Ward")
for i in range(16):
    theta = tau * i / 16
    p = 1.291 * (F * cos(theta) + X * sin(theta)) + 0.584 * Z
    joint(f"Hands.{i}", p, p - 0.318 * Z, "Root")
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


h.front = lime = patina("Ward plaster", (0.249, 0.182, 0.122), 0.864, 0.034, 0.448)
linen = patina("Shut linen", (0.226, 0.174, 0.12), 0.791, 0.041, 0.293)
oak = patina("Oak frame", (0.091, 0.041, 0.026), 0.696, 0.167, 0.097)
fire = patina("Lamplight", (0.787, 0.381, 0.099), 0.236, 0.294, 0, 1.281)
skin = patina("Staff hands", (0.181, 0.089, 0.047), 0.592, 0.147, 0.163)
gold = patina("Ward brass", (0.231, 0.113, 0.036), 0.328, 0.684, 0.261)
slate = patina("Rain slates", (0.053, 0.057, 0.058), 0.611, 0.221, 0.144)
shadow = patina("Shut ward", (0.013, 0.009, 0.006), 0.842)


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

    grid(5, 8, edge, m, x.cross(y).dot(z) < 0)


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


# A plaster pesthouse with arched, blacked-out windows and an
# admissions door. Framing continues beneath the tied linen at back.
w = group("Ward")
timber(root + 0.029 * Z, 1.331 * X, 1.284 * Y, 0.062 * Z, w, oak)
timber(root + 0.706 * Z, 1.23 * X, 1.163 * Y, 0.642 * Z, w, lime)
for i in range(4):
    a = i * tau / 4
    d = F * cos(a) + X * sin(a)
    x = X * cos(a) + Y * sin(a)
    q = root + d * (1.244 if i % 2 else 1.179)
    for j in range(7):
        p = q + x * (j - 3) * 0.394
        timber(p + 0.708 * Z, 0.029 * x, 0.036 * d, 0.667 * Z, w, oak)
        if j == 6:
            continue
        p += 0.197 * x
        if i == 0 and j in [1, 2]:
            continue
        timber(p + 0.478 * Z, 0.124 * x, 0.017 * d, 0.342 * Z, w, shadow)
        oval(p + 0.819 * Z, 0.124 * x, 0.018 * d, 0.166 * Z, shadow, w, 13, 7)
        for s in sides:
            timber(
                p + 0.044 * d + 0.468 * Z + 0.141 * s * x,
                0.019 * x,
                0.016 * d,
                0.371 * Z,
                w,
                oak,
            )
            timber(
                p + 0.037 * d + 0.479 * Z + 0.058 * s * x,
                0.009 * x,
                0.012 * d,
                0.322 * Z,
                w,
                gold,
            )
        tube(
            lambda t: p
            + 0.037 * d
            + 0.819 * Z
            + 0.146 * x * cos(pi * t)
            + 0.181 * Z * sin(pi * t),
            0.019,
            w,
            oak,
            11,
            5,
        )
        for j2 in range(5):
            timber(
                p + 0.051 * d + Z * (0.187 + 0.133 * j2),
                0.129 * x,
                0.013 * d,
                0.009 * Z,
                w,
                oak,
            )
        for j2 in range(3):
            post(
                p + 0.026 * d + Z * (0.231 + 0.131 * j2),
                p + 0.027 * d + Z * (0.273 + 0.131 * j2),
                0.008,
                w,
                fire,
                5,
            )
    for z in [0.143, 0.814, 1.102, 1.319]:
        timber(q + z * Z + 0.01 * d, 1.271 * x, 0.033 * d, 0.027 * Z, w, oak)
    for j in range(4):
        p = q + Z * 1.299 + x * (j - 1.5) * 0.624
        post(p, p + 0.093 * d + 0.536 * Z, 0.031, w, oak, 7)
        post(
            p + 0.09 * d + 0.503 * Z,
            p + 0.71 * x + 0.091 * d + 0.539 * Z,
            0.019,
            w,
            oak,
            7,
        )

        # Three widths of hand-knotted drapery with torn trailing corners.
        def curtain(t, v):
            return (
                p
                + (0.046 + 0.701 * v) * x
                + Z
                * (
                    0.496
                    - 0.431 * t
                    - (0.227 + 0.076 * sin(j)) * sin(pi * v)
                    + 0.029 * cos(27 * v) * t * t
                )
                + d * (0.127 + 0.073 * t + 0.037 * cos(46 * v + 0.3 * sin(4 * t)))
            )

        grid(12, 33, lambda t, v: (curtain(t, v), w, (v, t)), linen)
        for k in [0, 0.969]:
            tube(lambda v: curtain(k, v), 0.007, w, oak, 31, 4)
        for k in range(11):
            b = curtain(1, k / 11)
            post(b, b - rf(0.027, 0.084) * Z, 0.005, w, linen, 4, 0.001)
# The door actually opens. The hollow behind it shows a ward lamp
# and a second, smaller door shut against the far wall.
q = gate + 0.236 * X + 0.043 * Y
timber(q + 0.391 * Z, 0.25 * X, 0.018 * Y, 0.396 * Z, w, shadow)
oval(q + 0.769 * Z, 0.248 * X, 0.019 * Y, 0.217 * Z, shadow, w, 18, 8)
for s in sides:
    post(q + 0.243 * s * X, q + 0.243 * s * X + 0.784 * Z, 0.034, w, oak, 7)
tube(
    lambda t: q + 0.783 * Z + 0.248 * cos(t * pi) * X + 0.227 * sin(t * pi) * Z,
    0.034,
    w,
    oak,
    15,
    6,
)
for j in range(3):
    timber(
        q - 0.091 * X + 0.061 * j * X + 0.021 * F + 0.507 * Z,
        0.011 * X,
        0.006 * Y,
        0.078 * Z,
        w,
        fire,
    )
w = group("Porch")
for j in range(7):
    x = (j + 0.5) * 0.066
    z = 0.766 + 0.189 * sqrt(1 - ((x - 0.231) / 0.231) ** 2)
    timber(gate + x * X + 0.5 * z * Z, 0.032 * X, 0.027 * Y, z * 0.5 * Z, w, oak)
for z in [0.121, 0.637, 0.817]:
    timber(
        gate + 0.224 * X + 0.047 * F + z * Z, 0.221 * X, 0.014 * Y, 0.024 * Z, w, slate
    )
for j in [-1, 0, 1]:
    post(
        gate + (0.23 + 0.059 * j) * X + 0.034 * F + 0.378 * Z,
        gate + (0.23 + 0.059 * j) * X + 0.034 * F + 0.573 * Z,
        0.011,
        w,
        gold,
        8,
    )
ring(gate + 0.36 * X + 0.079 * F + 0.423 * Z, 0.043 * X, 0.052 * Z, 0.011, w, gold, 13)
w = group("Ramp")
for j in range(9):
    timber(
        gate + 0.236 * X + (0.021 + 0.107 * j) * Y - 0.069 * Z,
        0.283 * X,
        0.051 * Y,
        0.027 * Z,
        w,
        oak,
    )
for s in sides:
    timber(
        gate + (0.236 + 0.259 * s) * X + 0.429 * Y - 0.031 * Z,
        0.013 * X,
        0.474 * Y,
        0.031 * Z,
        w,
        gold,
    )
# Tall gables, staggered slate courses, and a capped smoke stack.
w = group("Head")
for s in sides:
    for j in range(10):
        p = head + 0.133 * s * (j + 0.5) * X + Z * (1.131 - 0.093 * j)
        for k in range(11):
            q = p + Y * (k - 5) * 0.263 + rf(0.002, 0.014) * Z
            timber(
                q,
                X * 0.097 * s - Z * 0.059,
                Y * 0.135,
                X * 0.014 * s + Z * 0.019,
                w,
                slate,
            )
    for z in (range(10) if s > 0 else []):
        timber(
            head + Z * (0.106 + 0.1 * z),
            X * (1.328 - 0.14 * z),
            1.148 * Y,
            0.052 * Z,
            w,
            lime,
        )
    for d in sides:
        post(
            head + s * 1.356 * X + 1.349 * d * Y + 0.229 * Z,
            head + 1.349 * d * Y + 1.199 * Z,
            0.047,
            w,
            oak,
            8,
        )
    for j in range(3):
        p = head + s * 0.679 * X + (0.702 * j - 0.702) * Y + 0.392 * Z
        post(p, p + 0.069 * Z + 0.603 * s * X, 0.029, w, oak, 8)
post(head - 1.43 * Y + 1.191 * Z, head + 1.43 * Y + 1.191 * Z, 0.047, w, oak, 8)
q = head + 0.38 * X + 0.311 * Y
for j in range(9):
    timber(
        q + (0.79 + 0.063 * j) * Z,
        0.129 * X,
        0.131 * Y,
        0.03 * Z,
        w,
        oak if j in [0, 7] else slate,
    )
for i, (p, d, x) in lights.items():
    post(p - 0.557 * d, p + 0.071 * d, 0.027, group("Ward"), oak, 7)
    post(p - 0.471 * d - 0.263 * Z, p - 0.129 * d, 0.019, group("Ward"), oak, 6)
    w = group(f"Lamp.{i}")
    for j in range(7):
        ring(
            p - j * 0.041 * Z,
            0.018 * (x if j % 2 else d),
            0.029 * Z,
            0.005,
            w,
            gold,
            8,
            4,
        )
    q = p - 0.379 * Z
    for s in sides:
        ring(q + 0.109 * s * Z, 0.077 * X, 0.077 * Y, 0.011, w, gold, 11, 4)
        post(q + 0.101 * s * Z, q + 0.149 * s * Z, 0.081, w, slate, 11, 0.034)
    oval(q, 0.032 * X, 0.033 * Y, 0.066 * Z, fire, w, 9, 6)
    for j in range(5):
        e = (cos(j * tau / 5) * X + sin(j * tau / 5) * Y) * 0.069
        post(q + e - 0.119 * Z, q + e + 0.119 * Z, 0.008, w, gold, 5)
# Each gable wears its own smaller admission banner, tied to a
# pair of braces below the ridge and spanning the plaster apex.
w = group("Head")
for s in sides:
    q = head + 1.181 * s * Y
    for x in [-0.519, 0, 0.519]:
        post(
            q + 0.116 * Z + x * X,
            q + (1.133 - 0.71 * abs(x)) * Z + x * X,
            0.028,
            w,
            oak,
            6,
        )
        post(
            q + 0.111 * Z + x * X,
            q + x * X + 0.422 * Z + 0.194 * s * Y,
            0.027,
            w,
            oak,
            6,
        )
    for j in sides:
        x = 0.452 * j

        def drape(t, v):
            a = v - 0.5
            return (
                q
                + X * (x + 0.594 * a)
                + Y * s * (0.05 + 0.021 * cos(33 * v + t) + 0.041 * t)
                + Z
                * (
                    0.802
                    - 0.247 * t
                    - 0.199 * sin(pi * v)
                    - 0.434 * a * j
                    + 0.023 * cos(31 * v)
                )
            )

        grid(12, 31, lambda t, v: (drape(t, v), w, (v, t)), linen)
        tube(lambda t: drape(0.989, t), 0.007, w, gold, 27, 4)
        post(drape(0, 0.5), drape(0, 0.5) - 0.226 * s * Y, 0.022, w, oak, 7)
    p = head + s * 0.909 * X + 0.184 * Y + 0.58 * Z
    timber(p, 0.127 * X, 0.199 * Y, 0.158 * Z, w, oak)
    timber(p + 0.134 * s * X, 0.013 * X, 0.117 * Y, 0.13 * Z, w, shadow)
    for j in sides:
        timber(
            p + 0.204 * Z + j * 0.12 * Y,
            0.219 * X,
            0.17 * Y - j * 0.121 * Z,
            0.021 * Z,
            w,
            slate,
        )
        post(
            p + 0.143 * s * X + 0.051 * j * Y - 0.091 * Z,
            p + 0.143 * s * X + 0.051 * j * Y + 0.111 * Z,
            0.008,
            w,
            fire,
            7,
        )
# The staff never emerges above the sill. Twelve distinct palms per
# register. The lowest hand of each register leads the next passing
# step, with fingers separated into curled, articulated knuckles.
for i in range(16):
    a = i * tau / 16
    d = F * cos(a) + X * sin(a)
    x = Y * sin(a) + X * cos(a)
    w = group(f"Hands.{i}")
    for j in range(12):
        col = j % 3 - 1
        layer = j // 3
        r = 1.171 / max(abs(cos(a)), abs(sin(a)))
        p = (
            d * (r + 0.089 - 0.141 * layer)
            + x * (col * 0.179 + 0.039 * layer)
            + Z * (0.498 - 0.119 * layer)
        )
        p += rf(-0.019, 0.019) * x + 0.027 * sin(j * 7 + i) * d
        q = p + 0.029 * Z
        top = V((p.x, p.y, 0.741)) - 0.136 * d
        arc(
            [top, p - 0.059 * d + 0.129 * Z, q],
            lambda t: 0.064 - 0.017 * t,
            w,
            skin,
            6,
            6,
        )
        oval(p, 0.081 * x, 0.051 * d, 0.089 * Z, skin, w, 9, 6)
        ring(
            q + 0.054 * Z,
            0.061 * x,
            0.055 * d,
            0.009,
            w,
            linen if j % 3 else oak,
            10,
            4,
        )
        for k in range(4):
            u = (k - 1.5) * 0.033
            b = p + u * x - 0.056 * Z
            curl = 0.106 + 0.029 * sin(k * 1.672 + j * 0.9 + i)
            knuckle = V((p.x, p.y, max(0.029, p.z - 0.156))) + u * x + 0.019 * d
            tip = knuckle + d * curl + 0.043 * Z
            arc(
                [b, knuckle, knuckle + 0.067 * d, tip, tip - 0.024 * d + 0.031 * Z],
                lambda t: 0.018 - 0.007 * t,
                w,
                skin,
                7,
                4,
            )
            if j < 6:
                oval(tip, 0.009 * x, 0.013 * d, 0.006 * Z, linen, w, 6, 4)
        arc(
            [
                p + 0.054 * x + 0.017 * d,
                p + 0.091 * x + 0.069 * d - 0.043 * Z,
                p + 0.043 * x + 0.095 * d - 0.081 * Z,
            ],
            0.019,
            w,
            skin,
            6,
            4,
        )
        if layer == 3:
            oval(
                V((p.x, p.y, 0.019)) + 0.039 * d,
                0.059 * x,
                0.033 * d,
                0.019 * Z,
                skin,
                w,
                7,
                4,
            )
h.finish("The House That Cares • Compulsory Admission")
counts = dict(Idle=162, Move=56, Attack=144, Hit=39, Victory=141, Yield=117)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 144, b / 144, c / 144, d / 144)

    gait = float(name == "Move")
    call = cue(2, 21, 29, 49)
    enter = cue(22, 49, 72, 92)
    drag = cue(57, 78, 82, 114)
    seal = cue(83, 102, 109, 137)
    hit = beat("Hit", 0, 0.182, 0.26, 0.667)
    echo = beat("Hit", 0.219, 0.544, 0.577, 0.986)
    hail = beat("Victory", 0.039, 0.284, 0.548, 0.926)
    close = beat("Victory", 0.327, 0.629, 0.721, 0.998)
    bow = beat("Yield", 0.026, 0.937)
    hush = beat("Yield", 0.39, 0.968)
    breath = sin(p)
    shift = V(
        (
            0.016 * breath
            + 0.051 * gait * cos(p)
            + 0.132 * call
            + 0.169 * drag
            - 0.139 * hit,
            -0.017 * breath + 0.082 * enter - 0.491 * drag + 0.111 * hit,
            0.015 * breath
            + 0.036 * gait * cos(p * 2)
            + 0.064 * call
            - 0.063 * enter
            - 0.092 * drag
            - 0.076 * hit
            + 0.077 * hail
            - 0.281 * bow,
        )
    )
    key("Root", Q(), shift)
    for i in range(16):
        phase = p + pi * (i % 2)
        step = gait * (0.187 * F * cos(phase) + 0.109 * Z * max(0, sin(phase)) ** 2)
        step += (
            V((0, -0.216, 0.072)) * cue(21, 44, 61, 87)
            if i % 2
            else V((0, -0.236, 0.086)) * cue(62, 89, 103, 129)
        )
        step.z = (
            0
            if name == "Attack"
            and ((t * 144 <= 62 and i % 2 == 0) or (t * 144 >= 62 and i % 2 == 1))
            else step.z
        )
        key(
            f"Hands.{i}",
            Q(
                Z,
                0.037 * sin(p + i)
                + 0.067 * gait * sin(phase)
                + 0.039 * drag
                - 0.071 * hit
                + 0.089 * hail
                + 0.11 * hush,
            ),
            step - 0.72 * (shift.x * X + shift.y * Y) - shift.z * Z,
        )
    turn = Q(
        Z,
        0.021 * breath
        + 0.039 * gait * sin(p)
        - 0.109 * call
        + 0.196 * enter
        - 0.137 * drag
        + 0.143 * seal
        - 0.104 * hit
        + 0.237 * hail
        - 0.187 * close,
    ) @ Q(
        X,
        0.014 * breath
        + 0.033 * gait
        - 0.048 * enter
        + 0.063 * drag
        - 0.071 * hit
        + 0.027 * echo
        + 0.066 * bow,
    )
    key("Ward", turn)
    key(
        "Head",
        Q(
            Y,
            0.009 * breath
            + 0.018 * gait
            + 0.031 * call
            - 0.034 * drag
            + 0.043 * seal
            - 0.066 * hit
            + 0.041 * hail
            + 0.161 * hush,
        ),
    )
    key(
        "Porch",
        Q(
            Z,
            -0.051
            - 0.044 * breath
            - 0.066 * gait
            - 0.281 * call
            - 1.441 * enter
            - 1.319 * drag
            - 0.074 * seal
            - 0.484 * hit
            - 1.792 * hail
            - 0.96 * hush,
        ),
    )
    key(
        "Ramp",
        Q(
            X,
            0.024 * breath + 0.046 * gait + 0.118 * drag - 0.086 * hit + 0.171 * close,
        ),
        F
        * (
            0.023 * breath
            + 0.217 * enter
            + 0.928 * drag
            + 0.091 * echo
            + 0.641 * hail
            + 0.393 * bow
        ),
    )
    for i in range(12):
        q = cue(4 + i * 3, 17 + i * 3, 22 + i * 3, 33 + i * 3)
        key(
            f"Lamp.{i}",
            Q(
                X,
                0.133 * sin(p + i)
                + 0.218 * gait * sin(p * 2 + i)
                + 0.411 * q
                - 0.651 * drag
                + 0.416 * seal
                + 0.617 * hit
                - 0.391 * echo
                + 0.547 * hail
                - 0.283 * hush,
            )
            @ Q(Y, 0.077 * cos(p + i) + 0.37 * q - 0.219 * drag + 0.148 * close),
        )


bake(rig, tuple(counts.values()), pose)
