"""Breathless Note • Aftertone. Blender 4.3 -- breathless_note/model.glb."""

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
rng = random.Random(612371)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Breathless Note", bpy.data.armatures.new("Hollow Abbey")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 1.174))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.126 * Z
joint("Body", root, root + 0.261 * Z, "Root")
joint("Head", root, root + 0.211 * F, "Body")
for s in sides:
    joint(f"Lip.{s}", root + 0.381 * Z, root - 0.273 * Z, "Head")
    joint(f"Feather.{s}", root + 0.11 * s * X, root + 0.29 * s * X, "Body")
joint("Curl", root - 0.361 * Z, root - 0.843 * Z, "Body")
joint("Tip", root - 0.831 * Z, root - 0.971 * Z, "Curl")
joint("Crest", root + 0.419 * Z, root + 0.751 * Z, "Body")
joint("Bud", root + 0.733 * Z, root + 0.977 * Z, "Crest")
trail = V((0.466, -0.063, 1.068))
for i in range(9):
    p = trail + X * i * 0.013
    joint(f"Echo.{i}", p, p + 0.043 * Z, "Root")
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


h.front = dark = patina("Silent nap", (0.022, 0.009, 0.023), 0.859, 0.073, 0.043)
wake = patina("Aftertone", (0.104, 0.037, 0.153), 0.478, 0.271, 0.081, 0.093)
gold = patina("Gilded breath", (0.319, 0.166, 0.071), 0.352, 0.651, 0.191)
pearl = patina("Choir pearl", (0.424, 0.181, 0.671), 0.131, 0.362, 0, 0.713)
iris = patina("Undertone", (0.016, 0.004, 0.029), 0.533, 0.169, 0.053, 0.081)
stone = patina("Echostone", (0.197, 0.124, 0.184), 0.517, 0.321, 0.231)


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


# A hollow note in an irregular column of violet felt. The two
# margins split and rejoin behind the vertically stretched mouth.
def edge(s, t):
    z, x, y, r = profile(
        [
            (2.199, -0.151, 0.046, 0.002),
            (2.094, -0.114, 0.051, 0.064),
            (1.942, 0.093 if s > 0 else -0.102, 0.139, 0.123),
            (1.766, 0.124 if s > 0 else -0.289, 0.076, 0.126),
            (1.557, 0.016 if s > 0 else -0.218, 0.112, 0.118),
            (1.372, 0.203 if s > 0 else -0.161, 0.039, 0.114),
            (1.266, 0.294 if s > 0 else -0.143, -0.026, 0.128),
            (1.102, 0.181 if s > 0 else -0.107, -0.039, 0.089),
            (0.923, 0.149 if s > 0 else -0.169, 0.044, 0.118),
            (0.812, 0.319 if s > 0 else -0.143, 0.084, 0.096),
            (0.692, 0.233 if s > 0 else -0.072, 0.016, 0.113),
            (0.542, 0.071 if s > 0 else -0.043, -0.016, 0.114),
            (0.379, -0.016, -0.073, 0.104),
            (0.262, 0.035, -0.081, 0.069),
            (0.157, 0.183, -0.029, 0.006),
        ],
        t,
    )
    return V((x, y, z)), r


def bind(s, t):
    n = f"Feather.{s}"
    if t < 0.149:
        return mix("Bud", "Crest", ease(t / 0.149))
    if t < 0.344:
        return mix("Crest", n, ease((t - 0.149) / 0.195))
    if t < 0.668:
        return group(n)
    if t < 0.844:
        return mix(n, "Curl", ease((t - 0.668) / 0.176))
    return mix("Curl", "Tip", ease((t - 0.844) / 0.156))


