"""Seraphel Orr, The Noon That Kneels. Blender 4.3 -- original.glb model.glb."""

import sys, bpy, random, hashlib
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "f9842525dfedbb5e3bad642204b601279f73407da15812d1d824814d0867bfff"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
old = next(o for o in bpy.context.scene.objects if o.type == "MESH")
assert len(old.data.vertices) > 29000 and old.find_armature().data.bones["halo"]
assert 2.58 < old.dimensions.z < 2.73, old.dimensions.z
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Arch-Lumen Seraphel Orr"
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


root = V((0, 0.003, 1.265))
spine = V((0, -0.027, 1.458))
neck = V((0, -0.014, 1.976))
head = V((0, -0.049, 2.167))
center = V((0, 0.304, 2.224))
hinge("Body", root, None)
hinge("Spine", spine)
hinge("Head", head, "Spine")
# Eleven lancets measured around the window. The burn at nine cuts
# through the panel, with a few teeth of lead and a thorn of black glass.
hinge("Rose", center, "Spine")
for r, d, k, c in [
    (0.103, 0, 0.009, brass),
    (0.123, 0, 0.009, gold),
    (0.389, 0, 0.006, brass),
    (0.407, 0, 0.013, wax),
    (0.424, 0, 0.019, stone),
    (0.44, 0, 0.008, ivory),
]:
    ring(center + Y * d, X * r, Z * r, k, c, 96, 8)
for s in (-1, 1):
    for r in (0.408, 0.425, 0.438):
        ring(center + s * 0.018 * Y, X * r, Z * r, 0.0028, gold, 103, 5)
for j in range(11):
    angle = tau * j / 11
    axis = Q(Y, angle) @ Z
    across = Q(Y, angle) @ X

    def place(x, y, z):
        return center + across * x + Y * y + axis * z

    offset = Q(Y, angle + pi / 11) @ Z
    pipe(
        lambda t: center + offset * (0.089 + 0.346 * t),
        lambda t: 0.008 + 0.004 * t,
        porcelain,
        3,
        7,
        9,
    )
    for s in (-1, 1):
        rod(
            center + offset * 0.117 + Y * 0.009 * s,
            center + offset * 0.438 + Y * 0.011 * s,
            0.0022,
            gilt,
            3,
            3,
            5,
        )

        def arch(t):
            return place(
                s * spline([0, 0.032, 0.047, 0.064, 0.071, 0.065, 0.043, 0], t),
                0,
                spline([0.142, 0.179, 0.234, 0.298, 0.351, 0.378, 0.405, 0.412], t),
            )

        pipe(arch, 0.0093, porcelain if j != 9 else brass, 3, 28, 7)
        for k in (-1, 1):
            pipe(lambda t: arch(t) + Y * 0.0091 * k, 0.00246, gold, 3, 28, 4)
        path = [
            place(x * s, 0, z)
            for x, z in [
                (0, 0.114),
                (0.021, 0.121),
                (0.038, 0.137),
                (0.031, 0.166),
                (0.003, 0.167),
            ]
        ]
        pipe(lambda t: spline(path, t), 0.0046, brass, 3, 13, 6)
        path = [
            place(x * s, 0, z)
            for x, z in [
                (0, 0.278),
                (0.013, 0.316),
                (0.032, 0.347),
                (0.034, 0.374),
                (0.023, 0.391),
                (0, 0.409),
            ]
        ]
        a = place(0, 0, 0.157)
        if j == 9:
            for i in range(6):
                t = 0.21 + 0.12 * i
                p = arch(t)
                tip = p + V((0.004, 0.009, 0.002)) - across * s * rand(0.005, 0.026)
                line([p, tip, tip + 0.017 * axis], 0.0035, brass, 3, 7, 4)
                if i in (0, 3, 5):
                    lozenge(
                        p - across * 0.007 * s,
                        0.009 * axis,
                        0.004 * Y,
                        0.019 * across,
                        coal,
                    )
            continue

        def glass(u, v):
            p = arch(u)
            return (
                p
                - across * p.dot(across) * (1 - v)
                + across * center.dot(across) * (1 - v)
                + Y * (0.0024 * sin(v * 7 + 11 * u) + 0.004 * v * v)
            )

        shell(
            7,
            27,
            glass,
            lambda u, v: shade(
                coal, 1.204 + 0.468 * sin(8 * u - 3 * v + j) + 0.278 * sin(9 * v)
            ),
            2,
            s < 0,
            0.242,
        )
        for side in (-1, 1):

            def trace(ps):
                line([p + Y * 0.0066 * side for p in ps], 0.0026, gilt, 3, 13, 4)

            trace(path)
            trace(
                [
                    place(s * x, 0, z)
                    for x, z in [
                        (0, 0.234),
                        (0.034, 0.26),
                        (0.046, 0.292),
                        (0.031, 0.315),
                        (0, 0.274),
                    ]
                ]
            )
            trace(
                [
                    place(s * x, 0, z)
                    for x, z in [
                        (0.034, 0.347),
                        (0.049, 0.352),
                        (0.058, 0.34),
                        (0.047, 0.309),
                        (0.063, 0.302),
                    ]
                ]
            )
            trace(
                [
                    place(s * x, 0, z)
                    for x, z in [(0, 0.159), (0.023, 0.186), (0.027, 0.226), (0, 0.247)]
                ]
            )
            if s == 1:
                rod(
                    place(0, side * 0.006, 0.153),
                    place(0, side * 0.007, 0.277),
                    0.0024,
                    gilt,
                    3,
                    4,
                    5,
                )
                lozenge(
                    place(0, side * 0.011, 0.278),
                    0.007 * across,
                    0.005 * Y,
                    0.013 * axis,
                    gold,
                )
    medallion(place(0, -0.011, 0.119), -Y, 0.012)
    if j in (0, 2, 4, 7, 9):
        lozenge(place(0, 0, 0.441), across * 0.024, Y * 0.019, axis * 0.029, porcelain)
        lozenge(place(0, -0.016, 0.441), across * 0.011, Y * 0.009, axis * 0.022, gold)
        lozenge(place(0, 0.016, 0.441), across * 0.011, Y * 0.009, axis * 0.022, gold)
    for k in (-1, 1):
        p = center + offset * 0.419 + Y * 0.019 * k
        lozenge(p, Q(Y, angle + pi / 11) @ X * 0.009, Y * 0.004, 0.022 * offset, brass)
