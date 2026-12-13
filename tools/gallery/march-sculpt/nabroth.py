"""Nabroth, Ninth Hour. Blender -- <model.glb>."""

import sys, bpy, random
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Nabroth"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(7134)
rand = rng.uniform


def hinge(n, p, parent="Body", axis=Z):
    global joint
    joint = n
    j = joints.new(n)
    j.head = p
    j.tail = p + 0.051 * axis
    if parent:
        j.parent = joints[parent]


def bind(n):
    global joint
    joint = n


def shade(c, k):
    return tuple(t * k for t in c)


def mix(c, d, k):
    return tuple(t * (1 - k) + s * k for t, s in zip(c, d))


def shell(n, m, fn, c, surf=0, flip=False, noise=0.1):
    start = len(points)
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = i / m, j / n
            p = fn(u, v)
            tint = c(u, v) if callable(c) else c
            colors.append((*shade(tint, rand(1 - noise, 1 + noise)), 1))
            points.append(p)
            if i < m and j < n:
                a = len(points) - 1
                f = (a, a + 1, a + n + 2, a + n + 1)
                faces.append(f[::-1] if flip else f)
                surfaces.append(surf)
    weights.setdefault(joint, []).extend(range(start, len(points)))


def oval(p, x, y, z, c, surf=0, n=16, m=10):
    shell(
        n,
        m,
        lambda u, v: p
        - z * cos(pi * u)
        + (cos(tau * v) * x + sin(tau * v) * y) * sin(pi * u),
        c,
        surf,
        x.cross(y).dot(z) < 0,
    )


def bead(p, r, c, surf=0, n=10):
    oval(p, r * X, r * Y, r * Z, c, surf, n, n // 2 + 1)


def pipe(fn, r, c, surf=1, m=9, n=8):
    frames = []
    for i in range(m + 1):
        u = i / m
        d = (fn(u + 0.0001) - fn(u - 0.0001)).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def sample(u, v):
        a, b = frames[round(m * u)]
        return fn(u) + (r(u) if callable(r) else r) * (
            a * cos(tau * v) + b * sin(tau * v)
        )

    shell(n, m, sample, c, surf)


def rod(a, b, r, c, surf=1, m=5, n=9):
    pipe(lambda u: a + (b - a) * u, r, c, surf, m, n)


def ring(p, a, b, r, c, m=30, n=8):
    pipe(lambda u: p + a * cos(tau * u) + b * sin(tau * u), r, c, 3, m, n)


def spline(rows, u):
    u = u * (len(rows) - 1)
    i = min(len(rows) - 2, max(0, int(u)))
    a, b, c, d = [rows[max(0, min(j, len(rows) - 1))] for j in range(i - 1, i + 3)]
    t = u - i
    return b + 0.5 * t * (
        c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))
    )


def line(ps, r, c, surf=1, m=11, n=6):
    pipe(
        lambda t: spline(ps, t),
        lambda t: r * (0.021 + 0.979 * sin(t * pi) ** 0.573),
        c,
        surf,
        m,
        n,
    )


tar = (0.018, 0.009, 0.007)
crease = (0.013, 0.006, 0.005)
fold = (0.052, 0.028, 0.021)
sweat = (0.086, 0.047, 0.029)
rose = (0.071, 0.026, 0.019)
oak = (0.347, 0.201, 0.099)
pale = (0.587, 0.399, 0.209)
amber = (0.739, 0.352, 0.059)
gold = (0.484, 0.254, 0.061)
green = (0.078, 0.122, 0.103)
brass = (0.196, 0.103, 0.036)
iron = (0.063, 0.051, 0.038)
tin = (0.229, 0.164, 0.098)
brown = (0.062, 0.034, 0.017)
linen = (0.089, 0.064, 0.037)
hemp = (0.195, 0.121, 0.062)
rope = (0.289, 0.187, 0.079)
smoke = (0.029, 0.023, 0.017)
pitch = (0.014, 0.008, 0.006)
rag = (0.066, 0.043, 0.024)
black = (0.004, 0.002, 0.001)


