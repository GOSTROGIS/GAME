"""Anther Barge • Flower Sweep. Blender 4.3 -- anther_barge/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as harbor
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
rng = random.Random(653724)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Anther Barge", bpy.data.armatures.new("Dunmire")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0.072, 0.486))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.193 * Z
joint("Hull", root, root + 0.482 * Z, "Root")
neck = root + 0.776 * F + 0.081 * Z
head = neck + 0.439 * F + 0.142 * Z
joint("Neck", neck, head, "Hull")
joint("Head", head, head + 0.291 * F, "Neck")
joint("Chin", head, head + 0.21 * F - 0.079 * Z, "Head")
legs = {}
oars = {}
flowers = {}
for s in sides:
    for j in sides:
        a = root + 0.462 * s * X + 0.623 * j * Y - 0.021 * Z
        k = a + 0.253 * s * X + 0.141 * j * Y - 0.091 * Z
        b = V((0.806 * s, 0.071 + 0.926 * j, 0.101))
        n = f"Haunch.{s}.{j}"
        legs[n] = a, k, b, s, j
        joint(n, a, k, "Root")
        joint(n + ".Shin", k, b, n)
        joint(n + ".Foot", b, b + 0.148 * s * X - 0.049 * Z, n + ".Shin")
    for j in range(6):
        p = root + 0.682 * s * X + (0.167 * j - 0.429) * Y
        n = f"Oar.{s}.{j}"
        oars[n] = p, s, j
        joint(n, p, p + 0.277 * s * X - 0.161 * Z, "Hull")
for i in range(3):
    q = root + 0.489 * Z + Y * (0.451 * i - 0.42) + X * (0.161 * sin(i * 3 + 1))
    n = "Anther" if i == 1 else f"Anther.{i}"
    flowers[n] = q, i
    joint(n, q, q + 0.391 * Z, "Hull")
    for s in sides:
        joint(f"Petal.{i}.{s}", q, q + 0.264 * X * s, "Hull")
harbor.sculpt()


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


harbor.front = grass = patina("Sedge shell", (0.124, 0.081, 0.033), 0.871, 0.052, 0.174)
petal = patina("Barge petal", (0.216, 0.078, 0.089), 0.724, 0.086, 0.121)
gold = patina("Pollen", (0.674, 0.331, 0.039), 0.452, 0.201, 0.121, 0.119)
tie = patina("Reed ties", (0.284, 0.168, 0.057), 0.782, 0.113, 0.187)
eye = patina("Tortoise eye", (0.018, 0.009, 0.004), 0.132, 0.261)
claw = patina("River claws", (0.216, 0.161, 0.107), 0.463, 0.256, 0.194)
skin = patina("Fluvial scales", (0.086, 0.054, 0.036), 0.624, 0.183, 0.116)
dry = patina("Husk", (0.057, 0.031, 0.019), 0.809)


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


# Raised ribbed gunwales around three pollen sacks. The shell
# narrows to a tied peak at the stern, leaving space for the neck.
w = group("Hull")
oval(root, 0.737 * X, 1.081 * Y, 0.343 * Z, skin, w, 35, 17)


def lip(a, h=0):
    return (
        root
        + (0.743 + 0.041 * cos(7 * a)) * X * sin(a)
        + 1.011 * Y * cos(a)
        + (0.223 + 0.071 * cos(a) + 0.051 * cos(5 * a) + h) * Z
    )


def hold(t, v):
    z, r = profile(
        [
            (-0.127, 0.646),
            (0.011, 1),
            (0.122, 0.967),
            (0.251, 0.847),
            (0.369, 0.672),
            (0.441, 0.394),
            (0.429, 0.009),
        ],
        t,
    )
    a = tau * v
    return root + Z * z + (lip(a) - root - 0.251 * Z) * r, w, (v, t)


grid(24, 53, hold, grass)
for i in range(6):
    tube(
        lambda t: lip(t * tau, 0.031 * cos(tau * 15 * t + i))
        + 0.033 * sin(tau * 15 * t + i) * (X * sin(t * tau) + Y * cos(t * tau)),
        0.013,
        w,
        tie if i % 2 else grass,
        119,
        5,
    )
for i in range(14):
    a = tau * i / 14
    h = 0.176 + 0.131 * cos(a) + 0.173 * abs(sin(a))
    q = lip(a)
    for k in range(3):

        def curve(t):
            d = tau * t / 14
            r = 0.196 * (1 - cos(d * 14))
            return (
                lip(a + d)
                + Z * h * sin(pi * t)
                + 0.012 * (k - 1) * X
                - r * 0.373 * (X * sin(a + d) + Y * cos(a + d))
            )

        tube(curve, 0.017, w, grass if k % 2 else tie, 19, 5)
        ring(q - 0.027 * k * Z, 0.061 * X, 0.061 * Y, 0.009, w, dry, 13, 5)
    arc(
        [
            q - 0.061 * Z,
            q - 0.221 * Z,
            q - 0.226 * Z - 0.116 * (X * sin(a) + Y * cos(a)),
        ],
        lambda t: 0.023 - 0.021 * t,
        w,
        grass,
    )
    for k in range(6):
        p = q + 0.067 * Z + 0.013 * k * X
        arc(
            [p, p + 0.066 * Z + 0.026 * k * F, p - 0.081 * Z + 0.036 * k * F],
            0.004,
            w,
            tie,
            8,
            4,
        )
for n, (q, i) in flowers.items():
    w = group(n)
    r = 0.109 + 0.024 * (i % 2)
    stem = V((0.076 * (i - 1), 0.194, 0.406 + 0.047 * sin(3 * i)))
    up = stem.normalized()
    d = X.cross(up)
    x = up.cross(d)
    p = q + stem
    post(q - 0.076 * Z, p, 0.023, w, tie, 11)
    for s in sides:
        a = p + x * 0.047 * s
        oval(a, x * 0.061, d * r, up * 0.264, grass, w, 14, 11)
        oval(a + x * s * 0.039, x * 0.041, d * r * 0.851, up * 0.229, gold, w, 16, 11)
        for b in sides:
            arc(
                [
                    a - 0.227 * up,
                    a - 0.171 * up + b * r * d,
                    a + b * r * d,
                    a + 0.167 * up + b * r * d,
                    a + 0.229 * up,
                ],
                0.013,
                w,
                gold,
                16,
                5,
            )
        for j in range(46):
            t = rf(-0.81, 0.81)
            p1 = (
                a
                + 0.083 * s * x
                + up * 0.247 * t
                + d * rf(-0.933, 0.933) * r * sqrt(1 - t * t)
            )
            bead(p1, 0.011, w, gold)
        w1 = group(f"Petal.{i}.{s}")
        for j in [-1, 0, 1]:

            def flower(t, v):
                side = 0.176 * (2 * v - 1) * sin(0.161 + pi * 0.903 * t)
                z = (
                    0.219 * sin(4.14 * t)
                    - 0.057 * t
                    + 0.061 * cos(v * tau)
                    + 0.021 * cos(v * tau * 3 + t * 5)
                )
                return (
                    q
                    + X * s * (0.701 * t + 0.029 * sin(v * 14 + t * 3))
                    + Y * (side + 0.195 * j * t)
                    + Z * z
                )

            grid(19, 17, lambda t, v: (flower(t, v), w1, (t, v)), petal, s < 0)
            for k in [0.02, 0.449, 0.98]:
                tube(
                    lambda t: flower(t, k), lambda t: 0.011 - 0.008 * t, w1, tie, 17, 5
                )
            for k in range(13):
                bead(
                    flower(rf(0.029, 0.471), rf(0.041, 0.917)) + 0.009 * Z,
                    0.009,
                    w1,
                    gold,
                )
    for j in range(59):
        q1 = q + rf(-0.313, 0.313) * X + rf(-0.187, 0.187) * Y + rf(0.011, 0.149) * Z
        bead(q1, rf(0.007, 0.014), w, gold)
# A sculpted taper from brow to upper beak, ringed pupils, lower
# hinges and pendant weed trailing from the folded neck.
w = group("Neck")
arc(
    [neck, neck + 0.139 * F, head - 0.023 * Z, head],
    lambda t: 0.197 - 0.091 * t,
    w,
    skin,
    21,
    15,
)
for i in range(7):
    p = neck + 0.069 * i * F + 0.024 * i * Z
    ring(p, (0.194 - 0.012 * i) * X, (0.161 - 0.01 * i) * Z, 0.011, w, dry, 17, 5)
    for s in sides:
        q = p + 0.161 * s * X
        arc(
            [q, q + 0.093 * s * X - 0.031 * Z, q + 0.063 * s * X - 0.149 * Z],
            lambda t: 0.017 - 0.016 * t,
            w,
            tie,
            9,
            5,
        )
w = group("Head")


def face(t, v):
    y, r, z, k = profile(
        [
            (-0.086, 0.031, -0.011, 0.047),
            (0.011, 0.131, 0.009, 0.137),
            (0.117, 0.153, 0.033, 0.133),
            (0.226, 0.122, 0.013, 0.089),
            (0.309, 0.059, -0.006, 0.043),
            (0.326, 0.009, -0.039, 0.011),
        ],
        t,
    )
    a = tau * v
    return head + y * F + X * r * cos(a) + Z * (z + k * sin(a)), w, (t, v)


grid(26, 34, face, skin)
for s in sides:
    q = head + 0.137 * F + 0.144 * s * X + 0.068 * Z
    oval(q, 0.019 * X, 0.043 * F, 0.039 * Z, eye, w, 17, 11)
    ring(q, 0.046 * F, 0.042 * Z, 0.009, w, tie, 21, 6)
    bead(q + 0.017 * s * X + 0.013 * F + 0.013 * Z, 0.005, w, claw)
    arc(
        [
            q - 0.079 * F + 0.071 * Z,
            q + 0.029 * Z + 0.023 * s * X,
            q + 0.071 * F + 0.043 * Z,
        ],
        0.013,
        w,
        skin,
        11,
    )
    for i in range(6):
        p = head + 0.051 * F * i + 0.014 * Z
        arc(
            [
                p + 0.086 * Z,
                p + 0.04 * s * X + 0.117 * Z,
                p + 0.116 * s * X + 0.041 * Z,
            ],
            0.008,
            w,
            claw,
            8,
            5,
        )
    p = head + 0.294 * F + 0.039 * s * X + 0.031 * Z
    oval(p, 0.011 * X, 0.016 * Y, 0.008 * Z, eye, w, 8, 5)
w = group("Chin")
oval(head + 0.134 * F - 0.074 * Z, 0.097 * X, 0.149 * Y, 0.061 * Z, claw, w, 16, 11)
for i in range(17):
    q = head + 0.041 * F + i * 0.011 * F + 0.077 * X * sin(i * 3.56) - 0.084 * Z
    arc(
        [q, q - 0.064 * Z, q - 0.017 * F - rf(0.091, 0.166) * Z],
        lambda t: 0.006 - 0.005 * t,
        w,
        grass,
        7,
        4,
    )
for n, (a, k, b, s, j) in legs.items():
    w = group(n)
    arc(
        [a, k],
        lambda t: 0.151 - 0.029 * t,
        lambda t: mix("Root", n, ease(t / 0.819)),
        skin,
        16,
        14,
    )
    w = group(n + ".Shin")
    oval(k, 0.141 * X, 0.147 * Y, 0.116 * Z, skin, w, 14, 8)
    arc([k, b], lambda t: 0.126 - 0.023 * t, w, skin, 11, 13)
    for i in range(5):
        for l in range(6):
            t = i * 0.142 + 0.036 * (l % 2)
            r = 0.126 - 0.023 * t
            p = (
                k.lerp(b, t)
                + (X * s * cos(l * 0.531 - 1.4) + Y * j * sin(l * 0.531 - 1.4))
                * r
                * 0.859
            )
            oval(
                p,
                0.037 * X,
                0.036 * Y,
                0.052 * Z,
                claw if (l + i) % 3 == 2 else skin,
                w,
                7,
                4,
            )
    w = group(n + ".Foot")
    oval(b + 0.026 * Z, 0.127 * X, 0.129 * Y, 0.093 * Z, skin, w, 18, 12)
    oval(b - 0.029 * Z, 0.149 * X, 0.124 * Y, 0.072 * Z, skin, w, 17, 10)
    for i in range(4):
        a = i * 0.464 - 0.711
        d = X * s * cos(a) + Y * j * sin(a)
        v = d.cross(Z)
        p = b + 0.151 * d - 0.061 * Z
        oval(p, 0.039 * v, 0.082 * d, 0.04 * Z, skin, w, 11, 6)
        arc(
            [p + 0.012 * Z, p + 0.049 * d + 0.039 * Z, p + 0.091 * d - 0.019 * Z],
            lambda t: 0.025 - 0.024 * t,
            w,
            claw,
            9,
        )
for n, (p, s, j) in oars.items():
    w = group(n)
    q = p + 0.181 * s * X - 0.167 * Z
    d = V((s * 0.179, 0.116, -0.113))
    v = V((-0.116, s * 0.179, 0))
    arc(
        [p, p + 0.099 * s * X - 0.051 * Z, q],
        lambda t: 0.022 - 0.011 * t,
        w,
        dry,
        13,
        7,
    )
    bead(q, 0.028, w, tie)
    oval(q + 0.54 * d, 0.286 * v, 0.547 * d, 0.009 * Z, tie, w, 11, 6)
    for i in [-1, 0, 1]:
        arc([q, q + 0.5 * d + 0.181 * v * i, q + d], 0.004, w, grass, 9, 4)
harbor.finish("Anther Barge • Flower Sweep")
counts = dict(Idle=139, Move=48, Attack=112, Hit=33, Victory=129, Yield=103)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 112, b / 112, c / 112, d / 112)

    step = float(name == "Move")
    bloom = cue(1, 15, 21, 36)
    fold = cue(12, 34, 47, 65)
    pull = cue(27, 46, 49, 61)
    sweep = cue(47, 61, 65, 91)
    shed = cue(68, 84, 91, 109)
    hit = beat("Hit", 0, 0.189, 0.277, 0.679)
    echo = beat("Hit", 0.186, 0.557, 0.637, 0.986)
    bask = beat("Victory", 0.033, 0.384, 0.563, 0.957)
    shine = beat("Victory", 0.346, 0.641, 0.717, 0.99)
    fall = beat("Yield", 0.042, 0.873)
    close = beat("Yield", 0.471, 0.972)
    wave = sin(p)
    shift = V(
        (
            0.016 * wave
            + 0.044 * step * cos(p)
            - 0.069 * fold
            + 0.046 * pull
            + 0.061 * sweep
            + 0.093 * hit,
            0.021 * wave + 0.029 * pull - 0.539 * sweep + 0.118 * hit,
            0.011 * wave
            + 0.026 * step * cos(2 * p)
            + 0.049 * bloom
            - 0.054 * fold
            - 0.076 * sweep
            - 0.039 * hit
            + 0.056 * bask
            - 0.107 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b, s, j) in legs.items():
        phase = p + (pi if s * j < 0 else 0)
        stride = cue(39, 50, 68, 82) if s * j < 0 else cue(50, 61, 82, 96)
        target = (
            b
            + step * (0.163 * F * cos(phase) + 0.117 * Z * max(0, sin(phase)) ** 2)
            + 0.423 * F * stride
            + 0.137 * Z * sin(pi * stride)
        )
        top, bottom, slide = solve(
            a, k, b, a + shift, target, s * X + 0.134 * j * Y + 0.511 * Z
        )
        key(n, top, slide)
        key(n + ".Shin", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
    key(
        "Hull",
        Q(
            Z,
            0.047 * wave
            + 0.089 * step * cos(p)
            + 0.079 * bloom
            - 0.127 * fold
            + 0.141 * pull
            - 0.071 * sweep
            + 0.207 * hit
            - 0.163 * bask
            + 0.11 * shine,
        )
        @ Q(
            X,
            0.016 * wave
            + 0.037 * step
            - 0.053 * pull
            + 0.059 * sweep
            - 0.061 * hit
            + 0.049 * fall,
        ),
    )
    key(
        "Neck",
        Q(
            X,
            0.073 * wave
            + 0.091 * step
            - 0.288 * bloom
            + 0.129 * fold
            + 0.171 * pull
            - 0.084 * sweep
            - 0.226 * hit
            - 0.197 * bask
            + 0.281 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.081 * wave
            - 0.061 * step
            - 0.334 * fold
            + 0.217 * sweep
            + 0.287 * hit
            - 0.419 * shine
            + 0.274 * close,
        )
        @ Q(
            X,
            0.053 * wave
            - 0.097 * bloom
            + 0.131 * pull
            - 0.114 * sweep
            + 0.127 * hit
            - 0.196 * bask
            + 0.089 * fall,
        ),
    )
    key(
        "Chin",
        Q(
            X,
            0.06
            + 0.041 * wave
            + 0.021 * step
            + 0.217 * bloom
            + 0.29 * sweep
            + 0.166 * hit
            + 0.264 * shine
            + 0.093 * close,
        ),
    )
    for n, (a, i) in flowers.items():
        stop = cue(6 + 11 * i, 21 + 11 * i, 59 + 7 * i, 81 + 8 * i)
        key(
            n,
            Q(
                Y,
                0.146 * sin(p + i)
                + 0.076 * step
                + 0.166 * stop
                - 0.429 * sweep
                + 0.217 * hit
                - 0.276 * shine
                + 0.341 * fall,
            )
            @ Q(
                X,
                0.153 * bloom
                - 0.47 * stop
                + 0.218 * pull
                + 0.311 * sweep
                + 0.171 * echo
                - 0.359 * bask
                - 0.41 * close,
            ),
        )
        for s in sides:
            key(
                f"Petal.{i}.{s}",
                Q(
                    Y,
                    -s
                    * (
                        0.097 * sin(p + i)
                        + 0.113 * step
                        - 0.161 * bloom
                        + 0.984 * stop
                        + 0.116 * sweep
                        + 0.517 * hit
                        - 0.29 * bask
                        + 0.961 * fall
                    ),
                ),
            )
    for n, (q, s, j) in oars.items():
        lag = cue(44 + j, 59 + j, 62 + j, 82 + j)
        key(
            n,
            Q(
                Z,
                s
                * (
                    0.169 * sin(2 * p + j)
                    + 0.486 * step * cos(2 * p + j * 0.69)
                    + 0.267 * fold
                    + 0.911 * pull
                    - 1.661 * lag
                    + 0.209 * shed
                    + 0.571 * hit
                    - 0.617 * shine
                    + 0.493 * close
                ),
            )
            @ Q(
                Y,
                -s
                * (
                    0.233
                    + 0.159 * wave
                    + 0.229 * step
                    + 0.441 * pull
                    + 0.191 * lag
                    + 0.187 * hit
                    + 0.413 * bask
                    + 0.29 * fall
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
