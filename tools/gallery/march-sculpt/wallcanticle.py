"""Wall Canticle • Unwatched Hymn. Blender 4.3 -- wall_canticle/model.glb."""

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
rng = random.Random(592332)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Wall Canticle", bpy.data.armatures.new("Hollow Abbey")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 1.352))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.161 * Z
joint("Head", root, root + 0.237 * Z, "Root")
for s in sides:
    joint(f"Stone.{s}", root - 0.324 * X, root + 0.236 * X, "Head")
centers = []
for i, (x, z) in enumerate(
    [
        (0.076, 2.463),
        (0.113, 2.291),
        (0.171, 2.086),
        (0.207, 1.899),
        (0.266, 1.741),
        (0.306, 1.568),
        (0.318, 1.449),
        (0.293, 1.177),
        (0.261, 0.974),
        (0.218, 0.756),
        (0.157, 0.532),
        (0.069, 0.312),
    ]
):
    p = V((x, -0.183, z))
    centers.append(p)
    s = 1 if i < 7 else -1
    joint(f"Mouth.{i}", p, p + 0.092 * F, f"Stone.{s}")
    for j in sides:
        joint(f"Lip.{i}.{j}", p, p + 0.049 * j * Z, f"Mouth.{i}")
    if i in [0, 1, 2, 3, 5, 7, 8, 10]:
        joint(f"Tendril.{i}", p + 0.174 * Y, p + 0.174 * Y + 0.469 * X, f"Stone.{s}")
        joint(
            f"Hook.{i}",
            p + 0.174 * Y + 0.417 * X,
            p + 0.174 * Y + 0.614 * X,
            f"Tendril.{i}",
        )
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


h.front = slate = patina("Canticle basalt", (0.034, 0.032, 0.039), 0.667, 0.174, 0.062)
stone = patina("Scree", (0.091, 0.081, 0.072), 0.817, 0.026, 0.134)
violet = patina("Amethyst", (0.083, 0.042, 0.089), 0.327, 0.418, 0.087)
gold = patina("Gilt lips", (0.321, 0.166, 0.089), 0.312, 0.643, 0.121)
iris = patina("Iris", (0.196, 0.071, 0.123), 0.218, 0.286, 0, 0.176)
black = patina("Pupil", (0.005, 0.003, 0.008), 0.224)
bone = patina("Dentine", (0.419, 0.382, 0.334), 0.614, 0.226, 0.097)
throat = patina("Throat", (0.031, 0.017, 0.026), 0.336, 0.076, 0.031)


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


# Both halves share a stepped fault line, carved through to the rear.
# The crevice is lined with a second row of inward-facing resonators.
def fault(x):
    return 1.391 - 0.339 * x + 0.014 * sin(24 * x) + 0.009 * sin(17 * x)


def surface(s, u, v):
    a = (u - 0.5) * 0.873 - 0.037
    left, right, z, thick = profile(
        (
            [
                (0, 0, 0, 0.166),
                (0.03, 0.01, 0.156, 0.184),
                (0.039, -0.05, 0.517, 0.183),
                (0.029, -0.149, 0.867, 0.157),
                (0.067, -0.183, 1.011, 0.141),
                (0.198, -0.241, 1.136, 0.066),
                (0.347, -0.412, 1.189, 0.014),
            ]
            if s == 1
            else [
                (0, 0, 0, 0.164),
                (0.029, 0.067, 0.359, 0.186),
                (0.117, 0.018, 0.717, 0.162),
                (0.187, -0.057, 0.955, 0.132),
                (0.302, -0.122, 1.108, 0.094),
                (0.487, -0.267, 1.202, 0.026),
                (0.546, -0.304, 1.211, 0.011),
            ]
        ),
        v,
    )
    x = a + left * (1 - u) + right * u
    f = fault(a)
    z = f + (z + 0.021) * s + v * (0.151 * a + 0.038 * cos(u * 4) + 0.017 * sin(7 * u))
    x += 0.016 * sin(27 * v + 5 * u) + 0.011 * sin(41 * v - 6 * u)
    return x, z, thick


def rock(s, u, v, side):
    x, z, t = surface(s, u, v)
    k = 1 - 0.194 * (abs(u * 2 - 1) ** 17) - 0.167 * (1 - v) ** 10
    y = (
        k * t
        + 0.007 * sin(34 * u + 14 * v)
        + 0.004 * sin(107 * v + u * 21)
        + 0.009 * cos(v * 3 + 5 * u)
    ) * side
    return V((x, y, z))