def fade(x, a, b):
    u = min(1, max(0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def row(p, w, h):
    return (*p, w, h)


def vary(c, spread=0.22):
    return shade(c, rand(1 - spread, 1 + spread))


def loft(rows, col, surf=1, n=36, m=19, wrinkle=0.0):
    def fn(u, v):
        x, y, z, w, d = [spline(r, u) for r in zip(*rows)]
        a = tau * v
        r = wrinkle * (
            sin(a * 13 + u * 2)
            + 0.4 * cos(a * 23 - u * 8)
            + 0.319 * sin(a * 7 + u * 11)
        )
        return V((x + (w + r) * sin(a), y - (d + r) * cos(a), z))

    shell(n, m, fn, col, surf, rows[0][2] > rows[-1][2], 0.196)
    return fn


def patina(u, v):
    return mix(
        iron, green, 0.337 + 0.276 * sin(37 * v - 3 * u) + 0.191 * cos(81 * v + 4 * u)
    )


def salt(u, v):
    return mix(
        smoke,
        linen,
        0.513 + 0.199 * sin(47 * v + 13 * u) + 0.083 * sin(121 * v + u * 11),
    )


def skin(u, v):
    return shade(
        fold, 0.682 + 0.071 * sin(u * 18 + v * 3) + 0.096 * cos(51 * v + u * 11)
    )


def vein(ps, width=0.0028, c=sweat):
    line(ps, width, c, 1, 8, 4)


def coin(p, r, n, face=True, c=gold):
    x = n.orthogonal().normalized()
    y = n.cross(x)
    oval(
        p,
        x * r,
        y * r,
        n * (0.151 * r),
        lambda u, v: shade(c, 0.691 + 0.289 * sin(7 * tau * v + u * 3)),
        3,
        12,
        5,
    )
    ring(p + n * (0.093 * r), x * (0.849 * r), y * (0.849 * r), 0.071 * r, c, 14, 4)
    if face:
        p += n * 0.144 * r
        line(
            [p - 0.4 * r * x, p + 0.1 * r * y, p + 0.41 * r * x],
            r * 0.13,
            brass,
            3,
            3,
            4,
        )
        line(
            [p - 0.51 * r * y, p + 0.15 * r * x, p + 0.52 * r * y], r * 0.12, c, 3, 3, 4
        )


def cable(fn, r, m=30, c=hemp):
    pipe(
        fn,
        r,
        lambda u, v: shade(c, 0.842 + 0.282 * cos(v * tau * 3 - 116 * u)),
        0,
        m,
        9,
    )
    for i in range(3):

        def thread(t):
            d = (fn(t + 0.001) - fn(t - 0.001)).normalized()
            a = tau * (12 * t + i / 3)
            x = d.cross(Z if abs(d.z) < 0.8 else X).normalized()
            return fn(t) + r * 0.856 * (x * cos(a) + d.cross(x) * sin(a))

        pipe(thread, r * 0.269, vary(c), 0, m * 2, 4)


root = V((0, 0, 1.172))
spine = V((0, -0.031, 1.436))
head = V((0, -0.181, 2.234))
hinge("Body", root, None)
hinge("Spine", spine)
hinge("Head", head, "Spine")


# The ferryman has two full purses of buried fares under his cheeks.
def at(x, y, z):
    return head + V((x, y, z))


skull = loft(
    [
        row(at(0, 0.03, -0.245), 0.006, 0.008),
        row(at(0, 0.017, -0.167), 0.251, 0.252),
        row(at(0, 0.009, -0.041), 0.273, 0.25),
        row(at(0, 0.018, 0.081), 0.248, 0.229),
        row(at(0, 0.009, 0.167), 0.224, 0.207),
        row(at(-0.008, 0.024, 0.229), 0.166, 0.161),
        row(at(-0.01, 0.028, 0.258), 0.09, 0.092),
        row(at(-0.011, 0.034, 0.269), 0.005, 0.005),
    ],
    skin,
    1,
    60,
    38,
    0.0021,
)
for i in range(6):

    def browline(t):
        v = 0.872 + 0.256 * t
        return skull(
            0.53 + 0.034 * i + 0.032 * cos((t - 0.5) * pi) + 0.011 * sin(i + 14 * t), v
        )

    pipe(browline, lambda t: 0.0027 * sin(pi * t) ** 0.58, tar, 1, 22, 4)
    pipe(
        lambda t: browline(t) + Z * 0.0041,
        lambda t: 0.0035 * sin(pi * t) ** 0.54,
        fold,
        1,
        22,
        5,
    )
for s in (-1, 1):
    cheek = at(s * 0.209, -0.132, -0.036)

    def plump(u, v):
        a = tau * v
        d = sin(pi * u)
        pad = 0.006 * cos(16 * a + 7 * u) + 0.003 * sin(13 * pi * u + 6 * a)
        return cheek + V(
            (
                (0.127 + pad) * sin(a) * d + s * 0.025 * cos(pi * u),
                -(0.168 + pad) * cos(a) * d,
                -0.176 * cos(pi * u),
            )
        )

    shell(
        39,
        24,
        plump,
        lambda u, v: shade(fold, 0.604 + 0.335 * sin(pi * u) + 0.093 * sin(16 * v)),
        1,
        noise=0.277,
    )
    for i in range(4):
        for j in range(5):
            u = 0.221 + i * 0.177 + rand(-0.033, 0.032)
            v = s * (-0.019 + 0.066 * j + 0.037 * (i % 2) + rand(-0.019, 0.018))
            p = plump(u, v)
            d = (p - cheek).normalized()
            r = rand(0.026, 0.036)
            pos = p + 0.0018 * d
            coin(
                pos,
                r,
                d,
                (i + j) % 3 == 0,
                vary(brass if (i + j) % 4 == 2 else gold, 0.463),
            )
            x = d.orthogonal().normalized()
            y = d.cross(x)
            line(
                [
                    pos + 0.94 * r * (x * cos(a) + y * sin(a)) + d * 0.003
                    for a in (0, 0.891, 1.681, 2.598, 3.442, 4.634)
                ],
                0.0046,
                fold,
                1,
                12,
                5,
            )
    # Eye sockets sit between raised malar rolls and beetling brows.
    p = at(0.087 * s, -0.222, 0.103)
    axis = Q(Y, 0.251 * s)
    oval(p, axis @ X * 0.064, Y * 0.03, axis @ Z * 0.036, crease, 1, 21)
    eye = p - Y * 0.022
    oval(eye, axis @ X * 0.033, Y * 0.019, axis @ Z * 0.013, brass, 2, 17)
    bead(eye - Y * 0.013 + Z * 0.003, 0.011, amber, 2, 13)
    bead(eye - Y * 0.021 + Z * 0.003, 0.0061, black, 2)
    bead(eye - Y * 0.026 + Z * 0.007 - X * 0.002, 0.0025, pale, 2, 7)
    for i in range(3):
        line(
            [
                p + V((s * x, -0.027 - y, -0.011 - 0.008 * i + z))
                for x, y, z in [
                    (-0.046, -0.011, 0.013),
                    (-0.02, 0.003, -0.004),
                    (0.014, 0.003, -0.006),
                    (0.047, -0.011, 0.002),
                    (0.086, -0.044, 0.006),
                ]
            ],
            0.007 - 0.001 * i,
            fold if i % 2 == 0 else tar,
            1,
            17,
        )
    ridgepts = [
        at(s * x, y, z)
        for x, y, z in [
            (0.008, -0.208, 0.187),
            (0.039, -0.232, 0.149),
            (0.076, -0.234, 0.149),
            (0.124, -0.216, 0.153),
            (0.17, -0.171, 0.131),
            (0.192, -0.126, 0.097),
        ]
    ]
    line(ridgepts, 0.041, fold, 1, 26, 12)
    for i in range(3):
        vein([q + V((0, -0.033 + 0.003 * i, 0.011 * i)) for q in ridgepts], 0.0052, tar)
    oval(at(0.141 * s, -0.21, 0.044), X * 0.093, Y * 0.059, Z * 0.049, skin, 1, 22)
    ear = at(0.247 * s, 0.003, 0.041)
    oval(ear, X * 0.051, Y * 0.052, Z * 0.079, skin, 1, 19)
    oval(ear + X * 0.029 * s - Y * 0.024, X * 0.024, Y * 0.032, Z * 0.051, rose, 1)
    line(
        [
            ear + V((s * 0.039, 0.043 * cos(a) - 0.016, 0.064 * sin(a)))
            for a in (-1, -0.07, 0.871, 1.831, 2.655, 3.74, 4.683)
        ],
        0.012,
        fold,
        1,
        18,
    )
    vein(
        [
            ear + V((s * 0.05, -0.029, -0.04)),
            ear + X * s * 0.05 - Y * 0.014,
            ear + V((s * 0.046, -0.032, 0.041)),
        ],
        0.009,
    )
    for i in range(9):
        u = 0.034 + 0.011 * i
        line(
            [
                plump(0.29 + 0.382 * t, s * (0.323 + u + 0.018 * cos(t * 8)))
                for t in (0, 0.2, 0.4, 0.6, 0.8, 1)
            ],
            rand(0.0016, 0.004),
            vary(fold),
            1,
            13,
            4,
        )
    for i in range(41):
        a = s * (0.173 + 0.286 * rand(0, 1))
        p = skull(rand(0.621, 0.891), a)
        q = skull(0.557, a) + V((s * 0.031, 0.021, 0.011))
        d = at(s * rand(0.271, 0.359), rand(0.044, 0.186), rand(-0.144, 0.013))
        path = [
            p,
            p.lerp(q, 0.46) + Z * rand(0.022, 0.046),
            q,
            d + V((s * 0.028, 0, 0.059)),
            d,
            d + V((s * 0.046, 0.041, -rand(0.079, 0.248))),
        ]
        line(path, rand(0.0016, 0.0074), vary(pitch, 0.57), 0, 22, 5)
        if i % 2:
            line(
                [p + V((0.009 * s, 0.009, 0.009)) for p in path], 0.0017, iron, 0, 19, 4
            )
# A squashed, flaring nose with a puckered upper lip.
loft(
    [
        row(at(0, -0.204, 0.159), 0.022, 0.026),
        row(at(0.002, -0.225, 0.127), 0.039, 0.05),
        row(at(0, -0.255, 0.096), 0.052, 0.065),
        row(at(-0.004, -0.295, 0.068), 0.084, 0.081),
        row(at(0.002, -0.314, 0.043), 0.063, 0.061),
        row(at(0.002, -0.323, 0.018), 0.023, 0.024),
    ],
    skin,
    1,
    34,
    23,
    0.0018,
)
for i in range(3):
    vein(
        [
            at(x, -0.353 + 0.026 * i + 0.034 * (x / 0.05) ** 2, 0.084 + 0.012 * i)
            for x in (-0.05, -0.035, 0, 0.028, 0.05)
        ],
        0.0044,
        tar,
    )
for s in (-1, 1):
    oval(at(s * 0.069, -0.29, 0.054), X * 0.045, Y * 0.059, Z * 0.034, skin, 1)
    oval(
        at(s * 0.058, -0.352, 0.043),
        X * 0.025 + Z * 0.004 * s,
        Y * 0.012,
        Z * 0.013,
        black,
        1,
    )
    line(
        [
            at(s * x, y, z)
            for x, y, z in [
                (0.079, -0.334, 0.037),
                (0.104, -0.294, 0.039),
                (0.129, -0.253, 0.001),
                (0.144, -0.242, -0.028),
                (0.158, -0.231, -0.085),
            ]
        ],
        0.0093,
        tar,
        1,
        15,
    )
    line(
        [
            at(s * x, y, z)
            for x, y, z in [
                (0.084, -0.329, 0.032),
                (0.12, -0.28, 0.021),
                (0.15, -0.252, -0.025),
                (0.157, -0.238, -0.067),
            ]
        ],
        0.013,
        sweat,
        1,
        18,
    )


# Uneven oak pegs and tooth sockets between two swelling lips.
def smile(t):
    return at(
        0.3 * (t - 0.5),
        -0.292 + 0.217 * (t - 0.5) ** 2,
        -0.069 + 0.259 * (t - 0.5) ** 2 + 0.009 * sin(t * 5),
    )


oval(at(0, -0.223, -0.026), X * 0.158, Y * 0.055, Z * 0.093, black, 1, 31)
for bottom in [False, True]:
    if bottom:
        hinge("Chin", at(0.0, -0.086, -0.082), "Head")
        oval(at(0, -0.099, -0.164), X * 0.193, Y * 0.157, Z * 0.107, skin, 1, 31)
        for i in range(2):
            oval(
                at((i - 0.5) * 0.076, -0.232, -0.166),
                X * 0.086,
                Y * 0.047,
                Z * 0.069,
                skin,
                1,
                18,
            )
        line(
            [
                at(0.227 * sin(a), -0.234 * cos(a), -0.194 - 0.031 * cos(a))
                for a in (-1.56, -1.13, -0.7, -0.35, 0, 0.35, 0.7, 1.13, 1.56)
            ],
            0.037,
            fold,
            1,
            28,
            9,
        )
    s = 1 if bottom else -1
    for i in range(8):
        t = (i + 0.571 + 0.209 * bottom) / 8.38
        p = smile(t) + V(
            (0, -bottom * 0.011, 0.016 - 0.019 * s + 0.008 * sin(17 * i + bottom))
        )
        w = rand(0.013, 0.019)
        h = rand(0.017, 0.025)

        def plug(u, v):
            a = tau * v

            def flat(x):
                return abs(x) ** 0.546 * (1 if x > 0 else -1)

            return p + Q(Z, (t - 0.5) * 0.614) @ Q(Y, randangle) @ V(
                (
                    w * flat(sin(a)) * sin(pi * u) ** 0.266,
                    -0.018 * flat(cos(a)) * sin(pi * u) ** 0.266,
                    h * cos(pi * u) + s * 0.008 * u,
                )
            )

        randangle = rand(-0.17, 0.17)
        shell(
            10,
            9,
            plug,
            lambda u, v: shade(
                oak, 0.577 + 0.47 * sin(pi * u) + 0.198 * sin(39 * v + i)
            ),
            1,
            True,
            0.231,
        )
    pipe(
        lambda t: smile(t) + Z * (0.023 - s * 0.043),
        lambda t: 0.008 + 0.017 * sin(pi * t),
        rose,
        1,
        31,
        11,
    )
    for i in range(12):
        t = 0.03 + 0.942 * i / 12
        p = smile(t) + Z * (0.023 - s * 0.046) - Y * 0.018
        vein([p + Z * 0.011, p, p - Z * 0.011], 0.0015, tar)
    line(
        [
            smile(t) + V((0, -0.014, 0.024 - s * 0.049))
            for t in (0, 0.157, 0.311, 0.5, 0.682, 0.893, 1)
        ],
        0.007,
        fold,
        1,
        21,
    )
p = smile(0.603) - Y * 0.046 - Z * 0.02
for j in range(5):
    hinge("Fare." + str(j), p, "Chin" if j == 0 else "Fare." + str(j - 1))
    d = V((0.014 * sin(j * 2), -0.02 if j < 2 else -0.007, -0.049))
    coin(
        p + 0.5 * d, 0.024, Q(X, 0.236 + 0.648 * cos(j)) @ Q(Z, j * 0.683) @ (-Y), True
    )
    rod(p, p + d, 0.0016, brass, 3, 2, 4)
    p += d
# Oil-dark jaw folds, scattered old pox scars and threads breaking off the crown.
bind("Chin")
for j in range(5):
    line(
        [
            at(
                0.144 * sin(a),
                -0.182 - 0.093 * cos(a) + 0.004 * cos(16 * a + j),
                -0.139 - 0.016 * j + 0.015 * sin(3 * a + j),
            )
            for a in (
                -1.351,
                -1.04,
                -0.73,
                -0.47,
                -0.18,
                0.1,
                0.411,
                0.723,
                0.976,
                1.363,
            )
        ],
        0.0082 if j % 2 else 0.0061,
        fold if j % 2 else tar,
        1,
        28,
        6,
    )
bind("Head")
for j in range(62):
    v = rand(-0.16, 0.16)
    u = rand(0.741, 0.947)
    p = skull(u, v)
    bead(p, rand(0.0012, 0.0043), vary(tar if j % 3 else fold), 1, 6)
for j in range(53):
    u = rand(0.67, 0.958)
    a = rand(0.227, 0.788)
    d = rand(-0.083, 0.056)
    path = [
        skull(u * (1 - 0.84 * t), a + d * t)
        + Y * (0.043 * t + 0.009 * sin(14 * t + j))
        - Z * 0.092 * t**3
        + X * 0.018 * sin(12 * t + j)
        for t in (0, 0.14, 0.29, 0.47, 0.59, 0.76, 0.89, 1)
    ]
    line(path, rand(0.0017, 0.0076), vary(pitch if j % 6 else brown, 0.521), 0, 19, 4)
for s in (-1, 1):
    for j in range(21):
        p = at(
            s * rand(0.137, 0.173),
            -0.171 + rand(-0.013, 0.019),
            -0.087 + rand(-0.034, 0.036),
        )
        line(
            [
                p,
                p - Y * 0.073 + X * 0.013 * s,
                p - Y * 0.103 + Z * 0.076,
                p - Y * 0.096 + Z * 0.123 + X * 0.018 * s,
            ],
            rand(0.0011, 0.0036),
            vary(rose),
            1,
            13,
            4,
        )
bind("Spine")
for j in range(3):
    oval(
        V((0, -0.066, 1.937 + 0.047 * j)),
        (0.357 - 0.029 * j) * X,
        (0.321 - 0.014 * j) * Y,
        0.107 * Z,
        skin,
        1,
        29,
    )


def habit(u, v):
    a = tau * v
    z = 1.023 + 1.016 * u + 0.049 * sin(8 * a + 4 * u) * sin(pi * u)
    r = spline([0.39, 0.474, 0.493, 0.513, 0.578, 0.595, 0.496, 0.289], u)
    f = (
        0.027 * sin(39 * u + 8 * sin(a) + 2 * sin(9 * a))
        + 0.013 * sin(26 * a + 6 * u)
        + 0.016 * cos(17 * a - 7 * u)
    )
    return V(((r + f) * sin(a), -0.027 - (0.771 * r + f) * cos(a), z))


shell(78, 51, habit, salt, 0, noise=0.291)
for side in (-1, 1):
    for j in range(6):

        def foldline(t):
            u = 0.176 + j * 0.115 + 0.086 * sin(5 * t + 0.6 * j)
            return habit(u, side * (0.023 + t * 0.452))

        pipe(
            foldline,
            lambda t: 0.029 * sin(pi * t) ** 0.593,
            lambda u, v: shade(rag, 0.793 + 0.273 * sin(v * tau)),
            0,
            34,
            8,
        )
    for j in range(5):

        def cape(u, v):
            p = habit(0.949 - 0.326 * u, side * (0.076 + 0.369 * v))
            return p + V(
                (
                    side * (0.049 + 0.021 * j + 0.036 * u) * sin(v * pi),
                    0.031 - 0.021 * cos(tau * v),
                    0.018 * j
                    + 0.071 * sin(v * pi)
                    - 0.091 * u
                    + 0.021 * sin(17 * v + j + 5 * u),
                )
            )

        shell(31, 8, cape, salt, 0, side > 0, 0.236)
        line([cape(0.991, t / 12) for t in range(13)], 0.009, hemp, 0, 28)

    # A broad brace rises from each shoulder to the prow socket.
    def harness(t):
        return V(
            (
                side * (0.394 - 0.209 * t),
                0.151 - 0.627 * t,
                2.061 - 0.513 * t * t + 0.069 * sin(t * pi),
            )
        )

    pipe(harness, 0.04, brown, 0, 27)
    for k in (-1, 1):
        pipe(lambda t: harness(t) + X * 0.032 * k + Z * 0.024, 0.008, hemp, 0, 29, 5)
# Two layers of cracked canvas keep their folds all the way around the shoulders.
for j in range(2):

    def mantle(u, v):
        a = (v - 0.5) * 3.47
        r = 0.535 + 0.059 * u + 0.009 * cos(19 * a) + 0.016 * j
        return V(
            (
                r * sin(a),
                0.864 * r * cos(a) + 0.019,
                2.072
                + 0.042 * j
                - 0.435 * u
                + 0.043 * cos(13 * a + 7 * u)
                + 0.021 * sin(37 * a + 3 * u)
                + 0.041 * cos(a),
            )
        )

    shell(67, 19, mantle, salt, 0, False, 0.313)
    for k in range(3):
        pipe(lambda t: mantle(0.743 + 0.101 * k, t), 0.008, rag, 0, 68, 5)
    for i in range(27):
        p = mantle(1, i / 26)
        line(
            [p + 0.031 * Z, p, p - Z * rand(0.029, 0.119) + Y * 0.029],
            0.009,
            linen,
            0,
            6,
            4,
        )
    pipe(lambda t: mantle(0, t), 0.013, brown, 0, 54, 6)
    shell(
        67,
        6,
        lambda u, v: mantle(0, v).lerp(V((0, 0.024, 1.91)), u),
        rag,
        0,
        False,
        0.24,
    )
for s in (-1, 1):

    def strap(t):
        return V(
            (
                s * (0.317 - 0.561 * t),
                0.408 + 0.139 * sin(pi * t) + 0.018 * s,
                2.109 - 0.667 * t,
            )
        )

    pipe(strap, 0.038, brown, 0, 26, 10)
    for i in range(7):
        bead(strap(0.091 + 0.125 * i) + Y * 0.034, 0.012, brass, 3, 7)
# The breastplate is an iron prow with an arched, spiked gunwale.
hinge("Prow", V((0, -0.415, 1.779)), "Spine")


def rim(t):
    return V((0.604 * sin(t * 1.394), -0.653 + 0.405 * t * t, 1.721 + 0.539 * t * t))


def prow(u, v):
    t = v * 2 - 1
    return rim(t) + V(
        (
            -0.121 * t * u,
            0.046 * u,
            -u * (0.159 + 0.189 * (1 - abs(t))) * (1 - 0.833 * t * t),
        )
    )


shell(71, 16, prow, patina, 3, True, 0.316)
for k in (0, 0.195, 0.79, 1):
    pipe(lambda t: prow(k, t), 0.014 if k in (0, 1) else 0.0049, brass, 3, 56, 6)
for j in range(24):
    p = prow(0.567, (j + 0.5) / 24)
    bead(p - Y * 0.011, 0.013, brass, 3, 7)
for s in (-1, 1):
    for i in range(7):
        p = rim(s * (0.576 + 0.064 * i))
        d = V((s * (0.038 + 0.012 * i), -0.015, 0.071 - 0.014 * i))
        pipe(lambda t: p + t * d, lambda t: 0.027 * (1 - t) ** 1.26, iron, 3, 6, 7)
        bead(p, 0.027, brass, 3, 8)
    for i in range(6):
        p = prow(0.4, 0.5 + s * (0.044 + i * 0.035)) - Y * 0.007
        line(
            [
                p + V((s * x, -0.008, z))
                for x, z in [(-0.016, 0.024), (0, -0.014), (0.021, 0.031)]
            ],
            0.0054,
            gold,
            3,
            6,
            4,
        )
nose = V((0, -0.924, 1.302))
for s in (-1, 1):

    def keel(u, v):
        a = prow(0.042, 0.5 + s * 0.147 * v)
        return a.lerp(nose + V((s * 0.082 * v, 0.162 * v, 0.176 * v)), u)

    shell(9, 11, keel, patina, 3, s > 0, 0.16)
    for v in (0, 1):
        pipe(lambda t: keel(t, v), 0.011, brass, 3, 8, 6)
    pipe(lambda t: keel(1, t), 0.009, brass, 3, 8, 6)
    line(
        [
            prow(0.809, 0.5 + s * 0.203),
            V((0.181 * s, -0.517, 1.58)),
            V((0.179 * s, -0.36, 1.456)),
        ],
        0.046,
        iron,
        3,
    )
hinge("Keel", nose, "Prow")
bead(nose, 0.014, gold, 3)
bind("Body")
oval(root, 0.479 * X, 0.382 * Y, 0.296 * Z, salt, 0, 33)
for j in range(3):

    def belt(t):
        a = tau * t
        return V(
            (
                0.487 * sin(a),
                -0.029 - 0.394 * cos(a),
                1.195 + 0.049 * j + 0.043 * sin(3 * a + 0.423 * j),
            )
        )

    cable(belt, 0.038, 58)
knot = V((-0.177, -0.419, 1.245))
for i in range(3):
    ring(knot + X * 0.037 * i, Y * 0.056, Z * 0.071, 0.029, hemp)
hinge("Ties", knot, "Body")
for i in range(2):

    def tail(t):
        return knot + V(
            (
                0.076 * sin(4 * t + i) - 0.027,
                -0.086 * t + 0.021 * sin(t * 9),
                -(0.41 + 0.193 * i) * t,
            )
        )

    cable(tail, 0.028, 21)
    for j in range(12):
        p = tail(1) + V((rand(-0.015, 0.016), rand(-0.015, 0.016), 0.013))
        line(
            [
                p,
                p + X * 0.012 - Z * 0.051,
                p + V((rand(-0.029, 0.023), 0, rand(-0.114, -0.051))),
            ],
            0.005,
            hemp,
            0,
            7,
            4,
        )
for s in (-1, 1):
    p = V((0.354 * s, -0.317, 1.241))
    hinge("Chain." + str(s), p, "Body")
    for j in range(6):
        ring(
            p - Z * j * 0.055,
            0.031 * (X if j % 2 else Y),
            Z * 0.045,
            0.009,
            brass,
            12,
            5,
        )
    if s > 0:
        ring(p - Z * 0.381, X * 0.094, Z * 0.106, 0.021, iron, 21, 7)
    else:
        coin(p - Z * 0.331, 0.059, -Y)
    for rear in (False, True):
        n = ("Back." if rear else "Hem.") + str(s)
        hinge(n, V((0.225 * s, 0.0, 1.138)), "Body")

        def skirt(u, v):
            a = s * ((1.387 if rear else 0.017) + 1.746 * v + u * 0.187)
            z = 1.204 - u * (
                0.743
                + 0.058 * rear
                + 0.066 * sin(a * 7)
                + 0.061 * sin(18 * a)
                + 0.023 * sin(71 * a)
            )
            f = 0.047 * cos(17 * a + 1.419 * u) + 0.021 * sin(33 * a + u * 6)
            return V(
                ((0.451 + 0.179 * u + f) * sin(a), (0.419 + 0.084 * u + f) * -cos(a), z)
            )

        shell(48, 25, skirt, salt, 0, s > 0, 0.357)
        pipe(lambda t: skirt(0.953, t), 0.005, linen, 0, 46, 5)
        for j in range(19):
            v = (j + 0.5) / 19
            p = skirt(1, v)
            line(
                [p + 0.034 * Z, p, p - Z * rand(0.013, 0.095) + X * 0.017],
                0.006,
                vary(linen),
                0,
                5,
                4,
            )
            bead(skirt(0.89, v), 0.009, brass, 3, 6)
        for j in range(3):

            def ragged(u, v):
                k = 0.03 + 0.337 * j + 0.317 * v
                p = skirt(u * (0.771 + 0.157 * sin(v * 12 + j)), k)
                return p + V(
                    (
                        s * 0.043 * sin(k * pi),
                        (0.063 if rear else -0.064) * sin(u * pi + 0.268),
                        0.021 * sin(34 * v + u * 3),
                    )
                )

            shell(
                26,
                17,
                ragged,
                lambda u, v: shade(rag, 0.97 + 0.339 * sin(23 * v + u)),
                0,
                s > 0,
                0.319,
            )
            for i in range(9):
                p = ragged(1, i / 9)
                line(
                    [p + 0.011 * Z, p, p - Z * rand(0.033, 0.114) + X * 0.012],
                    0.009,
                    vary(hemp),
                    0,
                    6,
                    4,
                )
legs = {}
arms = {}


def sleeve(p, q, r, w, j):
    d = q - p
    x = d.cross(X).normalized()
    y = d.normalized().cross(x)

    def cloth(u, v):
        a = tau * v
        f = (
            (r * (1 - u) + w * u)
            + 0.018 * sin(7 * a + 3 * u)
            + 0.024 * cos(25 * u + 3 * sin(4 * a))
        )
        if j == 1:
            f += 0.076 * u
        return p + u * d + f * (x * cos(a) + y * sin(a)) - Z * 0.079 * u

    shell(38, 22, cloth, salt, 0, noise=0.341)
    if j == 1:
        for i in range(9):

            def cuff(u, v):
                k = (i + v) / 9
                return cloth(0.839 + 0.163 * u, k) - Z * (
                    u * (0.066 + 0.146 * cos(i * 3) ** 2 + 0.046 * sin(12 * v))
                )

            shell(13, 7, cuff, lambda t, v: shade(salt(t, v), 1.109), 0, noise=0.251)
            for k in range(4):
                p1 = cuff(1, k / 4)
                line(
                    [p1 + 0.022 * Z, p1, p1 - Z * rand(0.023, 0.091) + X * 0.017],
                    0.006,
                    rag,
                    0,
                    6,
                    4,
                )
        shell(37, 4, lambda t, v: cloth(1, v).lerp(q, t), smoke, 0)
    pipe(lambda t: cloth(0.932, t), 0.013, hemp, 0, 32, 5)
    for i in range(4):
        pipe(
            lambda t: cloth(0.252 + i * 0.181 + 0.067 * sin(8 * t + i), t),
            0.0088,
            linen,
            0,
            31,
            5,
        )


for s in (-1, 1):
    h = str(s)
    a = V((0.234 * s, 0.004, 1.115))
    b = V((0.306 * s, -0.152, 0.627))
    c = V((0.356 * s, 0.051 * s, 0.169))
    legs[s] = a, b, c
    hinge("Thigh." + h, a, "Body")
    pipe(
        lambda t: a.lerp(b, t),
        lambda t: 0.213 - 0.032 * t + 0.009 * sin(22 * t),
        smoke,
        0,
        21,
        28,
    )
    hinge("Shin." + h, b, "Thigh." + h)
    oval(b, 0.181 * X, 0.177 * Y, 0.177 * Z, salt, 0, 19)
    gaiter = loft(
        [
            row(b, 0.174, 0.19),
            row(b.lerp(c, 0.316), 0.167, 0.175),
            row(b.lerp(c, 0.76), 0.136, 0.148),
            row(c, 0.138, 0.144),
        ],
        lambda u, v: shade(brown, 0.714 + 0.216 * sin(25 * v + 12 * u)),
        1,
        38,
        22,
        0.009,
    )
    for i in range(6):
        pipe(
            lambda t: gaiter(0.149 + i * 0.133 + 0.042 * sin(12 * t + 3 * i), t),
            0.017,
            tar if i % 2 else brown,
            1,
            31,
            5,
        )
    hinge("Foot." + h, c, "Shin." + h)
    q = Q(Z, s * 0.255)

    def boot(u, v):
        w, d, y, z = [
            spline(vals, u)
            for vals in zip(
                (0.01, 0.023, -0.096, 0.011),
                (0.15, 0.287, -0.096, 0.0),
                (0.158, 0.295, -0.096, 0.047),
                (0.156, 0.281, -0.089, 0.101),
                (0.15, 0.221, -0.057, 0.161),
                (0.138, 0.148, 0.001, 0.217),
                (0.149, 0.154, 0, 0.267),
            )
        ]
        return c + q @ V((w * sin(tau * v), y - d * cos(tau * v), z - 0.169))

    shell(
        36,
        18,
        boot,
        lambda u, v: shade(brown, 0.441 + 0.32 * u + 0.124 * sin(tau * v * 4)),
        1,
        noise=0.2,
    )
    for j in (0.35, 0.423, 0.784, 0.947):
        pipe(lambda t: boot(j, t), 0.0117, iron if j == 0.423 else tar, 1, 35, 6)
    for j in range(21):
        line(
            [boot(0.39, (j + t) / 21) for t in (0.011, 0.344, 0.705)],
            0.0046,
            linen,
            0,
            4,
            4,
        )
    for j in range(3):
        line(
            [
                boot(0.654 + j * 0.074 + 0.021 * sin(t * 8), t)
                for t in (-0.211, -0.134, -0.051, 0, 0.085, 0.151, 0.19)
            ],
            0.014,
            brown,
        )
    a = V((s * 0.501, -0.027, 1.933))
    b = V((s * 0.703, -0.203, 1.512))
    c = V((-0.728, -0.446, 1.861) if s < 0 else (0.743, -0.631, 1.523))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, 0.216 * X, 0.254 * Y, 0.186 * Z, salt, 0, 24)
    sleeve(a, b, 0.19, 0.161, 0)
    hinge("Forearm." + h, b, "Sleeve." + h)
    oval(b, 0.177 * X, 0.188 * Y, 0.192 * Z, salt, 0, 16)
    sleeve(b, b.lerp(c, 0.756), 0.165, 0.12, 1)
    pipe(
        lambda t: b.lerp(c, t),
        lambda t: 0.142 - 0.044 * t + 0.014 * sin(15 * t),
        skin,
        1,
        18,
        24,
    )
    hinge("Hand." + h, c, "Forearm." + h)
    oval(c, 0.113 * X, 0.127 * Y, 0.116 * Z, skin, 1, 23)
    palm = c + V((0.007, -0.096, 0.018))
    oval(palm, 0.144 * X, 0.14 * Y, 0.084 * Z if s > 0 else 0.149 * Z, skin, 1, 27)
    if s > 0:
        for j in range(3):
            line(
                [
                    palm
                    + V(
                        (
                            x,
                            -0.026 * j + 0.013 * cos(x * 21),
                            0.083 - 0.028 * (x / 0.099) ** 2,
                        )
                    )
                    for x in (-0.103, -0.041, 0.01, 0.066, 0.106)
                ],
                0.004,
                crease,
                1,
                11,
            )
        coin(palm + 0.086 * Z, 0.051, Z, True)
        for j in range(5):
            x = (j - 1.5) * 0.057
            kn = (
                palm + V((x, -0.074, 0.007))
                if j < 4
                else palm + V((-0.088, 0.016, 0.044))
            )
            hinge("Finger." + str(j), kn, "Hand.1")
            d = (
                V((x * 0.39, -0.103 + 0.013 * abs(j - 1), 0.021 + 0.011 * (j - 1)))
                if j < 4
                else V((-0.087, -0.038, 0.038))
            )
            t = kn + d
            pipe(
                lambda u: kn + d * u,
                lambda u: 0.038 - 0.007 * u + 0.004 * cos(7 * u),
                skin,
                1,
                12,
                11,
            )
            bead(kn, 0.04, fold, 1, 14)
            hinge("Distal." + str(j), t, "Finger." + str(j))
            bead(t, 0.034, skin, 1, 13)
            end = (
                t + V((x * 0.134, -0.067 + 0.007 * abs(j - 1), 0.064))
                if j < 4
                else t + V((-0.024, -0.059, 0.051))
            )
            pipe(
                lambda u: t.lerp(end, u),
                lambda u: 0.034 - 0.009 * u + 0.002 * sin(7 * u),
                skin,
                1,
                11,
                11,
            )
            bead(end, 0.026, fold, 1, 12)
            oval(
                end + V((0, -0.017, -0.008)),
                0.019 * X,
                Y * 0.011 + Z * 0.007,
                Z * 0.018 - Y * 0.014,
                linen,
                1,
                11,
            )
            vein([t + V((x, 0.022, -0.012)) for x in (-0.026, 0, 0.026)], 0.004)
    else:
        pole = V((-0.687, -0.624, 1.881))
        for j in range(4):
            z = 0.097 - 0.062 * j
            path = [
                pole + V((x, y, z + 0.011 * sin(k * 2 + j)))
                for k, (x, y) in enumerate(
                    [
                        (-0.105, 0.076),
                        (-0.094, -0.016),
                        (-0.065, -0.074),
                        (0.011, -0.085),
                        (0.058, -0.06),
                    ]
                )
            ]
            pipe(
                lambda u: spline(path, u),
                lambda u: 0.036 - 0.008 * u + 0.002 * sin(15 * u),
                skin,
                1,
                18,
                12,
            )
            bead(path[-1], 0.028, fold, 1, 11)
            oval(path[-1] - Y * 0.018, X * 0.026, Y * 0.012, Z * 0.018, linen, 1, 12)
            for v in (0.27, 0.51, 0.771):
                p = spline(path, v)
                d = V((p.x - pole.x, p.y - pole.y, 0)).normalized()
                vein(
                    [
                        p + d * 0.027 - Z * 0.017,
                        p + d * 0.033,
                        p + d * 0.027 + Z * 0.017,
                    ],
                    0.0036,
                    tar,
                )
        path = [
            palm + X * 0.077,
            pole + V((0.104, 0.068, 0.104)),
            pole + V((0.094, -0.006, 0.071)),
            pole + V((0.068, -0.046, 0.023)),
        ]
        pipe(lambda u: spline(path, u), lambda u: 0.057 - 0.022 * u, skin, 1, 17, 13)
        bead(path[-1], 0.037, fold, 1, 14)
        hinge("Pole", pole, "Hand.-1")
        base = pole - Z * 1.873

        def shaft(t):
            return base + Z * (2.591 * t)

        def spar(u, v):
            r = (
                0.051
                + 0.005 * sin(18 * v * tau + u * 7)
                + 0.014 * u**7
                + 0.018 * (1 - u) ** 8
            )
            return shaft(u) + V((r * cos(tau * v), r * sin(tau * v), 0))

        shell(
            36,
            27,
            spar,
            lambda u, v: shade(brown, 1.108 + 0.447 * cos(v * 83 + u * 6)),
            1,
            noise=0.262,
        )
        for j in range(9):
            line(
                [
                    spar(u, j / 9 + 0.009 * sin(9 * u + j))
                    for u in (0, 0.16, 0.35, 0.539, 0.702, 0.901, 1)
                ],
                0.005,
                vary(hemp),
                0,
                27,
                4,
            )
        for u in (0, 1):
            oval(shaft(u), X * 0.067, Y * 0.067, Z * 0.005, iron, 3)
        for u in (0.011, 0.04, 0.595, 0.851, 0.931, 0.981):
            ring(shaft(u), 0.064 * X, 0.064 * Y, 0.013, brass)
            ring(shaft(u) + Z * 0.022, 0.064 * X, 0.064 * Y, 0.009, hemp)
        hinge("Heel", base, "Pole")
        bead(base, 0.006, iron, 3, 7)
bind("Pole")
cable(
    lambda t: shaft(0.83)
    + V((0.071 * cos(4 * tau * t), 0.071 * sin(4 * tau * t), 0.108 * t)),
    0.017,
    56,
)
for j in range(7):
    p = shaft(0.859) - X * 0.07 - Y * 0.015
    line(
        [
            p,
            p + V((-0.033, -0.015, 0.014)),
            p + V((-0.041, -0.021, -0.064)),
            p + V((rand(-0.072, -0.033), rand(-0.027, 0.017), rand(-0.182, -0.098))),
        ],
        rand(0.003, 0.0084),
        vary(hemp),
        0,
        12,
        4,
    )
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Lower crossing")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Waterlogged wool", 0.036, 0.746),
    ("Hide", 0.023, 0.437),
    ("Vitreous", 0.116, 0.149),
    ("Verdigris", 0.674, 0.459),
]:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    paint = tree.nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Patina"
    tree.links.new(paint.outputs["Color"], shader.inputs["Base Color"])
    mesh.materials.append(mat)