for s in sides:

    def thread(t, a, count=6, d=1):
        p, r = edge(s, t)
        u = tau * t * count + a
        x = (0.94 + 0.177 * sin(t * 21)) * r * sin(u)
        y = (1.291 + 0.391 * cos(t * 27) - 0.219 * cos(u)) * r * cos(u)
        n = V((x, y, 0.023 * sin(7 * u + t * 61)))
        return p + d * n

    def wool(t, v):
        r = 0.936 + 0.061 * cos(v * tau * 13 + 13 * t) + 0.036 * sin(t * 291 + 7 * v)
        return thread(t, v * tau, 0, r), bind(s, t), (v, t * 3)

    grid(79, 28, wool, dark)
    for i in range(13):
        a = tau * i / 13
        count = rf(2.741, 5.431) * s
        d = rf(0.911, 1.329)
        mat = rng.choice([dark, iris, wake, dark])
        tube(
            lambda t: thread(t, a, count, d),
            lambda t: 0.002 + 0.004 * sin(t * pi),
            lambda t: bind(s, t),
            mat,
            81,
            4,
        )
        for k in range(6):
            t = rf(0.091, 0.898)
            q = thread(t, a, count, d)
            arc(
                [q, q + 0.015 * F - 0.016 * Z, thread(t + 0.033, a, count, d)],
                0.0018,
                bind(s, t),
                mat,
                6,
                4,
            )
    for t in (
        [0.124, 0.211, 0.414, 0.628, 0.749, 0.913]
        if s > 0
        else [0.034, 0.214, 0.341, 0.571, 0.81]
    ):
        q, r = edge(s, t)
        p = q + r * (s * 0.727 * X + 0.491 * F)
        w = bind(s, t)
        for i in range(8):
            d = rf(-0.044, 0.044) * X + rf(-0.039, 0.039) * Y + rf(-0.049, 0.049) * Z
            m = rf(0.011, 0.039)
            oval(p + d, 0.921 * m * X, 0.647 * m * Y, m * Z, stone, w, 7, 5)
        ring(p, 0.047 * X, 0.061 * Z, 0.004, w, gold, 12, 5)
        for j in range(6):
            p1 = thread(t + j * 0.003, 1.171 + j * 0.197, 1, 1.227)
            bead(p1, 0.007, w, gold if j % 3 else stone)
# Fluted gold lips. The lining contracts around a violet core.
for s in sides:
    w = group(f"Lip.{s}")

    def point(t):
        z, x, y = profile(
            [
                (0.389, -0.097, 0.211),
                (0.311, -0.066 + 0.034 * s, 0.236),
                (0.123, -0.039 + 0.079 * s, 0.224),
                (-0.014, -0.009 + 0.099 * s, 0.214),
                (-0.136, -0.016 + 0.087 * s, 0.199),
                (-0.268, -0.029 + 0.034 * s, 0.196),
                (-0.379, -0.039, 0.146),
            ],
            t,
        )
        return root + z * Z + x * X + (y + 0.023 * sin(pi * t)) * F

    def ridge(t, v):
        q = point(t)
        r = 0.006 + 0.021 * sin(t * pi) ** 1.371 + 0.002 * cos(t * 166 + v * tau * 4)
        return q + r * (X * cos(v * tau) + Y * sin(v * tau)), w, (t, v)

    grid(53, 16, ridge, gold)
    for u in [0.124, 0.31, 0.73]:
        tube(lambda t: ridge(t, u)[0], 0.003, w, stone, 36, 5)
    for i in range(31):
        a = i / 31
        arc(
            [
                point(a),
                point(a) + s * 0.041 * X + 0.061 * Y + 0.016 * sin(i * 1.57) * Z,
                point(a) + s * (0.147 + 0.041 * sin(i * 0.519)) * X + 0.181 * Y,
            ],
            lambda t: 0.009 + 0.017 * t,
            w,
            iris,
            8,
            5,
        )
w = group("Head")


def yawning(t, v):
    a = tau * v
    return (
        root
        + V(
            (
                -0.038 + 0.143 * sin(a) * sin(pi * t),
                -0.084 + 0.057 * cos(a) * sin(pi * t) + 0.027 * sin(7 * t),
                0.384 - 0.774 * t,
            )
        ),
        w,
        (v, t),
    )