for s in sides:
    w = group(f"Stone.{s}")
    for side in sides:

        def face(u, v):
            return rock(s, u, v, side), w, (u, v)

        grid(31, 47, face, slate, s * side < 0)
    for edge in [0, 1, 2, 3]:

        def rim(u, j):
            v = [(u, 0), (1, u), (1 - u, 1), (0, 1 - u)][edge]
            return rock(s, *v, -1).lerp(rock(s, *v, 1), j)

        grid(
            47 if edge % 2 else 31, 3, lambda u, j: (rim(u, j), w, (j, u)), stone, s < 0
        )
        for k in range(21):
            u = (k + 0.5) / 21
            d = rim(u + 0.013, 0) - rim(u - 0.013, 0)
            n = d.normalized().cross(Y)
            q = rim(u, rf(0.071, 0.977))
            r = rf(0.011, 0.037) if edge else rf(0.005, 0.011)
            oval(
                q,
                r * n,
                2.63 * r * Y,
                d.normalized() * r * 1.619,
                stone if k % 4 else gold,
                w,
                6,
                4,
            )
    # Veins bridge the pitted rear and curled fracture on the front.
    for side in [-1, 1]:
        for k in range(15 if side > 0 else 7):
            a = rf(0.12, 0.88)
            b = rf(0.091, 0.813)
            m = rng.choice([black, black, stone, gold])
            dots = []
            for j in range(11):
                a = min(0.977, max(0.04, a + rf(-0.044, 0.028)))
                b += rf(0.004, 0.016)
                dots.append(rock(s, a, b, side) + side * 0.002 * Y)
            arc(dots, lambda t: 0.005 * (1 - 0.816 * t), w, m, 13, 4)
            for j in range(4):
                p = rng.choice(dots)
                r = rf(0.003, 0.014)
                oval(p, X * r, Y * r * 0.616, Z * r * 1.34, stone, w, 6, 4)
    for j in range(21):
        x = rf(0.029, 0.983)
        q = rock(s, x, 0.018, 1)
        n = V((0.336, 0, 1))
        post(q + 0.017 * s * n, q - 0.037 * s * n, 0.012, w, stone, 5, 0.002)
# One narrow unbroken bridge sits beneath the split. A separate
# stone keel provides a rolling contact point on the lower corner.
w = group("Head")
for i in range(8):
    p = V((-0.313 + 0.041 * i, 0, 1.456 - 0.016 * i))
    arc([p + 0.239 * Z, p + 0.101 * Y, p - 0.229 * Z], 0.033, w, throat)
w = group("Stone.-1")
q = V((0.062, 0.009, 0.163))
oval(q, 0.073 * X, 0.069 * Y, 0.163 * Z, stone, w, 11, 11)
for k in range(6):
    oval(
        q + rf(-0.044, 0.042) * X + rf(-0.044, 0.045) * Y,
        0.032 * X,
        0.038 * Y,
        0.129 * Z,
        stone,
        w,
        8,
        6,
    )
# A blade of stone inlaid on the left repeats the larger row in miniature.
p = V((-0.187, -0.194, 1.078))
oval(p, X * 0.062, Y * 0.031, Z * 0.162, stone, w, 11, 11)
for i in [-1, 0, 1]:
    q = p + 0.036 * F + 0.067 * i * Z + 0.012 * i * X
    ring(q, 0.036 * X, 0.022 * Z, 0.005, w, gold, 14, 5)
    oval(q, 0.036 * X, 0.011 * Y, 0.021 * Z, black, w, 11, 7)
