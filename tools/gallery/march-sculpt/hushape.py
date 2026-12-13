"""Hush Ape, Ninth Hour. Blender -- <model.glb>."""

import sys, bpy, random
from math import pi, tau, sin, cos, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Hush Ape"
joints = rig.data.edit_bones
joints.remove(joints[0])
points = []
faces = []
colors = []
surfaces = []
weights = {}
rng = random.Random(8642)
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


def tuft(p, d, n, width, c):
    side = d.cross(n).normalized()

    def point(u, v):
        a = tau * v
        return (
            p
            + d * u
            + width
            * (
                n * (0.48 * sin(pi * u) + 0.32 * sin(a))
                + side * (cos(a) + 0.367 * sin(2 * pi * u))
            )
            * max(0.001, 1 - u**2) ** 0.68
        )

    shell(
        4,
        4,
        point,
        lambda u, v: shade(c, 0.673 + 0.69 * u + 0.193 * sin(tau * v)),
        0,
        side.cross(n).dot(d) < 0,
        0.272,
    )


def fleece(rows, color, coats=0, length=0.063, side=X, detail=30):
    # Each station stores centre, cross radius and vertical radius.
    rows = (
        [V(row[:3]) for row in rows],
        [row[3] for row in rows],
        [row[4] for row in rows],
    )

    def frame(u):
        p = spline(rows[0], u)
        d = (spline(rows[0], u + 0.0001) - spline(rows[0], u - 0.0001)).normalized()
        z = d.cross(side).normalized()
        x = z.cross(d).normalized()
        return p, x, z, d

    def skin(u, v):
        p, x, z, d = frame(u)
        return (
            p
            + x * (spline(rows[1], u) * cos(tau * v))
            + z * (spline(rows[2], u) * sin(tau * v))
        )

    def at(u, v):
        return color(u, v) if callable(color) else color

    shell(detail, detail, skin, at, noise=0.225)
    for i in range(coats):
        u = rand(0.053, 0.914)
        v = rand(0, 1)
        p = skin(u, v)
        a, x, z, d = frame(u)
        n = (p - a).normalized()
        t = (skin(u + 0.001, v) - p).normalized()
        sideward = n.cross(t).normalized()
        h = length * rand(0.69, 1.38)
        tangent = (
            t * rand(0.61, 1.14)
            + sideward * rand(-0.176, 0.176)
            + n * rand(0.173, 0.317)
        )
        width = h * rand(0.068, 0.163)
        tint = shade(at(u, v), rand(0.638, 1.371))
        if (
            p.z > length * 1.47
            and 0.058 < u
            and (not joint.startswith("Forearm") or u < 0.623)
        ):
            # Keep the long calf locks above the ankle during the recoil step.
            if joint.startswith("Shin"):
                h = min(h, 0.704 * (p.z - 0.064))
            tuft(p - n * h * 0.025, (tangent * 0.824 - Z * 0.28) * h, n, width, tint)
    return skin


coal = (0.006, 0.002, 0.001)
leather = (0.072, 0.042, 0.032)
hide = (0.122, 0.079, 0.059)
ridge = (0.178, 0.104, 0.073)
claw = (0.211, 0.142, 0.082)
sable = (0.073, 0.055, 0.044)
smoke = (0.148, 0.114, 0.094)
flax = (0.445, 0.345, 0.254)
milk = (0.781, 0.683, 0.526)
scarlet = (0.47, 0.042, 0.016)
rose = (0.344, 0.072, 0.046)
gold = (0.493, 0.264, 0.106)


def hair(u, v):
    return mix(
        sable, smoke, 0.613 + 0.429 * sin(v * 27 + u * 4) + 0.251 * cos(v * 80 - u * 9)
    )


def shape(p, r, z=None):
    return (*p, r, r if z is None else z)


def line(ps, r, c, surf=1, m=11, n=6):
    pipe(
        lambda t: spline(ps, t),
        lambda t: r * (0.021 + 0.979 * sin(t * pi) ** 0.573),
        c,
        surf,
        m,
        n,
    )


def waves(p, d, n, w, c, fly=False):
    cross = d.cross(n).normalized()
    turn = rand(-0.42, 0.42)
    bend = rand(-0.45, 0.45)

    def curve(u):
        return (
            p
            + d * u
            + w
            * (
                n * (sin(pi * u) + 0.31 * u)
                + cross * (bend * sin(pi * 1.81 * u) + turn * sin(tau * 1.5 * u))
            )
        )

    def curl(u, v):
        a = tau * v
        return (
            curve(u)
            + w
            * (n * 0.489 * sin(a) + cross * cos(a))
            * max(0.001, 1 - u**1.49) ** 0.741
        )

    shell(
        6,
        7,
        curl,
        lambda u, v: shade(c, 0.629 + 0.622 * u + 0.215 * cos(v * 12)),
        0,
        cross.cross(n).dot(d) < 0,
        0.251,
    )
    if fly:
        pipe(
            lambda t: curve(t)
            + w * (n * (0.608 + 0.214 * sin(11 * t)) + cross * 0.14 * cos(9 * t)),
            lambda t: w * 0.083 * (1.01 - t),
            shade(c, 1.36),
            0,
            9,
            4,
        )