grid(36, 27, yawning, iris, True)
oval(root - 0.024 * X + 0.151 * F, 0.061 * X, 0.023 * Y, 0.274 * Z, dark, w, 18, 16)
for j in range(41):
    t = j / 41
    p = root + 0.381 * Z - 0.093 * X + 0.209 * F
    q = edge(-1, 0.343 * (1 - t))[0] + 0.109 * F
    q = q.lerp(p, 1 - t)
    r = 0.007 + 0.003 * cos(19 * t)
    oval(
        q,
        r * X,
        r * Y,
        0.024 * Z,
        wake if j % 5 else pearl,
        bind(-1, 0.343 * (1 - t)),
        7,
        5,
    )
oval(
    root + 0.384 * Z - 0.095 * X + 0.217 * F,
    0.021 * X,
    0.024 * Y,
    0.022 * Z,
    pearl,
    w,
    11,
    9,
)
# A pearl travels the last sound backwards. Eight fully skinned
# knots successively sample the same path, producing the aftertone.
q = edge(1, 0.448)[0]
arc(
    [q, q + 0.089 * X - 0.093 * Z, trail - 0.018 * X],
    0.004,
    lambda t: mix("Feather.1", "Echo.0", t),
    wake,
    17,
    6,
)
for i in range(9):
    w = group(f"Echo.{i}")
    p = trail + i * 0.013 * X
    r = 0.037 / (1 + i * 0.516)
    oval(p, r * X, r * Y, r * Z, pearl if i % 2 == 0 else stone, w, 13, 8)
    if i:
        post(p, p - 0.012 * X, r * 0.68, w, wake, 7)
        tube(
            lambda t: p - 0.013 * t * X,
            0.006,
            lambda t: mix(f"Echo.{i}", f"Echo.{i-1}", t),
            wake,
            5,
            5,
        )
    for j in range(11):
        d = V((rf(-1, 1), rf(-1, 1), rf(-1, 1))).normalized()
        bead(p + r * 1.46 * d, 0.004 if j % 3 else 0.007, w, stone)
