"""Oris Clegg, Keeper of the hearing rope. Blender 4.3 -- model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Oris Clegg"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(6184)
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


black = (0.002, 0.001, 0.001)
soot = (0.014, 0.009, 0.006)
burn = (0.076, 0.039, 0.017)
brown = (0.13, 0.087, 0.043)
coal = (0.033, 0.027, 0.021)
bone = (0.443, 0.323, 0.187)
stone = (0.658, 0.512, 0.341)
wax = (0.786, 0.689, 0.557)
ivory = (0.931, 0.834, 0.673)
silver = (0.692, 0.664, 0.598)
gilt = (0.612, 0.356, 0.119)
brass = (0.312, 0.179, 0.067)
gold = (0.862, 0.596, 0.252)
glow = (1, 0.712, 0.266)


def chased(u, v):
    return mix(
        brass, gold, 0.56 + 0.213 * sin(v * 7 + u * 12) + 0.139 * cos(32 * v - 6 * u)
    )


def porcelain(u, v):
    return shade(wax, 0.896 + 0.073 * sin(v * 12 + u * 4) + 0.054 * cos(41 * v))


def lining(u, v):
    return shade(coal, 0.811 + 0.394 * sin(7 * v + u))


def leaf(p, d, width, n, c=gold):
    x = d.cross(n).normalized()

    def bud(u, v):
        size = (0.005 + sin(pi * u) ** 0.853) * width
        return p + d * u + size * (x * cos(tau * v) + n * (0.39 * sin(tau * v) + 0.21))

    shell(5, 6, bud, c, 3, x.cross(n).dot(d) < 0)


def lozenge(p, x, y, z, c):
    def cut(u, v):
        a = tau * v
        return p + (1 - abs(2 * u - 1)) * (x * cos(a) + y * sin(a)) + z * (2 * u - 1)

    shell(4, 2, cut, c, 3, x.cross(y).dot(z) < 0)


def medallion(p, d, r, c=gold):
    n = d.normalized()
    x = n.orthogonal().normalized()
    y = n.cross(x)
    oval(p, x * r, y * r, n * (0.19 * r), brass, 3, 12, 5)
    ring(p + 0.12 * r * n, x * 0.79 * r, y * 0.79 * r, 0.088 * r, c, 12, 4)
    bead(p + 0.161 * r * n, 0.29 * r, c, 3, 6)


root = V((0, 0.021, 1.078))
spine = V((0, -0.002, 1.253))
head = V((0, -0.061, 1.979))
hinge("Body", root, None)
hinge("Spine", spine)
hinge("Head", head, "Spine")
dark = (0.009, 0.006, 0.004)
bristle = (0.071, 0.044, 0.028)
umber = (0.042, 0.024, 0.016)
ash = (0.222, 0.171, 0.132)
putty = (0.376, 0.274, 0.201)
cream = (0.52, 0.354, 0.207)
sorrel = (0.144, 0.078, 0.043)
snout = (0.372, 0.163, 0.114)
flush = (0.234, 0.083, 0.051)
pink = (0.492, 0.229, 0.169)
bronze = (0.256, 0.145, 0.061)
brass = (0.388, 0.208, 0.079)
gilt = (0.601, 0.351, 0.161)
wine = (0.112, 0.022, 0.014)
wool = (0.048, 0.031, 0.023)
cord = (0.019, 0.012, 0.009)
straw = (0.318, 0.18, 0.083)
hide = (0.119, 0.067, 0.042)
dark = (0.013, 0.008, 0.006)


def trim(fn, r=0.0039, c=gilt, m=28):
    pipe(fn, r, c, 3, m, 5)


def strand(ps, r, c, m=14, n=5):
    pipe(
        lambda u: spline(ps, u),
        lambda u: r * (0.016 + sin(pi * (0.16 + 0.84 * u)) ** 0.741),
        c,
        0,
        m,
        n,
    )


def cloth(u, v):
    return shade(
        straw, 0.897 + 0.226 * sin(31 * v + u * 6) + 0.134 * cos(87 * v - u * 7)
    )


def nap(u, v):
    return shade(
        wool, 0.876 + 0.165 * cos(57 * v - 4 * u) + 0.219 * sin(27 * v + 4 * u)
    )


def stipple(u, v):
    return shade(
        bristle, 0.956 + 0.326 * sin(33 * v + 9 * u) + 0.168 * cos(89 * v - u * 7)
    )


def stitches(fn, n=16, r=0.0017, c=cream):
    for j in range(n):
        rod(fn((j + 0.163) / n), fn((j + 0.783) / n), r, c, 0, 1, 4)


def tuft(p, d, w, c, axis=X):
    # Slightly arched three-edged lock with split, narrowing tips.
    side = axis.normalized()
    up = d.cross(side).normalized()

    def tip(t, v):
        a = v * tau
        size = w * (1 - t) ** 0.821
        return (
            p
            + d * t
            + size * (cos(a) * side + 0.571 * sin(a) * up)
            + 0.613 * w * up * sin(t * pi)
        )

    shell(3, 3, tip, lambda u, v: shade(c, 0.814 + 0.334 * u), 0)


def spot(x, z, w, h):
    return exp(-((x / w) ** 2 + (z / h) ** 2))


# Brindled skull, long tapered muzzle and wrinkled, folded nasal disc.
bind("Head")


def at(x, y, z):
    return head + V((x, y, z))


first = len(points)


def skull(u, v):
    a = tau * v
    t = pi * u
    w = sin(t) * (0.206 + 0.046 * sin(pi * u * 1.916))
    z = -0.241 * cos(t)
    x = w * sin(a)
    y = 0.018 - (0.217 * cos(a) + 0.027) * sin(t)
    y += 0.027 * spot(abs(x) - 0.114, z - 0.019, 0.043, 0.034) - 0.024 * spot(
        abs(x) - 0.092, z - 0.065, 0.057, 0.036
    )
    return at(x, y, z)


def blotch(u, v):
    x, y, z = skull(u, v) - head
    return mix(
        shade(stipple(u, v), 0.781),
        ash,
        0.422 * spot(abs(x) - 0.172, z + 0.086, 0.063, 0.079),
    )


shell(57, 36, skull, blotch, 0, False, 0.41)
oval(at(0, -0.144, -0.141), 0.164 * X, 0.163 * Y, 0.086 * Z, stipple, 0, 23, 13)


def muzzle(u, v):
    a = tau * v
    y, z, w, d = [
        spline(values, u)
        for values in zip(
            (-0.109, -0.054, 0.164, 0.152),
            (-0.193, -0.06, 0.139, 0.123),
            (-0.263, -0.079, 0.122, 0.099),
            (-0.322, -0.105, 0.091, 0.074),
            (-0.358, -0.118, 0.082, 0.064),
            (-0.368, -0.122, 0.064, 0.054),
        )
    ]
    w += 0.0043 * cos(69 * u) * u * u
    return at(
        w * sin(a), y - 0.019 * cos(a), (d + 0.005 * sin(u * 54) * u) * cos(a) + z
    )


def muzzlecolor(u, v):
    return mix(stipple(u, v), snout, fade(u, 0.571, 0.962) * 0.82)


shell(48, 32, muzzle, muzzlecolor, 0, True, 0.379)
for j in range(5):
    line(
        [
            muzzle(0.711 + 0.055 * j + 0.016 * cos(7 * t), 0.263 * t) - 0.002 * Y
            for t in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)
        ],
        0.0034,
        flush,
        0,
        18,
        5,
    )
nose = at(0, -0.374, -0.124)


def pad(u, v):
    a = tau * v
    x = 0.092 * u * sin(a)
    z = 0.061 * u * cos(a)
    z += 0.012 * spot(x, z, 0.027, 0.04) - 0.011 * spot(x, z - 0.057, 0.02, 0.023)
    w = 0.028 * spot(abs(x) - 0.043, z + 0.004, 0.021, 0.019)
    y = 0.003 - 0.036 * (1 - u * u) ** 0.703 + w + 0.007 * cos(a * 7) * u**6
    return nose + V((x, y, z))


def pinkpad(u, v):
    x, y, z = pad(u, v) - nose
    nostril = spot(abs(x) - 0.043, z + 0.004, 0.024, 0.019)
    return mix(
        mix(pink, flush, 0.149 + 0.321 * abs(sin(tau * 3 * v)) + 0.247 * u),
        dark,
        fade(nostril, 0.244, 0.578),
    )


shell(73, 32, pad, pinkpad, 0, False, 0.214)
for s in (-1, 1):
    p = nose + V((s * 0.044, -0.014, -0.002))

    line(
        [
            p + V((x * s, y, z))
            for x, y, z in [
                (-0.019, -0.012, -0.004),
                (-0.01, -0.016, 0.017),
                (0.013, -0.011, 0.021),
                (0.022, -0.009, 0.008),
                (0.021, -0.008, -0.006),
            ]
        ],
        0.006,
        vary(snout),
    )
    line(
        [
            p + V((x * s, y, z))
            for x, y, z in [
                (-0.016, -0.014, -0.007),
                (-0.014, -0.013, 0.003),
                (0.009, -0.012, 0.012),
                (0.017, -0.009, 0.007),
            ]
        ],
        0.0022,
        flush,
    )
    # Scuffed enamel tusks, the left one restored with a ferrule.
    route = [
        at(x * s, y, z)
        for x, y, z in [
            (0.097, -0.231, -0.155),
            (0.136, -0.281, -0.14),
            (0.155, -0.314, -0.109),
            (0.162, -0.331, -0.068),
            (0.154, -0.347, -0.02),
        ]
    ]

    def tine(u):
        return spline(route, u)

    pipe(
        tine,
        lambda u: 0.036 * (1.014 - u) ** 0.698,
        lambda u, v: shade(cream, 0.651 + 0.681 * u + 0.034 * sin(62 * v)),
        1,
        19,
        12,
    )
    for k in ([0.131, 0.202] if s < 0 else [0.127, 0.191, 0.416, 0.64, 0.683]):
        d = (tine(k + 0.01) - tine(k - 0.01)).normalized()
        x = d.cross(Y).normalized()
        w = 0.036 * (1.014 - k) ** 0.698
        ring(tine(k), x * w, d.cross(x) * w, 0.0048, gilt, 17, 5)
    if s == 1:
        pipe(
            lambda u: tine(0.138 + 0.551 * u),
            lambda u: 0.039 * (0.876 - 0.551 * u) ** 0.698,
            lambda u, v: shade(brass, 1 + 0.219 * cos(24 * v)),
            3,
            16,
            11,
        )
        for j in range(4):
            bead(tine(0.231 + j * 0.107) - Y * (0.031 - j * 0.003), 0.0037, gilt, 3, 7)
    lip = [
        at(x * s, y, z)
        for x, y, z in [
            (0.005, -0.322, -0.168),
            (0.047, -0.314, -0.169),
            (0.099, -0.279, -0.155),
            (0.137, -0.238, -0.127),
        ]
    ]
    line(lip, 0.0062, dark)
    eye = at(s * 0.108, -0.196, 0.012)
    u = V((s * 0.926, 0.378, 0))
    n = V((s * 0.378, -0.926, 0))
    oval(eye - n * 0.009, u * 0.051, n * 0.032, Z * 0.035, dark, 0, 21, 10)

    def almond(t, v):
        a = sin(t * pi)
        return (
            eye
            + u * ((t - 0.5) * 0.076)
            + n * (0.022 + 0.007 * a + 0.009 * a * sin(v * pi))
            + Z * (0.012 * t + a * (0.038 * v - 0.024))
        )

    def amber(t, v):
        d = almond(t, v) - eye
        r = ((d.dot(u) + 0.006) ** 2 + (d.z + 0.001) ** 2) ** 0.5
        if r < 0.009:
            return black
        if r < 0.015:
            return shade((0.418, 0.159, 0.031), 0.847 + 0.26 * sin(t * 79))
        if r < 0.018:
            return dark
        return hide

    shell(11, 36, almond, amber, 2, s < 0)
    bead(almond(0.331, 0.764) + 0.001 * n, 0.0024, stone, 2, 7)
    for k in (0, 1):

        def lid(t, v):
            p = almond(t, k)
            q = (
                eye
                + u * ((t - 0.5) * 0.106)
                + Z * ((0.041 if k else -0.038) * sin(t * pi) + 0.01 * t)
            )
            return p.lerp(q, v) + 0.005 * sin(v * pi) * n

        shell(5, 16, lid, lambda t, v: mix(umber, bristle, v), 0, (s > 0) == bool(k))
        trim(lambda t: almond(t, k), 0.0024, dark, 17)
    brow = [
        eye + u * x + n * y + Z * z
        for x, y, z in [
            (-0.066, -0.017, 0.046),
            (-0.027, 0.028, 0.034),
            (0.007, 0.035, 0.042),
            (0.054, 0.013, 0.051),
            (0.083, -0.033, 0.03),
        ]
    ]
    line(brow, 0.024, umber, 0, 18, 9)
    for j in range(31):
        t = rand(0.103, 0.796)
        p = spline(brow, t) + n * 0.019 + Z * rand(-0.014, 0.016)
        strand(
            [
                p,
                p + n * 0.014 + u * 0.019 + Z * 0.009,
                p + u * rand(0.036, 0.051) + Z * rand(0.009, 0.03),
            ],
            rand(0.0016, 0.004),
            vary(rng.choice([bristle, ash, umber])),
            5,
            4,
        )
    # The bowls of the ears fold forwards around the heavy rim.
    hinge("Ear." + str(s), at(s * 0.121, 0.013, 0.133), "Head")

    def ear(t, v):
        a = tau * v
        w = 0.072 * (1 - t) ** 0.74
        p = at(s * (0.115 + 0.132 * t), 0.022 + 0.019 * t, 0.117 + 0.189 * t)
        return p + V(
            (
                0.88 * s * w * cos(a),
                w * (0.571 * sin(a) + 0.23 * cos(a) + 0.248 * max(0, -sin(a)) ** 6),
                -0.571 * w * cos(a),
            )
        )

    shell(
        21,
        14,
        ear,
        lambda t, v: mix(umber, flush, 0.493 * max(0, -sin(tau * v)) ** 6),
        0,
        s < 0,
        0.314,
    )
    for j in range(38):
        p = ear(rand(0.111, 0.984), rand(0.031, 0.978))
        tuft(
            p,
            V((s * rand(0.012, 0.041), rand(-0.013, 0.019), rand(0.019, 0.057))),
            rand(0.0021, 0.008),
            vary(rng.choice([umber, bristle, ash])),
        )
    bind("Head")
# Grey sideburns, tawny cheek scars, salt-and-pepper guard hairs and mane.
for s in (-1, 1):
    for j in range(481):
        t = rand(0.201, 0.814)
        v = s * rand(0.091, 0.50)
        p = skull(t, v)
        x, y, z = p - head
        if y < -0.089 and abs(z - 0.021) < 0.072 and abs(x) < 0.152:
            continue
        d = V((s * rand(0.014, 0.046), rand(0.017, 0.081), rand(-0.104, -0.039)))
        if t > 0.65:
            d = V((s * 0.025, rand(0.049, 0.104), rand(-0.005, 0.061)))
        k = rand(0.339, 1.312)
        gray = abs(x) > 0.16 and -0.147 < z < -0.049
        color = (
            rng.choice([ash, bristle, putty])
            if gray and rand(0, 1) < 0.52
            else rng.choice([dark, umber, bristle, bristle, sorrel])
        )
        tuft(p, d * k, rand(0.007, 0.021), vary(color, 0.622), X * s + Y)
    for j in range(67):
        p = muzzle(rand(0.291, 0.756), s * rand(0.066, 0.382))
        strand(
            [
                p,
                p + V((0.018 * s, -0.002, 0.003)),
                p
                + V((s * rand(0.043, 0.079), rand(0.004, 0.054), rand(-0.049, 0.009))),
            ],
            rand(0.0007, 0.0016),
            vary(ash if j % 4 else cream),
            5,
            4,
        )
    for j in range(40):
        p = at(s * rand(0.006, 0.097), rand(-0.291, -0.199), rand(-0.17, -0.143))
        tuft(
            p,
            V((0.029 * s, 0.017, rand(-0.113, -0.051))),
            rand(0.003, 0.012),
            vary(rng.choice([ash, hide, putty])),
        )
for j in range(337):
    p = skull(rand(0.667, 0.986), rand(-0.25, 0.25))
    k = rand(0.044, 0.149)
    tuft(
        p,
        V((rand(-0.071, 0.041), k, rand(0.014, 0.071))),
        rand(0.003, 0.017),
        vary(rng.choice([dark, bristle, ash if j % 7 == 1 else umber])),
    )
for j in range(111):
    p = skull(rand(0.54, 0.801), rand(-0.063, 0.063))
    tuft(
        p,
        V((rand(-0.018, 0.022), 0.054, rand(0.037, 0.083))),
        rand(0.003, 0.01),
        vary(rng.choice([sorrel, umber, bristle])),
    )
scar = [
    at(x, y, z)
    for x, y, z in [
        (-0.136, -0.171, -0.033),
        (-0.169, -0.144, -0.057),
        (-0.198, -0.124, -0.076),
        (-0.226, -0.089, -0.107),
    ]
]
line(scar, 0.0039, flush, 0, 17, 5)
for t in (0.264, 0.49, 0.664):
    p = spline(scar, t)
    line(
        [p + X * 0.006 - 0.009 * Z, p - 0.002 * Y, p - X * 0.006 + 0.009 * Z],
        0.0018,
        snout,
    )
# A dense reverse pelt insulates the nape and carries on below the ears.
for j in range(653):
    p = skull(rand(0.167, 0.891), rand(0.221, 0.779))
    n = (p - head).normalized()
    d = V((rand(-0.038, 0.038), rand(0.021, 0.046), rand(-0.127, -0.053))) + n * 0.021
    tuft(
        p + n * 0.001,
        d,
        rand(0.012, 0.024),
        vary(rng.choice([umber, bristle, bristle, dark, sorrel])),
        X,
    )
for s in (-1, 1):
    for j in range(163):
        t = rand(0.382, 0.692)
        p = skull(t, s * rand(0.128, 0.273))
        if abs(p.x) < 0.151 and p.z < head.z + 0.064:
            continue
        d = V((s * rand(0.021, 0.059), rand(0.061, 0.132), rand(-0.069, -0.018)))
        tuft(
            p, d, rand(0.009, 0.023), vary(rng.choice([umber, bristle, sorrel, ash])), Z
        )
    for j in range(131):
        p = skull(rand(0.55, 0.739), s * rand(0.013, 0.213))
        tuft(
            p,
            V((0.038 * s, 0.053, 0.041)),
            rand(0.007, 0.022),
            vary(rng.choice([bristle, umber, sorrel])),
            X,
        )
    for j in range(121):
        p = at(s * rand(0.143, 0.199), rand(-0.149, -0.092), rand(-0.111, -0.061))
        strand(
            [
                p,
                p + V((0.031 * s, 0.016, -0.011)),
                p + V((0.061 * s, 0.068, -0.047)),
                p + V((rand(0.067, 0.11) * s, 0.106, -0.079)),
            ],
            rand(0.0024, 0.005),
            vary(rng.choice([ash, putty, bristle, umber])),
            8,
            4,
        )
# Double-breasted oxblood waistcoat. A watch ring hangs below the points.
bind("Spine")
loft(
    [
        (0, 0.016, 1.426, 0.241, 0.172),
        (0, 0.011, 1.632, 0.283, 0.216),
        (0, 0.019, 1.763, 0.218, 0.183),
        (0, -0.014, 1.884, 0.179, 0.153),
    ],
    stipple,
    0,
    28,
    14,
    0.009,
)


def velvet(u, v):
    return shade(
        wine,
        0.798
        + 0.196 * sin(v * 11 - u * 5)
        + 0.107 * sin(tau * v * 17 - 3 * u)
        + 0.14 * cos(39 * u),
    )


def doublet(u, v):
    a = tau * v
    w, d, z = [
        spline(val, u)
        for val in zip(
            (0.342, 0.311, 0.992),
            (0.366, 0.331, 1.132),
            (0.362, 0.33, 1.283),
            (0.337, 0.291, 1.461),
            (0.367, 0.266, 1.589),
            (0.317, 0.241, 1.712),
            (0.226, 0.196, 1.793),
        )
    ]
    fold = 0.004 * cos(12 * a + u * 7) + 0.005 * sin(41 * u + 2 * sin(6 * a))
    return V(
        (
            (w + fold) * sin(a),
            0.034 - (d + fold) * cos(a),
            z
            + 0.086 * abs(cos(a)) ** 42 * (1 - u) ** 9
            - 0.127 * max(0, cos(a)) ** 14 * u**4,
        )
    )


shell(74, 42, doublet, velvet, 0, False, 0.461)
for u in (0.009, 0.039, 0.982):
    trim(lambda t: doublet(u, t), 0.0046, hide, 72)
stitches(lambda t: doublet(0.021, t), 106, 0.0024, straw)
for s in (-1, 1):
    trim(lambda t: doublet(t, 0.169 * s), 0.0044, hide, 33)
    for i in range(5):
        p = doublet(0.102 + i * 0.137, 0.041 * s)
        n = V((0.27 * s, -0.961, 0))
        medallion(p + 0.009 * n, n, 0.021, brass)
        stitches(lambda t: p + 0.009 * n + 0.04 * X * s * t, 6, 0.0018, hide)

    def pocket(u, v):
        return (
            doublet(0.21 + 0.036 * u + 0.019 * v, s * (0.071 + 0.102 * v)) - 0.014 * Y
        )

    shell(14, 4, pocket, velvet, 0, s < 0)
    trim(lambda t: pocket(1, t), 0.0043, hide, 14)
    stitches(lambda t: pocket(0.16, t), 14, 0.0019, brown)

    def lapel(u, v):
        p = doublet(0.647 + 0.353 * u, s * (0.009 + 0.109 * u + 0.048 * v))
        return p + V(
            (-0.014 * s * (1 - u), -0.028 - 0.013 * sin(pi * v), -0.03 * v + 0.031 * u)
        )

    shell(9, 13, lapel, lambda u, v: shade(velvet(u, v), 1.132), 0, s < 0)
    for v in (0, 1):
        trim(lambda t: lapel(t, v), 0.0048, hide, 17)
    stitches(lambda t: lapel(t, 0.847), 17, 0.0017, bronze)

    def shirt(u, v):
        a = s * (0.026 + 3.21 * v)
        w = 0.233 + 0.018 * sin(u * pi) + 0.007 * sin(a * 17)
        return V(
            (
                w * sin(a),
                0.006 - w * 0.945 * cos(a),
                1.721 + 0.111 * u - 0.121 * max(0, cos(a)) ** 7 + 0.026 * cos(5 * a),
            )
        )

    shell(29, 11, shirt, cloth, 0, s < 0)
    trim(lambda t: shirt(1, t), 0.0037, straw, 29)
    line(
        [
            shirt(0.871, 0.161),
            shirt(0.237, 0.121),
            lapel(0.313, 0.224),
            doublet(0.632, 0) - 0.041 * Y,
        ],
        0.007,
        cord,
    )
p = doublet(0.63, 0) - 0.043 * Y
ring(p - Z * 0.023, 0.026 * X, Z * 0.031, 0.0053, brass, 19, 7)
for s in (-1, 1):
    line(
        [
            doublet(0.621, 0.081 * s) - Y * 0.013,
            doublet(0.751, 0.051 * s) - Y * 0.01,
            shirt(0.046, 0.051),
        ],
        0.011,
        straw,
    )
trim(lambda t: doublet(t, 0.013 * sin(6 * t)) - 0.009 * Y, 0.0047, hide, 26)
bind("Body")
oval(root - 0.061 * Z, X * 0.324, Y * 0.287, Z * 0.221, nap, 0, 28, 11)
hinge("Curl", V((0, 0.289, 0.966)))


def tail(u):
    a = tau * 1.373 * u
    return V((0.071 * sin(a), 0.227 + 0.235 * u, 0.927 + 0.066 * cos(a) + 0.022 * u))


pipe(tail, lambda u: 0.027 - 0.016 * u, shade(snout, 0.57), 0, 35, 7)
for j in range(12):
    tuft(
        tail(0.966),
        V((rand(-0.049, 0.043), rand(0.021, 0.094), rand(-0.073, 0.033))),
        0.0087,
        vary(umber),
    )
# An adjustment belt closes across the small of his back, with two keepers.
bind("Spine")


def band(u, v):
    return (
        doublet(0.231 + u * 0.053 - 0.021 * sin(pi * v), 0.325 + 0.35 * v) + 0.014 * Y
    )


shell(42, 5, band, lambda u, v: shade(umber, 0.626 + 0.225 * sin(v * 16)), 1)
for u in (0, 1):
    trim(lambda t: band(u, t), 0.0042, hide, 37)
for j in range(13):
    bead(band(0.511, (j + 0.5) / 13), 0.0053, brass, 3, 7)
ring(band(0.5, 0.517), X * 0.041, Z * 0.024, 0.0057, gilt, 14, 6)
for s in (-1, 1):
    trim(lambda t: doublet(t, 0.5 + s * 0.004) + 0.008 * Y, 0.0032, umber)
    stitches(lambda t: doublet(t, 0.5 + s * 0.009) + 0.009 * Y, 37, 0.0021, bronze)
    trim(lambda t: doublet(t, 0.5 + s * 0.103) + 0.008 * Y, 0.0037, hide, 31)
# Bloused trouser knees over bristled hocks and flattened cloven hooves.
legs = {}
for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.172, 0.018, 1.064))
    knee = V((s * 0.207, -0.083 + s * 0.063, 0.556))
    ankle = V((s * 0.224, 0.021 + s * 0.084, 0.137))
    legs[s] = hip, knee, ankle
    hinge("Thigh." + h, hip)

    def breeches(u, v):
        a = tau * v
        width = spline([0.15, 0.183, 0.168, 0.147, 0.127], u)
        w = width + 0.009 * sin(9 * a + u * 3) + 0.009 * cos(u * 19 - sin(4 * a + u))
        return hip.lerp(knee, u) + w * (X * sin(a) - Y * 1.128 * cos(a))

    shell(39, 18, breeches, nap, 0, True, 0.323)
    for v in (0.238 * s, 0.256 * s):
        trim(lambda t: breeches(t, v), 0.0044, hide, 19)
    stitches(lambda t: breeches(t, 0.249 * s), 26, 0.00173, ash)
    oval(knee, X * 0.131, Y * 0.145, Z * 0.117, nap, 0, 18, 11)
    hinge("Shin." + h, knee, "Thigh." + h)
    hock = loft(
        [
            row(knee, 0.111, 0.135),
            row(knee.lerp(ankle, 0.271) + 0.048 * Y, 0.109, 0.123),
            row(knee.lerp(ankle, 0.579) + 0.063 * Y, 0.073, 0.088),
            row(ankle, 0.066, 0.074),
        ],
        stipple,
        0,
        22,
        14,
        0.0036,
    )
    for j in range(117):
        t, v = rand(0.183, 0.981), rand(0, 1)
        p = hock(t, v)
        tuft(
            p,
            V((rand(-0.023, 0.023), rand(-0.023, 0.011), rand(-0.061, -0.029))),
            rand(0.005, 0.011),
            vary(rng.choice([ash, umber, bristle, hide])),
        )

    def roll(u, v):
        a = tau * v
        w = (
            0.137
            - 0.039 * u
            + 0.009 * cos(8 * a + u * 3)
            + 0.007 * cos(21 * u + 3 * sin(6 * a))
        )
        return knee.lerp(ankle, 0.284 * u) + V(
            (w * sin(a), 0.029 * u - 1.16 * w * cos(a), 0.017 * sin(4 * a))
        )

    shell(27, 12, roll, nap, 0, True, 0.29)
    trim(lambda v: roll(0.946, v), 0.0067, hide, 24)
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, 0.147 * s)
    toe = rot @ (-Y)
    side = rot @ X
    foot = ankle - 0.137 * Z
    oval(ankle - Z * 0.031, X * 0.078, Y * 0.082, Z * 0.081, stipple, 0, 14, 9)
    for k in (-1, 1):

        def cleft(u, v):
            a = tau * v
            z, w, d, f = [
                spline(row, u)
                for row in zip(
                    (0, 0.052, 0.124, 0.042),
                    (0.016, 0.057, 0.129, 0.047),
                    (0.057, 0.051, 0.116, 0.038),
                    (0.098, 0.041, 0.09, 0.021),
                    (0.131, 0.031, 0.063, 0.014),
                    (0.147, 0.006, 0.019, 0),
                )
            ]
            return (
                foot
                + side * (k * (w + 0.003 * (1 - u)) + w * sin(a))
                + toe * (f + d * cos(a))
                + Z * z
            )

        shell(
            24,
            13,
            cleft,
            lambda u, v: shade(umber, 0.662 + 0.716 * u + 0.162 * cos(34 * v + 2 * u)),
            1,
            False,
            0.234,
        )
        shell(19, 1, lambda u, v: foot.lerp(cleft(0, v), u), dark, 1)
        trim(lambda v: cleft(0.131, v), 0.003, cord, 21)
        for i in range(4):
            line(
                [
                    cleft(t, k * (0.044 * i - 0.031)) - 0.001 * Y
                    for t in (0.13, 0.35, 0.61, 0.746)
                ],
                0.0026,
                vary(hide),
                1,
                7,
                4,
            )
        p = ankle + Y * 0.069 + X * 0.038 * k
        oval(p, 0.023 * X, 0.021 * Y, Z * 0.034, umber, 1, 9, 6)
arms = {}
grips = {}
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.321, 0.023, 1.602))
    b = V((s * 0.489, -0.058, 1.301 + 0.016 * s))
    c = V((s * 0.546, -0.32 - 0.047 * s, 1.194 + 0.063 * s))
    grips[s] = c + V((-0.031 * s, -0.074, -0.056))
    arms[s] = a, b, c
    hinge("Sleeve." + h, a, "Spine")
    oval(a, 0.146 * X, 0.151 * Y, 0.154 * Z, cloth, 0, 20, 13)

    def sleeve(u, v):
        t = tau * v
        w = 0.146 - 0.04 * u + 0.014 * sin(11 * t + 2 * u) + 0.008 * sin(22 * u + 4 * t)
        return a.lerp(b, u) + w * (X * sin(t) - Y * cos(t)) + Z * 0.044 * sin(s * t)

    shell(32, 17, sleeve, cloth, 0, True, 0.31)
    stitches(lambda t: sleeve(t, 0.233 * s), 21, 0.0028, cream)

    def roll(u, v):
        t = v * tau
        w = 0.151 - 0.02 * u + 0.014 * sin(u * 16 + 4 * cos(t)) + 0.005 * cos(t * 12)
        return b.lerp(c, 0.38 * u) + V(
            (
                w * sin(t),
                -0.091 * cos(t),
                0.114 * cos(t) + 0.078 - 0.149 * u + 0.017 * sin(5 * t),
            )
        )

    shell(
        46,
        15,
        roll,
        lambda u, v: shade(cloth(u, v), 0.833 + 0.181 * cos(16 * u + 4 * cos(v * tau))),
        0,
        True,
        0.334,
    )
    for k in (0.113, 0.551, 0.966):
        trim(lambda v: roll(k, v), 0.0057, brown, 47)
    hinge("Forearm." + h, b, "Sleeve." + h)
    oval(b, 0.093 * X, 0.093 * Y, 0.117 * Z, stipple, 0)
    direction = (c - b).normalized()
    side = direction.cross(Z).normalized()
    up = direction.cross(side)

    def forearm(u, v):
        w = spline([0.106, 0.117, 0.093, 0.073, 0.055], u)
        return b.lerp(c, u) + w * (side * cos(tau * v) + up * sin(tau * v))

    shell(
        22,
        11,
        forearm,
        lambda u, v: mix(stipple(u, v), hide, 0.221 * u),
        0,
        False,
        0.54,
    )
    for j in range(193):
        u, v = rand(0.169, 0.911), rand(0, 1)
        p = forearm(u, v)
        d = p - b.lerp(c, u)
        tuft(
            p,
            d * 0.093 + direction * rand(0.019, 0.069),
            rand(0.003, 0.0089),
            vary(
                rng.choice([bristle, hide, umber, ash if j % 9 == 0 else bristle]),
                0.418,
            ),
        )
    hinge("Hand." + h, c, "Forearm." + h)
    p = grips[s]
    palm = p + Y * 0.036 + Z * 0.034
    oval(
        palm,
        X * 0.089,
        Y * 0.061,
        Z * 0.06,
        lambda u, v: mix(stipple(u, v), hide, 0.432),
        0,
        15,
        11,
    )
    rod(c, palm, 0.067, stipple, 0, 5, 14)
    oval(c, X * 0.067, Y * 0.068, Z * 0.064, stipple, 0, 12, 8)
    for i in range(5):
        thumb = i == 4
        if thumb:
            path = [
                p + V((s * x, y, z))
                for x, y, z in [
                    (-0.047, 0.036, 0.063),
                    (-0.084, 0.004, 0.068),
                    (-0.078, -0.034, 0.049),
                    (-0.054, -0.047, 0.017),
                ]
            ]
        else:
            d = (i - 1.5) * 0.036 * s
            path = [
                p + V((d, y, z))
                for y, z in [
                    (0.014, 0.048),
                    (-0.031, 0.039),
                    (-0.043, 0.003),
                    (-0.024, -0.029),
                    (0.014, -0.022),
                ]
            ]
        hinge(f"Finger.{s}.{i}", path[0], "Hand." + h)
        radius = 0.026 if thumb else 0.021 - 0.001 * i
        pipe(
            lambda t: spline([palm.lerp(path[0], 0.611)] + path, t),
            lambda t: radius * (1.144 + 0.081 * cos(7 * pi * t) - 0.263 * t),
            lambda u, v: mix(hide, snout, 0.183 * u),
            0,
            13,
            8,
        )
        bead(path[-1], radius * 0.885, hide, 0, 8)
        tip = path[-1].lerp(path[-2], 0.219)
        oval(
            tip - Y * radius * 0.549,
            X * radius * 0.647,
            Y * 0.009,
            Z * 0.016,
            umber,
            1,
            8,
            5,
        )
        bead(path[1], radius * 1.046, hide, 0, 8)
    for i in range(35):
        q = c + V((rand(-0.046, 0.046), rand(-0.04, 0.009), 0.051))
        tuft(
            q,
            V((rand(-0.019, 0.019), -0.051, rand(-0.017, 0.002))),
            rand(0.002, 0.006),
            vary(bristle),
        )
hinge("Coil", V((-0.303, 0.028, 1.738)), "Spine")


def twist(fn, r, n):
    # Each cord is a three-lobed braid swept through a transported frame.
    frames = []
    for j in range(n + 1):
        t = j / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        if j == 0:
            a = Y.copy()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def shape(t, v):
        phase = tau * v
        k = phase + tau * t * 19
        a, b = frames[round(t * n)]
        return fn(t) + r * (1 + 0.2 * cos(3 * k)) * (a * cos(phase) + b * sin(phase))

    shell(
        13,
        n,
        shape,
        lambda t, v: shade(cord, 1.127 + 0.731 * cos(3 * (tau * v + tau * t * 19))),
        0,
        False,
        0.381,
    )


for j in range(7):

    def loop(t):
        a = t * tau + 0.011 * j
        height = 0.302 + 0.058 * j
        return V(
            (
                -0.307 + 0.094 * sin(2 * a + 0.18) + 0.017 * j * cos(a * 3),
                -0.036 - (0.344 + 0.061 * sin(a)) * sin(a),
                1.799 + 0.013 * j - height * (1 - cos(a)),
            )
        )

    twist(loop, 0.022, 117)
# The hanging loops pay out real length without thinning the braid.
reserve = []
feedskin = {}
feedlength = 0
for i in range(2):
    p = grips[-1] - 0.019 * i * X

    def loop(t):
        a = t * tau
        return p + V(
            (
                -0.149 * sin(a) - 0.061 * (1 - cos(a)),
                -0.064 * sin(a),
                -(0.19 + 0.057 * i) * (1 - cos(a)),
            )
        )

    slices = []
    for j in range(12):
        name = f"Feed.{i}.{j}"
        hinge(name, loop(j / 12), "Hand.-1")
        slices.append(name)
        reserve.append((name, loop(j / 12) - p))
    feedlength += sum((loop(j / 12) - loop((j + 1) / 12)).length for j in range(12))
    ix = len(points)
    twist(loop, 0.021, 84)
    weights[slices[-1]] = []
    for j in range(85):
        t = j // 7
        for k in range(14):
            index = ix + j * 14 + k
            if j % 7 == 0:
                weights.setdefault(slices[t % 12], []).append(index)
            else:
                feedskin[index] = (slices[t], slices[(t + 1) % 12], (j % 7) / 7)
bind("Hand.1")
tailpoint = grips[1]
strand(
    [
        tailpoint,
        tailpoint + V((0.073, -0.026, -0.011)),
        tailpoint + V((0.137, -0.047, -0.127)),
        tailpoint + V((0.118, -0.026, -0.239)),
    ],
    0.023,
    cord,
)
for s in (-1, 1):
    hinge(f"Grip.{s}", grips[s], f"Hand.{s}")
    rod(grips[s] - 0.067 * X, grips[s] + 0.067 * X, 0.017, cord, 0, 2, 8)
# A single continuous three-strand rope. Each cross section has its own
# transported frame, including the two grips. No split or overlapping joints.
steps = 48
anchors = []
for i in range(steps + 1):
    a = grips[-1].lerp(grips[1], i / steps)
    name = "Bight" if i == steps // 2 else f"Line.{i}"
    hinge(name, a)
    anchors.append((name, a))


def ropepoint(t, v):
    c = grips[-1].lerp(grips[1], t)
    angle = tau * v
    return c + 0.017 * (Y * cos(angle) + Z * sin(angle)) * (
        1 + 0.198 * cos(3 * angle - 37 * tau * t)
    )


start = len(points)
shell(
    13,
    steps * 4,
    ropepoint,
    lambda t, v: shade(cord, 1.23 + 0.63 * cos(3 * v * tau - 37 * tau * t)),
    0,
    False,
    0.32,
)
weights[anchors[-1][0]] = []
for i, (name, p) in enumerate(anchors):
    for j in range(14):
        weights.setdefault(name, []).append(start + 14 * i * 4 + j)
wireweights = {}
for i in range(steps * 4 + 1):
    if i % 4 == 0:
        continue
    for j in range(14):
        ix = start + 14 * i + j
        wireweights[ix] = (i // 4, (i % 4) / 4)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Keeper of the hearing rope")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Sateen", 0.036, 0.746),
    ("Oxide", 0.023, 0.437),
    ("Oiled calf", 0.116, 0.149),
    ("Electrum", 0.628, 0.323),
    ("Dawn", 0, 0.413),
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
    if name == "Dawn":
        shader.inputs["Emission Color"].default_value = (1, 0.225, 0.051, 1)
        shader.inputs["Emission Strength"].default_value = 2.68
    mesh.materials.append(mat)
obj = bpy.data.objects.new("Oris Clegg · Keeper of the hearing rope", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
for ix, (i, w) in wireweights.items():
    obj.vertex_groups[anchors[i][0]].add([ix], 1 - w, "REPLACE")
    obj.vertex_groups[anchors[i + 1][0]].add([ix], w, "REPLACE")
for ix, (a, b, w) in feedskin.items():
    obj.vertex_groups[a].add([ix], 1 - w, "REPLACE")
    obj.vertex_groups[b].add([ix], w, "REPLACE")
counts = {"Idle": 90, "Move": 34, "Attack": 76, "Hit": 19, "Victory": 84, "Yield": 64}


def pose(action, t, r, key, beat):
    f = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / f, b / f, c / f, d / f)

    idle = (action == "Idle") * sin(r)
    snort = (action == "Idle") * pulse(26, 43, 47, 65)
    step = action == "Move"
    walk = sin(r) * step
    stride = cos(r) * step
    attack = action == "Attack"
    draw = attack * pulse(2, 18, 21, 34)
    push = attack * pulse(18, 32, 41, 58)
    reachout = attack * pulse(21, 37, 37, 56)
    follow = attack * pulse(34, 46, 51, 69)
    brace = attack * pulse(7, 21, 51, 66)
    cheer = (action == "Victory") * pulse(0, 29, 59, 81)
    lift = (action == "Victory") * pulse(19, 43, 53, 76)
    recoil = (action == "Hit") * pulse(0, 5, 6, 18)
    fall = beat("Yield", 0.039, 0.779)
    bow = beat("Yield", 0.349, 0.936)
    wave = sin(2 * r) * step
    q = Q(Z, 0.091 * walk + 0.082 * draw - 0.094 * push) @ Q(
        X, 0.026 * brace + 0.058 * fall
    )
    sq = Q(
        X,
        0.126 * push
        - 0.087 * draw
        - 0.105 * cheer
        + 0.43 * bow
        - 0.23 * recoil
        + 0.036 * idle,
    ) @ Q(
        Z, -0.164 * walk - 0.091 * push + 0.191 * draw + 0.301 * recoil + 0.087 * lift
    )
    shift = V(
        (
            0.047 * walk + 0.043 * brace,
            -0.077 * push + 0.091 * recoil - 0.047 * fall,
            -0.047 * walk * walk
            - 0.054 * step
            - 0.119 * brace
            - 0.096 * recoil
            - 0.363 * fall
            + 0.011 * idle,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    key(
        "Head",
        Q(
            Z,
            0.177 * idle
            - 0.211 * draw
            + 0.091 * push
            - 0.211 * cheer
            - 0.204 * recoil
            - 0.112 * bow
            - 0.067 * walk,
        )
        @ Q(
            X,
            0.139 * snort
            - 0.211 * lift
            + 0.12 * draw
            - 0.171 * push
            - 0.147 * recoil
            + 0.268 * bow
            + 0.081 * wave,
        ),
    )
    key(
        "Curl",
        Q(
            X,
            0.279 * idle
            + 0.176 * wave
            + 0.349 * recoil
            + 0.473 * brace
            + 0.53 * bow
            + 0.171 * lift,
        ),
    )
    key(
        "Coil",
        Q(
            X,
            0.141 * walk
            - 0.048 * idle
            - 0.213 * push
            + 0.096 * follow
            - 0.079 * lift
            - 0.088 * recoil
            - 0.176 * bow,
        )
        @ Q(Y, 0.031 * stride + 0.091 * draw + 0.072 * bow),
    )
    ends = {}
    for s in (-1, 1):
        h = str(s)
        key(
            "Ear." + h,
            Q(
                Y,
                s
                * (
                    0.271 * snort
                    + 0.313 * brace
                    - 0.178 * push
                    + 0.138 * wave
                    + 0.352 * recoil
                    + 0.097 * cheer
                    + 0.244 * bow
                ),
            )
            @ Q(X, -0.234 * lift + 0.066 * s * idle),
        )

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
            return hip + axis

        lead = s > 0
        goal = legs[s][-1] + V(
            (
                s * (0.061 * brace + 0.052 * fall),
                0.154 * s * stride
                + (-0.242 * brace - 0.216 * fall if lead else 0.213 * fall),
                0.117 * max(0, s * walk) ** 2
                + (
                    0.081 * attack * (pulse(7, 14, 15, 21) + pulse(51, 58, 59, 66))
                    if lead
                    else 0
                ),
            )
        )
        reach(
            legs[s],
            "Thigh.",
            "Shin.",
            "Foot.",
            goal,
            Q(),
            -Y + s * X * (0.224 + 0.122 * fall),
        )
        wrist = arms[s][-1]
        home = root + shift + q @ (spine - root + sq @ (wrist - spine))
        goal = home + V(
            (
                s * (0.178 * recoil + 0.024 * idle),
                0.121 * s * walk - 0.041 * idle - 0.115 * bow,
                0.066 * recoil + 0.035 * abs(walk) + 0.033 * s * idle,
            )
        )
        goal = goal.lerp(V((s * 0.743, -0.272, 1.469 + 0.086 * s)), draw)
        goal = goal.lerp(V((s * 0.354, -0.668, 1.226)), push)
        goal = goal.lerp(V((s * 0.601, -0.365, 1.092)), follow)
        goal = goal.lerp(
            V((s * 0.616, -0.331, 1.487 + (0.346 if s > 0 else -0.181) * lift)), cheer
        )
        orientation = Q(
            X,
            -0.076 * idle
            + 0.213 * s * walk
            - 0.476 * draw
            - 0.316 * push
            - 0.291 * cheer
            - 0.274 * recoil
            - 0.287 * bow,
        ) @ Q(Z, -s * (0.276 * push + 0.127 * brace - 0.191 * lift))
        position = reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orientation,
            0.74 * s * X - Z + 0.466 * Y,
            True,
        )
        ends[s] = position + orientation @ (grips[s] - wrist)
        for j in range(5):
            key(
                f"Finger.{h}.{j}",
                Q(
                    X,
                    0.046 * idle
                    + 0.073 * wave
                    - 0.101 * brace
                    + 0.113 * recoil
                    + 0.088 * cheer
                    - 0.164 * bow,
                ),
            )
    a, b = ends[-1], ends[1]
    # Pull the center of the rope into a bight, paying it out from the loops
    # in his right hand. Keep a catenary sag when he relaxes his arms.
    mid = (a + b) * 0.5
    target = mid + V(
        (
            0.019 * idle,
            -0.067 - 0.039 * walk - 0.121 * draw - 0.154 * follow,
            -0.117
            + 0.089 * draw
            - 0.051 * idle
            - 0.041 * wave
            + 0.081 * cheer
            - 0.045 * follow,
        )
    )
    target = target.lerp(V((0, -1.904, 1.073)), reachout)

    def profile(v):
        x = 2 * v - 1
        axis = mid + (b - a) * (0.5 * x)
        arch = (1 - x * x) * (1 + (0.21 - 0.766 * reachout) * x * x)
        return axis + (target - mid) * arch

    pts = [profile(i / steps) for i in range(steps + 1)]
    for i, (name, p) in enumerate(anchors):
        tangent = (profile((i + 0.1) / steps) - profile((i - 0.1) / steps)).normalized()
        key(
            name,
            q.inverted() @ X.rotation_difference(tangent),
            q.inverted() @ (pts[i] - root - shift) - (p - root),
        )
    length = sum((p - v).length for p, v in zip(pts, pts[1:]))
    payout = (1.091 - length) / feedlength
    for name, radial in reserve:
        key(name, Q(), radial * payout)


bake(rig, tuple(counts.values()), pose)