rump = V((0, 0.293, 0.732))
spine = V((0, 0.183, 1.161))
head = V((0, -0.207, 1.764))
hinge("Body", rump, None)
fleece(
    [
        (0, 0.12, 1.436, 0.191, 0.24),
        (0, 0.241, 1.14, 0.391, 0.321),
        (0, 0.298, 0.864, 0.413, 0.357),
        (0, 0.311, 0.603, 0.371, 0.307),
        (0, 0.256, 0.438, 0.097, 0.089),
        (0, 0.194, 0.463, 0.0, 0.0),
    ],
    hair,
    395,
    0.187,
)
hinge("Chest", spine)
fleece(
    [
        (0, 0.036, 1.849, 0.091, 0.118),
        (0, 0.112, 1.712, 0.437, 0.358),
        (0, 0.083, 1.527, 0.539, 0.439),
        (0, 0.109, 1.287, 0.446, 0.381),
        (0, 0.149, 1.031, 0.383, 0.322),
        (0, 0.182, 0.916, 0.121, 0.145),
    ],
    hair,
    555,
    0.177,
)
for s in (-1, 1):
    for j in range(74):
        a = rand(-1.13, 1.91)
        r = rand(0.32, 0.53)
        p = V((s * r * 0.784, 0.104 + 0.288 * sin(a), 1.526 + cos(a) * 0.198))
        n = V((s * 0.67, sin(a), cos(a))).normalized()
        waves(
            p,
            V((s * rand(0.033, 0.163), 0.139 * sin(a), -0.214 + 0.117 * cos(a))),
            n,
            rand(0.027, 0.062),
            mix(smoke, flax, rand(0.195, 0.914)),
            j % 6 == 0,
        )

for j in range(105):
    a = rand(-1.16, 1.16)
    r = rand(0.01, 0.32)
    p = V((0.42 * sin(a), 0.097 + (0.285 + 0.107 * r) * cos(a), 1.766 - r))
    waves(
        p,
        V((0.118 * sin(a), 0.134 * cos(a), -rand(0.178, 0.289))),
        V((sin(a), cos(a), 0)),
        rand(0.027, 0.056),
        mix(smoke, flax, rand(0.125, 0.945)),
        j % 7 == 0,
    )