h.finish("Breathless Note • Aftertone")
counts = dict(Idle=132, Move=44, Attack=114, Hit=28, Victory=117, Yield=104)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    step = float(name == "Move")
    hush = cue(0, 14, 21, 34)
    lift = cue(14, 28, 32, 44)
    peal = cue(31, 49, 51, 72)
    fold = cue(53, 74, 79, 107)
    hit = beat("Hit", 0, 0.151, 0.241, 0.753)
    echo = beat("Hit", 0.192, 0.552, 0.617, 0.991)
    hail = beat("Victory", 0.044, 0.328, 0.566, 0.917)
    joy = beat("Victory", 0.384, 0.627, 0.679, 0.991)
    bow = beat("Yield", 0.069, 0.937)
    rest = beat("Yield", 0.441, 0.979)
    wave = sin(p)
    drift = V(
        (
            0.034 * wave
            + 0.091 * step * sin(p)
            + 0.143 * hush
            - 0.111 * lift
            - 0.126 * peal
            + 0.134 * hit,
            0.033 * wave - 0.126 * step + 0.108 * lift - 0.586 * peal + 0.134 * hit,
            0.061
            + 0.033 * wave
            + 0.051 * step * cos(p)
            + 0.157 * lift
            + 0.071 * peal
            + 0.05 * hit
            + 0.075 * hail
            - 0.063 * bow,
        )
    )
    key("Root", Q(), drift)
    key(
        "Body",
        Q(
            Z,
            0.186 * wave
            + 0.211 * step * cos(p)
            - 0.366 * hush
            + 0.454 * lift
            - 0.341 * peal
            + 0.287 * hit
            + 0.593 * hail
            - 0.266 * joy,
        )
        @ Q(
            Y,
            0.073 * wave
            + 0.181 * step
            - 0.163 * hush
            + 0.211 * lift
            - 0.34 * peal
            + 0.173 * fold
            - 0.364 * hit
            - 0.412 * hail
            + 0.719 * bow,
        )
        @ Q(
            X,
            0.078 * wave
            + 0.107 * step
            - 0.264 * lift
            + 0.279 * peal
            - 0.177 * hit
            + 0.187 * echo
            + 0.246 * rest,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.079 * wave
            - 0.141 * step
            + 0.213 * hush
            - 0.379 * lift
            + 0.287 * peal
            - 0.167 * echo
            - 0.413 * hail
            + 0.187 * bow,
        ),
    )
    for s in sides:
        key(
            f"Lip.{s}",
            Q(
                Y,
                -s
                * (
                    0.034 * wave
                    + 0.034 * step
                    - 0.076 * hush
                    + 0.082 * lift
                    + 0.117 * peal
                    - 0.067 * fold
                    + 0.089 * hit
                    + 0.14 * hail
                    - 0.083 * bow
                ),
            ),
        )
        key(
            f"Feather.{s}",
            Q(
                Y,
                s
                * (
                    0.069 * wave
                    + 0.041 * step
                    + 0.089 * hush
                    - 0.131 * lift
                    + 0.133 * peal
                    + 0.247 * hit
                    - 0.213 * joy
                    + 0.107 * rest
                ),
            )
            @ Q(
                X,
                0.044 * sin(2 * p + s)
                + 0.127 * step
                - 0.126 * hush
                + 0.171 * peal
                - 0.117 * echo,
            ),
        )
    key(
        "Curl",
        Q(
            X,
            0.179 * sin(p - 0.387)
            - 0.187 * step
            + 0.311 * lift
            - 0.551 * peal
            + 0.27 * fold
            + 0.53 * hit
            - 0.396 * hail
            + 0.609 * bow,
        ),
    )
    key(
        "Tip",
        Q(
            Y,
            0.193 * sin(2 * p)
            + 0.404 * step
            - 0.453 * lift
            + 0.63 * peal
            - 0.449 * hit
            + 0.46 * joy
            + 0.419 * rest,
        ),
    )
    key(
        "Crest",
        Q(
            Y,
            0.116 * cos(p)
            + 0.111 * step
            - 0.279 * hush
            + 0.477 * peal
            + 0.191 * hit
            - 0.289 * hail
            - 0.411 * rest,
        ),
    )
    key(
        "Bud",
        Q(
            X,
            0.154 * wave
            + 0.264 * step
            - 0.314 * lift
            + 0.361 * peal
            - 0.187 * echo
            + 0.281 * joy
            + 0.44 * bow,
        ),
    )
    for i in range(9):
        # The last point to depart comes back first.
        u = min(114 * t, (1 - t) * 114 * 53 / 61)
        a = 14 + i * 1.5
        b = 31 + i * 1.5
        out = ease((u - b) / (17 - i * 0.51)) if name == "Attack" else 0
        pre = (ease((u - a) / 12) - out) if name == "Attack" else 0
        x = (
            wave * 0.076
            + 0.091 * step
            + 0.24 * pre
            - 0.292 * out
            - 0.219 * hit
            + 0.311 * hail
            - 0.163 * rest
        )
        y = (
            0.076 * wave
            - 0.134 * step
            + 0.134 * pre
            - 1.101 * out
            + 0.14 * echo
            - 0.418 * joy
        )
        z = (
            0.051 * wave
            + 0.083 * step
            + 0.359 * pre
            - 0.279 * out
            + 0.172 * hit
            + 0.291 * hail
            - 0.343 * rest
        )
        key(
            f"Echo.{i}",
            Q(
                Z,
                0.61 * wave
                + 0.284 * step
                - 0.819 * pre
                + 1.321 * out
                - 0.53 * hit
                + 0.421 * joy
                + 0.61 * bow,
            ),
            V((x, y, z)),
        )


bake(rig, tuple(counts.values()), pose)