# Twelve singers share a single seam. Each mouth has independently
# weighted lips and a ribbed throat recessed into its stone socket.
for i, p in enumerate(centers):
    s = 1 if i < 7 else -1
    w = group(f"Stone.{s}")
    width = [
        0.105,
        0.111,
        0.109,
        0.098,
        0.084,
        0.063,
        0.061,
        0.099,
        0.093,
        0.103,
        0.112,
        0.092,
    ][i]
    rise = width * 0.699
    oval(p + 0.087 * Y, 1.243 * width * X, 0.141 * Y, 1.39 * rise * Z, stone, w, 19, 12)
    for j in range(15):
        a = tau * j / 15
        r = rf(0.016, 0.028)
        q = (
            p
            + 1.191 * width * X * cos(a)
            + rise * 1.17 * Z * sin(a)
            + rf(-0.019, 0.041) * Y
        )
        oval(q, r * X, 0.064 * Y, r * Z, stone, w, 7, 5)
    w = group(f"Mouth.{i}")
    q = p + 0.046 * F
    oval(q, width * X, 0.019 * F, rise * Z, black, w, 15, 11)
    for k in [0, 1]:
        ring(
            q + 0.022 * F,
            (0.476 - k * 0.211) * width * X,
            (0.461 - k * 0.211) * rise * Z,
            0.005,
            w,
            iris if not k else throat,
            15,
            5,
        )
    oval(q + 0.02 * F, width * 0.264 * X, 0.018 * F, rise * 0.274 * Z, black, w, 13, 7)
    for j in sides:
        w = group(f"Lip.{i}.{j}")

        def lip(t):
            x = t * 2 - 1
            h = (1 - x * x) * (0.777 + 0.089 * cos(2 * pi * x + i))
            return q + 0.033 * F + x * width * X + j * rise * h * Z

        tube(lip, lambda t: 0.017 + 0.006 * sin(t * pi), w, gold, 18, 7)
        tube(lambda t: lip(t) + 0.009 * F + j * 0.019 * Z, 0.006, w, stone, 18, 5)
        for k in range(6):
            a = (k + 0.88) / 6.771
            r = lip(a) - 0.009 * j * Z - 0.011 * F
            post(r, r - rf(0.014, 0.026) * j * Z, 0.004, w, bone, 6, 0.001)
            ring(lip(a), 0.024 * F, 0.024 * Z, 0.002, w, stone, 9, 4)
    if i not in [0, 1, 2, 3, 5, 7, 8, 10]:
        continue
    start = p + 0.117 * Y
    h1 = rf(0.231, 0.517)
    reach = rf(0.391, 0.649)
    sign = -1 if i < 5 else 1

    def hook(u):
        return path(
            [
                start,
                start + 0.217 * X + 0.091 * Y,
                start + reach * X + 0.141 * Y + sign * 0.089 * Z,
                start + (reach + 0.041) * X - 0.081 * Y + sign * 0.241 * Z,
                start + (reach - 0.086) * X - 0.29 * Y + sign * h1 * Z,
            ],
            u,
        )

    def coiling(t):
        return mix(f"Tendril.{i}", f"Hook.{i}", ease((t - 0.257) * 2.741))

    tube(hook, lambda t: 0.041 * (1 - t**2) + 0.002, coiling, violet, 27, 9)
    for k in range(15):
        t = k / 16 + 0.019
        d = (hook(t + 0.007) - hook(t)).normalized()
        n = d.orthogonal().normalized()
        b = d.cross(n)
        r = 0.043 * (1 - t**2)
        a = t * 54
        q = hook(t)
        ring(q, r * n, r * b, 0.004, coiling(t), throat, 10, 4)
        post(
            q,
            q + 0.071 * (n * cos(a) + b * sin(a)) + 0.019 * d,
            r * 0.415,
            coiling(t),
            stone if k % 5 else gold,
            6,
            0.001,
        )
