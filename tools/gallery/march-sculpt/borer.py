"""Brick Dust Borer. A curling masonry worm surfaces in a falling ring of grit."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
import harbor_mesh as m
from performance import bake, Q, X, Y, Z
from harbor_mesh import (
    P,
    grid,
    tube,
    path,
    profile,
    group,
    mix,
    uv,
    joint,
    ease,
    material,
)

m.begin("brick_dust_borer", 0, 769, "Hearthmere Underways")
r = m.rng.uniform
pick = m.rng.choice
F = -Y
head = P(0, 0.426, 0.616)
root = P(0, -0.214, 0.546)
m.root_at(root, head)
joint("Spiral", head, head + F * 0.9, "Head")
curve = [
    P(*p)
    for p in [
        (0, 0.426, 0.616),
        (0, 0.25, 0.61),
        (0, 0.063, 0.602),
        (0, -0.124, 0.594),
        (-0.034, -0.315, 0.59),
        (-0.116, -0.507, 0.581),
        (-0.193, -0.712, 0.563),
        (-0.192, -0.909, 0.535),
        (-0.112, -1.086, 0.484),
        (0.014, -1.231, 0.439),
        (0.186, -1.331, 0.41),
        (0.38, -1.354, 0.37),
        (0.574, -1.32, 0.342),
        (0.762, -1.216, 0.313),
        (0.894, -1.057, 0.279),
        (0.975, -0.866, 0.249),
        (1.012, -0.657, 0.215),
        (1.056, -0.464, 0.185),
        (1.138, -0.291, 0.156),
        (1.277, -0.188, 0.126),
        (1.414, -0.167, 0.098),
    ]
]
last = len(curve) - 1


def bone(i):
    return "Head" if i == 0 else f"Course.{i}"


for i in range(1, last + 1):
    q = curve[i]
    joint(bone(i), q, q + Z * 0.09, "Root")
center = P(0, 1.78, 0.018)
for i in range(16):
    a = tau * i / 16
    p = center + P(0.52 * cos(a), 0.52 * sin(a), 0)
    joint(f"Fall.{i}", p, p + Z * 0.084, "Root")
joint("Rim", center, center + Z * 0.08, "Root")
m.sculpt()
coal = material("Deep mortar", (0.037, 0.023, 0.017))
clay = material("Red kiln", (0.234, 0.053, 0.026))
sienna = material("Spalled face", (0.319, 0.101, 0.048))
grit = material("Crushed tile", (0.48, 0.21, 0.096))
ochre = material("Dry grout", (0.43, 0.296, 0.203))
dark = material("Sooted lip", (0.078, 0.042, 0.021))
tarnish = material("Old threads", (0.209, 0.149, 0.098))
tarnish.metallic = 0.61
tarnish.roughness = 0.325


def radius(i):
    return 0.484 * (1 - 0.883 * (i / last) ** 1.47)


def frame(i):
    d = (curve[max(0, i - 1)] - curve[min(i + 1, last)]).normalized()
    u = Z.cross(d).normalized()
    return d, u, d.cross(u)


def course(t, v):
    i = min(last - 1, int(t * last))
    f = t * last - i
    a = tau * v

    def q(j):
        d, x, z = frame(j)
        return curve[j] + (x * cos(a) + z * sin(a)) * radius(j) * 0.896

    return (
        q(i).lerp(q(i + 1), f),
        mix(bone(i), bone(i + 1), f),
        uv(203 + 103 * t, 206 - 59 * sin(a)),
    )


grid(80, 52, course, m.back, True)


def tile(origin, x, y, z, half, w, col, patch):
    # Chipped octagonal brick faces with an inset, lighter bevel.
    a, b, h = half
    corners = [
        (-1, -0.73),
        (-0.76, -1),
        (0.81, -1),
        (1, -0.74),
        (1, 0.84),
        (0.83, 1),
        (-0.69, 1),
        (-1, 0.71),
    ]
    points = [
        x * a * u * r(0.91, 1.044)
        + y * b * v * r(0.919, 1.04)
        + z * h * r(-0.073, 0.073)
        for u, v in corners
    ]

    def face(t, v):
        j = round(t * 5)
        k = round(v * 8) % 8
        scale = [0.001, 0.949, 1, 0.983, 0.853, 0.001][j]
        q = origin + points[k] * scale + z * h * [-1, -1, -0.79, 0.624, 0.988, 1.013][j]
        u, v = corners[k]
        return q, w, uv(patch[0] + 17 * u * scale, patch[1] + 14 * v * scale)

    first = len(m.faces)
    grid(5, 8, face, col, x.cross(y).dot(z) < 0)
    m.flat.update(range(first, first + 40))


for i, q in enumerate(curve):
    d, x, z = frame(i)
    rad = radius(i)
    sides = max(6, round(rad * 24) + 4)
    angle = tau / sides
    w = group(bone(i))
    for j in range(sides):
        a = angle * (j + 0.5 * (i % 2)) + 0.113 * i
        n = x * cos(a) + z * sin(a)
        u = -x * sin(a) + z * cos(a)
        c = q + n * rad
        span = min(0.101, 0.065 + rad * 0.103)
        c += d * r(-0.013, 0.013)
        tile(
            c,
            u,
            d,
            n,
            (rad * angle * 0.478, span, 0.142 * rad),
            w,
            pick([m.front, m.front, m.front, m.back, clay, sienna, dark]),
            (r(126, 236), r(179, 263)),
        )
        if i < 12:
            for k in range(3):
                o = (
                    c
                    + u * r(-0.15, 0.15) * rad
                    + d * r(-0.85, 0.85) * span
                    + n * 0.146 * rad
                )
                tile(
                    o,
                    u,
                    d,
                    n,
                    (r(0.003, 0.014), r(0.005, 0.02), 0.006),
                    w,
                    pick([m.oxide, m.rust, ochre, dark]),
                    (136, 178),
                )
            if r(0, 1) > 0.33:
                p = c + u * 0.227 * rad
                line = [
                    p,
                    p + n * 0.137 * rad - F * 0.032,
                    p + n * 0.197 * rad + F * r(-0.08, 0.08),
                    p + n * 0.18 * rad + F * r(0.02, 0.14) - Z * 0.062,
                ]
                # Fibres on the belly bend back along the mortar.
                for v in line:
                    if v.z < 0.042:
                        v.y += 0.042 - v.z
                        v.z = 0.042
                tube(
                    lambda t: path(line, t),
                    lambda t: 0.004 * (1 - 0.97 * t),
                    w,
                    pick([m.rust, m.chestnut, ochre]),
                    9,
                    4,
                )
# Pack the last ring with dark cement and seat the spiral in an inner collar.
m.oval(curve[-1], X * 0.092, Y * 0.064, Z * 0.061, coal, group(bone(last)))
m.oval(head, X * 0.449, Y * 0.131, Z * 0.449, coal, group("Head"), 36, 16)
for j in range(23):
    a = tau * j / 23
    n = X * cos(a) + Z * sin(a)
    tile(
        head + F * 0.127 + n * 0.398,
        -X * sin(a) + Z * cos(a),
        F,
        n,
        (0.053, 0.047, 0.042),
        group("Head"),
        pick([dark, m.rust, m.oxide]),
        (194, 223),
    )
# A scalloped taper under a continuous helical mineral ridge.
w = group("Spiral")


def core(t, v):
    a = v * tau
    radius = 0.327 * (1 - t) ** 0.911 + 0.002
    return (
        head + F * (0.047 + 0.955 * t) + (X * cos(a) + Z * sin(a)) * radius,
        w,
        uv(249 + 219 * t, 294 + 146 * t + 29 * sin(a)),
    )


grid(54, 36, core, m.front)


def ridge(t, v):
    a = 8.18 * t * tau
    radius = 0.329 * (1 - t) ** 0.911 + 0.002
    u = X * cos(a) + Z * sin(a)
    extent = (0.082 + 0.005 * sin(a * 7)) * (1 - t) ** 0.649
    return (
        head
        + F * (0.047 + 0.955 * t + (v - 0.5) * extent * 0.736)
        + u * (radius + extent * sin(v * pi) ** 0.6),
        w,
        uv(282 + 137 * t, 305 + 100 * t + 12 * v),
    )


grid(592, 9, ridge, tarnish, True)


def lip(t):
    return ridge(t, 0.5)[0]


tube(lip, lambda t: 0.011 * (1 - t) ** 0.78, w, m.rust, 389, 6)
for i in range(98):
    t = r(0.012, 0.858)
    q = lip(t)
    line = [
        q,
        q + F * 0.028 + Z * 0.006,
        q + F * 0.064 + X * r(-0.041, 0.04) - Z * r(0.015, 0.083),
    ]
    tube(
        lambda u: path(line, u),
        lambda u: 0.0026 * (1 - 0.97 * u),
        w,
        pick([ochre, m.mink, m.chestnut]),
        5,
        3,
    )
# Ventral pads support the articulated courses while the anterior arches up.
for i in range(3, 16):
    q = curve[i]
    rad = radius(i)
    m.oval(
        P(q.x, -q.y, q.z * 0.363),
        X * rad * 0.616,
        Y * 0.133,
        Z * q.z * 0.363,
        coal,
        group(bone(i)),
        18,
        12,
    )
for i in range(16):
    a = tau * i / 16
    for j in range(18):
        angle = a + r(-0.185, 0.185)
        rad = r(0.477, 0.557)
        p = P(cos(angle) * rad, 1.78 + sin(angle) * rad, 0.023 + r(0.008, 0.309))
        sz = r(0.005, 0.021)
        tile(
            p,
            X,
            Y,
            Z,
            (sz, 0.8 * sz, 0.76 * sz),
            group(f"Fall.{i}"),
            pick([sienna, clay, grit, ochre]),
            (196, 205),
        )
for i in range(83):
    a = tau * i / 83
    p = center + P(0.52 * cos(a), 0.52 * sin(a), 0)
    tile(
        p,
        P(cos(a), sin(a), 0),
        P(-sin(a), cos(a), 0),
        Z,
        (r(0.018, 0.049), 0.019, 0.011),
        group("Rim"),
        pick([clay, sienna, grit]),
        (142, 212),
    )
m.finish("Kiln wyrm")
counts = (116, 36, 78, 20, 86, 64)


def pose(name, t, p, key, beat):
    def action(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    def size(n, radius):
        b = m.rig.pose.bones[n]
        b.scale = (max(0.00002, radius),) * 3
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )

    f = t * 78
    hit = beat("Hit", 0, 0.26, 0.37, 0.97)
    fall = beat("Yield", 0.03, 0.86)
    rise = beat("Victory", 0.083, 0.39, 0.59, 0.94)
    crawl = float(name == "Move")
    load = action(4, 24, 29, 42)
    drive = action(26, 43, 46, 72)
    lift = action(34, 45, 47, 63)
    # Keep the base on the ground. A wave in the plate rows follows the head.
    key("Root", Q())
    for i in range(1, last + 1):
        lag = 0.356 * i
        up = (1 - ease(i / 3)) * (0.336 * lift + 0.46 * rise + 0.039 * (1 + cos(p)))
        dx = (
            0.037 * sin(p - lag)
            + 0.106 * crawl * sin(2 * p - lag)
            + 0.09 * hit * sin(0.52 * i)
        )
        dy = (0.56 * drive - 0.133 * load - 0.11 * hit) * (
            1 - ease(i / 8)
        ) + 0.067 * crawl * sin(p * 2 - lag)
        key(
            bone(i),
            Q(Z, 0.108 * sin(p - lag) + 0.117 * crawl * sin(p * 2 - lag)),
            P(dx, dy, up),
        )
    tilt = (
        0.212
        + 0.053 * sin(p)
        + 0.187 * load
        - 0.621 * lift
        - 0.806 * rise
        - 0.188 * hit
        + 0.103 * fall
    )
    key(
        "Head",
        Q(Z, 0.073 * sin(p) * (1 - drive) + 0.226 * hit - 0.257 * fall) @ Q(X, tilt),
        P(
            0.053 * sin(p) * (1 - drive),
            0.44 * drive - 0.141 * load - 0.133 * hit,
            0.348 * lift + 0.474 * rise + 0.029 * (1 + sin(p)) + 0.088 * load,
        ),
    )
    key(
        "Spiral",
        Q(
            F,
            0.194 * sin(p)
            + p * crawl
            + tau * 2 * action(13, 45, 46, 73)
            + tau * rise
            - 0.516 * hit
            + 0.32 * fall,
        ),
    )
    for i in range(16):
        n = f"Fall.{i}"
        start = 6 + (i * 7) % 16
        u = ease((f - start) / 24) * (1 - ease((f - 54) / 15))
        key(n, Q(Z, 0.659 * u), Z * (1.121 * (1 - u * u) if name == "Attack" else 0))
        size(n, action(start, start + 4, start + 23, start + 29))
    key("Rim", Q(Z, 0.014 * sin(4 * p)))
    size("Rim", action(25, 31, 48, 55))


bake(m.rig, counts, pose)