hind = {}
front = {}
for s in (-1, 1):
    h = str(s)
    a = V((s * 0.212, 0.303, 0.73))
    k = V((s * 0.334, -0.256, 0.846 if s == -1 else 0.786))
    c = V((s * 0.301, 0.01, 0.148))
    hind[s] = (a, k, c)
    hinge("Thigh." + h, a)
    fleece(
        [
            shape(a + Y * 0.117, 0.128),
            shape(a, 0.211),
            shape(a.lerp(k, 0.53), 0.227),
            shape(k, 0.162),
            shape(k - Y * 0.099, 0.061),
        ],
        hair,
        158,
        0.119,
        detail=19,
    )
    hinge("Shin." + h, k, "Thigh." + h)
    fleece(
        [
            shape(k + Z * 0.122, 0.043),
            shape(k, 0.171),
            shape(k.lerp(c, 0.375), 0.16),
            shape(k.lerp(c, 0.76), 0.131),
            shape(c, 0.097),
            shape(c - Z * 0.087, 0.048),
        ],
        hair,
        198,
        0.107,
        detail=20,
    )
    hinge("Foot." + h, c, "Shin." + h)
    oval(c + V((0, -0.093, -0.046)), X * 0.153, Y * 0.224, Z * 0.101, leather, 1)
    fleece(
        [
            shape(c + Y * 0.092, 0.089, 0.074),
            shape(c, 0.136, 0.094),
            shape(c - Y * 0.112 - Z * 0.018, 0.156, 0.069),
            shape(c - Y * 0.226 - Z * 0.042, 0.135, 0.037),
        ],
        hair,
        62,
        0.071,
        detail=13,
    )
    for i in range(5):
        t = (i - 2) * s
        p = V((s * 0.302 + t * 0.052, -0.193, 0.066))
        q = p + V((t * 0.022, -0.196 + 0.018 * (i - 1.4) ** 2, -0.024))
        hinge(f"Toe.{s}.{i}", p, "Foot." + h)
        pipe(
            lambda u: p.lerp(q, u) + Z * 0.014 * sin(pi * u),
            lambda u: 0.0419 - 0.006 * u + 0.004 * sin(pi * 3 * u),
            hide,
            1,
            12,
            9,
        )
        bead(q, 0.042, leather, 1, 10)
        oval(q - 0.022 * Y + 0.007 * Z, X * 0.026, Y * 0.035, Z * 0.026, claw, 1, 10, 7)
        for v in (0.38, 0.49):
            x = p.lerp(q, v) + Z * 0.054
            line(
                [x - X * 0.029 - Z * 0.012, x, x + X * 0.029 - Z * 0.012],
                0.0028,
                leather,
                m=6,
                n=4,
            )
    shoulder = V((s * 0.443, 0.044, 1.539))
    elbow = V((s * 0.768, -0.238, 0.972))
    wrist = V((s * 0.622, -0.966, 0.71))
    front[s] = (shoulder, elbow, wrist)
    hinge("Arm." + h, shoulder, "Chest")
    fleece(
        [
            shape(shoulder + Z * 0.153 - X * s * 0.076, 0.076),
            shape(shoulder, 0.214),
            shape(shoulder.lerp(elbow, 0.41), 0.183),
            shape(shoulder.lerp(elbow, 0.76), 0.139),
            shape(elbow, 0.132),
            shape(elbow - Z * 0.087, 0.037),
        ],
        hair,
        208,
        0.154,
        detail=22,
    )
    hinge("Forearm." + h, elbow, "Arm." + h)
    fleece(
        [
            shape(elbow + Y * 0.133, 0.075),
            shape(elbow, 0.16),
            shape(elbow.lerp(wrist, 0.327), 0.161),
            shape(elbow.lerp(wrist, 0.68), 0.126),
            shape(wrist, 0.089),
            shape(wrist - Y * 0.034, 0.017),
        ],
        hair,
        226,
        0.125,
        detail=21,
    )
    # Wrist lanyard. The ring sits on the ulnar side of the right forearm.
    if s == 1:
        d = (elbow - wrist).normalized()
        j = d.cross(X).normalized()
        i = j.cross(d)
        anchor = wrist + 0.077 * d
        ringbone = anchor + 0.117 * i
        for k in (-1, 0, 1):
            pipe(
                lambda u: anchor
                + d * (0.024 * k + 0.014 * sin(tau * u + k))
                + 0.119 * (cos(tau * u) * i + sin(tau * u) * j),
                0.0054,
                shade(scarlet, 0.84 + 0.19 * k),
                0,
                36,
                6,
            )
        bead(ringbone, 0.015, scarlet, 0)
        hinge("Latchkey", ringbone, "Forearm.1")
        rod(ringbone, ringbone - 0.055 * Z, 0.005, scarlet, 0)
        hub = ringbone - Z * 0.089
        ring(hub + Z * 0.023, X * 0.017, Z * 0.018, 0.0044, gold, 20, 6)
        ring(hub, X * 0.031, Z * 0.029, 0.006, gold, 26, 6)
        rod(hub - Z * 0.024, hub - Z * 0.155, 0.009, gold, 3)
        for z in (0.041, 0.053, 0.061, 0.149):
            oval(hub - z * Z, X * 0.016, Y * 0.016, Z * 0.006, gold, 3, 12, 6)
        for z, r in [(0.098, 0.028), (0.114, 0.042), (0.127, 0.023), (0.141, 0.039)]:
            rod(hub - z * Z, hub - z * Z + X * r, 0.0077, gold, 3, 2, 6)
    hinge("Palm." + h, wrist, "Forearm." + h)
    oval(wrist + Z * 0.068, 0.108 * X, 0.091 * Y, 0.154 * Z, leather, 1, 22, 16)
    palm = wrist + Z * 0.184
    oval(palm, X * 0.176, Y * 0.082, Z * 0.184, hide, 1, 25, 18)
    for k in (-1, 1):
        oval(
            palm + s * k * 0.101 * X - 0.017 * Y - Z * 0.021,
            X * 0.073,
            Y * 0.051,
            Z * 0.121,
            hide,
            1,
        )
    for i in range(16):
        a = rand(-0.098, 0.076)
        r = rand(0.05, 0.11)

        def crease(t):
            x = (t - 0.5) * 2 * r
            z = a - 0.034 * sin(pi * t) - s * x * 0.173
            return palm + V(
                (
                    x,
                    -0.082 * max(0.04, 1 - (x / 0.176) ** 2 - (z / 0.184) ** 2) ** 0.5,
                    z,
                )
            )

        line([crease(t / 5) for t in range(6)], rand(0.0012, 0.0029), leather, m=8, n=4)
    for i in range(5):
        f = i - 1.52
        base = (
            wrist
            + s * X * (0.076 * f if i < 4 else -0.124)
            + Z * (0.307 - 0.013 * f * f if i < 4 else 0.121)
        )
        d = V(
            (
                s * (0.18 * f if i < 4 else -0.766),
                -0.19 if i < 4 else -0.334,
                1 if i < 4 else 0.64,
            )
        ).normalized()
        thick = 0.036 if i < 4 else 0.049
        reach = [0.241, 0.248, 0.216, 0.161, 0.203][i]
        bone = f"Finger.{s}.{i}"
        a = base + d * reach * 0.541
        b = base + d * reach - Y * 0.031
        hinge(bone, base, "Palm." + h)
        bead(base, thick * 1.29, leather, 1, 11)
        pipe(
            lambda u: base.lerp(a, u) + 0.012 * Y * sin(pi * u),
            lambda u: thick * (1.17 - 0.196 * u - 0.128 * sin(pi * u)),
            hide,
            1,
            8,
            9,
        )
        hinge(f"Tip.{s}.{i}", a, bone)
        bead(a, thick * 1.048, hide, 1, 11)
        pipe(
            lambda u: a.lerp(b, u) + 0.011 * Y * sin(pi * u),
            lambda u: thick * (0.977 - 0.136 * sin(pi * u)),
            hide,
            1,
            8,
            10,
        )
        for t in (0.038, 0.137, 0.618):
            p = a.lerp(b, t) + Y * 0.011 * sin(pi * t)
            v = d.cross(Y).normalized()
            line(
                [
                    p + v * 0.026 - Y * thick * 0.67,
                    p - Y * thick,
                    p - v * 0.026 - Y * thick * 0.67,
                ],
                0.0023,
                leather,
                m=6,
                n=4,
            )
        bead(b, thick * 1.013, hide, 1, 12)
        x = d.cross(Y).normalized()
        oval(
            b + thick * (Y * 0.708 + d * 0.459),
            x * thick * 0.756,
            Y * thick * 0.371,
            d * thick * 0.766,
            claw,
            1,
            12,
            7,
        )
        line(
            [
                b + thick * (x * 0.55 + Y * 0.569 + d),
                b + thick * (Y * 0.576 + d * 1.223),
                b + thick * (-x * 0.55 + Y * 0.569 + d),
            ],
            0.0027,
            flax,
            m=6,
            n=5,
        )
    # Raised human auricles: helix, forked antihelix, tragus and canal.
    e = palm + Z * 0.017 - Y * 0.078
    hinge("Ear." + h, e, "Palm." + h)

    def local(x, y, z):
        return e + 0.001 * V((s * x, y, z))

    oval(e, 0.043 * X, 0.017 * Y, 0.062 * Z, shade(rose, 0.69), 1, 18, 14)
    oval(
        local(-5, -15, 4),
        0.023 * X,
        0.006 * Y,
        0.033 * Z,
        shade(rose, 0.323),
        1,
        15,
        10,
    )
    oval(local(-7, -18, -5), 0.012 * X, 0.008 * Y, 0.015 * Z, coal, 1, 12, 8)
    helix = [
        (-14, -52),
        (12, -48),
        (34, -21),
        (40, 16),
        (33, 47),
        (10, 62),
        (-18, 59),
        (-33, 39),
        (-29, 24),
        (-16, 18),
        (-8, 11),
    ]
    pipe(
        lambda t: spline([local(x, -19, z) for x, z in helix], t),
        lambda u: 0.011 * (1.135 - 0.52 * u),
        rose,
        1,
        30,
        n=10,
    )
    for path in [
        [(-11, -44), (18, -18), (18, 8), (5, 23), (-13, 30)],
        [(14, 14), (23, 31), (23, 38)],
        [(-27, -16), (-18, -5), (-24, 11)],
    ]:
        line([local(x, -22, z) for x, z in path], 0.0083, shade(rose, 1.31), m=14)
    oval(local(-9, -15, -45), 0.022 * X, 0.016 * Y, 0.022 * Z, rose, 1, 12, 8)