obj = bpy.data.objects.new("Nabroth · Ninth Hour", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = dict(Idle=128, Move=46, Attack=92, Hit=24, Victory=108, Yield=76)


def pose(name, t, phase, key, beat):
    def pulse(action, a, b, c, d):
        rate = counts[action]
        return beat(action, a / rate, b / rate, c / rate, d / rate)

    turn = pulse("Idle", 7, 27, 36, 63) - 0.7 * pulse("Idle", 69, 91, 99, 124)
    count = pulse("Idle", 47, 61, 82, 103) + pulse("Attack", 2, 13, 18, 29)
    gait = name == "Move"
    walk = sin(phase) * gait
    offer = pulse("Attack", 3, 14, 21, 29)
    clutch = pulse("Attack", 16, 24, 52, 69)
    lean = pulse("Attack", 15, 29, 31, 43)
    drive = pulse("Attack", 30, 47, 47, 79)
    brace = pulse("Attack", 41, 53, 58, 68)
    recover = pulse("Attack", 54, 64, 71, 84)
    impact = pulse("Attack", 47, 51, 51, 59)
    stagger = pulse("Hit", 0, 6, 7, 17)
    shake = pulse("Hit", 6, 14, 14, 24)
    rise = pulse("Victory", 0, 21, 73, 103)
    grin = pulse("Victory", 19, 46, 59, 87)
    laugh = sum(pulse("Victory", a, a + 7, a + 8, a + 16) for a in [29, 44, 60])
    drop = beat("Yield", 0.062, 0.736)
    wilt = beat("Yield", 0.351, 0.967)
    breath = sin(phase * 2) * (1 - wilt) * (1 - drive)
    q = (
        Q(
            Z,
            0.104 * turn + 0.097 * walk + 0.152 * lean - 0.141 * stagger - 0.066 * rise,
        )
        @ Q(
            X,
            0.022 * breath
            + 0.037 * count
            - 0.082 * lean
            + 0.087 * drive
            + 0.08 * impact
            - 0.201 * stagger
            + 0.089 * shake
            + 0.196 * drop,
        )
        @ Q(Y, 0.039 * walk + 0.052 * turn - 0.071 * stagger - 0.097 * wilt)
    )
    shift = V(
        (
            0.081 * drive
            + 0.046 * turn
            + 0.058 * walk
            + 0.052 * stagger
            - 0.081 * wilt,
            0.093 * lean
            - 0.75 * drive
            - 0.089 * recover
            + 0.12 * stagger
            - 0.082 * shake
            - 0.096 * drop,
            -0.022
            + 0.016 * breath
            - 0.049 * walk**2
            - 0.123 * lean
            - 0.092 * drive
            - 0.051 * brace
            - 0.026 * stagger
            - 0.085 * shake
            + 0.022 * rise
            - 0.308 * drop,
        )
    )
    key("Body", q, shift)
    sq = Q(
        Z,
        0.107 * turn
        + 0.116 * count
        - 0.184 * walk
        + 0.183 * lean
        - 0.152 * brace
        - 0.212 * stagger
        + 0.183 * shake
        - 0.149 * grin
        + 0.103 * wilt,
    ) @ Q(
        X,
        0.023 * breath
        + 0.096 * count
        - 0.092 * lean
        + 0.055 * drive
        + 0.082 * impact
        + 0.13 * shake
        - 0.114 * rise
        + 0.089 * laugh
        + 0.239 * wilt,
    )
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.187
            + 0.31 * turn
            + 0.267 * count
            + 0.093 * walk
            - 0.195 * lean
            - 0.128 * drive
            + 0.22 * stagger
            - 0.143 * shake
            - 0.166 * rise
            - 0.246 * wilt,
        )
        @ Q(
            X,
            -0.079
            + 0.021 * breath
            + 0.161 * count
            + 0.108 * offer
            + 0.106 * lean
            - 0.166 * drive
            + 0.156 * impact
            - 0.194 * stagger
            + 0.229 * shake
            - 0.276 * grin
            + 0.177 * laugh
            + 0.352 * wilt,
        )
        @ Q(Y, 0.047 * turn - 0.071 * offer + 0.144 * stagger - 0.103 * wilt),
    )
    key(
        "Chin",
        Q(
            X,
            0.061
            + 0.041 * breath
            + 0.123 * count
            + 0.193 * lean
            + 0.094 * drive
            - 0.083 * impact
            + 0.23 * stagger
            + 0.272 * grin
            + 0.264 * laugh
            - 0.091 * wilt,
        ),
    )
    for i in range(5):
        key(
            "Fare." + str(i),
            Q(
                Y,
                0.205 * sin(phase * 3 + i * 0.512) * (1 - wilt)
                - 0.081 * drive
                + 0.182 * stagger
                + 0.127 * laugh,
            )
            @ Q(
                X,
                0.072 * breath
                + 0.137 * walk
                - 0.082 * count
                - 0.274 * lean
                + 0.165 * drive
                - 0.329 * impact
                + 0.217 * recover
                - 0.225 * stagger
                + 0.21 * shake
                - 0.143 * wilt,
            ),
        )
    key(
        "Prow",
        Q(
            X,
            -0.051 * breath
            - 0.156 * lean
            - 0.50 * drive
            + 0.129 * impact
            - 0.075 * stagger
            + 0.134 * shake
            - 0.122 * rise
            - 0.082 * wilt,
        ),
    )
    key(
        "Ties",
        Q(
            Y,
            -0.147 * walk
            - 0.176 * lean
            + 0.221 * drive
            - 0.227 * stagger
            + 0.214 * wilt,
        )
        @ Q(
            X,
            -0.175 * walk
            + 0.157 * lean
            - 0.50 * drive
            - 0.179 * impact
            + 0.173 * shake
            - 0.516 * drop,
        ),
    )
    for s in (-1, 1):
        h = str(s)

        def reach(path, label, lower_label, end, goal, orientation, pole, arm=False):
            a, b, c = path
            hip = (
                root
                + shift
                + q @ (spine - root + sq @ (a - spine) if arm else a - root)
            )
            parent = q @ sq if arm else q
            axis = goal - hip
            u = b - a
            v = c - b
            d = axis.normalized()
            length = min(
                u.length + v.length - 0.002,
                max(abs(u.length - v.length) + 0.003, axis.length),
            )
            extra = V() if arm else axis - d * length
            axis = d * length
            pole = (pole - d * d.dot(pole)).normalized()
            along = (u.length_squared - v.length_squared + length * length) / (
                2 * length
            )
            k = d * along + pole * max(0, u.length_squared - along**2) ** 0.5
            upper = u.rotation_difference(k)
            lower = v.rotation_difference(axis - k)
            key(label + h, parent.inverted() @ upper, parent.inverted() @ extra)
            key(lower_label + h, upper.inverted() @ lower)
            key(end + h, lower.inverted() @ orientation)
            return lower

        lead = s == 1
        lift = max(0, s * cos(phase)) ** 2 * gait
        advance = pulse(
            "Attack",
            28 if lead else 44,
            44 if lead else 54,
            63 if lead else 55,
            78 if lead else 62,
        )
        step = (
            pulse("Attack", 28, 36, 36, 44) + pulse("Attack", 63, 69, 70, 78)
            if lead
            else pulse("Attack", 44, 49, 49, 54) + pulse("Attack", 55, 58, 58, 62)
        )
        foot = legs[s][2] + V(
            (
                s * 0.049 * (advance + drop),
                -0.297 * s * walk
                - (1.004 if lead else 0.623) * advance
                - 0.237 * s * drop,
                0.159 * lift + 0.149 * step,
            )
        )
        reach(
            legs[s],
            "Thigh.",
            "Shin.",
            "Foot.",
            foot,
            Q(X, 0.211 * lift + 0.133 * step),
            -Y + 0.297 * s * X,
        )
        key(
            "Hem." + h,
            Q(Y, s * (-0.214 * lift - 0.31 * drop - 0.144 * lean - 0.097 * stagger))
            @ Q(
                X,
                0.361 * s * walk
                - 0.374 * advance
                - 0.167 * step
                - 0.716 * drop
                + 0.129 * shake
                - 0.139 * brace,
            ),
        )
        key(
            "Back." + h,
            Q(
                X,
                0.082 * breath
                + 0.201 * s * walk
                + 0.437 * drive
                + 0.133 * stagger
                - 0.148 * shake
                + 0.71 * drop
                + 0.201 * lean,
            )
            @ Q(Y, s * (-0.13 * drive - 0.291 * drop - 0.119 * stagger)),
        )
        key(
            "Chain." + h,
            Q(
                X,
                0.16 * s * walk
                - 0.18 * drive
                - 0.156 * impact
                + 0.138 * lean
                + 0.242 * stagger
                - 0.311 * drop,
            )
            @ Q(
                Y,
                -0.184 * turn
                - 0.166 * walk
                + 0.168 * lean
                - 0.227 * impact
                + 0.113 * shake,
            ),
        )
        if not lead:
            orient = Q(
                X,
                0.062 * walk
                - 0.033 * turn
                - 0.046 * lean
                + 0.278 * drive
                + 0.081 * impact
                - 0.043 * stagger
                + 0.075 * shake
                + 0.172 * wilt,
            ) @ Q(
                Y,
                0.024 * turn
                - 0.093 * lean
                + 0.031 * drive
                - 0.124 * stagger
                - 0.037 * wilt,
            )
            heel = base + V(
                (
                    -0.041 * stagger,
                    -0.166 * walk - 0.106 * drive,
                    0.042 * lift
                    + 0.085 * rise
                    + 0.124 * laugh
                    + 0.076 * stagger
                    + 0.074 * lean
                    + 0.018 * drive
                    + 0.014 * wilt,
                )
            )
            goal = heel + orient @ (pole - base) - orient @ (pole - arms[s][2])
            reach(arms[s], "Sleeve.", "Forearm.", "Hand.", goal, orient, -X - Z, True)
        else:
            goal = (
                arms[s][2]
                + shift
                + V(
                    (
                        0.048 * turn
                        - 0.124 * count
                        - 0.058 * offer
                        + 0.062 * lean
                        + 0.114 * drive
                        + 0.191 * stagger
                        - 0.131 * grin,
                        0.166 * walk
                        + 0.039 * breath
                        - 0.273 * offer
                        + 0.371 * clutch
                        + 0.137 * drive
                        + 0.147 * stagger
                        + 0.238 * grin,
                        0.037 * breath
                        + 0.127 * walk
                        + 0.091 * count
                        + 0.041 * offer
                        + 0.28 * clutch
                        + 0.124 * drive
                        + 0.258 * stagger
                        - 0.112 * shake
                        + 0.648 * grin
                        + 0.093 * laugh,
                    )
                )
            )
            goal = goal.lerp(V((0.676, -0.624, 0.798)), drop)
            orient = (
                Q(
                    Z,
                    -0.263
                    - 0.142 * turn
                    - 0.16 * count
                    + 0.111 * walk
                    - 0.214 * offer
                    + 0.343 * drive
                    - 0.511 * grin,
                )
                @ Q(
                    Y,
                    0.071 * turn
                    + 0.093 * lean
                    - 0.58 * drive
                    + 0.392 * stagger
                    + 0.116 * wilt,
                )
                @ Q(
                    X,
                    -0.043
                    + 0.094 * breath
                    + 0.102 * walk
                    - 0.117 * count
                    + 0.281 * offer
                    - 0.39 * clutch
                    + 0.143 * brace
                    + 0.433 * stagger
                    - 0.623 * grin
                    + 0.631 * wilt,
                )
            )
            reach(
                arms[s],
                "Sleeve.",
                "Forearm.",
                "Hand.",
                goal,
                orient,
                X * 0.517 - Z,
                True,
            )
            for i in range(5):
                close = (
                    0.057 * breath
                    + 0.32 * count
                    + 0.152 * walk
                    + 0.824 * clutch
                    + 0.682 * grin
                    + 0.092 * laugh
                    - 0.109 * stagger
                    + 0.418 * shake
                    + 0.211 * wilt
                )
                key(
                    f"Finger.{i}",
                    Q(X, -close * (1 if i < 4 else 0.531))
                    @ Q(Z, (-0.064 * (i - 1.5) if i < 4 else 0.612) * close),
                )
                key(
                    f"Distal.{i}",
                    Q(X, -0.741 * close) @ Q(Z, 0.616 * close if i == 4 else 0),
                )


bake(rig, tuple(counts.values()), pose)