ring(center, 0.064 * X, 0.064 * Z, 0.009, brass)
for j in range(11):
    d = Q(Y, tau * j / 11) @ Z
    rod(center + 0.058 * d, center + 0.108 * d, 0.0056, brass, 3, 4, 6)
oval(center, 0.063 * X, 0.023 * Y, 0.063 * Z, coal, 2, 18)
medallion(center + 0.017 * Y, Y, 0.038)
bind("Spine")
for s in (-1, 1):
    line(
        [
            center,
            center - Y * 0.093 + X * 0.047 * s,
            V((s * 0.127, 0.189, 2.033)),
            V((s * 0.19, 0.12, 1.849)),
        ],
        0.023,
        brass,
        3,
        18,
    )
# A mortal effigy remains just visible behind the blackened funerary grille.
bind("Head")


def at(x, y, z):
    return head + V((x, y, z))


loft(
    [
        row(at(0, -0.061, -0.113), 0.024, 0.014),
        row(at(0, -0.044, -0.094), 0.051, 0.037),
        row(at(0, -0.016, -0.066), 0.076, 0.073),
        row(at(0, -0.004, -0.012), 0.087, 0.096),
        row(at(0, 0, 0.041), 0.083, 0.101),
        row(at(0, 0, 0.074), 0.078, 0.081),
        row(at(0, 0.007, 0.11), 0.052, 0.049),
        row(at(0, 0.007, 0.126), 0.003, 0.004),
    ],
    lining,
    2,
    36,
    31,
)
loft(
    [
        row(at(0, -0.095, 0.046), 0.008, 0.004),
        row(at(0, -0.101, 0.021), 0.012, 0.012),
        row(at(0, -0.105, -0.01), 0.009, 0.014),
        row(at(0, -0.117, -0.021), 0.019, 0.014),
        row(at(0, -0.108, -0.026), 0.013, 0.008),
    ],
    coal,
    1,
    17,
    12,
)
for s in (-1, 1):
    p = at(0.031 * s, -0.093, 0.011)
    oval(p, 0.024 * X, 0.013 * Y, 0.011 * Z, black, 1)
    line(
        [
            p + X * (s * x) - Y * 0.012 + Z * z
            for x, z in [(-0.016, -0.001), (0, 0.003), (0.021, 0.005)]
        ],
        0.00152,
        bone,
        2,
    )
    line(
        [
            p + V((s * x, y, z))
            for x, y, z in [
                (-0.024, -0.01, 0.023),
                (-0.004, -0.013, 0.021),
                (0.018, -0.002, 0.024),
                (0.032, 0.013, 0.011),
            ]
        ],
        0.0068,
        coal,
    )
    line(
        [
            at(0.026 * s, -0.091, -0.012),
            at(0.048 * s, -0.081, -0.017),
            at(0.072 * s, -0.042, -0.037),
        ],
        0.012,
        coal,
    )
    oval(at(0.011 * s, -0.118, -0.025), 0.004 * X, 0.005 * Y, 0.002 * Z, black, 2)
line(
    [
        at(x, -0.094 + 0.005 * (x / 0.023) ** 2, -0.053 + 0.002 * cos(86 * x))
        for x in (-0.023, -0.012, 0, 0.012, 0.023)
    ],
    0.0031,
    brown,
)
line(
    [
        at(x, -0.093 + 0.005 * (x / 0.023) ** 2, -0.051)
        for x in (-0.023, -0.012, 0, 0.012, 0.023)
    ],
    0.0014,
    black,
)


def arch(t):
    return spline(
        [
            V(p)
            for p in [
                (0, -0.142, -0.134),
                (0.059, -0.134, -0.09),
                (0.084, -0.113, -0.025),
                (0.087, -0.105, 0.037),
                (0.062, -0.116, 0.098),
                (0, -0.139, 0.137),
            ]
        ],
        t,
    )