hinge("Head", head, "Chest")
oval(head, 0.283 * X, 0.253 * Y, 0.327 * Z, sable, 0, 26, 17)
oval(head - 0.153 * Y, 0.204 * X, 0.169 * Y, 0.259 * Z, leather, 1, 28, 22)


def loc(x, y, z):
    return head + V((x, y, z))


# Skull mantle and streaming beard frame the recessed dark eye sockets.
for j in range(513):
    a = rand(-pi, pi)
    b = rand(0.03, 2.456)
    n = V((cos(a) * sin(b), sin(a) * sin(b), cos(b)))
    if n.y < -0.264 and abs(n.x) < 0.667 and n.z < 0.669:
        continue
    p = head + V((0.259 * n.x, 0.247 * n.y, 0.304 * n.z))
    side = 1 if n.x > 0 else -1
    d = V(
        (
            side * (0.068 + 0.135 * max(0, n.z)),
            n.y * 0.157,
            -rand(0.167, 0.318) + 0.251 * n.z,
        )
    )
    waves(
        p,
        d,
        n,
        rand(0.029, 0.063),
        shade(mix(smoke, milk, 0.43 + 0.179 * n.z), rand(0.623, 1.27)),
        j % 4 == 0,
    )
for s in (-1, 1):
    for j in range(75):
        r = rand(-0.053, 0.054)
        p = loc(s * (0.196 + r), -0.197 + r, 0.014 + rand(-0.137, 0.183))
        waves(
            p,
            V((s * (0.012 + 2 * r), -0.096 - r, -rand(0.151, 0.317))),
            V((s * 0.62, -0.78, 0)),
            rand(0.016, 0.044),
            mix(smoke, flax, rand(0.328, 1.222)),
            j % 5 == 0,
        )
    for j in range(34):
        r = rand(0, 0.09)
        p = loc(s * (-0.013 + r), -0.202 + r * 0.47, 0.17 + r)
        waves(
            p,
            V(
                (
                    s * rand(0.129, 0.258),
                    -0.092 + rand(-0.062, 0.031),
                    rand(-0.089, 0.059),
                )
            ),
            V((s * 0.243, -0.971, 0)),
            rand(0.018, 0.041),
            mix(smoke, milk, rand(0.162, 0.568)),
            j % 3 == 0,
        )
    h = str(s)
    e = loc(0.086 * s, -0.309, 0.047)
    oval(
        e + Y * 0.014, X * 0.079, Y * 0.029, Z * 0.063, shade(leather, 0.462), 1, 16, 12
    )
    bead(e, 0.038, shade(ridge, 0.37), 2, 18)
    oval(
        e - Y * 0.033,
        0.019 * X,
        0.0065 * Y,
        0.019 * Z,
        (0.237, 0.084, 0.011),
        2,
        18,
        10,
    )
    bead(e - Y * 0.038, 0.011, coal, 2, 14)
    bead(e - Y * 0.047 - X * 0.005 + Z * 0.006, 0.0036, milk, 2, 10)
    for j in range(3):
        line(
            [
                e
                + V(
                    (
                        s * 0.054 * t,
                        -0.031 + 0.029 * t * t + 0.009 * j,
                        -0.021 - 0.009 * j + 0.018 * t * t,
                    )
                )
                for t in (-1, -0.6, 0, 0.66, 1)
            ],
            0.0056 - 0.00071 * j,
            hide,
            m=13,
        )
    brow = [
        loc(s * x, y, z)
        for x, y, z in [
            (0, -0.311, 0.097),
            (0.037, -0.329, 0.106),
            (0.102, -0.322, 0.116),
            (0.147, -0.29, 0.114),
            (0.19, -0.231, 0.062),
        ]
    ]
    line(brow, 0.037, leather, m=18, n=12)
    for j in range(38):
        p = spline(brow, rand(0.11, 0.892))
        tuft(
            p - Y * rand(0.012, 0.034),
            V((s * 0.046, -0.014, 0.024)),
            -Y,
            rand(0.003, 0.009),
            mix(sable, smoke, rand(0.072, 0.981)),
        )
    for j in range(4):
        line(
            [
                loc(s * x, y, z)
                for x, y, z in [
                    (0.009, -0.312, 0.106 + j * 0.008),
                    (0.042, -0.294, 0.117 + j * 0.009),
                    (0.077, -0.273, 0.142 + j * 0.007),
                    (0.12, -0.218, 0.149 + j * 0.008),
                ]
            ],
            0.0037,
            hide,
            m=10,
            n=5,
        )
    hinge("Lid." + h, e, "Head")
    shell(
        18,
        7,
        lambda u, v: e
        + 0.041
        * V(
            (
                cos(pi * v),
                -sin(pi * v) * cos(u * 1.31 + 0.426),
                sin(pi * v) * sin(u * 1.31 + 0.426),
            )
        ),
        hide,
        1,
        True,
    )
    bind("Head")
