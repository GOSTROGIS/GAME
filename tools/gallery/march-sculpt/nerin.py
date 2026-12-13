"""Nerin Veil, Maker of Breathing Masks. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "4c9ee78d8356f4179aa98cc8a524b3117f05428bb3ef10a928a8b2ccea7d7f27"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert old.data.bones["pinions.R"] and old.data.bones["implement"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Nerin Veil"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(3762)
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


root = V((0, 0.043, 0.786))
spine = V((0, 0.042, 1.059))
head = V((0, -0.07, 1.969))
hinge("Body", root, None)
hinge("Spine", spine)
hinge("Head", head, "Spine")
skin = (0.486, 0.289, 0.172)
flesh = (0.362, 0.176, 0.11)
ruddy = (0.286, 0.084, 0.057)
hair = (0.032, 0.018, 0.014)
lock = (0.078, 0.036, 0.017)
dark = (0.012, 0.004, 0.002)
pearl = (0.829, 0.648, 0.475)
silk = (0.501, 0.322, 0.193)
cream = (0.618, 0.416, 0.28)


def pearlwork(p, g=0.017):
    oval(p, X * g, Y * g, Z * (g * 1.51), pearl, 2, 11, 7)
    ring(p + g * 1.21 * Z, X * g * 0.623, Y * g * 0.623, g * 0.18, gilt, 9, 4)


def trim(fn, r=0.0039, c=gilt, m=28):
    pipe(fn, r, c, 3, m, 5)


def strand(ps, r, c=hair, m=14, n=5):
    pipe(
        lambda u: spline(ps, u),
        lambda u: r * (0.016 + sin(pi * (0.16 + 0.84 * u)) ** 0.741),
        c,
        0,
        m,
        n,
    )


def chain(ps, n, r=0.009):
    pipe(lambda u: spline(ps, u), r * 0.324, brass, 3, n * 2, 5)
    for j in range(n):
        bead(spline(ps, (j + 0.5) / n), r, brass if j % 2 else gold, 3, 6)


# Pearl-lit upturned profile. Build skin from brow, cheek and jaw landmarks.
bind("Head")
face_start = len(points)


def at(x, y, z):
    return head + V((x, y, z))


slices = [
    (-0.202, 0.0001, -0.121, 0.0001),
    (-0.188, 0.052, -0.087, 0.071),
    (-0.163, 0.091, -0.051, 0.113),
    (-0.122, 0.134, -0.018, 0.142),
    (-0.082, 0.151, -0.003, 0.169),
    (-0.032, 0.166, 0.002, 0.175),
    (0.012, 0.162, 0.011, 0.179),
    (0.057, 0.159, 0.015, 0.181),
    (0.11, 0.144, 0.021, 0.167),
    (0.163, 0.111, 0.024, 0.133),
    (0.202, 0.04, 0.022, 0.046),
    (0.208, 0.002, 0.022, 0.004),
]


def coords(z):
    for i in range(len(slices) - 1):
        if z <= slices[i + 1][0]:
            u = (z - slices[i][0]) / (slices[i + 1][0] - slices[i][0])
            return [spline(vals, (i + u) / (len(slices) - 1)) for vals in zip(*slices)][
                1:
            ]
    return slices[-1][1:]


def gaussian(x, z, sx, sz):
    return exp(-((x / sx) ** 2 + (z / sz) ** 2))


def feature(x, z):
    x = abs(x)
    return (
        -0.013 * gaussian(x - 0.09, z + 0.039, 0.051, 0.047)
        + 0.018 * gaussian(x - 0.064, z - 0.013, 0.042, 0.023)
        - 0.012 * gaussian(x - 0.052, z - 0.05, 0.047, 0.016)
        - 0.011 * gaussian(x, z + 0.111, 0.069, 0.024)
        - 0.007 * gaussian(x, z + 0.166, 0.047, 0.017)
        - 0.018 * gaussian(x, z - 0.008, 0.025, 0.053)
    )


def front(x, z, offset=0):
    w, y, d = coords(z)
    return at(
        x, y - d * (max(0, 1 - (x / w) ** 2)) ** 0.453 + feature(x, z) - offset, z
    )


def portrait(u, v):
    a = v * tau
    z = -0.202 + 0.41 * u
    w, y, d = coords(z)
    x = w * sin(a)
    return at(
        x,
        y
        - d * cos(a) * abs(cos(a)) ** (-0.094)
        + feature(x, z) * fade(cos(a), 0.13, 0.746),
        z,
    )


def complexion(u, v):
    x, _, z = portrait(u, v) - head
    tone = mix(
        skin, flesh, 0.132 + 0.46 * gaussian(abs(x) - 0.096, z + 0.064, 0.053, 0.039)
    )
    tone = mix(tone, burn, 0.56 * gaussian(abs(x) - 0.069, z - 0.018, 0.045, 0.028))
    return shade(tone, 0.962 + 0.073 * sin(7 * v + 8 * u))


shell(104, 73, portrait, complexion, 0, False, 0.034)
# Taper the tip into the alae with a modeled underside and naris.
nose = [
    (0.058, 0.023, -0.177),
    (0.027, 0.027, -0.192),
    (-0.014, 0.036, -0.202),
    (-0.041, 0.036, -0.214),
    (-0.052, 0.04, -0.213),
    (-0.062, 0.04, -0.195),
    (-0.071, 0.032, -0.184),
    (-0.078, 0.016, -0.176),
]


def bridge(u, v):
    z, width, depth = [spline(values, u) for values in zip(*nose)]
    a = v * 2 - 1
    p = front(a * width, z, -0.0014)
    p.y += (depth + head.y - p.y) * (1 - a * a) ** 1.84 - 0.012 * gaussian(
        abs(a) - 0.62, z + 0.055, 0.23, 0.012
    )
    return p


shell(
    28,
    33,
    bridge,
    lambda u, v: mix(skin, flesh, 0.31 * fade(u, 0.43, 0.969)),
    0,
    True,
    0.036,
)
for s in (-1, 1):
    oval(
        at(s * 0.022, -0.192, -0.061),
        X * 0.0096,
        Y * 0.004 - Z * 0.001,
        Z * 0.0045 + X * 0.001 * s,
        dark,
        0,
        13,
        6,
    )
    line(
        [
            at(s * x, y, z)
            for x, y, z in [
                (0.007, -0.194, -0.068),
                (0.021, -0.192, -0.061),
                (0.029, -0.185, -0.059),
                (0.034, -0.171, -0.063),
            ]
        ],
        0.0027,
        skin,
    )
    line(
        [
            front(x * s, z, d)
            for x, z, d in [
                (0.01, -0.071, 0.004),
                (0.009, -0.083, 0.002),
                (0.013, -0.093, 0.002),
            ]
        ],
        0.0035,
        skin,
    )

    # The inner canthus is below the swept outer lash. Cut the iris into the aperture.
    def eye(u, v):
        x = 0.027 + 0.085 * u
        z = 0.002 + 0.011 * u + sin(pi * u) * (-0.009 + 0.021 * v)
        p = front(s * x, z, 0.003 + 0.009 * sin(pi * u) * (0.81 + 0.19 * sin(v * pi)))
        return p

    def iris(u, v):
        x, y, z = eye(u, v) - head
        d = ((abs(x) - 0.065) ** 2 + (z - 0.012) ** 2) ** 0.5
        if d < 0.0078:
            return black
        if d < 0.0131:
            return (0.066, 0.037, 0.021)
        if d < 0.015:
            return dark
        return mix((0.389, 0.256, 0.175), ruddy, abs(2 * u - 1) ** 4)

    shell(18, 47, eye, iris, 2, s > 0, 0.055)
    for k in (0, 1):

        def lid(u, v):
            p = eye(u, k)
            q = front(
                p.x, p.z - head.z + (0.019 if k else -0.012) * sin(pi * u), -0.001
            )
            return p.lerp(q, v) - Y * (0.0025 * sin(pi * v) * sin(pi * u))

        shell(
            8,
            26,
            lid,
            lambda u, v: mix(flesh, skin, 0.389 + 0.56 * v),
            0,
            (s > 0) == (k == 1),
            0.039,
        )
        trim(
            lambda t: eye(t, k) - Y * 0.0008,
            0.0028 if k else 0.0012,
            dark if k else ruddy,
            27,
        )
    bead(eye(0.405, 0.599) - Y * 0.0014, 0.0023, ivory, 2, 9)
    for j in range(11):
        p = eye(0.39 + 0.055 * j, 1)
        line(
            [
                p,
                p + V((s * 0.004, -0.004, 0.002)),
                p + V((s * 0.009, -0.006, 0.004 + 0.00016 * j)),
            ],
            0.00092,
            dark,
            0,
            5,
            4,
        )
    brow = [
        front(s * x, z, d)
        for x, z, d in [
            (0.026, 0.043, 0.001),
            (0.048, 0.051, 0.003),
            (0.078, 0.056, 0.004),
            (0.098, 0.052, 0.002),
            (0.124, 0.036, 0.003),
        ]
    ]
    line(brow, 0.0074, hair)
    for i in range(14):
        p = spline(brow, 0.042 + 0.063 * i)
        line(
            [
                p - 0.006 * Z - 0.003 * Y,
                p + 0.007 * s * X + 0.004 * Z - Y * 0.006,
                p + 0.013 * s * X + 0.009 * Z,
            ],
            0.0013,
            vary(lock),
            0,
            5,
            4,
        )


def lips(u, v, top):
    x = (2 * u - 1) * 0.051
    a = abs(2 * u - 1)
    b = sin(pi * u)
    z = -0.112 + a * 0.005
    if top:
        z += b * (0.003 + (0.014 + 0.004 * sin(3 * pi * a)) * v)
    else:
        z -= b * (0.006 + 0.013 * v)
    return front(x, z, b * (0.009 + 0.004 * sin(pi * v) - 0.011 * v**4))


shell(6, 33, lambda u, v: lips(u, 0, False).lerp(lips(u, 0, True), v), dark, 1, True)
for k in (False, True):
    shell(
        8,
        32,
        lambda u, v: lips(u, v, k),
        lambda u, v: mix(ruddy, flesh, v * 0.8 + 0.14),
        0,
        k,
        0.048,
    )
line(
    [lips(u, 0.312, False) - Y * 0.0017 for u in (0.273, 0.376, 0.469, 0.588)],
    0.0015,
    bone,
)
for j in range(4):
    p = lips(0.332 + j * 0.113, 0.01, True) + 0.002 * Y - 0.002 * Z
    oval(p, 0.0054 * X, 0.0018 * Y, Z * 0.003, stone, 0, 8, 4)


# Sweep the wet crown backwards. Each dark clump carries warm, loose flyaways.
def cap(u, v):
    a = tau * v
    angle = u * (2.016 - 0.909 * cos(a))
    return at(
        0.184 * sin(angle) * sin(a),
        0.024 - 0.219 * sin(angle) * cos(a),
        0.231 * cos(angle),
    )


shell(
    62,
    27,
    cap,
    lambda u, v: mix(dark, hair, 0.736 + 0.239 * cos(77 * v - u * 8)),
    0,
    True,
)
for s in (-1, 1):
    for j in range(21):
        u = j / 20
        path = []
        for i in range(10):
            f = i / 9
            a = s * (0.044 + 1.935 * u + (3.038 - 0.044 - 1.935 * u) * f)
            theta = (
                1.134
                + u**1.675 * 1.211
                + f * (1.397 - u**1.675 * 1.064)
                - 1.134 * sin(pi * f) * (1 - u)
            )
            path.append(
                at(
                    0.188 * sin(theta) * sin(a),
                    0.026 - 0.217 * sin(theta) * cos(a),
                    0.239 * cos(theta),
                )
            )
        path[0] = path[0].lerp(head, 0.235)
        path[-1] = path[-1].lerp(head, 0.18)
        strand(path, 0.015, vary(hair, 0.315), 17, 7)
        for k in range(4):
            strand(
                [
                    p.lerp(head, -rand(0.065, 0.113))
                    + V((rand(-0.007, 0.007), rand(-0.014, 0.014), rand(-0.008, 0.008)))
                    for p in path
                ],
                rand(0.0012, 0.0034),
                vary(lock if k < 2 else dark, 0.49),
                15,
                4,
            )
    for j in range(13):
        d = j / 12
        ps = [
            at(0.015 * s, -0.121, 0.119),
            at(s * 0.024, -0.168, 0.134),
            at(s * (0.059 + 0.044 * d), -0.123 + 0.106 * d, 0.178 + 0.03 * d),
            at(s * (0.08 + 0.059 * d), 0.003 + 0.103 * d, 0.218 - 0.071 * d),
            at(s * 0.093, 0.159, 0.151 - 0.106 * d),
            at(s * 0.041, 0.238, 0.073 - 0.097 * d),
            at(0.029 * s, 0.165, -0.09),
        ]
        strand(ps, rand(0.004, 0.013), vary(hair), 18, 6)
        strand([p.lerp(head, -0.066) for p in ps], 0.0027, vary(lock), 17, 4)
    for j in range(9):
        u = j / 8
        strand(
            [
                at(s * (0.023 + 0.061 * u), -0.149, 0.127),
                at(s * (0.082 + 0.038 * u), -0.148, 0.105),
                at(s * (0.105 + 0.038 * u), -0.131, 0.042 + 0.041 * u),
                at(s * (0.14 + 0.018 * u), -0.116, 0.018),
                at(s * (0.113 + 0.049 * u), -0.147, -0.023 - 0.006 * u),
                at(s * 0.159, -0.066, -0.126 - 0.036 * u),
            ],
            rand(0.0011, 0.005),
            vary(lock, 0.477),
            23,
            5,
        )
    ear = at(s * 0.154, -0.002, -0.063)
    oval(ear, X * 0.03, Y * 0.034 + 0.018 * Z, Z * 0.056, flesh)
    oval(ear + s * 0.025 * X, X * 0.011, Y * 0.021, Z * 0.039, burn)
    ring(ear + 0.02 * s * X, Y * 0.024 + 0.009 * Z, Z * 0.045, 0.006, flesh, 20, 5)
    p = ear + s * 0.026 * X - 0.048 * Z
    medallion(p, -Y, 0.014)
    pearlwork(p - 0.049 * Z, 0.017)
    chain([p, p + Z * (-0.014), p + Z * (-0.026)], 3, 0.0068)
    chain(
        [
            p,
            p + s * 0.024 * X + 0.063 * Y - 0.092 * Z,
            p + s * 0.021 * X + 0.12 * Y - 0.113 * Z,
            p + 0.18 * Y + 0.016 * Z,
        ],
        17,
        0.0088,
    )


# Single jaw-shell on the left cheek with carved roots, two horns and a dark oral seam.
def cheek(x, z, r=0):
    return front(-x, z, r)


def slit(u, v):
    x = 0.071 + 0.079 * u
    z = -0.097 + 0.034 * u + (0.006 + 0.029 * u) * v
    return cheek(x, z, 0.01)


shell(7, 18, slit, dark, 1)
for j in range(10):
    t = 0.044 + j * 0.098
    for k in (0, 1):
        p = slit(t, k)
        oval(p, X * 0.0033, Y * 0.004, Z * (0.003 + 0.009 * t), stone, 3, 8, 5)
for i in range(2):
    trim(lambda t: slit(t, i), 0.0037, burn, 17)
for k in range(2):
    if k == 0:
        base = [
            (-0.123, -0.096, -0.028),
            (-0.188, -0.055, 0.009),
            (-0.234, -0.004, 0.044),
            (-0.308, 0.042, 0.059),
            (-0.371, 0.062, 0.039),
            (-0.429, 0.087, -0.013),
        ]
    else:
        base = [
            (-0.117, -0.118, -0.102),
            (-0.17, -0.081, -0.121),
            (-0.226, -0.038, -0.106),
            (-0.273, 0.007, -0.091),
            (-0.303, 0.064, -0.052),
            (-0.327, 0.092, -0.013),
        ]

    def axis(u):
        return spline([at(*p) for p in base], u)

    def radius(u):
        return (
            (0.051 if k == 0 else 0.034)
            * (0.016 + (1 - u) ** 0.764)
            * (0.928 + 0.095 * cos(16 * pi * u))
        )

    def horn(u, v):
        phase = tau * v
        p = axis(u)
        d = (axis(u + 0.001) - axis(u - 0.001)).normalized()
        a = d.cross(Z).normalized()
        b = d.cross(a)
        return p + (a * cos(phase) + b * sin(phase)) * radius(u) * (
            1 + 0.071 * sin(phase * 7 + u * 15)
        )

    shell(
        21,
        39,
        horn,
        lambda u, v: shade(
            bone if k == 0 else flesh,
            0.701 + 0.217 * cos(u * 16 * pi) + 0.163 * sin(tau * 3 * v + u * 11),
        ),
        1,
    )
    for j in range(8):
        u = j * 0.108 + 0.047
        trim(
            lambda t: horn(u, t),
            0.0031 if k == 0 else 0.0021,
            gilt if j % 3 == 0 else cream,
            18,
        )
    for j in range(3):
        line(
            [
                horn(u, 0.25 * j + 0.033 * sin(9 * u))
                for u in (0, 0.14, 0.26, 0.42, 0.58, 0.731, 0.869, 0.997)
            ],
            0.0034,
            brass,
            3,
            19,
            5,
        )
    p = axis(0.161) - 0.041 * Y
    oval(p, 0.024 * X, Y * 0.009, 0.029 * Z, burn)
    ring(p - Y * 0.009, 0.021 * X, 0.024 * Z, 0.0053, cream, 19, 6)
    oval(p - Y * 0.007, 0.016 * X, Y * 0.004, 0.016 * Z, dark)
    for j in range(7):
        a = j * tau / 7
        d = Q(Y, a) @ Z
        leaf(p - Y * 0.009 + d * 0.016, d * 0.024, 0.005, -Y, bone)
    for j in range(5):
        p = axis(0.291 + j * 0.126)
        if k == 0:
            leaf(
                p + Z * radius(0.291 + j * 0.126) * 0.611,
                Z * 0.029 - X * 0.017,
                0.007,
                -Y,
                bone,
            )
# The asymmetric face ornament must stay clear of the collar as the chin lifts.
incline = Q(Z, 0.221) @ Q(X, -0.291)
for j in range(face_start, len(points)):
    points[j] = head + incline @ (points[j] - head)
# Mother-of-pearl halo with hairline seams and twenty-five beaded spokes.
halo = V((0.029, 0.238, 2.004))
hinge("Halo", halo, "Spine")
for radius in (0.201, 0.224, 0.333, 0.344):
    ring(
        halo, radius * X, radius * Z, 0.006 if radius == 0.333 else 0.0038, brass, 76, 6
    )
for j in range(25):
    a = j * tau / 25
    d = Q(Y, a) @ Z

    def lamina(u, v):
        arc = Q(Y, a + tau / 25 * v) @ Z
        return (
            halo
            + arc * (0.207 + 0.126 * u)
            + Y * (0.009 * sin(pi * v) - 0.003 * cos(u * 18))
        )

    shell(
        6,
        8,
        lamina,
        lambda u, v: mix(
            silk, pearl, 0.533 + 0.317 * cos(6 * v + 4 * u) + 0.129 * sin(j * 8)
        ),
        2,
        False,
        0.131,
    )
    rod(halo + 0.192 * d, halo + 0.346 * d, 0.0037, gold, 3, 3, 6)
    bead(halo + 0.344 * d, 0.0081, gilt, 3, 7)
    leaf(halo + 0.312 * d, d * (0.116 if j % 2 else 0.074), 0.0037, -Y, brass)
    for k in range(3):
        bead(halo + d * (0.264 + 0.027 * k) - Y * 0.004, 0.0038, gold, 3, 6)
# The two pinions are intentionally unequal. Hollow pearl barbs over a bruised wing root.
shoulders = {}


def feather(p, d, w, n, col, shine=True):
    side = d.cross(n).normalized()
    curve = rand(-0.054, 0.033) * d.length

    def barb(u, v):
        t = 2 * v - 1
        width = w * (0.003 + abs(sin(pi * abs(u) ** 0.828)) ** 0.693) * (1 - 0.311 * u)
        flap = 0.7 * (1 - t * t) - 0.26 * abs(t)
        return (
            p
            + d * u
            + side * (width * t + curve * u * u)
            + n * (width * flap * 0.352 + 0.031 * sin(pi * u))
        )

    shell(
        4,
        8,
        barb,
        lambda u, v: shade(
            col, 0.847 + 0.162 * sin(7 * u + v * 4) + 0.24 * (1 - abs(v - 0.5) * 2)
        ),
        3 if shine else 0,
        False,
        0.176,
    )
    shell(
        3,
        6,
        lambda u, v: barb(u, v) - n * (0.013 * sin(pi * u) * sin(pi * v)),
        lambda u, v: shade(col, 0.63 + 0.214 * cos(7 * v)),
        0,
        True,
    )
    trim(lambda u: barb(u, 0.5), 0.0023, gilt if shine else brown, 7)
    if shine:
        trim(lambda u: barb(u, 0.009), 0.0021, brass, 7)
        for i in (0, 1):
            p1 = barb(0.522, 0.5)
            p2 = barb(0.807, i)
            rod(p1, p2, 0.00185, gilt, 3, 1, 4)


for s in (-1, 1):
    h = str(s)
    wing = V((0.17 * s, 0.211, 1.505))
    crest = V((0.716 * s, 0.406, 2.161 if s < 0 else 1.864))
    end = V((0.968 * s, 0.489, 1.513 if s < 0 else 1.479))
    hinge("Wing." + h, wing, "Spine")
    arm = [
        wing,
        wing + V((s * 0.179, 0.057, 0.063)),
        crest - V((s * 0.135, 0.073, 0.214)),
        crest,
    ]
    pipe(
        lambda t: spline(arm, t),
        lambda t: 0.056 + 0.026 * sin(pi * t),
        lambda u, v: shade(flesh, 0.667 + 0.204 * sin(5 * v + 4 * u)),
        0,
        18,
        12,
    )
    bead(crest, 0.083, brown, 0, 12)
    for j in range(8):
        if j > 0:
            p = spline(arm, j / 8)
            feather(
                p + 0.067 * Z - 0.051 * Y,
                V((0.104 * s, -0.072, -0.189)),
                0.091,
                -Y,
                vary(pearl),
            )
        t = 0.027 + j * 0.129
        p = spline(arm, t)
        d = V(
            (
                s * (0.052 + 0.061 * t),
                0.073,
                -(0.481 + 0.199 * t) * (0.812 if s > 0 else 1),
            )
        )
        feather(p, d, 0.098, -Y, mix(burn, flesh, t), False)
        for frontside in (-1, 1):
            g = Y * frontside
            feather(
                p + g * 0.075, d * 0.771, 0.083, g, mix(flesh, stone, t * 0.649), False
            )
            feather(
                p + g * 0.107 + 0.046 * Z,
                d * 0.432,
                0.078,
                g,
                mix(silk, bone, 0.867 * t),
                True,
            )
    hinge("Pinion." + h, crest, "Wing." + h)
    edge = [crest, crest + V((s * 0.101, 0.034, -0.091)), end + Z * 0.249, end]
    pipe(lambda t: spline(edge, t), lambda t: 0.059 - 0.047 * t, brown, 1, 14, 9)
    for i in range(8):
        u = i / 8
        p = spline(edge, u)
        d = V(
            (
                s * (0.063 + 0.131 * u),
                0.147,
                -(0.848 - 0.406 * u) * (1 if s < 0 else 0.792),
            )
        )
        feather(p, d, 0.096, -Y, mix(silk, cream, u), False)
        for g in (-Y, Y):
            feather(p + g * 0.052, d * 0.744, 0.082, g, vary(cream, 0.227), False)
            feather(p + g * 0.068, d * 0.437, 0.077, g, mix(bone, pearl, u), i % 2 == 0)
            feather(
                p + g * 0.061 + 0.046 * Z,
                d * 0.238 + s * 0.038 * X,
                0.056,
                g,
                vary(pearl),
                True,
            )
    chain(
        [
            crest + 0.048 * Z,
            crest + V((s * 0.071, -0.063, -0.026)),
            crest + V((s * 0.113, -0.056, -0.156)),
        ],
        11,
        0.007,
    )
# Single continuous cloth from lap to floor. Knee ridges are part of this surface.
bind("Body")


def gown(u, v):
    a = tau * v
    width, depth, cy, z = [
        spline(r, u)
        for r in zip(
            (0.143, 0.123, 0.054, 0.934),
            (0.309, 0.34, -0.092, 0.903),
            (0.372, 0.494, -0.211, 0.827),
            (0.401, 0.588, -0.212, 0.693),
            (0.409, 0.592, -0.196, 0.528),
            (0.419, 0.67, -0.147, 0.284),
            (0.501, 0.782, -0.112, 0.083),
            (0.566, 0.871, -0.058, 0.021),
            (0.649, 0.955, -0.036, 0.001),
        )
    ]
    folded = (
        0.021 * sin(16 * a + u * 1.861)
        + 0.014 * cos(23 * a + 4 * u)
        + 0.007 * cos(39 * a - u * 7)
    )
    folded *= 0.033 + u * 1.33
    x = (width + folded) * sin(a)
    y = cy - (depth + folded) * cos(a)
    left = gaussian(x + 0.198, y + 0.524, 0.179, 0.266)
    right = gaussian(x - 0.194, y + 0.617, 0.189, 0.261)
    z += (
        0.114 * left + 0.199 * right - 0.039 * gaussian(x, y + 0.581, 0.086, 0.357)
    ) * (1 - fade(u, 0.311, 0.513))
    z += 0.021 * sin(11 * a - u * 3) * sin(pi * u)
    return V((x, y, max(0.0, z)))


def linen(u, v):
    a = tau * v
    ember = (
        0.404 * fade(u, 0.546, 1)
        + 0.165 * cos(16 * a + u * 1.861)
        + 0.09 * sin(26 * a + u * 3.106)
    )
    return mix(silk, burn, ember)


shell(112, 39, gown, linen, 0, True, 0.201)
shell(72, 1, lambda u, v: V((0, 0, 0)).lerp(gown(1, v), u), brown, 0)
for u in (0.114, 0.638, 0.683, 0.854, 0.877, 0.914):
    trim(lambda t: gown(u, t), 0.0046, brass if u < 0.878 else gilt, 96)
for j in range(12):
    a = j / 12 + 0.017
    trim(lambda u: gown(0.13 + u * 0.751, a + 0.013 * sin(pi * u)), 0.0035, cream, 21)


# A narrow bandage of crimson sewing crosses the raised knee.
def seam(u, v):
    return (
        gown(0.087 + 0.641 * u, 0.078 + 0.029 * v - 0.021 * u) + Z * 0.006 - Y * 0.006
    )


shell(9, 27, seam, lambda u, v: shade(ruddy, 0.773 + 0.111 * cos(73 * u)), 0, True)
for v in (0, 1):
    trim(lambda u: seam(u, v), 0.0036, brass)
for i in range(29):
    a = seam(i / 31, 0.123)
    b = seam((i + 1) / 31, 0.818)
    rod(a, b, 0.0027, cream, 0, 1, 4)
# Fitted bodice under the beaded lace and long clavicular tendons.
bind("Spine")
neck = loft(
    [
        (0, 0.002, 1.407, 0.191, 0.168),
        (0, -0.006, 1.526, 0.189, 0.138),
        (0, -0.003, 1.608, 0.165, 0.119),
        (0, -0.001, 1.693, 0.114, 0.114),
        (0, -0.01, 1.813, 0.102, 0.101),
        (0, -0.023, 1.907, 0.122, 0.122),
    ],
    lambda u, v: shade(skin, 0.887 + 0.072 * sin(13 * v - u * 4)),
    0,
    37,
    21,
)
bodice = loft(
    [
        (0, 0.043, 0.713, 0.206, 0.221),
        (0, 0.039, 0.847, 0.283, 0.224),
        (0, 0.031, 1.026, 0.214, 0.165),
        (0, 0.012, 1.222, 0.221, 0.177),
        (0, -0.024, 1.371, 0.287, 0.198),
        (0, -0.016, 1.487, 0.304, 0.184),
        (0, 0, 1.552, 0.284, 0.158),
        (0, -0.002, 1.602, 0.157, 0.143),
    ],
    lambda u, v: mix(brown, cream, 0.589 + 0.17 * sin(76 * v - u * 4)),
    0,
    59,
    23,
    0.0065,
)
for s in (-1, 1):
    line(
        [
            neck(u, s * v)
            for u, v in [
                (0.037, 0.007),
                (0.41, 0.116),
                (0.689, 0.152),
                (0.836, 0.181),
                (0.916, 0.196),
            ]
        ],
        0.011,
        skin,
        0,
        13,
        6,
    )
    ps = [
        bodice(u, s * v) - 0.009 * Y
        for u, v in [
            (0.714, 0),
            (0.742, 0.043),
            (0.829, 0.101),
            (0.88, 0.139),
            (0.958, 0.2),
        ]
    ]
    chain(ps, 21, 0.0116)
    chain([p - 0.018 * Z - Y * 0.012 for p in ps], 24, 0.0079)
    for j in range(4):
        trim(
            lambda t: bodice(
                0.212 + 0.621 * t, s * (0.027 * j + 0.006 + 0.022 * sin(4 * t))
            ),
            0.0037,
            brass,
        )
    for j in range(5):
        p = spline(ps, 0.131 + j * 0.164)
        pearlwork(p - 0.038 * Z - 0.018 * Y, 0.0091)
    chain(
        [
            bodice(0.812, s * 0.237),
            bodice(0.708, s * 0.354) + 0.041 * Y,
            bodice(0.573, 0.5) + 0.027 * Y,
        ],
        18,
        0.0117,
    )
medallion(V((0, -0.232, 1.398)), -Y, 0.044)
pearlwork(V((0, -0.238, 1.344)), 0.018)
# A single continuous plait down the center back, crisscrossed with gold and pearl.
hinge("Plait", V((0, 0.131, 1.901)), "Spine")


def braid(u):
    return V(
        (
            0.024 * sin(u * 13),
            spline([0.086, 0.178, 0.256, 0.261, 0.251, 0.343, 0.417, 0.521, 0.659], u),
            1.979 - 1.831 * u,
        )
    )


for j in range(3):

    def thread(u):
        w = 0.043 * (1 - 0.793 * u)
        return braid(u) + w * (
            X * sin(11 * pi * u + j * tau / 3)
            + Y * cos(22 * pi * u + j * tau * 2 / 3) * 0.67
        )

    pipe(thread, lambda u: 0.061 * (1 - 0.869 * u), vary(hair), 0, 84, 8)
    for k in range(4):
        trim(
            lambda u: thread(u)
            + (0.044 * (1 - 0.852 * u))
            * (X * sin(k * pi / 2 + 0.07) + Y * cos(k * pi / 2 + 0.07)),
            0.0027,
            lock if k else brass,
            79,
        )
for j in range(6):
    p = braid(0.143 + 0.127 * j) + Y * (0.077 - 0.008 * j)
    medallion(p, Y, 0.019)
    pearlwork(p - 0.037 * Z, 0.014)
for s in (-1, 1):
    hinge("Tress." + str(s), head + 0.139 * s * X, "Spine")
    path = [
        head + 0.124 * s * X,
        head + V((0.171 * s, 0.016, -0.14)),
        V((0.164 * s, -0.042, 1.702)),
        V((0.189 * s, -0.12, 1.575)),
        V((0.208 * s, -0.158, 1.4)),
        V((0.178 * s, -0.142, 1.231)),
        V((0.146 * s, -0.161, 1.106)),
    ]
    for j in range(12):
        rand_phase = rand(0, pi * 2)

        def curl(u):
            a = rand_phase + 24 * u
            return (
                spline(path, u)
                + X * (0.026 * sin(a) + 0.011 * cos(33 * u + j))
                + Y * 0.026 * cos(a)
            )

        pipe(
            curl,
            lambda u: (0.017 if j < 5 else 0.004) * (0.017 + (1 - u) ** 0.721),
            vary(hair if j < 7 else lock),
            0,
            32,
            5,
        )
arms = {}
mask = V((0.083, -0.656, 1.119))
eyelet = mask + V((-0.041, -0.064, 0.139))
pinch = V((0.014, -0.688, 1.445))
needle = V((0.034, -0.019, -0.075))
eye = pinch - needle * 0.572
for s in (-1, 1):
    h = str(s)
    sh = V((s * 0.291, -0.005, 1.502))
    elbow = V((s * 0.432, -0.267, 1.206 if s == 1 else 1.267))
    wrist = V((0.339, -0.604, 1.178)) if s > 0 else V((-0.201, -0.597, 1.355))
    arms[s] = sh, elbow, wrist
    hinge("Sleeve." + h, sh, "Spine")
    d = (elbow - sh).normalized()
    normal = X.cross(d).normalized()
    side = d.cross(normal)
    oval(sh, X * 0.129, Y * 0.137, Z * 0.129, silk, 0, 14, 8)

    def sleeve(u, v):
        a = v * tau
        fold = 0.011 * sin(9 * a + 3 * u) + 0.007 * sin(15 * a + u)
        return (
            sh.lerp(elbow, u)
            + (side * sin(a) + normal * cos(a)) * (0.131 + 0.046 * u + fold)
            - Z * (0.142 * u**3 * max(0, -sin(a)) ** 2)
        )

    shell(
        34,
        13,
        sleeve,
        lambda u, v: mix(silk, brown, 0.391 * u + 0.23 * sin(9 * tau * v + 3 * u)),
        0,
        False,
    )
    for u in (0.27, 0.388, 0.9, 0.971):
        trim(lambda v: sleeve(u, v), 0.0054, gilt if u > 0.4 else brass, 28)
    shell(32, 3, lambda u, v: sleeve(1, v).lerp(elbow, u), brown, 0)
    for i in range(6):
        a = i * pi / 5
        n = s * X * sin(a) - Y * cos(a)
        feather(
            sh + 0.093 * n + Z * 0.094,
            V((s * 0.058, -0.046, -0.201)),
            0.071,
            n,
            vary(pearl),
            True,
        )
    hinge("Forearm." + h, elbow, "Sleeve." + h)
    oval(elbow, X * 0.148, Y * 0.133, Z * 0.149, silk, 0, 15, 9)
    pipe(
        lambda t: elbow.lerp(wrist, t),
        lambda t: 0.065 + 0.017 * sin(pi * t) - 0.022 * t,
        skin,
        0,
        9,
        14,
    )

    def drape(u, v):
        a = tau * v
        f = 0.022 * sin(8 * a - 5 * u) + 0.013 * sin(13 * a + u * 7)
        radius = 0.117 - 0.046 * u + 0.035 * sin(pi * u)
        c = elbow.lerp(wrist, 0.773 * u)
        return c + V(
            (
                (radius + f) * sin(a),
                (radius + f) * cos(a),
                (0.096 + f) * cos(a)
                - (0.325 - 0.19 * u) * (0.5 - 0.5 * cos(a))
                + 0.046 * sin(12 * v + u),
            )
        )

    shell(
        47,
        19,
        drape,
        lambda u, v: mix(cream, brown, 0.316 + 0.181 * sin(8 * v * tau - u * 5)),
        0,
        s > 0,
    )
    for j in (0.038, 0.849, 0.969, 1):
        trim(lambda t: drape(j, t), 0.005, brass if j != 1 else pearl, 42)
    for i in range(16):
        bead(drape(0.916, i / 16), 0.0089, gilt, 3, 6)
    d = (wrist - elbow).normalized()
    a = d.cross(Z).normalized()
    ring(wrist - 0.012 * d, a * 0.051, d.cross(a) * 0.051, 0.0041, brass, 17, 6)
    ring(wrist - 0.032 * d, a * 0.056, d.cross(a) * 0.056, 0.0053, gilt, 17, 6)
    hinge("Hand." + h, wrist, "Forearm." + h)

    def hand(x, y, z):
        return wrist + V((-s * x, y, z))

    palm = hand(0.055, -0.026, 0.013 if s == 1 else 0.042)
    axis = (palm - wrist).normalized()
    tangent = axis.cross(Y).normalized()
    oval(wrist, 0.051 * X, 0.045 * Y, 0.048 * Z, skin, 0, 14, 9)
    oval(palm, 0.089 * axis, 0.041 * Y, tangent * 0.064, skin, 0, 18, 10)
    for i in range(5):
        if s < 0:
            if i == 4:
                path = [
                    hand(0.041, -0.022, 0.018),
                    hand(0.109, -0.049, 0.027),
                    hand(0.173, -0.068, 0.053),
                    pinch + V((-0.007, 0.004, -0.009)),
                ]
            else:
                path = [
                    hand(0.104, -0.047, 0.109 - 0.026 * i),
                    hand(0.157 - 0.007 * i, -0.089, 0.136 - 0.031 * i),
                    hand(0.199 - 0.009 * i, -0.109, 0.128 - 0.033 * i),
                    pinch + V((-0.018 * i, -0.007 - 0.002 * i, 0.011 - 0.025 * i)),
                ]
        elif i == 4:
            path = [
                hand(0.038, -0.028, -0.016),
                hand(0.098, -0.082, -0.031),
                hand(0.143, -0.12, -0.034),
                hand(0.18, -0.131, -0.037),
            ]
        else:
            path = [
                hand(0.101, -0.037, 0.059 - 0.027 * i),
                hand(0.151, -0.044, 0.079 - 0.027 * i),
                hand(0.182, -0.067, 0.076 - 0.027 * i),
                hand(0.202, -0.098, 0.062 - 0.028 * i),
            ]
        hinge(f"Finger.{s}.{i}", path[0], "Hand." + h)
        thickness = 0.0189 if i == 4 else 0.0148 - 0.00049 * i
        p0 = path[0].lerp(palm, 0.479)
        strandpoints = [p0] + path
        pipe(
            lambda t: spline(strandpoints, t),
            lambda u: thickness * (1.172 + 0.103 * cos(8 * pi * u) - 0.346 * u),
            lambda u, v: mix(skin, flesh, 0.196 + 0.316 * u),
            0,
            11,
            8,
        )
        bead(path[-1], thickness * 0.887, flesh, 0, 8)
        tip = path[-1].lerp(path[-2], 0.218) - 0.011 * Y
        oval(
            tip,
            (path[-1] - path[-2]).normalized() * 0.011,
            Y * 0.0027,
            Z * 0.007,
            mix(flesh, cream, 0.34),
            1,
            8,
            5,
        )
        if i != 4:
            line(
                [
                    wrist - Y * 0.034,
                    palm + V((0, -0.029, 0.017 - 0.012 * i)),
                    path[0] - Y * 0.009,
                ],
                0.0018,
                mix(skin, flesh, 0.177),
                0,
                6,
                4,
            )
# Needle eye and puncture are the two anchors of an extensible silk strand.
hinge("Needle", pinch, "Hand.-1")
rod(eye, pinch + needle, lambda u: 0.0035 * (1.16 - u**6), gold, 3, 7, 7)
ring(eye, Y * 0.005, needle.normalized() * 0.012, 0.0023, gilt, 10, 4)
hinge("Mask", mask, "Hand.1")


def linenmask(u, v):
    a = v * tau
    w = 0.158 * sin(pi * u) ** 0.521
    return mask + V(
        (
            w * sin(a),
            -0.101 * sin(pi * u) ** 0.68 * cos(a) + 0.004 * sin(15 * a + u * 6),
            -0.147 + 0.299 * u,
        )
    )


shell(
    32,
    22,
    linenmask,
    lambda u, v: mix(cream, brown, 0.041 + 0.16 * sin(19 * v + 6 * u)),
    0,
    False,
    0.233,
)
for k in (0.143, 0.212, 0.843):
    trim(lambda t: linenmask(k, t), 0.0041, brass, 28)
for s in (-1, 1):
    p = mask + V((s * 0.129, -0.063, 0))
    ring(p, 0.032 * X + 0.028 * Y * s, 0.045 * Z, 0.0059, gilt, 18, 6)
    medallion(p, -Y, 0.015)
    strand(
        [
            p,
            p + X * s * 0.042 - 0.05 * Z,
            p + X * s * 0.059 - 0.141 * Z,
            p + X * s * 0.022 + Y * 0.052 - 0.246 * Z,
        ],
        0.011,
        bone,
    )
    ps = [
        mask + V((0.128 * s, -0.057, -0.039)),
        mask + V((0.093 * s, -0.08, 0.024)),
        mask + V((0.07 * s, -0.081, 0.066)),
        eyelet,
    ]
    chain(ps, 18, 0.0057)
line(
    [eyelet + Y * 0.051, eyelet, eyelet - Y * 0.013, mask - Y * 0.113 + Z * 0.036],
    0.011,
    cream,
)
medallion(eyelet, -Y, 0.012)
mouth = mask - 0.103 * Y - 0.027 * Z
oval(mouth, X * 0.078, Y * 0.017, Z * 0.048, dark, 1, 17, 9)
for k in (0, 1):
    if k:
        hinge("Jaw", mouth + 0.065 * Y, "Mask")

    def lip(u):
        return mouth + V(
            (
                0.159 * (u - 0.5),
                -0.018 * sin(u * pi),
                (0.036 - 0.078 * k) * sin(u * pi) + 0.004 * cos(u * 4 * pi),
            )
        )

    pipe(lip, lambda u: 0.007 + 0.008 * sin(pi * u), ruddy, 0, 16, 8)
    for j in range(7):
        p = lip(0.156 + 0.115 * j) + 0.004 * Y + Z * (-0.014 + 0.028 * k)
        oval(p, X * 0.008, Y * 0.008, Z * 0.012, stone, 0, 8, 5)
# Bones for the two thread lengths, one between the living mask and
# needle eye, one projected in the unfolding stitch.
hinge("Thread", eyelet)
rod(eyelet, eyelet + 0.1 * Z, 0.0034, gold, 3, 1, 6)
hinge("Stitch", mouth)
rod(mouth, mouth + 0.1 * Z, 0.0059, gilt, 4, 1, 6)
for i in range(2):
    pipe(
        lambda t: mouth
        + Z * 0.1 * t
        + (-1) ** i
        * sin(pi * t)
        * (0.043 * X * cos(7 * pi * t) + 0.023 * Y * sin(7 * pi * t)),
        0.0037,
        gold,
        3,
        39,
        5,
    )
hinge("Knot", mouth)
for j in range(6):
    d = Q(Y, j * tau / 6) @ Z
    ring(mouth + d * 0.047, d * 0.046, d.cross(Y) * 0.023, 0.0057, gilt, 14, 5)
bead(mouth, 0.031, gold, 4)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("The second mouth")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Noon linen", 0.036, 0.746),
    ("Oxide", 0.023, 0.437),
    ("Lead glass", 0.116, 0.149),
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
        shader.inputs["Emission Color"].default_value = (1, 0.634, 0.193, 1)
        shader.inputs["Emission Strength"].default_value = 2.68
    mesh.materials.append(mat)
obj = bpy.data.objects.new("Nerin Veil · Maker of Breathing Masks", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 104, "Move": 48, "Attack": 82, "Hit": 24, "Victory": 108, "Yield": 78}


def pose(action, t, r, key, beat):
    f = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / f, b / f, c / f, d / f)

    sew = (action == "Idle") * pulse(11, 33, 38, 67)
    idle = (action == "Idle") * sin(r)
    walk = (action == "Move") * sin(r)
    wingbeat = (action == "Move") * sin(2 * r)
    attack = action == "Attack"
    draw = attack * pulse(4, 23, 29, 39)
    openwing = attack * pulse(7, 33, 42, 71)
    cast = attack * pulse(27, 39, 48, 72)
    bolt = attack * pulse(31, 41, 41, 63)
    win = action == "Victory"
    praise = win * pulse(0, 38, 71, 107)
    sing = win * pulse(21, 55, 65, 91)
    shock = (action == "Hit") * pulse(0, 6, 8, 22)
    bow = beat("Yield", 0.064, 0.891)
    shut = beat("Yield", 0.361, 0.974)
    shift = V((0.026 * walk, 0.035 * wingbeat, 0))
    q = Q(Z, 0.093 * walk)
    sq = Q(
        X,
        0.068 * sew
        - 0.074 * draw
        + 0.179 * cast
        - 0.117 * praise
        - 0.191 * shock
        + 0.407 * bow
        + 0.048 * wingbeat,
    ) @ Q(
        Z,
        -0.168 * draw
        + 0.123 * cast
        + 0.024 * idle
        - 0.279 * shock
        + 0.119 * shut
        - 0.161 * walk,
    )
    key("Body", q, shift)
    key("Spine", sq)
    nod = Q(
        X,
        0.187 * sew
        + 0.106 * draw
        - 0.127 * cast
        - 0.114 * sing
        - 0.067 * shock
        + 0.239 * shut
        + 0.042 * idle
        - 0.041 * walk,
    ) @ Q(
        Z,
        -0.176 * sew
        - 0.165 * cast
        - 0.107 * sing
        + 0.173 * shock
        + 0.124 * idle
        + 0.161 * walk,
    )
    key("Head", nod)
    key(
        "Halo",
        Q(
            Y,
            0.096 * idle
            + 0.166 * walk
            - 0.283 * draw
            + 0.528 * cast
            - 0.188 * shock
            + 0.519 * sing
            + 0.661 * shut,
        ),
    )
    key(
        "Plait",
        Q(
            X,
            0.053 * idle
            + 0.044 * wingbeat
            - 0.265 * bow
            + 0.066 * cast
            + 0.117 * shock,
        )
        @ Q(Y, 0.077 * walk - 0.086 * draw + 0.081 * sing),
    )
    for s in (-1, 1):
        h = str(s)
        key(
            "Tress." + h,
            Q(Y, -s * (0.048 * idle + 0.121 * cast + 0.188 * shock - 0.071 * shut))
            @ Q(
                X,
                0.083 * walk - 0.113 * sew - 0.257 * bow - 0.096 * cast - 0.057 * sing,
            ),
        )
        span = (
            0.54 * openwing
            + 0.264 * praise
            + 0.166 * shock
            - 0.416 * bow
            + 0.041 * s * idle
            + 0.271 * walk
        )
        key(
            "Wing." + h,
            Q(Y, -s * span)
            @ Q(
                Z,
                s
                * (
                    0.034 * idle
                    + 0.326 * wingbeat
                    - 0.286 * openwing
                    + 0.146 * bow
                    - 0.266 * praise
                ),
            ),
        )
        key(
            "Pinion." + h,
            Q(
                Y,
                -s
                * (
                    0.683 * openwing
                    - 0.071 * s * idle
                    + 0.291 * wingbeat
                    + 0.481 * praise
                    - 0.398 * shut
                    + 0.264 * shock
                ),
            )
            @ Q(X, 0.224 * cast + 0.143 * sing + 0.053 * idle - 0.393 * shut),
        )
        a, b, c = arms[s]
        if s < 0:
            goal = c + V(
                (
                    0.027 * sew
                    - 0.297 * draw
                    - 0.198 * cast
                    - 0.127 * sing
                    - 0.196 * shock
                    - 0.061 * bow,
                    -0.033 * sew
                    + 0.16 * draw
                    - 0.111 * cast
                    + 0.081 * shock
                    + 0.164 * bow,
                    0.027 * idle
                    + 0.051 * walk
                    - 0.114 * sew
                    + 0.344 * draw
                    + 0.204 * praise
                    + 0.081 * shock
                    - 0.239 * bow,
                )
            )
            orient = Q(Z, -0.388 * draw + 0.209 * cast + 0.119 * walk) @ Q(
                Y,
                0.127 * sew
                + 0.031 * idle
                - 0.289 * sing
                - 0.137 * draw
                - 0.271 * cast
                + 0.162 * bow,
            )
        else:
            goal = c + V(
                (
                    -0.063 * draw - 0.081 * cast - 0.139 * praise - 0.043 * bow,
                    0.079 * draw - 0.151 * cast + 0.084 * shock + 0.033 * bow,
                    0.031 * walk
                    + 0.016 * idle
                    + 0.012 * sew
                    + 0.26 * draw
                    + 0.173 * cast
                    + 0.508 * praise
                    + 0.132 * shock
                    - 0.04 * bow,
                )
            )
            orient = Q(
                Y,
                0.051 * idle
                - 0.058 * walk
                + 0.099 * draw
                + 0.051 * cast
                + 0.27 * praise
                - 0.138 * shut,
            ) @ Q(
                X,
                0.144 * draw
                + 0.119 * cast
                - 0.056 * sew
                + 0.188 * sing
                + 0.163 * shock,
            )
        start = root + shift + q @ (spine - root + sq @ (a - spine))
        u, v = b - a, c - b
        axis = goal - start
        d = axis.normalized()
        length = min(axis.length, u.length + v.length - 0.001)
        axis = d * length
        pole = s * 0.754 * X - Z + 0.271 * Y
        pole = (pole - d * d.dot(pole)).normalized()
        along = (u.length_squared - v.length_squared + length * length) / (2 * length)
        knee = d * along + pole * max(0, u.length_squared - along**2) ** 0.5
        upper = u.rotation_difference(knee)
        lower = v.rotation_difference(axis - knee)
        key("Sleeve." + h, (q @ sq).inverted() @ upper)
        key("Forearm." + h, upper.inverted() @ lower)
        key("Hand." + h, lower.inverted() @ orient)
        for i in range(5):
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.043 * idle
                        + 0.041 * walk
                        - 0.154 * openwing
                        + 0.111 * sew
                        + 0.123 * shock
                        - 0.079 * bow
                        + 0.111 * sing
                    )
                    * (i in (2, 3)),
                ),
            )
        if s < 0:
            tip = start + axis + orient @ (eye - c)
        else:
            hole = start + axis + orient @ (eyelet - c)
            origin = start + axis + orient @ (mouth - c)
    key(
        "Jaw",
        Q(
            X,
            0.113 * sew
            + 0.148 * draw
            + 0.419 * cast
            + 0.432 * sing
            + 0.077 * idle
            + 0.127 * walk
            + 0.116 * shock
            + 0.062 * bow,
        ),
    )

    def anchor(name, rest, pos, orient, scale):
        key(
            name,
            q.inverted() @ orient,
            q.inverted() @ (pos - root - shift) - (rest - root),
        )
        b = rig.pose.bones[name]
        b.scale = scale
        b.keyframe_insert("scale", frame=round(t * f))

    def stretch(name, rest, pos, end, w):
        ray = end - pos
        anchor(
            name,
            rest,
            pos,
            Z.rotation_difference(ray.normalized()),
            V((w, ray.length * 10, w)),
        )

    stretch("Thread", eyelet, hole, tip, 1)
    weight = 0.001 + attack * pulse(30, 37, 46, 58)
    point = origin.lerp(V((0, -2.257, 1.381)), bolt) - Y * 0.002
    stretch("Stitch", mouth, origin, point, weight)
    anchor("Knot", mouth, point, Q(Y, r * 2), V((weight,) * 3))


bake(rig, tuple(counts.values()), pose)