for s in (-1, 1):

    def point(u):
        p = arch(u)
        return head + V((s * p.x, p.y, p.z))

    pipe(point, 0.0096, wax, 3, 29, 9)
    pipe(lambda t: point(t) - Y * 0.01, 0.00325, gold, 3, 29, 7)
    for j in range(17):
        p = point((j + 0.5) / 17) - Y * 0.009
        bead(p, 0.0047, brass if j % 2 else gold, 3, 6)

    def tracery(path, w=0.00256):
        ps = [at(s * x, y, z) for x, y, z in path]
        pipe(lambda t: spline(ps, t), w, chased, 3, 17, 5)

    tracery(
        [
            (0.005, -0.144, -0.126),
            (0.028, -0.143, -0.045),
            (0.021, -0.143, 0.013),
            (0.036, -0.141, 0.086),
            (0.005, -0.146, 0.134),
        ]
    )
    tracery(
        [
            (0.028, -0.143, -0.061),
            (0.051, -0.13, -0.023),
            (0.043, -0.132, 0.006),
            (0.053, -0.128, 0.039),
            (0.075, -0.117, 0.068),
        ]
    )
    tracery(
        [
            (0.009, -0.146, 0.006),
            (0.037, -0.138, 0.033),
            (0.068, -0.125, 0.024),
            (0.084, -0.113, 0.004),
        ]
    )
    tracery(
        [
            (0.011, -0.143, 0.002),
            (0.036, -0.136, -0.017),
            (0.067, -0.123, -0.009),
            (0.085, -0.116, 0.003),
        ]
    )
    for j in range(6):
        p = at(s * 0.017, -0.146, 0.006)
        d = Q(Y, s * (0.343 + 0.474 * j)) @ Z
        leaf(p, d * (0.029 + 0.009 * (j % 2)), 0.0043, -Y, brass if j % 2 else gold)
rod(at(0, -0.144, -0.119), at(0, -0.144, 0.144), 0.0036, gold, 3)
lozenge(at(0, -0.146, 0.003), 0.021 * X, 0.008 * Y, 0.044 * Z, gold)
lozenge(at(0, -0.151, 0.003), 0.013 * X, 0.008 * Y, 0.032 * Z, coal)
lozenge(at(0, -0.156, 0.002), 0.006 * X, 0.005 * Y, 0.018 * Z, chased)
lozenge(at(0, -0.144, -0.114), 0.022 * X, 0.017 * Y, 0.034 * Z, wax)


# Lined hood. The second shell follows the outer folds with a darker return.
def hood(u, v):
    a = (2 * v - 1) * spline([pi, 2.956, 2.571, 2.367, 2.447, 2.637], u)
    r = spline([0.004, 0.083, 0.126, 0.141, 0.147, 0.164], u)
    d = spline([0.101, 0.146, 0.165, 0.174, 0.163, 0.181], u)
    z = spline([0.161, 0.13, 0.083, 0.006, -0.097, -0.187], u)
    f = 0.005 * u * cos(18 * a + u * 2)
    return at((r + f) * sin(a), 0.004 + (d + f) * cos(a), z)


for k in (0, 1):
    shell(
        48,
        18,
        lambda u, v: hood(u, v).lerp(head, k * 0.057),
        porcelain if k == 0 else burn,
        0,
        k == 1,
        0.051,
    )
for s in (-1, 1):
    pipe(lambda t: hood(t, 1 if s > 0 else 0), 0.0058, gilt, 3, 26, 6)
    pipe(lambda t: hood(t, 0.988 if s > 0 else 0.012), 0.0041, wax, 0, 26, 6)
    line(
        [
            at(0, -0.124, 0.152),
            at(0.068 * s, -0.107, 0.123),
            at(0.09 * s, -0.111, 0.071),
            at(0.093 * s, -0.112, 0.007),
            at(0.091 * s, -0.119, -0.066),
        ],
        0.009,
        ivory,
    )
    hinge("Veil." + str(s), at(0.117 * s, -0.072, -0.036), "Head")

    def scarf(u, v):
        x, y, z, w = [
            spline(vals, u)
            for vals in zip(
                (0.119, -0.092, 0.027, 0.032),
                (0.128, -0.086, -0.122, 0.034),
                (0.144, -0.131, -0.229, 0.052),
                (0.144, -0.19, -0.318, 0.058),
                (0.125, -0.211, -0.476, 0.061),
                (0.117, -0.19, -0.681, 0.064),
                (0.138, -0.164, -0.84, 0.053),
            )
        ]
        f = 0.007 * sin(14 * v + 4 * u) + 0.011 * sin(7 * v - 3 * u)
        return at(
            s * (x + w * (2 * v - 1)), y + f + 0.019 * v * v, z + 0.109 * v * u**4
        )

    shell(
        20,
        32,
        scarf,
        lambda u, v: shade(wax, 0.822 + 0.182 * cos(8 * v - 2 * u)),
        0,
        s > 0,
        0.047,
    )
    shell(20, 32, lambda u, v: scarf(u, v) + 0.007 * Y, bone, 0, s < 0)
    for j in (0, 0.08, 0.88, 0.95, 1):
        pipe(
            lambda t: scarf(t, j),
            0.0033 if j in (0, 1) else 0.00144,
            gilt if j in (0.08, 0.95) else ivory,
            3,
            34,
            5,
        )
    for i in range(31):
        p = scarf((i + 0.5) / 31, 0.872) - 0.0015 * Y
        lozenge(p, 0.003 * X, 0.002 * Y, 0.007 * Z, brass)
hinge("Mantle", at(0, 0.046, -0.069), "Head")


