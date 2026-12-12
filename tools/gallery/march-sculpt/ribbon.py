"""Road Ribbon Serpent. Torn lengths of quarantine bunting in the verge."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau, exp
from functools import lru_cache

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
    oval,
)

m.begin("road_ribbon_serpent", 0, 307, "The Graven Road")
r = m.rng.uniform
F = -Y
line = [
    P(*a)
    for a in [
        (0.055, 0.867, 0.023),
        (-0.371, 0.832, 0.032),
        (-0.735, 0.678, 0.036),
        (-0.781, 0.267, 0.043),
        (-0.563, 0.028, 0.054),
        (-0.188, 0.027, 0.06),
        (0.074, 0.229, 0.08),
        (0.453, 0.364, 0.09),
        (0.721, 0.15, 0.101),
        (0.784, -0.237, 0.10),
        (0.575, -0.49, 0.123),
        (0.246, -0.466, 0.132),
        (-0.234, -0.367, 0.141),
        (-0.607, -0.479, 0.131),
        (-0.729, -0.646, 0.184),
        (-0.499, -0.79, 0.344),
        (-0.032, -0.747, 0.455),
        (0.329, -0.535, 0.505),
        (0.41, -0.278, 0.693),
        (0.252, -0.146, 0.837),
        (-0.195, -0.084, 0.974),
        (-0.358, 0.012, 1.16),
        (-0.319, 0.137, 1.404),
        (-0.106, 0.184, 1.552),
        (0.117, 0.24, 1.597),
        (0.149, 0.386, 1.603),
    ]
]
N = len(line) - 1
head = line[-1]
m.root_at(line[0], head)


def tag(i):
    return "Head" if i == N else f"Warp.{i}"


for i in range(N):
    joint(tag(i), line[i], line[i + 1], "Root")
joint("Jaw", head, head + F * 0.178, "Head")
joint("Tongue", head + F * 0.177, head + F * 0.291, "Jaw")
m.sculpt()


def weight(t):
    i = min(N - 1, int(t))
    return mix(tag(i), tag(i + 1), t - i)


@lru_cache(maxsize=26000)
def axes(t):
    d = (
        path(line, min(1, (t + 0.001) / N)) - path(line, max(0, (t - 0.001) / N))
    ).normalized()
    v = d.cross(Z if t < 17 else Y)
    if t >= 17:
        v = d.cross(Z * (1 - ease((t - 17) / 3)) + Y * ease((t - 17) / 3))
    if t > 22:
        v = d.cross(Y * (1 - ease((t - 22) / 2)) + Z * ease((t - 22) / 2))
    v.normalize()
    roll = 0.69 * sin(1.91 * t) + 0.21 * sin(3.54 * t)
    v = Q(d, roll) @ v
    width = (0.009 + 0.138 * ease(t / 6)) * (1 - 0.61 * ease((t - 20) / 5))
    return path(line, t / N), v * width, d.cross(v) * width


def skin(t, a):
    o, b, c = axes(t)
    return o + b * cos(a) + c * (0.295 + 0.21 * ease((t - 21) / 4)) * sin(a)


saffron = material("Saffron warp", (0.55, 0.292, 0.062))
tar = material("Pitch stripe", (0.021, 0.014, 0.017))
ochre = material("Tarnished weft", (0.307, 0.149, 0.026))
flax = material("Pulled thread", (0.462, 0.304, 0.148))


def band(t, u):
    a = tau * u
    x = (t + 0.212 * cos(a)) * 2.23
    return (
        skin(t, a),
        weight(t),
        uv(363 + 46 * cos(a) + 15 * sin(x), 420 + 15 * sin(a) + 19 * sin(4 * x)),
    )


grid(534, 32, lambda v, u: band(v * N, u), m.back)
# Diagonal bands carry frayed, discontinuous selvedges along each side.
for i in range(-1, 57):

    def surface(v, u, lift=0.015):
        a = tau * u
        t = min(N, max(0, (i + v) / 2.23 - 0.212 * cos(a)+.022*sin(9*a+2*i+2*v)))
        o, b, c = axes(t)
        p = skin(t, a)
        return (
            o
            + (p - o)
            * (1 + lift + 0.073 * sin(t * 9 + 2 * a) + 0.022 * sin(t * 54 - a * 5)),
            weight(t),
            uv(
                (315 if i % 2 else 433) + 13 * sin(a) + 8 * sin(7 * t),
                167 + 30 * v + 12 * cos(a),
            ),
        )

    grid(12, 36, lambda v, u: surface(v, u, 0.14), m.front)
    for j in range(7):
        u0 = r(0, 1)
        grid(
            10,
            2,
            lambda v, u: surface(v, u0 + 0.003 * u + 0.02 * sin(v * 3), 0.167),
            m.umber if i % 2 else ochre,
        )
for i in range(405):
    t = r(0.8, 24.52)
    o, b, c = axes(t)
    s = m.rng.choice([-1, 1])
    pt = skin(t, 0 if s > 0 else pi) + s * b * 0.1
    w = weight(t)
    d = b * s * r(0.04, 0.31)
    tail = P(r(-0.021, 0.021), r(-0.015, 0.015), -r(0.018, 0.19))
    curl = F * r(-0.022, 0.022)
    tube(
        lambda u: pt + d * ease(u * 2) + tail * u + curl * sin(u * 5),
        lambda u: 0.0038 * (1 - 0.89 * u),
        w,
        m.rng.choice([flax, m.umber, ochre, tar]),
        7,
        4,
    )
for i in range(240):
    t = r(3.1, 24.84)
    u = r(0.015, 0.945)
    o = axes(t)[0]

    def scrap(v, j):
        a = tau * (u + j * 0.025)
        z = t + 0.121 * v + 0.015 * j
        e = axes(z)[0]
        return (
            e + (skin(z, a) - e) * (1.237 + 0.102 * v),
            weight(z),
            uv(427 + 9 * j, 206 + 27 * v),
        )

    grid(3, 3, scrap, m.front)
# Raised scutes around the brows and the hooked corners of the mouth.
w = group("Head")


def crown(t, a):
    d, h, x, z = profile(
        [
            (-0.071, 0, 0.032, 0.024),
            (0.018, 0.003, 0.081, 0.048),
            (0.114, 0.009, 0.094, 0.056),
            (0.196, -0.002, 0.063, 0.04),
            (0.236, -0.016, 0.032, 0.028),
            (0.241, -0.02, 0.002, 0.001),
        ],
        t,
    )
    return head + P(x * cos(a), d, h + z * sin(a))


grid(
    42,
    36,
    lambda t, u: (crown(t, tau * u), w, uv(394 + t * 89, 53 - 18 * sin(tau * u))),
    m.front,
    True,
)
for s in (-1, 1):
    for j in range(6):
        for i in range(11):
            a = (0.23 * j + 0.09) * (1 if s > 0 else -1) + (0 if s > 0 else pi)
            t = 0.12 + i * 0.071 + (j % 2) * 0.03
            pt = crown(t, a)
            oval(
                pt,
                X * 0.013,
                F * 0.018,
                Z * 0.009,
                (
                    m.rng.choice([ochre, tar, ochre, saffron])
                    if j in (0, 4)
                    else m.charcoal
                ),
                w,
                8,
                5,
            )
    pt = head + P(s * 0.084, 0.123, 0.022)
    for off, rad, mat in [
        (0, 0.027, tar),
        (0.006, 0.021, m.gold),
        (0.011, 0.016, m.honey),
    ]:
        oval(pt + s * X * off, X * 0.012, F * rad, Z * rad, mat, w, 18, 10)
    oval(pt + s * X * 0.022, X * 0.005, F * 0.005, Z * 0.015, m.jet, w)
    oval(
        pt + s * X * 0.026 + F * 0.004 + Z * 0.007,
        X * 0.002,
        F * 0.003,
        Z * 0.003,
        m.shine,
        w,
    )
    oval(head + P(s * 0.043, 0.211, 0.006), X * 0.009, F * 0.013, Z * 0.005, m.ink, w)
jaw = group("Jaw")
oval(head + P(0, 0.117, -0.038), X * 0.082, F * 0.126, Z * 0.021, m.ink, jaw)
oval(
    head + P(0, 0.117, -0.054),
    X * 0.073,
    F * 0.119,
    Z * 0.021,
    m.front,
    jaw,
    24,
    10,
    uv(437, 66),
)
for s in (-1, 1):
    tube(
        lambda u: head
        + P(
            s * 0.026 * u * u,
            0.216 + 0.168 * u,
            -0.046 - 0.068 * u + 0.016 * sin(6 * u),
        ),
        lambda u: 0.006 * (1 - 0.86 * u),
        group("Tongue"),
        material("Mulberry", (0.209, 0.027, 0.034)),
        18,
        6,
    )
for pt in m.verts:
    if pt.z < 0.034:
        pt.z = 0.00024 + 0.03376 * max(0, pt.z / 0.034) ** 1.62
m.finish("Two mile pennant")
counts = (102, 40, 72, 19, 80, 60)
lengths = [(b - a).length for a, b in zip(line, line[1:])]


def pose(name, t, p, key, beat):
    load = beat("Attack", 0.04, 0.31, 0.33, 0.485)
    release = beat("Attack", 0.39, 39 / 72, 39 / 72, 0.877)
    move = float(name == "Move")
    call = beat("Victory", 0.05, 0.4, 0.59, 0.97)
    hit = beat("Hit", 0, 0.26, 0.28, 0.96)
    fall = beat("Yield", 0.08, 0.81)
    key("Root")
    points = line.copy()
    for i in range(16):
        offset = 0.064 * ease((15-i)/4) * move * sin(2 * p - 0.78 * i)
        key(tag(i), Q(Z, 0.075 * move * cos(p - 0.78 * i)), X * offset)
    for i in range(16, N + 1):
        u = (i - 15) / (N - 15)
        points[i] = line[i] + P(
            0.078 * u * sin(p + u) + 0.137 * move * sin(p * 2 - 4 * u) + 0.114 * load,
            -0.21 * load * u - 0.198 * hit * u + 0.086 * move * sin(2 * p),
            -0.372 * load * u + 0.185 * call * u - 0.26 * hit * u,
        )
        points[i] = points[i].lerp(
            P(0.19 * sin(u * tau), -0.747 + 2.47 * u, 0.455 + 0.575 * sin(u * 1.65)),
            release,
        )
        points[i] = points[i].lerp(
            P(-0.523 * sin(3.84 * u), -0.747 + 1.45 * u, 0.455 - 0.201 * u), fall
        )
    target = points[-1].copy()
    for _ in range(32):
        points[-1] = target
        for i in range(N - 1, 14, -1):
            points[i] = (
                points[i + 1] + (points[i] - points[i + 1]).normalized() * lengths[i]
            )
        points[15] = line[15]
        for i in range(15, N):
            points[i + 1] = (
                points[i] + (points[i + 1] - points[i]).normalized() * lengths[i]
            )
    for i in range(16, N):
        d = line[i + 1] - line[i - 1]
        key(
            tag(i),
            d.rotation_difference(points[i + 1] - points[i - 1]),
            points[i] - line[i],
        )
    key(
        "Head",
        Q(Z, 0.116 * sin(p) * (1 - release) + 0.432 * load - 0.295 * hit)
        @ Q(X, 0.061 * sin(p * 2) + 0.176 * release - 0.298 * call),
        points[N] - head,
    )
    key("Jaw", Q(X, 0.046 + 0.36 * load + 0.51 * release + 0.32 * call))
    key("Tongue", Q(X, 0.207 * sin(5 * p) + 0.42 * release))


bake(m.rig, counts, pose)