# Only lower-corner vertices can touch the floor. Bake root height
# from this contact patch after both slab pivots have been applied.
sole = np.array(
    [
        list(v)
        for v, w in zip(h.verts, h.weights)
        if v.z < 0.37 and w == group("Stone.-1")
    ]
)
h.finish("Wall Canticle • Unwatched Hymn")
counts = dict(Idle=144, Move=52, Attack=117, Hit=36, Victory=122, Yield=104)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 117, b / 117, c / 117, d / 117)

    step = float(name == "Move")
    shush = cue(1, 16, 23, 42)
    turn = cue(17, 39, 42, 59)
    inhale = cue(29, 49, 53, 65)
    chant = cue(49, 61, 64, 94)
    hush = cue(61, 78, 88, 114)
    hit = beat("Hit", 0, 0.216, 0.239, 0.662)
    echo = beat("Hit", 0.214, 0.49, 0.613, 0.933)
    rise = beat("Victory", 0.034, 0.364, 0.592, 0.932)
    praise = beat("Victory", 0.383, 0.659, 0.741, 0.993)
    fall = beat("Yield", 0.078, 0.884)
    dark = beat("Yield", 0.398, 0.987)
    wave = sin(p)
    # Tread on the chipped point, yaw away, then lean across the
    # foundation. Each slab shares a hidden axis at the back of the cleft.
    lean = (
        Q(
            Z,
            0.039 * wave
            + 0.189 * step * cos(p)
            - 0.381 * shush
            + 0.944 * turn
            - 0.218 * chant
            - 0.371 * hit
            + 0.417 * rise
            - 0.184 * praise
            + 0.224 * fall,
        )
        @ Q(
            Y,
            0.027 * wave
            + 0.154 * step * sin(p)
            + 0.146 * turn
            - 0.116 * chant
            - 0.14 * hit
            - 0.181 * rise
            - 0.37 * fall,
        )
        @ Q(
            X,
            0.033 * sin(p * 2)
            + 0.085 * step
            - 0.144 * inhale
            + 0.403 * chant
            - 0.144 * hit
            + 0.091 * echo
            - 0.137 * rise
            + 0.471 * dark,
        )
    )
    lift = (
        0.026
        + 0.023 * wave
        + 0.061 * step
        + 0.104 * turn
        + 0.319 * inhale
        + 0.173 * chant
        + 0.186 * hit
        + 0.301 * rise
        + 0.127 * praise
        + 0.409 * fall
    )
    lower = Q(Y, 0.047 * lift)
    pivot = root - 0.324 * X
    c = np.array(pivot)
    v = (sole - c) @ np.array(lower.to_matrix()).T + c
    v = (v - np.array(root)) @ np.array(lean.to_matrix()).T + np.array(root)
    shift = V(
        (0.061 * step * wave, 0.054 * step * cos(2 * p) - 0.141 * chant, -v[:, 2].min())
    )
    # Move the split stone around the foot rather than dragging it
    # as the choir leans in and withdraws.
    shift.x += (
        0.062
        - (lean @ (pivot - root + lower @ (V((0.062, 0.009, 0)) - pivot)) + root).x
    )
    shift.y += (
        0.009
        - (lean @ (pivot - root + lower @ (V((0.062, 0.009, 0)) - pivot)) + root).y
    )
    key("Root", Q(), shift)
    key("Head", lean)
    key("Stone.-1", lower)
    key(
        "Stone.1",
        Q(Y, -lift)
        @ Q(
            X,
            0.047 * wave - 0.091 * turn + 0.142 * chant - 0.167 * hit + 0.069 * praise,
        ),
    )
    for i in range(12):
        note = cue(4 + i * 2, 21 + i * 2, 45 + i, 58 + i)
        trill = cue(41 + i, 56 + i, 63 + i, 78 + i * 2)
        hum = sin(2 * p - 0.49 * i)
        key(
            f"Mouth.{i}",
            Q(
                Z,
                0.057 * hum
                + 0.193 * note
                + 0.121 * trill
                + 0.159 * hit
                - 0.137 * rise
                + 0.167 * dark,
            ),
            F * (0.005 * hum + 0.027 * note + 0.038 * trill),
        )
        for s in sides:
            key(
                f"Lip.{i}.{s}",
                Q(
                    X,
                    s
                    * (
                        0.051 * hum
                        - 0.216 * shush
                        - 0.125 * note
                        - 0.357 * trill
                        + 0.114 * hush
                        - 0.171 * hit
                        - 0.223 * rise
                        + 0.131 * dark
                    ),
                ),
                s
                * Z
                * (
                    0.006 * hum
                    - 0.009 * step
                    - 0.016 * shush
                    - 0.017 * note
                    + 0.016 * trill
                    - 0.018 * hit
                    + 0.011 * echo
                    + 0.014 * praise
                    - 0.017 * dark
                ),
            )
        if i in [0, 1, 2, 3, 5, 7, 8, 10]:
            lag = cue(44 + i, 59 + i, 65 + i, 87 + i)
            key(
                f"Tendril.{i}",
                Q(
                    Z,
                    0.166 * hum
                    + 0.37 * step
                    - 0.319 * turn
                    + 0.164 * inhale
                    - 1.059 * lag
                    + 0.277 * hit
                    - 0.374 * rise
                    + 0.221 * dark,
                )
                @ Q(
                    Y,
                    0.162 * wave
                    - 0.273 * turn
                    + 0.112 * chant
                    - 0.179 * echo
                    + 0.183 * rise
                    + 0.342 * dark,
                ),
            )
            key(
                f"Hook.{i}",
                Q(
                    X,
                    0.244 * cos(2 * p + i)
                    + 0.241 * step
                    - 0.459 * note
                    + 0.813 * lag
                    - 0.417 * echo
                    + 0.544 * praise
                    + 0.364 * fall,
                )
                @ Q(
                    Y,
                    0.247 * hum
                    - 0.358 * shush
                    - 0.387 * lag
                    + 0.392 * rise
                    + 0.421 * dark,
                ),
            )


bake(rig, tuple(counts.values()), pose)