def cape(u, v):
    a = (2 * v - 1) * (2.54 - 0.745 * u)
    w = 0.144 + 0.216 * sin(pi * 0.623 * u) + 0.014 * sin(8 * a + u)
    return at(
        w * sin(a),
        0.027 + 0.091 * u + (0.155 + 0.031 * u + 0.016 * cos(7 * a - 3 * u)) * cos(a),
        -0.061 - 0.592 * u + 0.137 * (2 * v - 1) ** 2 * u,
    )


shell(54, 24, cape, porcelain, 0, False, 0.063)
shell(54, 24, lambda u, v: cape(u, v) - Y * 0.009, burn, 0, True)
pipe(lambda t: cape(1, t), 0.006, gilt, 3, 61)
for k in (0, 1):
    pipe(lambda t: cape(t, k), 0.0047, gold, 3, 29)


# Riveted cuirass wrapping a blackened rib cage. Each flange has a return.
def trim(fn, r=0.004, c=gilt, m=32):
    pipe(fn, r, c, 3, m, 5)


def brocade(fn, count):
    for j in range(count):
        p = fn((j + 0.5) / count)
        d = fn((j + 0.82) / count) - fn((j + 0.18) / count)
        lozenge(p, 0.004 * X, 0.003 * Y, d * 0.34, brass)


bind("Spine")
loft(
    [
        row(V((0, 0, 1.839)), 0.127, 0.122),
        row(neck, 0.087, 0.086),
        row(head, 0.083, 0.081),
    ],
    coal,
    1,
    34,
    16,
)
for j in range(5):
    ring(neck + Z * (0.027 * j), X * 0.094, Y * 0.091, 0.0072, brass)
loft(
    [
        (0, 0.005, 1.211, 0.164, 0.118),
        (0, 0, 1.397, 0.182, 0.131),
        (0, 0, 1.558, 0.186, 0.122),
        (0, 0, 1.802, 0.249, 0.169),
        (0, 0, 1.911, 0.204, 0.139),
        (0, 0, 1.98, 0.116, 0.106),
    ],
    lining,
    1,
)


def cuirass(u, v):
    a = tau * v
    x, d, z = [
        spline(vals, u)
        for vals in zip(
            (0.214, 0.161, 1.278),
            (0.198, 0.148, 1.373),
            (0.211, 0.151, 1.531),
            (0.264, 0.184, 1.724),
            (0.287, 0.17, 1.837),
            (0.232, 0.137, 1.916),
            (0.139, 0.12, 1.942),
        )
    ]
    keel = 0.013 * abs(cos(8 * a)) ** 7
    return V(
        (
            (x + keel) * sin(a),
            -(d + keel) * cos(a),
            z - 0.09 * cos(a) ** 7 * (1 - u) ** 2,
        )
    )


shell(64, 34, cuirass, porcelain, 3, False, 0.057)
for k in (0.016, 0.041, 0.952, 0.997):
    trim(lambda t: cuirass(k, t), 0.0068)
for s in (-1, 1):
    for j in range(3):
        path = lambda t: cuirass(t, s * (0.137 + 0.06 * j + 0.022 * cos(pi * t)))
        trim(path, 0.0028, brass)
        for k in range(8):
            bead(path(0.12 + 0.106 * k), 0.0057, gold, 3, 6)
    for i in range(5):

        def lame(u, v):
            t = 0.067 + i * 0.082 + 0.117 * u + 0.067 * sin(pi * v)
            p = cuirass(t, s * (0.093 + 0.272 * v))
            return p + V((s * (0.011 + 0.014 * u) * sin(pi * v), -0.003, 0.007 * u))

        shell(17, 6, lame, porcelain, 3, s < 0, 0.053)
        trim(lambda t: lame(0.971, t), 0.004, brass, 19)
        medallion(lame(0.944, 0.478), X * s, 0.011)
for back in (False, True):
    k = 1 if back else -1

    def window(u, v):
        w = (0.093 if back else 0.079) * (0.114 + abs(sin(pi * u)) ** 0.817)
        p = cuirass(0.058 + 0.861 * u, 0.5 if back else 0)
        return p + X * (w * (v * 2 - 1)) + k * Y * (0.014 + 0.016 * sin(v * pi))

    shell(16, 33, window, lining, 2, back, 0.26)
    for i in (0, 1):
        trim(lambda t: window(t, i), 0.0076, gold, 32)
        trim(lambda t: window(t, 0.128 + 0.742 * i), 0.0026, brass, 32)
    trim(lambda t: window(t, 0.5), 0.0058, gilt, 31)
    for s in (-1, 1):
        for j in range(3):
            p = window(0.143 + j * 0.228, 0.5)
            arc = [
                window(
                    0.143 + j * 0.228 + t * 0.231,
                    0.5 + s * (0.295 * sin(pi * t) ** 0.727),
                )
                for t in (0, 0.25, 0.5, 0.75, 1)
            ]
            line(arc, 0.0046, chased, 3, 19, 5)
            leaf(p, k * 0.009 * Y + s * 0.027 * X + Z * 0.069, 0.007, Y * k, gold)
            medallion(p + k * 0.008 * Y, k * Y, 0.013)
    if back:
        for i in range(10):
            p = window(0.146 + i * 0.076, 0.5) + 0.014 * Y
            lozenge(p, X * 0.021, Y * 0.011, Z * 0.028, wax)
            bead(p + Y * 0.012, 0.007, gold, 3, 8)
    else:
        p = window(0.684, 0.5) - Y * 0.015
        for i in range(8):
            leaf(
                p,
                Q(Y, i * tau / 8) @ Z * (0.047 if i % 2 else 0.066),
                0.0061,
                -Y,
                chased,
            )
        lozenge(p - 0.003 * Y, 0.016 * X, 0.009 * Y, 0.023 * Z, porcelain)