# Tapered muzzle and corrugated cheeks.
muzzle_stations = [
    (0.086, -0.209, 0.161, 0.056),
    (0.006, -0.217, 0.149, 0.103),
    (-0.062, -0.226, 0.134, 0.134),
    (-0.132, -0.247, 0.111, 0.152),
    (-0.192, -0.238, 0.116, 0.145),
    (-0.226, -0.242, 0.108, 0.112),
    (-0.231, -0.204, 0.006, 0.006),
]


def muzzle(u, v):
    z, y, width, depth = [spline(column, u) for column in zip(*muzzle_stations)]
    a = pi * (v * 2 - 1)
    t = sin(a)
    relief = sin(pi * u) ** 0.73 * max(0, cos(a)) ** 0.63
    return loc(
        t * width,
        y
        - depth * cos(a)
        + relief * (0.012 * cos(37 * t + sin(11 * u) * t) - 0.024 * exp(-43 * t * t)),
        z,
    )


shell(
    97,
    38,
    muzzle,
    lambda u, v: shade(leather, 0.988 + 0.341 * sin(pi * u) * cos(37 * sin(tau * v))),
    1,
    True,
)
for s in (-1, 1):
    p = loc(s * 0.035, -0.401, -0.134)
    oval(p, 0.043 * X, 0.016 * Y, 0.034 * Z, hide, 1, 14, 9)
    oval(
        p + V((s * 0.001, -0.012, -0.007)),
        0.023 * X,
        0.008 * Y,
        0.019 * Z,
        coal,
        1,
        14,
        10,
    )
    line(
        [
            p + V((s * x, -0.017, z))
            for x, z in [
                (-0.024, -0.025),
                (-0.016, 0.006),
                (0.007, 0.016),
                (0.025, 0.016),
                (0.031, -0.004),
            ]
        ],
        0.0086,
        hide,
        m=13,
    )
    for j in range(55):
        p = loc(s * rand(0.017, 0.104), rand(-0.366, -0.318), rand(-0.219, -0.162))
        tuft(
            p,
            V((s * 0.026, -0.025, -0.039)),
            -Y,
            rand(0.002, 0.007),
            mix(sable, flax, rand(0.02, 0.446)),
        )
