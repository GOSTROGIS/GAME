"""Saddleburr Clinger. Run on the restored Graven Road blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("saddleburr_clinger", -22, 52533, "The Graven Road")
from harbor_mesh import (
    rig,
    rng,
    R,
    F,
    P,
    front,
    back,
    uv,
    grid,
    oval,
    tube,
    bead,
    thorn,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    link,
    lash,
    solve,
    ink,
    charcoal,
    seal,
    umber,
    gloss,
    chestnut,
    rust,
    mink,
    silt,
    ivory,
    honey,
    jet,
    shine,
    iron,
    oxide,
    bronze,
    gold,
    sand,
    slate,
)

body = group("Root")
skull = group("Head")
sides = (-1, 1)
root = P(0, 0.063, 0.452)
head = P(0, 0.321, 0.469)
burr = P(0, -0.34, 0.681)
quay.root_at(root, head)
joint("Burr", burr, burr + Z * 0.326, "Root")
husk = group("Burr")
legs = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    for j in range(4):
        a = A(0.204, 0.421 - 0.177 * j, 0.424)
        k = A(
            [0.348, 0.537, 0.688, 0.611][j],
            [0.695, 0.441, 0.036, -0.416][j],
            [0.548, 0.623, 0.735, 0.524][j],
        )
        h = A(
            [0.461, 0.809, 1.015, 0.866][j],
            [0.899, 0.621, -0.091, -0.721][j],
            [0.168, 0.213, 0.214, 0.169][j],
        )
        q = A([0.451, 0.837, 1.028, 0.889][j], [0.904, 0.629, -0.083, -0.784][j], 0)
        n = f"Hock.{s}.{j}"
        legs[n] = (s, j, a, k, h, q)
        joint(n, a, k, "Root")
        joint(n + ".Shin", k, h, n)
        joint(n + ".Grip", h, q, n + ".Shin")
    c = A(0.072, 0.627, 0.373)
    joint(f"Hook.{s}", c, c + A(-0.024, 0.139, -0.181), "Head")
    c = A(0.153, 0.497, 0.409)
    joint(f"Palp.{s}", c, c + A(0.023, 0.173, -0.125), "Head")
    c = A(0.284, -0.338, 0.991)
    joint(f"Hull.{s}", c, c + A(0.124, -0.122, 0.141), "Burr")
for j in range(8):
    a = j * tau / 8
    c = burr + P(0.313 * sin(a), 0.313 * cos(a), 0.154)
    joint(f"Barbs.{j}", c, c + P(0.121 * sin(a), 0.121 * cos(a), 0.102), "Burr")
quay.sculpt()
brass = material("Amber", (0.364, 0.162, 0.034))
chaff = material("Chaff", (0.276, 0.153, 0.064))
clove = material("Thistle", (0.144, 0.064, 0.041))
leaf = material("Red leaf", (0.117, 0.037, 0.026))
dry = material("Brittle leaf", (0.188, 0.091, 0.041))


def tuft(c, d, r, w):
    mat = rng.choice([mink, rust, chestnut, gloss, umber])
    side = d.orthogonal().normalized()
    f = lambda t: c + d * t + r * side * sin(pi * t)
    tube(f, lambda t: r * (1 - t), w, mat, 5, 4)
    tube(
        lambda t: f(t) + side * (1 + t) * r,
        lambda t: r * 0.31 * (1 - t),
        w,
        gloss if mat == mink else rust,
        4,
        3,
    )


oval(root, R * 0.279, F * 0.429, Z * 0.224, front, body, 20, 13, uv(274, 401))
oval(burr, R * 0.552, F * 0.513, Z * 0.501, back, husk, 31, 20, uv(371, 241))
for j in range(8):
    w = group(f"Barbs.{j}")
    angle = tau * j / 8
    # Long hooked guard burrs grow in rows from the seed seams.
    for i in range(32):
        a = angle + rng.uniform(-0.397, 0.397)
        b = rng.uniform(0.031, 2.456)
        if cos(a) > 0.56 and b > 1.476:
            continue
        d = P(sin(a) * sin(b), cos(a) * sin(b), cos(b))
        c = burr + P(0.529 * d.dot(R), 0.496 * d.dot(F), 0.49 * d.z)
        u = P(cos(a), -sin(a), 0)
        v = d.cross(u)
        g = rng.uniform(0.014, 0.043)
        oval(
            c,
            u * g,
            v * g,
            d * g * 0.777,
            rng.choice([gloss, chestnut, clove, umber]),
            husk,
            6,
            4,
        )
        length = rng.uniform(0.117, 0.244) * (1 - 0.293 * max(0, b - 1.51))
        drift = rng.uniform(-0.109, 0.071)
        e = rng.choice([clove, bronze, chaff, dry])
        f = (
            lambda t: c
            + d * length * (t + 0.176 * sin(pi * t))
            + u * drift * t * t
            + v * 0.057 * t**3
        )
        tube(
            f,
            lambda t: 0.014 * (1 - 0.943 * t),
            lambda t: mix("Burr", f"Barbs.{j}", quay.ease(t)),
            e,
            8,
            5,
        )
        if i % 3 == 0:
            thorn(f(0.884), -d * 0.052 + v * 0.031, 0.006, w, chaff)
    for i in range(13):
        a = angle + rng.uniform(-0.34, 0.34)
        b = rng.uniform(0.133, 1.923)
        p = burr + P(0.532 * sin(a) * sin(b), 0.497 * cos(a) * sin(b), 0.476 * cos(b))
        d = (p - burr).normalized()
        tuft(p, d * 0.084 - F * 0.056 - Z * 0.078, 0.014, husk)
    # Dried leaf that has caught in the spines.
    if j in (1, 3, 6, 7):
        s = 1 if j < 4 else -1
        w = group(f"Hull.{s}")

        def patch(t, v):
            a = angle + 0.327 * (2 * v - 1) * sin(t * pi) ** 0.61 * (
                1 + 0.174 * cos(23 * t)
            )
            b = 0.331 + 1.043 * t
            d = 0.556 + 0.026 * sin(3 * v * pi)
            return (
                burr + P(d * sin(a) * sin(b), d * cos(a) * sin(b), d * cos(b)),
                w,
                uv(292 + 47 * v, 136 + 87 * t),
            )

        grid(15, 8, patch, front if j % 2 else leaf)
        tube(lambda t: patch(t, 0.5)[0], lambda t: 0.009 * (1 - t), w, dry, 15, 5)
        for i in range(4):
            for v in (0, 1):
                tube(
                    lambda t: patch(0.12 + 0.167 * i + 0.198 * t, 0.5 + (v - 0.5) * t)[
                        0
                    ],
                    0.003,
                    w,
                    chaff,
                    6,
                    4,
                )
for j in range(5):
    c = burr - P(0, 0.488 - 0.048 * j, 0.032 + 0.086 * j)
    oval(
        c,
        R * (0.189 - 0.024 * j),
        F * 0.059,
        Z * 0.104,
        back,
        husk,
        13,
        7,
        uv(306, 291),
    )
    tube(
        lambda t: c
        + P(
            (0.187 - 0.022 * j) * (2 * t - 1),
            -0.051 * sin(pi * t),
            0.068 * sin(pi * t) - 0.071,
        ),
        0.012,
        husk,
        umber,
        12,
        5,
    )
# Fine webbing between the larger guard burrs carries the seed
# texture across the front of the abdomen.
back.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.814
for i in range(69):
    a = rng.uniform(-1.47, 1.47)
    b = rng.uniform(0.33, 1.759)
    c = burr + P(0.548 * sin(a) * sin(b), 0.504 * cos(a) * sin(b), 0.491 * cos(b))
    d = (c - burr).normalized()
    e = P(cos(a), -sin(a), 0)
    tube(
        lambda t: c + d * 0.101 * t + e * 0.056 * sin(1.81 * t) - Z * 0.059 * t * t,
        lambda t: 0.009 * (1 - t),
        husk,
        rng.choice([dry, clove, chaff, umber]),
        7,
        5,
    )
    oval(
        c,
        R * 0.024,
        F * 0.023,
        Z * 0.019,
        rng.choice([chestnut, gloss, umber, dry]),
        husk,
        6,
        4,
    )
for n, (s, j, a, k, h, q) in legs.items():
    for l, p, end, width in [(n, a, k, 0.079), (n + ".Shin", k, h, 0.061)]:
        w = group(l)
        d = (end - p).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        line = lambda t: p.lerp(end, t) + R * 0.016 * s * sin(t * pi)
        thick = lambda t: width * (1 - 0.492 * t + 0.137 * sin(t * pi))
        tube(line, thick, w, front, 14, 10, lambda t, v: uv(172 + 26 * v, 373 + 56 * t))
        oval(p, x * width, y * width, d * width, front, w, 11, 7, uv(186, 367))
        for i in range(29):
            t = rng.random()
            b = 2.399 * i
            e = x * cos(b) + y * sin(b)
            tuft(
                line(t) + e * thick(t) * 0.782,
                e * rng.uniform(0.034, 0.081)
                + d * rng.uniform(0.049, 0.106)
                - Z * 0.021,
                0.014,
                w,
            )
        for i in range(4):
            t = 0.169 + 0.187 * i
            e = R * s
            thorn(
                line(t) + e * thick(t) * 0.687,
                d * 0.096 + e * 0.041,
                0.014,
                w,
                chestnut,
            )
    w = group(n + ".Grip")
    for i in (-1, 1):
        f = lambda t: h.lerp(q, t) + P(i * 0.026 * (1 - t**4), 0.027 * sin(t * pi), 0)
        tube(f, lambda t: 0.024 * (1 - t**2.39), w, jet, 12, 6)
        tube(
            lambda t: f(t) + R * 0.021 * s * (1 - t**2.39),
            lambda t: 0.004 * (1 - t),
            w,
            chestnut,
            8,
            5,
        )
    oval(h, R * 0.051, F * 0.047, Z * 0.059, back, w, 10, 6, uv(188, 396))
oval(
    head + F * 0.087,
    R * 0.213,
    F * 0.236,
    Z * 0.177,
    front,
    skull,
    20,
    15,
    uv(242, 406),
)
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    for i, (x, d, z, size) in enumerate(
        [
            (0.043, 0.622, 0.483, 0.049),
            (0.124, 0.582, 0.486, 0.036),
            (0.16, 0.534, 0.533, 0.026),
            (0.073, 0.597, 0.549, 0.022),
        ]
    ):
        p = A(x, d, z)
        axis = A(x * 3, 0.771, 0.073 + i * 0.061).normalized()
        side = axis.cross(Z).normalized()
        for width, off, m in [
            (1.362, -0.192, umber),
            (1.231, 0.142, brass),
            (0.985, 0.627, jet),
        ]:
            oval(
                p + size * off * axis,
                side * width * size,
                Z * width * size,
                axis * size * 0.691,
                m,
                skull,
                14,
                10,
            )
        bead(
            p + size * (axis * 1.246 + Z * 0.374 - R * 0.11), 0.157 * size, skull, shine
        )
        tube(
            lambda t: p
            + axis * size * 0.553
            + size * 1.13 * (side * cos(pi * t) + Z * sin(pi * t)),
            0.006,
            skull,
            dry,
            14,
            5,
        )
    w = group(f"Palp.{s}")
    for j in range(2):
        p = A(0.158, 0.527 + 0.097 * j, 0.398 - 0.062 * j)
        d = A(0.014, 0.077, -0.086)
        oval(p, R * 0.048, F * 0.067, Z * 0.062, chestnut, w, 13, 8)
        tube(lambda t: p + d * t, lambda t: 0.039 * (1 - t**2), w, umber, 8, 6)
        for i in range(17):
            e = A(0.9 * cos(i), 0.54, sin(i))
            tuft(p + e * 0.04, e * 0.024 + d * 0.729, 0.009, w)
    w = group(f"Hook.{s}")
    oval(
        A(0.064, 0.642, 0.379),
        R * 0.058,
        F * 0.067,
        Z * 0.082,
        front,
        w,
        14,
        9,
        uv(235, 425),
    )
    bite = lambda t: A(
        0.072 + 0.049 * sin(pi * t) - 0.052 * t,
        0.627 + 0.162 * t,
        0.373 - 0.176 * t + 0.081 * t**4,
    )
    tube(bite, lambda t: 0.048 * (1 - t**1.67), w, jet, 21, 11)
    tube(
        lambda t: bite(t) + R * s * 0.046 * (1 - t**1.67),
        lambda t: 0.009 * (1 - t),
        w,
        chaff,
        14,
        5,
    )
    for i in range(4):
        thorn(bite(0.341 + 0.113 * i), A(-0.067, 0.032, -0.008), 0.013, w, clove)
    for i in range(91):
        t = rng.random()
        a = rng.uniform(-0.169, 1.71)
        e = A(sin(a), cos(a), t * 1.32).normalized()
        if a < 0.851 and t < 0.374:
            continue
        p = head + F * 0.084 + e * 0.179
        tuft(p, e * 0.044 + A(0.041, -0.071, -0.046), 0.011, skull)
for i in range(44):
    c = head + P(0.163 * sin(2.399 * i), 0.145, 0.111 + 0.039 * sin(i))
    tuft(c, P(0.037 * sin(i), -0.083, 0.058), 0.009, skull)
for i in range(127):
    a = rng.uniform(-1.041, 1.041)
    b = rng.uniform(0.114, 1.297)
    e = P(sin(a) * sin(b), cos(a) * sin(b), cos(b))
    p = head + F * 0.087 + P(0.21 * e.dot(R), 0.234 * e.dot(F), 0.174 * e.z)
    tuft(
        p,
        0.033 * e + P(0.027 * sin(a), -0.059, 0.013),
        rng.uniform(0.004, 0.011),
        skull,
    )
quay.finish("Saddleburr Clinger")
counts = (86, 24, 56, 16, 58, 48)


def pose(name, t, p, key, beat):
    gait = name == "Move"
    idle = name == "Idle"
    flow = 1 if idle or gait else 0.5 - 0.5 * cos(p)
    walk = gait * sin(p)
    breathe = idle * sin(2 * p)
    eye = beat("Idle", 0.044, 0.167, 0.251, 0.419) - beat(
        "Idle", 0.433, 0.593, 0.686, 0.916
    )

    def lunge(a, b, c, d):
        return beat("Attack", a / 56, b / 56, c / 56, d / 56)

    rock = lunge(0, 7, 22, 29)
    lean = rock * sin(p * 3)
    spring = lunge(13, 21, 23, 29)
    jump = lunge(21, 29, 29, 34)
    snap = lunge(23, 34, 34, 48)
    close = lunge(30, 34, 36, 43)
    brace = lunge(34, 38, 39, 51)
    hit = beat("Hit", 0, 0.19, 0.236, 0.461)
    bob = beat("Hit", 0.213, 0.527, 0.646, 0.974)
    scrape = beat("Victory", 0, 0.156, 0.391, 0.542)
    prance = beat("Victory", 0.306, 0.56, 0.779, 0.943)
    fall = beat("Yield", 0, 0.194, 0.237, 0.478)
    clutch = beat("Yield", 0.179, 0.511)
    buckle = beat("Yield", 0.409, 0.774)
    fold = beat("Yield", 0.642, 0.961)
    shift = P(
        0.027 * walk
        + 0.033 * eye
        + 0.092 * lean
        - 0.076 * spring
        + 0.062 * brace
        + 0.096 * hit
        - 0.077 * bob
        + 0.086 * scrape * sin(6 * p)
        + 0.113 * fall
        - 0.074 * clutch
        - 0.053 * buckle,
        0.013 * breathe
        - 0.173 * spring
        + 0.706 * snap
        + 0.073 * close
        - 0.034 * brace
        - 0.129 * hit
        + 0.047 * bob
        + 0.074 * scrape
        - 0.071 * prance
        + 0.054 * clutch,
        0.019 * breathe
        - 0.025 * walk * walk
        - 0.046 * rock
        - 0.062 * spring
        + 0.156 * jump
        - 0.034 * snap
        - 0.087 * brace
        + 0.083 * hit
        - 0.096 * bob
        - 0.048 * scrape
        + 0.044 * prance
        - 0.061 * fall
        - 0.079 * clutch
        - 0.081 * buckle,
    )
    rot = (
        Q(
            Z,
            0.068 * walk
            + 0.084 * eye
            - 0.173 * lean
            + 0.154 * spring
            + 0.109 * brace
            + 0.286 * hit
            - 0.122 * bob
            + 0.17 * scrape * sin(6 * p)
            + 0.214 * fall
            - 0.163 * clutch,
        )
        @ Q(
            R,
            0.023 * breathe
            + 0.046 * rock
            - 0.057 * spring
            - 0.134 * jump
            - 0.073 * snap
            + 0.089 * brace
            - 0.187 * hit
            + 0.067 * bob
            + 0.034 * scrape
            - 0.176 * prance
            + 0.066 * clutch
            - 0.076 * buckle,
        )
        @ Q(
            F,
            0.041 * walk
            + 0.119 * lean
            - 0.149 * spring
            + 0.174 * hit
            - 0.099 * scrape
            + 0.111 * fall
            + 0.127 * clutch
            - 0.108 * fold,
        )
    )
    key("Root", rot, shift)
    look = Q(
        Z,
        0.187 * eye
        - 0.104 * walk
        + 0.11 * lean
        - 0.146 * spring
        + 0.083 * brace
        - 0.141 * hit
        + 0.273 * bob
        + 0.171 * scrape * sin(p * 7)
        - 0.276 * fold,
    ) @ Q(
        R,
        0.061 * breathe
        - 0.052 * rock
        - 0.073 * spring
        + 0.139 * jump
        - 0.081 * snap
        - 0.212 * brace
        + 0.137 * hit
        - 0.067 * bob
        - 0.183 * prance
        - 0.059 * clutch
        - 0.131 * buckle,
    )
    key("Head", look)
    swing = (
        Q(
            F,
            0.148 * walk
            + 0.392 * lean
            - 0.262 * spring
            + 0.116 * brace
            - 0.326 * hit
            + 0.264 * scrape * sin(5 * p)
            - 0.281 * fall
            + 0.376 * buckle,
        )
        @ Q(
            Z,
            0.079 * breathe
            + 0.263 * lean
            - 0.189 * spring
            + 0.162 * close
            - 0.277 * hit
            + 0.316 * scrape * sin(5 * p)
            - 0.317 * buckle,
        )
        @ Q(
            R,
            0.069 * flow * sin(2 * p)
            + 0.161 * rock
            - 0.183 * spring
            + 0.227 * jump
            - 0.238 * brace
            + 0.211 * hit
            + 0.113 * prance
            - 0.243 * clutch
            - 0.136 * fold,
        )
    )
    key(
        "Burr",
        swing,
        P(
            0.033 * walk + 0.163 * lean + 0.114 * hit - 0.139 * buckle,
            -0.031 * rock - 0.113 * snap + 0.056 * brace + 0.079 * prance,
            0.017 * breathe
            + 0.044 * rock
            + 0.077 * jump
            - 0.045 * hit
            + 0.051 * prance
            - 0.029 * clutch
            + 0.103 * buckle,
        ),
    )
    for i in range(8):
        flutter = (
            0.063 * flow * sin(4 * p - 0.793 * i)
            + 0.171 * rock * sin(4 * p - 0.319 * i)
            + 0.136 * spring
            - 0.173 * snap
            + 0.138 * brace
            + 0.194 * hit
            - 0.166 * prance
            + 0.242 * buckle
        )
        key(f"Barbs.{i}", Q(P(cos(i * tau / 8), -sin(i * tau / 8), 0), flutter))
    for s in sides:
        key(
            f"Hull.{s}",
            Q(
                F,
                s
                * (
                    0.046 * flow * sin(4 * p + s)
                    + 0.167 * rock * sin(5 * p + s)
                    + 0.149 * jump
                    - 0.083 * snap
                    + 0.216 * brace
                    - 0.182 * hit
                    + 0.091 * prance
                    + 0.192 * clutch
                ),
            ),
        )
        key(
            f"Palp.{s}",
            Q(
                Z,
                s
                * (
                    0.114 * flow * sin(5 * p + s)
                    + 0.212 * rock
                    - 0.166 * spring
                    + 0.543 * snap
                    + 0.224 * hit
                    - 0.093 * bob
                    + 0.163 * prance
                    + 0.176 * clutch
                ),
            )
            @ Q(
                R,
                0.177 * eye
                - 0.219 * spring
                - 0.216 * jump
                - 0.179 * brace
                - 0.192 * bob
                - 0.417 * clutch,
            ),
        )
        key(
            f"Hook.{s}",
            Q(
                Z,
                s
                * (
                    0.047 * breathe
                    + 0.126 * rock
                    + 0.471 * spring
                    + 0.274 * jump
                    - 0.067 * close
                    + 0.176 * brace
                    + 0.277 * hit
                    + 0.364 * prance * sin(6 * p) ** 2
                    + 0.142 * clutch
                ),
            )
            @ Q(
                R,
                -0.051 * eye
                - 0.117 * spring
                - 0.363 * snap
                - 0.073 * brace
                - 0.163 * hit
                - 0.284 * prance
                - 0.281 * clutch,
            ),
        )
    for n, (s, j, a, k, h, q) in legs.items():
        phase = p - 0.297 * j
        sign = s * (-1 if j % 2 else 1)
        up = gait * max(0, sin(phase) * sign) ** 2
        # Front tarsi catch the ground first; hind pairs follow in two beats.
        frame = [21, 20, 29, 24][j]
        plant = [32, 29, 36, 33][j]
        stride = lunge(frame, plant, 39 + 7 * (j in (0, 2)), 46 + 7 * (j in (0, 2)))
        curl = clutch if sign < 0 else beat("Yield", 0.529, 0.829)
        pat = 0.5 * scrape * (1 + cos(7 * p) * s) if j == 0 else 0
        pose = prance if j == 0 else 0
        delta = P(
            0.029 * sign * up - 0.061 * s * stride - 0.166 * s * curl,
            -0.144 * sign * gait * cos(phase)
            + (0.591 + 0.039 * j) * stride
            + 0.113 * pose,
            0.119 * up
            + 0.176 * 4 * stride * (1 - stride)
            + 0.113 * pat
            + 0.291 * pose
            + 0.122 * 4 * curl * (1 - curl),
        )
        grasp = Q(Z, s * (0.153 * up + 0.239 * stride + 0.42 * curl)) @ Q(
            R, 0.231 * up + 0.39 * pose
        )
        base = root + shift + rot @ (a - root)
        target = q + delta + grasp @ (h - q)
        axis = (h - a).normalized()
        left, right, extra = solve(
            a, k, h, base, target, k - a - axis * (k - a).dot(axis)
        )
        key(n, rot.inverted() @ left, rot.inverted() @ extra)
        key(n + ".Shin", left.inverted() @ right)
        key(n + ".Grip", right.inverted() @ grasp)


bake(rig, counts, pose)