bind("Body")
oval(root, 0.216 * X, 0.157 * Y, 0.167 * Z, lining, 1, 26)
for j in range(3):

    def waist(u, v):
        a = tau * v
        w = 0.222 + 0.013 * u - 0.007 * j
        return V(
            (
                w * sin(a),
                -0.758 * w * cos(a),
                1.357 - 0.059 * j - 0.077 * u - 0.064 * cos(a) ** 9,
            )
        )

    shell(43, 5, waist, porcelain, 3, True)
    trim(lambda t: waist(1, t), 0.0059, gilt, 43)
    for s in (-1, 1):
        medallion(waist(0.756, 0.202 * s), s * X, 0.017)
medallion(V((0, -0.198, 1.258)), -Y, 0.039)
for s in (-1, 1):
    hinge("Train." + str(s), V((s * 0.117, 0.089, 1.359)), "Body")

    def train(u, v):
        a = s * (1.316 + 1.99 * v + 0.233 * u)
        f = 0.023 * cos(28 * v + 3 * u) + 0.011 * sin(47 * v - u * 3)
        w = 0.231 + u * 0.151 + f
        return V(
            (
                w * sin(a),
                0.079 + 0.186 * u - w * 0.779 * cos(a),
                1.349 - u * (0.832 + 0.126 * sin(v * 4) + 0.058 * cos(21 * v)),
            )
        )

    shell(
        37,
        24,
        train,
        lambda u, v: shade(bone, 1.046 - 0.41 * u + 0.167 * sin(v * 22 + 4 * u)),
        0,
        s > 0,
        0.165,
    )
    shell(
        37, 24, lambda u, v: train(u, v) + 0.008 * sin(v * pi) * (-Y), lining, 1, s < 0
    )
    for j in (0.012, 0.941, 0.993):
        trim(lambda t: train(t, j), 0.005, gilt)
    trim(lambda t: train(0.964, t), 0.0047, brown, 44)
    for i in range(12):
        d = train(0.929, i / 12)
        leaf(d, Z * 0.049, 0.009, Y, gilt)
hinge("Stole", V((0, -0.171, 1.266)), "Body")


def stole(u, v):
    x = v * 2 - 1
    return V(
        (
            x * (0.086 - 0.008 * u),
            -0.212 - 0.056 * u + 0.008 * sin(16 * v + u * 4),
            1.291 - u * (0.653 + 0.135 * (1 - abs(x))) - 0.061 * (1 - u) * (1 - abs(x)),
        )
    )


shell(20, 23, stole, porcelain, 0, True, 0.104)
shell(20, 23, lambda u, v: stole(u, v) + 0.005 * Y, lining, 0, False)
for i in (0, 0.092, 0.43, 0.5, 0.57, 0.908, 1):
    trim(lambda t: stole(t, i), 0.0027, gilt, 23)
for i in (0.007, 0.073, 0.881, 0.974):
    trim(lambda t: stole(i, t), 0.0034, brass, 18)
for v in (0.043, 0.957):
    brocade(lambda t: stole(t, v), 26)
sun = V((0, -0.071, 1.684))
hinge("Sun", sun, "Body")
bead(sun, 0.041, glow, 4, 18)
for i in range(2):
    hinge(f"Corona.{i}", sun, "Sun")
    ring(sun, X * 0.061, Z * 0.061, 0.0047, gold, 29)
    for j in range(7):
        d = Q(Y, j * tau / 7 + i * pi / 7) @ Z
        leaf(sun + d * 0.041, d * 0.052, 0.011, -Y, gold)
# Hollow, rolled borders over articulated blackened sleeves.
legs, arms = {}, {}


def mail(a, b, r):
    mid = (a + b) * 0.5
    oval(mid, X * r, Y * r, (a - b) * 0.577, lining, 1, 14, 9)
    oval(b, X * r, Y * r, Z * (r * 0.96), coal, 1, 14, 8)
    for t in (0.12, 0.19, 0.81, 0.894):
        ring(a.lerp(b, t), X * r, Y * r, r * 0.064, brass, 16, 5)


def armor(a, b, widths, points_down=0.061, flute=0.011):
    def plate(u, v):
        t = v * tau
        w = spline(widths, u)
        a1 = abs(cos(t)) ** 9
        keel = flute * (a1 + 0.397 * cos(t * 6) ** 6)
        return (
            a.lerp(b, u)
            + (w + keel) * (X * sin(t) - Y * cos(t))
            + Z * (points_down * (a1 - 0.237) * (1 - 2 * u))
        )

    shell(28, 12, plate, porcelain, 3, True, 0.076)
    for u in (0, 0.936, 1):
        trim(
            lambda v: plate(u, v),
            0.005 if u != 0.936 else 0.0026,
            gilt if u != 0.936 else brass,
            28,
        )
    for k in (0, 0.5):
        trim(lambda u: plate(u, k), 0.0032, gilt, 14)
        for s in (-1, 1):
            fn = lambda t: plate(t, k + s * (0.02 + 0.076 * sin(pi * t)))
            trim(fn, 0.0024, brass, 16)
            medallion(fn(0.201), fn(0.201) - a.lerp(b, 0.201), 0.009)
    return plate