mouth = [
    loc(x * 0.104, -0.367 + 0.061 * x * x, -0.217 - 0.022 * x * x)
    for x in (-1, -0.66, -0.32, 0, 0.32, 0.66, 1)
]
line(mouth, 0.014, hide, m=18)
line([p - 0.012 * Z for p in mouth], 0.008, coal, m=18)
hinge("Chin", loc(0, -0.19, -0.131), "Head")
oval(loc(0, -0.264, -0.247), X * 0.122, Y * 0.107, Z * 0.073, leather, 1, 20, 12)
line([p - Z * 0.026 + Y * 0.004 for p in mouth], 0.013, hide, m=16)
for j in range(84):
    x = rand(-0.109, 0.109)
    waves(
        loc(x, -0.326 + 4 * x * x, rand(-0.291, -0.268)),
        V((x * 0.34, -0.038, -rand(0.038, 0.105))),
        -Y,
        rand(0.006, 0.014),
        mix(sable, smoke, rand(0.114, 1.46)),
        j % 6 == 0,
    )
# Split the crest at the brow. Coarser guard hairs break the profile
# and make a continuous ruff from the temples onto the shoulder cap.
for s in (-1, 1):
    bind("Head")
    for j in range(53):
        b = rand(0, 1)
        p = loc(rand(-0.022, 0.026), -0.224 + 0.142 * b, 0.169 + 0.137 * b)
        d = V(
            (
                s * rand(0.103, 0.207),
                -0.054 + rand(-0.031, 0.047),
                rand(0.006, 0.086) - 0.027 * b,
            )
        )
        waves(
            p,
            d,
            V((0, -0.914, 0.404)),
            rand(0.012, 0.028),
            mix(smoke, flax, rand(0.113, 1.148)),
            j % 3 == 0,
        )
    bind("Arm." + str(s))
    a = front[s][0]
    for j in range(82):
        b = rand(-0.975, 1.22)
        v = rand(0.28, 1.45)
        n = V((s * cos(b) * sin(v), sin(b) * sin(v), cos(v)))
        p = a + 0.173 * n
        d = V((s * rand(0.119, 0.202), sin(b) * 0.154, -rand(0.073, 0.216)))
        waves(
            p,
            d,
            n,
            rand(0.021, 0.045),
            mix(smoke, flax, rand(0.238, 0.743) + 0.197 * cos(v)),
            j % 5 == 0,
        )