for s in (-1, 1):
    h = str(s)
    hip = V((s * 0.121, 0, 1.239))
    knee = V((s * 0.159, -0.059, 0.668))
    ankle = V((s * 0.184, s * 0.042, 0.132))
    legs[s] = (hip, knee, ankle)
    hinge("Thigh." + h, hip)
    mail(hip, knee, 0.086)
    thigh = armor(
        hip - Z * 0.028, knee + Z * 0.093, [0.105, 0.112, 0.083, 0.078], 0.112
    )
    for j in range(2):
        trim(
            lambda t: thigh(0.108 + j * 0.121 - 0.058 * abs(cos(tau * t)), t),
            0.005,
            gilt,
        )
    for d in (-1, 1):
        n = X * s * 0.74 + Y * d * 0.673
        p = hip.lerp(knee, 0.574) + n * 0.085
        oval(
            p,
            (X * d * 0.673 - Y * s * 0.74) * 0.03,
            n * 0.016,
            Z * 0.134,
            soot,
            2,
            13,
            7,
        )
        for m in range(3):
            lozenge(
                p + n * 0.012 + Z * (m - 1) * 0.062,
                (X * d * 0.673 - Y * s * 0.74) * 0.017,
                n * 0.007,
                Z * 0.034,
                gilt,
            )
    hinge("Shin." + h, knee, "Thigh." + h)
    mail(knee, ankle, 0.052)
    greave = armor(
        knee - Z * 0.047, ankle + Z * 0.017, [0.088, 0.082, 0.057, 0.044, 0.055], 0.069
    )
    oval(knee, X * 0.091, Y * 0.089, Z * 0.086, lining, 1)
    medallion(knee + s * 0.093 * X, s * X, 0.045)
    cup = armor(knee + Z * 0.029, knee - Z * 0.044, [0.088, 0.102, 0.089], 0.137)
    lozenge(knee - Y * 0.104, X * 0.037, Y * 0.021, Z * 0.103, wax)
    for d in (-1, 1):
        leaf(
            knee - Y * 0.12 - Z * 0.058, Z * 0.089 + X * d * 0.038 + Y * 0.02, 0.008, -Y
        )
    hinge("Foot." + h, ankle, "Shin." + h)
    rot = Q(Z, s * 0.204)
    side = rot @ X
    toe = rot @ (-Y)
    foot = ankle - 0.132 * Z

    def shoe(u, v):
        t = tau * v
        z, w, d, f = [
            spline(vals, u)
            for vals in zip(
                (0, 0.069, 0.166, 0.085),
                (0.023, 0.075, 0.176, 0.087),
                (0.053, 0.069, 0.166, 0.082),
                (0.086, 0.061, 0.112, 0.039),
                (0.122, 0.054, 0.074, 0.004),
                (0.164, 0.046, 0.051, 0),
                (0.175, 0.003, 0.003, 0),
            )
        ]
        return (
            foot
            + side * (w * sin(t) * (1 - 0.419 * max(0, cos(t)) ** 4))
            + toe * (f + d * cos(t))
            + Z * z
        )

    shell(24, 18, shoe, lambda u, v: burn if u < 0.132 else porcelain(u, v), 3)
    shell(24, 1, lambda u, v: foot.lerp(shoe(0, v), u), soot, 1)
    for u in (0.035, 0.233, 0.786):
        trim(lambda v: shoe(u, v), 0.003, gilt, 24)
    for k in range(4):

        def arch(t):
            f = 0.071 + k * 0.041
            a = t * pi
            return (
                foot
                + toe * f
                + side * cos(a) * (0.061 - 0.004 * k)
                + Z * (0.021 + sin(a) * (0.096 - k * 0.014))
            )

        trim(arch, 0.005, brass, 13)
    line([shoe(0.14, 0), shoe(0.384, 0), shoe(0.57, 0), shoe(0.827, 0)], 0.006, gold, 3)

    shoulder = V((s * 0.266, 0.002, 1.83))
    elbow = V((s * 0.344, -0.036, 1.465))
    wrist = V((s * 0.396, -0.146, 1.132))
    arms[s] = shoulder, elbow, wrist
    hinge("Sleeve." + h, shoulder, "Spine")
    mail(shoulder, elbow, 0.075)
    armor(shoulder - Z * 0.066, elbow + Z * 0.093, [0.106, 0.101, 0.079, 0.071], 0.066)
    hinge("Shoulder." + h, shoulder, "Spine")
    oval(shoulder, X * 0.119, Y * 0.111, Z * 0.109, lining, 1)
    for i in range(2):

        def epaulet(u, v):
            a = v * tau
            arc = (pi * 0.496) * u
            w = sin(arc) * (0.132 + 0.035 * i + 0.015 * u**7)
            crest = max(0, sin(a)) ** 6
            return shoulder + V(
                (
                    s * (0.051 * u + w * sin(a) + crest * 0.051 * u**8),
                    -(w + 0.008) * cos(a),
                    (0.146 + 0.031 * i) * cos(arc)
                    - 0.098
                    + 0.066 * i
                    - u * (0.079 * crest + 0.064 * cos(a) ** 8),
                )
            )

        shell(
            36,
            12,
            epaulet,
            porcelain if i else lambda u, v: shade(bone, 0.918),
            3,
            s > 0,
        )
        shell(36, 7, lambda u, v: epaulet(u, v) - Z * 0.013, lining, 1, s < 0)
        for u in (0.911, 0.972, 1):
            trim(
                lambda v: epaulet(u, v),
                0.0071 if u == 1 else 0.0032,
                gilt if u != 0.972 else brass,
                36,
            )
        for j in range(5):
            trim(lambda u: epaulet(u, 0.125 * j), 0.0043, brass, 16)
            if i:
                medallion(
                    epaulet(0.834, 0.125 * j),
                    epaulet(0.834, 0.125 * j) - shoulder,
                    0.014,
                )
    hinge("Forearm." + h, elbow, "Sleeve." + h)
    mail(elbow, wrist, 0.045)
    medallion(elbow + s * X * 0.071, s * X, 0.038)
    armor(elbow - Z * 0.058, wrist + Z * 0.02, [0.089, 0.075, 0.047, 0.058], 0.056)
    p = elbow + s * 0.08 * X
    lozenge(p + s * X * 0.019, X * 0.026, Y * 0.046, Z * 0.104, gilt)
    leaf(p + s * 0.012 * X, Z * 0.146 + s * 0.039 * X, 0.027, -Y, wax)
    hinge("Hand." + h, wrist, "Forearm." + h)
    palm = wrist - Z * 0.063 - Y * 0.018
    oval(palm, X * 0.038, Y * 0.057, Z * 0.078, coal, 1)
    oval(palm + s * 0.019 * X, X * 0.022, Y * 0.057, Z * 0.074, porcelain, 3)
    medallion(palm + s * 0.04 * X, s * X, 0.024)
    for k in range(4):
        d = palm + X * s * 0.029 + Y * (k - 1.5) * 0.024
        line([wrist + s * 0.025 * X, d + X * s * 0.012, d - Z * 0.054], 0.0043, gilt, 3)
    for i in range(5):
        thumb = i == 4
        first = (
            palm - Y * 0.044 - s * 0.013 * X
            if thumb
            else palm + Y * (i - 1.5) * 0.027 - Z * (0.054 - 0.004 * abs(i - 1))
        )
        hinge(f"Finger.{s}.{i}", first, "Hand." + h)
        v = (
            V((-s * 0.028, -0.029, -0.024))
            if thumb
            else V((s * 0.004, 0.004 * (i - 1.5), -0.046))
        )
        j = first
        for k in range(3):
            r = (0.018 if thumb else 0.015) - 0.0015 * k
            end = j + Q(Y, s * (0.41 * k + 0.059)) @ v * (
                1 - 0.094 * k - 0.091 * abs(i - 1) * (not thumb)
            )
            bead(j, r * 1.057, brass, 3, 8)
            rod(
                j, end, lambda u: r * (0.899 + 0.154 * cos(tau * u)), porcelain, 3, 4, 7
            )
            j = end
        bead(j, r * 0.876, gilt, 3, 7)
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Lucent reliquary")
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
obj = bpy.data.objects.new("Arch-Lumen · The Noon That Kneels", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = {"Idle": 116, "Move": 42, "Attack": 86, "Hit": 22, "Victory": 104, "Yield": 74}


def pose(action, t, r, key, beat):
    frames = counts[action]

    def pulse(a, b, c, d):
        return beat(action, a / frames, b / frames, c / frames, d / frames)

    idle = action == "Idle"
    step = action == "Move"
    walk = sin(r) * step
    stride = cos(r) * step
    breath = sin(r) * idle
    cast = action == "Attack"
    bend = pulse(4, 33, 51, 81) * cast
    charge = pulse(6, 26, 33, 44) * cast
    ready = pulse(3, 26, 54, 78) * cast
    loose = pulse(31, 44, 48, 71) * cast
    bolt = pulse(34, 44, 44, 59) * cast
    stagger = pulse(0, 5, 6, 21) * (action == "Hit")
    fall = beat("Yield", 0.038, 0.77)
    bow = beat("Yield", 0.416, 0.967)
    bless = pulse(5, 34, 74, 101) * (action == "Victory")
    lift = pulse(27, 56, 66, 89) * (action == "Victory")
    kneel = bend + 0.949 * fall
    sweep = sin(r * 2) * step
    q = Q(Z, 0.084 * walk - 0.161 * stagger - 0.044 * charge) @ Q(
        X, 0.086 * bend + 0.045 * fall
    )
    sq = Q(
        X,
        0.146 * charge
        - 0.23 * stagger
        - 0.152 * lift
        + 0.438 * bow
        - 0.127 * loose
        + 0.036 * sweep,
    ) @ Q(Z, -0.156 * walk + 0.248 * stagger + 0.021 * breath)
    shift = V(
        (
            0.032 * walk + 0.041 * kneel,
            -0.081 * kneel - 0.075 * loose + 0.076 * stagger,
            0.009 * (cos(r) - 1) * idle
            - 0.029 * step
            - 0.037 * walk * walk
            - 0.542 * kneel
            - 0.091 * stagger,
        )
    )
    key("Body", q, shift)
    key("Spine", sq)
    nod = Q(
        X,
        0.126 * charge
        - 0.134 * loose
        + 0.223 * bow
        + 0.038 * breath
        - 0.099 * lift
        - 0.133 * stagger,
    ) @ Q(Z, 0.101 * breath + 0.028 * walk - 0.186 * stagger + 0.069 * bow)
    key("Head", nod)
    key(
        "Rose",
        Q(
            Y,
            0.086 * breath
            + 0.067 * walk
            + 0.649 * ready
            + 1.041 * loose
            + 0.739 * bless
            + 0.884 * lift
            - 0.43 * stagger
            - 1.169 * fall,
        ),
    )
    key(
        "Mantle",
        nod.inverted()
        @ Q(X, 0.036 * sweep + 0.022 * breath - 0.027 * loose + 0.122 * stagger),
    )
    key(
        "Stole",
        Q(X, -0.526 * kneel - 0.131 * stagger - 0.136 * abs(walk) - 0.036 * breath)
        @ Q(Y, 0.109 * walk + 0.148 * kneel),
    )
    for s in (-1, 1):
        h = str(s)
        key(
            "Train." + h,
            Q(
                X,
                0.437 * kneel
                + 0.121 * stagger
                + 0.049 * loose
                + 0.068 * breath
                + (0.135 + 0.116 * walk * s) * step,
            )
            @ Q(Y, -s * (0.072 * kneel + 0.041 * walk)),
        )
        key(
            "Veil." + h,
            nod.inverted()
            @ Q(
                X,
                -0.039 * breath
                - 0.036 * s * walk
                - 0.154 * bow
                - 0.091 * charge
                - 0.051 * loose,
            )
            @ Q(Y, -s * (0.084 * ready + 0.041 * bless + 0.028 * breath)),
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
            return lower

        rear = s == -1
        shiftfoot = (
            cast * (pulse(6, 27, 57, 79) if rear else pulse(1, 6, 79, 85)) + fall
        )
        air = (
            max(0, s * walk) ** 2 * 0.103
            + cast
            * (
                pulse(6, 15, 16, 27) + pulse(57, 69, 70, 79)
                if rear
                else pulse(1, 3, 4, 6) + pulse(79, 81, 82, 85)
            )
            * 0.077
        )
        angle = 0.617 * shiftfoot * rear
        foot = legs[s][2] + V(
            (
                s * 0.038 * shiftfoot,
                (-0.357 if not rear else 0.502) * shiftfoot + 0.139 * s * stride,
                air + 0.248 * sin(angle) + 0.132 * (cos(angle) - 1),
            )
        )
        reach(
            legs[s],
            "Thigh.",
            "Shin.",
            "Foot.",
            foot,
            Q(X, angle),
            -Y + s * X * (0.174 + (-0.136 if rear else 0.224) * kneel),
        )
        goal = (
            root
            + shift
            + q @ (spine - root + sq @ (arms[s][-1] - spine))
            + V(
                (
                    s * (0.011 * breath + 0.154 * stagger),
                    -0.226 * walk * s - 0.021 * breath,
                    0.027 * abs(walk) + 0.069 * stagger,
                )
            )
        )
        goal = goal.lerp(V((s * 0.121, -0.487, 1.457)), ready)
        goal = goal.lerp(V((s * 0.354, -0.796, 1.323)), loose)
        goal = goal.lerp(V((s * 0.191, -0.501, 1.557 + lift * 0.547)), bless)
        goal = goal.lerp(V((s * 0.412, -0.472, 0.404 - 0.192 * bow)), fall)
        orientation = Q(Z, -s * (0.201 * charge - 0.292 * loose + 0.191 * bless)) @ Q(
            X,
            -0.261 * walk * s
            - 1.791 * ready
            - 2.049 * bless
            - 0.405 * lift
            - 0.54 * fall
            - 0.432 * stagger,
        )
        reach(
            arms[s],
            "Sleeve.",
            "Forearm.",
            "Hand.",
            goal,
            orientation,
            0.702 * s * X - Z + 0.243 * Y,
            True,
        )
        key(
            "Shoulder." + h,
            Q(
                Y,
                -s
                * (
                    0.13 * ready
                    + 0.191 * loose
                    + 0.239 * lift
                    + 0.188 * stagger
                    + 0.044 * walk
                ),
            )
            @ Q(X, -0.224 * ready - 0.054 * walk * s - 0.171 * lift),
        )
        for i in range(5):
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.029 * breath
                        + 0.051 * s * walk
                        + 0.167 * charge
                        - 0.421 * loose
                        - 0.218 * bless
                        + 0.129 * stagger
                        + 0.201 * bow
                    )
                    * (1 if i != 4 else -0.55),
                )
                @ Q(X, (i - 1) * (0.073 * loose + 0.071 * lift + 0.036 * breath)),
            )
    home = root + shift + q @ (spine - root + sq @ (sun - spine))
    orb = home.lerp(V((0, -0.601, 1.489)), pulse(13, 26, 52, 63) * cast)
    orb = orb.lerp(V((0, -2.027, 1.33)), bolt)
    orb = orb.lerp(V((0, -0.631, 1.681 + 0.553 * lift)), bless)
    key("Sun", q.inverted(), q.inverted() @ (orb - root - shift) - (sun - root))
    size = (
        0.002
        + cast * (pulse(13, 28, 44, 49) * 0.973 + bolt * 0.292)
        + bless * (0.827 + 0.264 * lift)
    )
    star = rig.pose.bones["Sun"]
    star.scale = V((size,) * 3)
    star.keyframe_insert("scale", frame=round(t * frames))
    for i in range(2):
        key(f"Corona.{i}", Q(Y, (1 - i * 2) * r * 3))


bake(rig, tuple(counts.values()), pose)