bpy.ops.object.mode_set(mode="OBJECT")
mesh = bpy.data.meshes.new("Listening pelt")
mesh.from_pydata(points, [], faces)
mesh.update()
mesh.polygons.foreach_set("material_index", surfaces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
attr = mesh.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set("color", [x for col in colors for x in col])
for name, metal, rough in [
    ("Long hair", 0.036, 0.746),
    ("Hide", 0.017, 0.589),
    ("Vitreous", 0.116, 0.149),
    ("Warded key", 0.745, 0.346),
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
obj = bpy.data.objects.new("Hush Ape · Ninth Hour", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = rig
obj.modifiers.new("Movement", "ARMATURE").object = rig
for name, ids in weights.items():
    obj.vertex_groups.new(name=name).add(ids, 1, "REPLACE")
counts = dict(Idle=132, Move=44, Attack=102, Hit=24, Victory=110, Yield=80)


def pose(name, t, phase, key, beat):
    def pulse(action, a, b, c, d):
        rate = counts[action]
        return beat(action, a / rate, b / rate, c / rate, d / rate)

    turn = pulse("Idle", 13, 28, 40, 61) - 0.7 * pulse("Idle", 75, 86, 93, 117)
    hear = pulse("Idle", 4, 17, 35, 50)
    blink = pulse("Idle", 61, 63, 64, 67) + pulse("Idle", 114, 116, 117, 119)
    gait = name == "Move"
    walk = sin(phase) * gait
    kneel = pulse("Attack", 2, 22, 44, 54)
    listen = pulse("Attack", 4, 21, 42, 55)
    tuck = pulse("Attack", 38, 45, 66, 79)
    load = pulse("Attack", 37, 47, 49, 55)
    spring = pulse("Attack", 48, 56, 57, 68)
    thrust = pulse("Attack", 49, 64, 64, 78)
    land = pulse("Attack", 64, 71, 73, 81)
    return_step = pulse("Attack", 74, 84, 85, 99)
    stagger = pulse("Hit", 0, 6, 6, 17)
    shake = pulse("Hit", 6, 13, 13, 24)
    rise = pulse("Victory", 0, 25, 71, 99)
    pound = pulse("Victory", 24, 32, 33, 41) + pulse("Victory", 48, 55, 56, 67)
    shout = pulse("Victory", 47, 69, 76, 99)
    collapse = beat("Yield", 0.089, 0.744)
    wilt = beat("Yield", 0.366, 0.964)
    sigh = pulse("Yield", 51, 66, 67, 78)
    breath = sin(phase * 2) * (1 - 0.88 * collapse) * (1 - kneel) * (1 - thrust)
    q = (
        Q(Z, 0.063 * turn + 0.112 * walk - 0.08 * stagger + 0.071 * load)
        @ Q(
            X,
            0.024 * breath
            + 0.224 * kneel
            - 0.221 * spring
            + 0.267 * thrust
            + 0.183 * land
            - 0.239 * rise
            + 0.127 * pound
            - 0.197 * stagger
            + 0.162 * shake
            + 0.366 * collapse,
        )
        @ Q(
            Y,
            0.047 * walk
            + 0.042 * turn
            + 0.101 * stagger
            - 0.117 * thrust
            + 0.056 * wilt,
        )
    )
    shift = V(
        (
            0.036 * turn
            + 0.054 * walk
            - 0.063 * stagger
            + 0.041 * thrust
            - 0.056 * wilt,
            0.083 * load
            - 0.115 * kneel
            - 0.794 * thrust
            - 0.43 * land
            - 0.143 * return_step
            + 0.119 * stagger
            - 0.062 * rise
            - 0.104 * collapse,
            0.01 * breath
            - 0.044 * walk * walk
            - 0.121 * kneel
            - 0.103 * load
            + 0.355 * spring
            + 0.191 * thrust
            - 0.132 * land
            + 0.052 * return_step
            + 0.238 * rise
            - 0.064 * pound
            + 0.076 * stagger
            - 0.066 * shake
            - 0.218 * collapse,
        )
    )
    key("Body", q, shift)
    sq = Q(
        Z,
        0.071 * turn
        - 0.178 * walk
        + 0.086 * listen
        + 0.403 * thrust
        + 0.21 * stagger
        - 0.123 * shake
        + 0.074 * shout,
    ) @ Q(
        X,
        0.016 * breath
        + 0.184 * kneel
        + 0.076 * load
        - 0.113 * thrust
        + 0.145 * land
        + 0.272 * wilt
        - 0.101 * rise
        + 0.036 * pound,
    )
    key("Chest", sq)
    key(
        "Head",
        Q(
            Z,
            0.38 * turn
            + 0.11 * walk
            - 0.074 * listen
            - 0.351 * thrust
            + 0.261 * stagger
            - 0.175 * shake
            - 0.119 * shout
            + 0.234 * wilt,
        )
        @ Q(
            X,
            0.023 * breath
            + 0.21 * kneel
            - 0.481 * load
            - 0.083 * thrust
            + 0.255 * land
            - 0.136 * stagger
            + 0.129 * shake
            + 0.312 * pound
            - 0.375 * shout
            + 0.267 * wilt
            + 0.069 * sigh,
        )
        @ Q(Y, -0.167 * hear + 0.052 * listen + 0.151 * stagger - 0.229 * wilt),
    )
    key(
        "Chin",
        Q(
            X,
            0.027 * breath
            + 0.071 * hear
            + 0.232 * spring
            + 0.171 * thrust
            + 0.094 * stagger
            + 0.412 * shout
            + 0.078 * sigh,
        ),
    )
    for s in (-1, 1):
        h = str(s)
        key("Lid." + h, Q(X, 0.426 * (blink + listen + stagger + wilt)))

        def reach(path, label, lower_label, end, goal, orientation, pole, arm=False):
            a, b, c = path
            hip = (
                rump
                + shift
                + q @ (spine - rump + sq @ (a - spine) if arm else a - rump)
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

        lift = max(0, s * cos(phase)) ** 2 * gait
        air = pulse("Attack", 49, 57, 58, 66)
        retreat = pulse(
            "Attack",
            72 if s < 0 else 82,
            77 if s < 0 else 87,
            78 if s < 0 else 88,
            82 if s < 0 else 94,
        )
        advance = pulse("Attack", 49, 66, 72 if s < 0 else 82, 82 if s < 0 else 94)
        step = lift + air + retreat
        goal = hind[s][2] + V(
            (
                s * (0.032 * step + 0.052 * air),
                -0.217 * s * walk - (0.537 - 0.124 * s) * advance - 0.052 * lift,
                0.161 * lift + 0.472 * air + 0.133 * retreat,
            )
        )
        reach(
            hind[s],
            "Thigh.",
            "Shin.",
            "Foot.",
            goal,
            Q(X, 0.096 * lift + 0.612 * air + 0.183 * retreat),
            -Y + 0.394 * s * X + 0.731 * Z,
        )
        for j in range(5):
            key(
                f"Toe.{s}.{j}",
                Q(X, 0.088 * lift + 0.303 * air + 0.118 * retreat)
                @ Q(Z, 0.059 * step * (j - 2)),
            )
        high = s == 1
        wave = pulse(
            "Idle",
            52 if high else 78,
            67 if high else 92,
            77 if high else 101,
            99 if high else 123,
        )
        low = 0.705 if not high else 1.294
        target = V(
            (
                s
                * (
                    0.624
                    + 0.023 * breath
                    - 0.054 * turn
                    + 0.112 * wave
                    + 0.063 * walk
                    + 0.286 * stagger
                    - 0.128 * shake
                ),
                (-0.814 if high else -1.075)
                + 0.036 * breath
                + 0.155 * s * walk
                + 0.156 * stagger
                + 0.123 * walk * walk
                - 0.076 * shake,
                low
                + 0.032 * breath
                + 0.116 * wave
                + 0.14 * s * walk
                + 0.204 * stagger
                - 0.131 * shake,
            )
        )
        angles = (
            Q(Z, s * (0.079 + 0.116 * wave + 0.115 * walk))
            @ Q(
                Y,
                (0.568 if high else -2.944)
                + s * (0.04 * breath - 0.416 * wave + 0.46 * stagger),
            )
            @ Q(X, 0.281 + 0.156 * wave + 0.217 * stagger)
        )
        target = target.lerp(V((s * 0.478, -0.734, 0.10935)), listen)
        angles = angles.slerp(Q(X, pi / 2), listen)
        # Roll both palms up, exposing the pinnae as they fold before takeoff.
        reveal = pulse("Attack", 36, 43, 46, 53)
        target = target.lerp(V((s * 0.524, -0.913, 0.403)), reveal)
        angles = angles.slerp(Q(Y, s * 1.213) @ Q(X, 0.127), reveal)
        if high:
            target = target.lerp(V((0.89, -0.274, 1.695)), spring).lerp(
                V((0.976, -0.812, 1.248)), thrust
            )
            angles = angles.slerp(Q(Y, 1.431) @ Q(X, 0.292), spring).slerp(
                Q(Y, 1.765) @ Q(X, 0.116), thrust
            )
        else:
            target = target.lerp(V((-0.477, -0.941, 1.682)), spring).lerp(
                V((0, -2.073, 1.104)), thrust
            )
            angles = angles.slerp(Q(Y, -0.676), spring).slerp(Q(X, 0.012), thrust)
        target = target.lerp(V((s * 0.616, -1.122, 0.714)), land).lerp(
            V((s * 0.794, -0.766, 1.025)), return_step
        )
        angles = angles.slerp(Q(X, 1.335), land).slerp(Q(Y, s * 1.782), return_step)
        target = (
            target.lerp(V((s * 0.817, -0.458, 1.766)), rise)
            .lerp(V((s * 0.334, -0.419, 1.674)), pound)
            .lerp(V((s * 0.786, 0.021, 1.982)), shout)
        )
        angles = (
            angles.slerp(Q(Y, -0.764), rise)
            .slerp(Q(Y, -1.027) @ Q(X, -1.006), pound)
            .slerp(Q(Y, s * 0.517), shout)
        )
        target = target.lerp(V((s * 0.678, -0.717, 0.268)), collapse).lerp(
            V((s * 0.669, -0.612, 0.115)), wilt
        )
        angles = angles.slerp(Q(X, 1.478), collapse).slerp(Q(X, pi * 0.5), wilt)
        lower = reach(
            front[s],
            "Arm.",
            "Forearm.",
            "Palm.",
            target,
            angles,
            Y + 0.696 * s * X + Z * (-0.295 + 0.772 * (listen + wilt)),
            True,
        )
        if high:
            p = target + lower @ (ringbone - wrist)
            pendulum = (
                0.089 * breath
                + 0.39 * walk
                + 0.147 * wave
                - 0.705 * spring
                + 0.554 * land
                - 0.363 * return_step
                + 0.518 * stagger
                - 0.347 * shake
                + 0.536 * pound
            )
            key(
                "Latchkey",
                lower.inverted()
                @ Q(Y, -1.468 * max(0, min(1, (0.334 - p.z) / 0.192)))
                @ Q(X, pendulum),
            )
        earbeat = pulse("Idle", 11 + s * 3, 16 + s * 3, 19 + s * 3, 25 + s * 3) + pulse(
            "Attack", 22 + s * 2, 27 + s * 2, 28 + s * 2, 35 + s * 2
        )
        key(
            "Ear." + h,
            Q(
                Z,
                s
                * (
                    0.042 * breath
                    + 0.119 * earbeat
                    + 1.217 * tuck
                    + 0.88 * wilt
                    + 0.505 * stagger
                ),
            ),
            Y * (0.006 * earbeat + 0.017 * tuck + 0.014 * wilt),
        )
        for i in range(5):
            curl = (
                (
                    0.123
                    + 0.044 * i
                    + 0.223 * wave
                    + 0.134 * s * walk
                    + 0.198 * hear
                    + 0.318 * shake
                    + 0.303 * rise
                    + 0.521 * pound
                    - 0.282 * shout
                )
                * (1 - listen)
                * (1 - wilt)
                * (1 - thrust)
            )
            key(
                f"Finger.{s}.{i}",
                Q(X, 0.511 * curl - 0.133 * listen - 0.104 * wilt)
                @ Q(
                    Y,
                    s
                    * ((i - 1.61) * 0.083 if i < 4 else -0.061)
                    * (hear + stagger + spring + shout),
                ),
            )
            key(f"Tip.{s}.{i}", Q(X, 0.785 * curl - 0.254 * listen - 0.245 * wilt))


bake(rig, tuple(counts.values()), pose)
