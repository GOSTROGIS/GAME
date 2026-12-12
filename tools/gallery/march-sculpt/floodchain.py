"""Floodchain Haunt. Run on the restored Hearthmere Underways blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("floodchain_haunt", 27, 37904, "Hearthmere Underways")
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
root = P(0, 0, 1.066)
chest = P(0, 0.027, 1.418)
head = P(0, 0.191, 1.962)
quay.root_at(root, head)
joint("Eddy", P(0, 0, 0.277), root, "Root")
joint("Breast", chest, P(0, 0.103, 1.781), "Root")
quay.bones["Head"].parent = quay.bones["Breast"]
arms = {}
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    a = A(0.233, 0.07, 1.767)
    k = A(0.461, 0.025, 1.383)
    h = A(0.636, 0.217, 1.022)
    n = f"Arm.{s}"
    arms[s] = (n, a, k, h)
    joint(n, a, k, "Breast")
    joint(n + ".Wrist", k, h, n)
    joint(n + ".Hand", h, h + A(0.023, 0.041, -0.142), n + ".Wrist")
    joint(
        n + ".Digits",
        h + A(0.023, 0.048, -0.14),
        h + A(-0.062, 0.136, -0.262),
        n + ".Hand",
    )
    joint(f"Veil.{s}", A(0.093, 0.261, 2.129), A(0.132, 0.339, 1.765), "Head")
    joint(f"Fall.{s}", A(0.132, 0.339, 1.795), A(0.148, 0.338, 1.622), f"Veil.{s}")
    c = A(0.418, 0.084, 1.391)
    joint(f"Drops.{s}", c, c - Z * 0.316, n)
for j in range(8):
    a = j * tau / 8
    c = P(0.209 * cos(a), 0.18 * sin(a), 0.592)
    joint(f"Surge.{j}", c, c + P(0.159 * cos(a), 0.169 * sin(a), 0.372), "Eddy")
# The chain is routed from a bore at the breastbone, through the
# wrist shackle and on to a free end. Arc increments are unit vectors
# so links meet at the same pitch through the whole cast.
pitch = 0.088
count = 21


def strands(anchor, x, y, bow, turn, trail):
    points = [anchor]
    for i in range(count - 1):
        bend = quay.ease((i - 6) / 6)
        t = i / (count - 2)
        a = x + turn * bend + 0.127 * bow * sin(t * 7)
        b = y + trail * bend + bow * sin(t * 6.28)
        vec = P(sin(a) * cos(b), cos(a) * cos(b), sin(b))
        points.append(points[-1] + vec * pitch)
    return points


def bind(i):
    return f"Link.{i}"


mouth = P(0, 0.138, 1.414)
chain = strands(mouth, -1.101, -0.452, -0.166, 0.981, -0.103)
n, a, k, h = arms[-1]
for label in (n + ".Hand", n + ".Digits"):
    bone0 = quay.bones[label]
    bone0.head += chain[8] - h
    bone0.tail += chain[8] - h
quay.bones[n + ".Wrist"].tail = chain[8]
arms[-1] = (n, a, k, chain[8])
for i, p in enumerate(chain):
    joint(bind(i), p, p + F * 0.072, "Root")
quay.sculpt()
deep = material("Floodwater", (0.011, 0.022, 0.022))
kelp = material("Kelp", (0.023, 0.048, 0.043))
foam = material("Foam", (0.249, 0.347, 0.365))
pearl = material("Ripple", (0.113, 0.178, 0.189))
cold = material("Reflected torch", (0.489, 0.649, 0.667))
swell = material("Undertow", (0.047, 0.098, 0.109))
for m in [deep, kelp, foam, pearl, cold, swell, front, back]:
    m.roughness = 0.219
    m.metallic = 0.221


def trail(c, d, w, r, mat=pearl):
    tube(lambda t: c + d * t, lambda t: r * (1 - 0.713 * t), w, mat, 5, 5)
    oval(c + d, R * r * 0.783, F * r * 0.683, Z * r * 1.59, foam, w, 7, 4)
    if rng.random() < 0.53:
        bead(c + d - Z * r * rng.uniform(3.3, 7), r * 0.519, w, cold)


breast = group("Breast")
pool = group("Eddy")
profile0 = [
    (0, 0.637, 0.516, 0, -0.045),
    (0.041, 0.488, 0.393, -0.064, -0.036),
    (0.16, 0.347, 0.283, -0.05, -0.024),
    (0.339, 0.314, 0.237, -0.013, -0.041),
    (0.593, 0.253, 0.203, 0.048, -0.024),
    (0.827, 0.244, 0.171, 0.039, 0.018),
    (0.998, 0.218, 0.161, 0, 0),
    (1.211, 0.164, 0.121, -0.026, 0.011),
    (1.418, 0.187, 0.128, -0.011, 0.041),
    (1.62, 0.246, 0.177, 0, 0.067),
    (1.764, 0.293, 0.162, 0, 0.057),
    (1.846, 0.117, 0.103, 0, 0.096),
    (1.974, 0.091, 0.086, 0, 0.192),
    (2.084, 0.043, 0.045, 0, 0.237),
]


def influence(t):
    if t < 0.473:
        return mix("Eddy", "Root", quay.ease((t - 0.203) / 0.27))
    if t < 0.711:
        return mix("Root", "Breast", quay.ease((t - 0.503) / 0.208))
    return mix("Breast", "Head", quay.ease((t - 0.846) / 0.123))


def water(t, a):
    z, x, y, u, v = profile(profile0, t)
    w = (
        1
        + 0.063 * sin(9 * a - 25 * t)
        + 0.06 * cos(17 * a - 41 * t)
        + 0.031 * sin(21 * a + 56 * t)
        + 0.044 * sin(6 * a + 13 * t)
    )
    return P(u + x * sin(a) * w, v + y * cos(a) * w, max(0, z))


def skin(t, v):
    z = profile(profile0, t)[0]
    a = (v - 0.5) * tau
    return water(t, a), influence(t), uv(318 + 36 * sin(a), 512 - 223 * z)


grid(69, 48, skin, back)
# Eddies split into pointed sheets where the moving column meets the pool.
for j in range(8):
    a = j * tau / 8
    m = f"Surge.{j}"
    w = group(m)

    def crest(t, v):
        angle = a - 1.37 * t + 0.54 * v
        u = 0.075 + 0.341 * t + 0.049 * sin(pi * v) * t
        p = (
            water(u, angle)
            + P(sin(angle), cos(angle), 0.397)
            * (0.189 + 0.116 * sin(2.74 * j))
            * sin(pi * t) ** 0.71
            * v**1.64
        )
        return p, mix("Eddy", m, quay.ease(t / 0.473)), uv(246 + 72 * v, 479 - 133 * t)

    grid(15, 6, crest, back)
    grid(
        15,
        6,
        lambda t, v: (crest(t, v)[0] - Z * 0.012, crest(t, v)[1], crest(t, v)[2]),
        kelp,
        True,
    )
    tube(
        lambda t: crest(t, 1)[0],
        lambda t: 0.014 * sin(pi * t),
        lambda t: crest(t, 1)[1],
        pearl,
        16,
        6,
    )
    for i in range(6):
        t = rng.uniform(0.472, 0.7)
        p = crest(t, 1)[0]
        bead(p + Z * 0.014, rng.uniform(0.004, 0.016), w, foam)
    for i in range(3):
        c = water(0.047, a + 0.171 * i)
        e = P(sin(a), cos(a), 0)
        oval(
            c + e * 0.047,
            e * 0.186,
            Z * 0.011,
            Z.cross(e) * 0.067,
            rng.choice([deep, kelp, swell]),
            pool,
            11,
            6,
        )
for j in range(54):
    a = tau * j / 54
    start = rng.uniform(0.067, 0.781)
    end = min(0.946, start + rng.uniform(0.087, 0.461))
    fn = lambda t: start + (end - start) * t

    def line(t):
        u = fn(t)
        b = a - 2.06 * t * (end - start)
        return water(u, b) + P(sin(b), cos(b), 0) * 0.006

    r = rng.uniform(0.004, 0.026)
    tube(
        line,
        lambda t: r * sin(pi * t),
        lambda t: influence(fn(t)),
        rng.choice([kelp, swell, pearl, deep]),
        15,
        5,
    )
    for i in range(4):
        t = rng.uniform(0.093, 0.864)
        bead(
            line(t) + Z * 0.017,
            rng.uniform(0.003, 0.008),
            influence(fn(t)),
            rng.choice([foam, pearl]),
        )


# Rolled links wrap twice around the torso. The return strand over
# the far shoulder descends to a coil with a fixed footprint.
def wrap(t):
    a = 0.427 + t * 9.101
    return water(0.293 + 0.491 * t, a) + P(0.057 * sin(a), 0.056 * cos(a), 0)


def wrap_links(curve, weight, pitch):
    points = [curve(t / 300) for t in range(301)]
    lengths = [0.0]
    for b, c in zip(points, points[1:]):
        lengths.append(lengths[-1] + (c - b).length)
    count = round(lengths[-1] / pitch)
    k = 1
    for i in range(count):
        d = (i + 0.5) * lengths[-1] / count
        while k < 300 and d > lengths[k]:
            k += 1
        t = (
            k - 1 + (d - lengths[k - 1]) / max(1e-6, lengths[k] - lengths[k - 1])
        ) / 300
        link(curve(t), curve(t + 0.012) - curve(t - 0.012), Z, pitch, i, weight(t))


wrap_links(wrap, lambda t: influence(0.293 + 0.491 * t), 0.093)


def coil(t):
    return P(0.671 * sin(t * 4.913), 0.562 * cos(t * 4.913), 0.061 + 0.028 * t)


lash(coil, pool, 0.083)
lash(
    lambda t: wrap(0).lerp(coil(0), t) + P(0.047, 0.211, 0.018) * sin(pi * t),
    pool,
    0.085,
)
lash(
    lambda t: wrap(1).lerp(P(0, 0.131, 1.417), t)
    + P(-0.255, 0.216, 0.188) * sin(pi * t),
    breast,
    0.085,
)
for s, (n, a, k, h) in arms.items():

    def A(x, d, z):
        return P(x * s, d, z)

    for j, (p, q, width) in enumerate([(a, k, 0.092), (k, h, 0.063)]):
        w = group(n if j == 0 else n + ".Wrist")
        axis = (q - p).normalized()
        x = axis.orthogonal().normalized()
        y = axis.cross(x)

        def line(t):
            return p.lerp(q, t) + A(0.037, 0.018, 0.014) * sin(pi * t)

        def size(t):
            return width * (1 - 0.34 * t + 0.176 * sin(t * pi) + 0.046 * sin(31 * t))

        tube(
            line,
            size,
            w,
            front,
            22,
            13,
            lambda t, v: uv(182 + 41 * v - 86 * t, 119 + 86 * t),
        )
        oval(p, x * width, y * width, axis * width * 1.17, back, w, 14, 9, uv(242, 177))
        for i in range(11):
            b = tau * i / 11

            def stream(t):
                return line(t) + size(t) * (x * cos(b + t) + y * sin(b + t))

            tube(
                stream,
                lambda t: width * 0.179 * sin(pi * t),
                w,
                rng.choice([deep, kelp, swell, pearl]),
                15,
                5,
            )
            p0 = stream(rng.uniform(0.167, 0.963))
            if i % 2 == 0:
                trail(
                    p0,
                    A(-0.031, 0.017, -rng.uniform(0.086, 0.236)),
                    w,
                    rng.uniform(0.003, 0.009),
                )
    drop = group(f"Drops.{s}")
    for i in range(13):
        c = a.lerp(k, rng.uniform(0.29, 0.83)) + A(0.026, 0.012, -0.03)
        trail(
            c,
            A(0.007, 0.006, -rng.uniform(0.192, 0.379)),
            drop,
            rng.uniform(0.003, 0.009),
        )
    w = group(n + ".Hand")
    fingers = group(n + ".Digits")
    oval(
        h + A(0.012, 0.019, -0.079),
        R * 0.055,
        F * 0.069,
        Z * 0.133,
        back,
        w,
        15,
        9,
        uv(197, 302),
    )
    for i in range(5):
        g = i - 1.5
        p = h + A(0.02 * g, 0.027 * g, -0.028)
        a1 = h + A(0.029 * g, 0.039 * g + 0.047, -0.139)
        a2 = h + A(0.043 * g - 0.027, 0.041 * g + 0.079, -0.253 + 0.016 * g * g)
        a3 = h + A(0.057 * g - 0.084, 0.042 * g + 0.119, -0.332 + 0.021 * g * g)
        if i == 4:
            p = h + A(-0.031, 0.027, -0.027)
            a1 = h + A(-0.076, 0.081, -0.091)
            a2 = h + A(-0.095, 0.123, -0.16)
            a3 = h + A(-0.069, 0.152, -0.213)
        for m, x, y in [(w, p, a1), (fingers, a1, a2), (fingers, a2, a3)]:
            tube(
                lambda t: x.lerp(y, t) + A(0.003, 0.006, 0.011) * sin(t * pi),
                lambda t: 0.018 - 0.006 * t,
                m,
                kelp,
                8,
                7,
            )
            tube(
                lambda t: x.lerp(y, t)
                + A(0.006, 0.015, 0.009) * sin(t * pi)
                + R * 0.009,
                lambda t: 0.006 - 0.003 * t,
                m,
                pearl,
                7,
                5,
            )
            oval(x, R * 0.021, F * 0.018, Z * 0.024, front, m, 7, 5, uv(141, 279))
        trail(a3, -Z * rng.uniform(0.057, 0.213), fingers, 0.005)
    if s == 1:
        lash(
            lambda t: h + R * 0.081 * sin(t * tau) + F * 0.085 * cos(t * tau), w, 0.073
        )


def direction(line, i):
    return (line[min(i + 1, count - 1)] - line[max(0, i - 1)]).normalized()


for i, c in enumerate(chain):
    w = group(bind(i))
    d = direction(chain, i)
    link(c, d, Z, pitch, i, w)
    if i == 8:
        x = d.orthogonal().normalized()
        y = d.cross(x)
        tube(
            lambda t: c + 0.092 * (x * cos(t * tau) + y * sin(t * tau)),
            0.017,
            w,
            oxide,
            19,
            8,
        )
    if i == count - 1:
        oval(c + 0.058 * d, R * 0.061, F * 0.061, Z * 0.061, iron, w, 13, 8)
        for j in range(7):
            bead(
                c
                + 0.058 * d
                + P(0.057 * sin(j * tau / 7), 0.057 * cos(j * tau / 7), 0),
                0.014,
                w,
                bronze,
            )
# A dark, hollow face seen beneath a continuously running veil.
oval(P(0, 0.251, 2.247), R * 0.083, F * 0.087, Z * 0.058, kelp, skull, 17, 10)
oval(
    head + P(0, 0.065, 0.106),
    R * 0.166,
    F * 0.157,
    Z * 0.223,
    front,
    skull,
    23,
    16,
    uv(457, 65),
)
oval(P(0, 0.364, 2.012), R * 0.115, F * 0.054, Z * 0.152, deep, skull, 18, 14)
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    eye = A(0.054, 0.414, 2.054)
    oval(eye, R * 0.039, F * 0.014, Z * 0.036, ink, skull, 11, 9)
    oval(eye + F * 0.016, R * 0.014, F * 0.006, Z * 0.004, cold, skull, 10, 6)
    tube(
        lambda t: A(0.006 + 0.106 * t, 0.424 - 0.052 * t * t, 2.063 + 0.049 * t),
        lambda t: 0.021 * sin(t * pi) ** 0.5,
        skull,
        kelp,
        12,
        7,
    )
    for i in range(15):
        angle = 0.031 + 0.212 * i
        h = rng.uniform(0.363, 0.598)
        width = rng.uniform(0.009, 0.032)

        def lock(t):
            extent = 0.041 + 0.143 * sin(t * pi * 0.943) ** 0.753 + 0.022 * t
            a = angle + 0.137 * sin(t * 7.4 + i)
            return A(
                extent * sin(a),
                0.251 + 0.026 * t + extent * cos(a),
                2.282 - h * t**1.38,
            )

        def weight(t):
            return mix("Head", f"Veil.{s}", quay.ease((t - 0.09) / 0.476))

        tube(
            lock,
            lambda t: width * (1 - 0.97 * t**2),
            weight,
            back,
            19,
            7,
            lambda t, v: uv(306 + 41 * v, 42 + 90 * t),
        )
        tube(
            lambda t: lock(t) + A(sin(angle), cos(angle), 0.11) * width * (1 - t * t),
            lambda t: width * 0.174 * (1 - t**2),
            weight,
            pearl if i % 3 else swell,
            12,
            4,
        )
        if i % 2 == 0:
            trail(
                lock(0.916),
                A(0.002, 0.006, -rng.uniform(0.096, 0.317)),
                group(f"Fall.{s}"),
                0.005,
            )
    for i in range(9):
        p = A(0.021 + 0.013 * i, 0.352 + 0.031 * cos(i), 1.952 + 0.016 * i)
        trail(
            p,
            A(0.003, 0.026, -rng.uniform(0.121, 0.33)),
            group(f"Veil.{s}"),
            rng.uniform(0.003, 0.008),
            kelp,
        )
    for j in range(7):
        c = A(0.006, 0.236, 1.713 - 0.051 * j)
        d = A(0.276 - 0.014 * j, -0.171, -0.062)
        tube(
            lambda t: c + d * t + P(0, 0.021, -0.041) * sin(t * pi),
            lambda t: 0.026 * sin(pi * t) ** 0.47,
            breast,
            swell if j % 3 else kelp,
            13,
            7,
        )
    for i in range(57):
        a = rng.uniform(0.021, 2.939)
        t = rng.uniform(0.49, 1.723)
        c = A(
            0.167 * sin(a) * sin(t),
            0.259 + 0.161 * cos(a) * sin(t),
            2.067 + 0.219 * cos(t),
        )
        bead(c, rng.uniform(0.002, 0.008), skull, foam)
quay.finish("Floodchain Haunt")
counts = (102, 38, 76, 20, 74, 60)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    sway = move * sin(p)
    flow = 1 if idle or move else 0.5 - 0.5 * cos(p)
    ripple = idle * sin(2 * p)
    peer = beat("Idle", 0.083, 0.189, 0.313, 0.47) - beat(
        "Idle", 0.504, 0.646, 0.718, 0.928
    )

    def draw(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    pull = draw(0, 16, 21, 34)
    bindback = draw(11, 28, 33, 44)
    tension = draw(26, 42, 48, 66)
    cast = draw(32, 47, 47, 68)
    jerk = draw(42, 47, 47, 52)
    settle = draw(49, 57, 62, 73)
    hit = beat("Hit", 0, 0.171, 0.241, 0.564)
    rush = beat("Hit", 0.176, 0.527, 0.657, 0.991)
    surge = beat("Victory", 0, 0.224, 0.367, 0.58)
    fountain = beat("Victory", 0.279, 0.591, 0.766, 0.979)
    falter = beat("Yield", 0, 0.183, 0.297, 0.478)
    unravel = beat("Yield", 0.103, 0.467)
    dissolve = beat("Yield", 0.417, 0.832)
    drown = beat("Yield", 0.632, 0.98)
    shift = P(
        0.042 * peer
        + 0.076 * sway
        - 0.104 * pull
        + 0.091 * bindback
        - 0.092 * settle
        + 0.183 * hit
        - 0.076 * rush
        + 0.108 * surge
        + 0.134 * falter
        - 0.068 * unravel
        - 0.107 * dissolve,
        0.027 * ripple
        + 0.079 * move * sin(p * 2)
        - 0.132 * pull
        - 0.147 * bindback
        + 0.242 * cast
        + 0.093 * jerk
        + 0.071 * settle
        - 0.133 * hit
        + 0.096 * rush
        - 0.061 * surge
        + 0.113 * fountain
        - 0.109 * falter
        + 0.142 * dissolve,
        0.031 * ripple
        + 0.086 * move * (0.5 - 0.5 * cos(2 * p))
        + 0.072 * pull
        - 0.134 * bindback
        + 0.054 * tension
        - 0.047 * jerk
        - 0.097 * settle
        + 0.079 * hit
        - 0.146 * rush
        - 0.173 * surge
        + 0.181 * fountain
        + 0.078 * falter
        - 0.233 * unravel
        - 0.316 * dissolve
        - 0.181 * drown,
    )
    rot = (
        Q(
            Z,
            0.129 * peer
            + 0.157 * sway
            - 0.282 * pull
            + 0.372 * bindback
            - 0.334 * settle
            + 0.358 * hit
            - 0.233 * rush
            + 0.446 * surge
            - 0.397 * fountain
            - 0.279 * falter
            + 0.598 * unravel
            - 0.837 * dissolve,
        )
        @ Q(
            R,
            0.039 * ripple
            - 0.121 * move * sin(2 * p)
            - 0.119 * pull
            + 0.147 * bindback
            + 0.186 * cast
            - 0.072 * settle
            - 0.288 * hit
            + 0.172 * rush
            + 0.241 * surge
            - 0.206 * fountain
            + 0.149 * unravel
            + 0.387 * dissolve,
        )
        @ Q(
            F,
            0.076 * sway
            + 0.109 * pull
            - 0.139 * bindback
            - 0.151 * hit
            + 0.139 * surge
            + 0.269 * dissolve,
        )
    )
    arch = Q(
        Z,
        0.077 * peer
        - 0.044 * sway
        - 0.417 * pull
        + 0.467 * bindback
        - 0.247 * settle
        - 0.19 * hit
        + 0.176 * rush
        + 0.296 * surge
        - 0.263 * fountain
        + 0.341 * unravel
        - 0.167 * dissolve,
    ) @ Q(
        R,
        -0.076 * ripple
        + 0.098 * pull
        - 0.127 * bindback
        + 0.167 * cast
        + 0.082 * settle
        - 0.088 * hit
        - 0.136 * surge
        - 0.221 * fountain
        + 0.087 * unravel
        + 0.374 * dissolve
        + 0.188 * drown,
    )
    key("Root", rot, shift)
    key("Breast", arch)
    # Keep the ground-level coil and pool centered while the upper column elongates.
    foot = P(0, 0, 0.277)
    key("Eddy", rot.inverted(), rot.inverted() @ (foot - root - shift) - (foot - root))
    key(
        "Head",
        Q(
            Z,
            0.318 * peer
            - 0.092 * sway
            + 0.334 * pull
            - 0.564 * bindback
            - 0.129 * cast
            + 0.337 * settle
            + 0.24 * hit
            - 0.317 * rush
            - 0.19 * surge
            + 0.443 * fountain
            + 0.47 * falter
            - 0.117 * unravel
            + 0.31 * dissolve,
        )
        @ Q(
            R,
            0.107 * ripple
            - 0.148 * pull
            + 0.184 * bindback
            - 0.23 * cast
            - 0.147 * jerk
            + 0.296 * settle
            + 0.341 * hit
            - 0.174 * rush
            + 0.309 * surge
            - 0.446 * fountain
            + 0.228 * unravel
            + 0.417 * drown,
        )
        @ Q(F, 0.078 * peer + 0.133 * hit + 0.226 * fountain - 0.21 * dissolve),
    )
    for j in range(8):
        amp = sin(p * 3 - j * 0.647) * flow
        spray = draw(27 + j, 33 + j, 44 + j, 51 + j)
        key(
            f"Surge.{j}",
            Q(
                Z,
                0.227 * amp
                + 0.268 * pull
                + 0.523 * spray
                - 0.263 * settle
                + 0.463 * hit
                - 0.357 * fountain
                + 0.619 * dissolve,
            )
            @ Q(R, 0.129 * amp - 0.181 * cast + 0.139 * rush + 0.346 * drown),
            Z
            * (
                0.056 * amp
                + 0.135 * spray
                + 0.076 * hit
                + 0.161 * fountain
                - 0.044 * dissolve
            ),
        )
    torso = rot @ arch
    hub = root + shift + rot @ (chest - root)
    anchor = hub + torso @ (mouth - chest)
    # Only the final release aligns the links. Curl the loose end back
    # toward the body before striking. Let the return wave reach it late.
    bow = 1 - cast
    yaw = (
        -1.101
        + 0.194 * sway
        + 0.147 * peer
        - 0.236 * pull
        + 0.83 * bindback
        + 0.247 * settle
        + 0.317 * hit
        - 0.173 * rush
        - 0.427 * surge
        + 0.673 * fountain
        - 0.111 * falter
        + 0.189 * unravel
    )
    rise = (
        -0.452
        + 0.112 * ripple
        + 0.179 * move * sin(2 * p)
        + 0.481 * pull
        + 0.761 * bindback
        - 0.019 * settle
        + 0.117 * hit
        + 0.174 * rush
        + 0.66 * surge
        + 0.915 * fountain
        + 0.191 * falter
        + 0.178 * unravel
        + 0.133 * dissolve
        + 0.116 * drown
    )
    curve = (
        -0.166
        + 0.096 * flow * sin(2 * p)
        + 0.572 * pull
        + 0.316 * bindback
        - 0.253 * settle
        + 0.323 * hit
        - 0.37 * surge
        + 0.541 * fountain
        + 0.22 * unravel
    )
    turn = (
        0.981
        + 0.329 * flow * sin(p)
        + 0.711 * pull
        + 1.414 * bindback
        - 0.161 * settle
        - 0.412 * hit
        + 0.284 * rush
        - 0.613 * surge
        + 0.913 * fountain
        - 0.181 * dissolve
    )
    trail = (
        -0.103
        + 0.059 * flow * sin(2 * p)
        - 0.237 * pull
        - 0.481 * bindback
        + 0.311 * settle
        + 0.291 * hit
        - 0.171 * surge
        - 0.342 * fountain
        + 0.181 * unravel
    )
    points = strands(
        anchor,
        bow * yaw,
        bow * rise - 0.179 * cast,
        bow * curve,
        bow * turn,
        bow * trail,
    )
    for i, c in enumerate(points):
        orient = direction(chain, i).rotation_difference(direction(points, i))
        key(
            f"Link.{i}",
            rot.inverted() @ orient,
            rot.inverted() @ (c - root - shift) - (chain[i] - root),
        )
    for s, (n, a, k, h) in arms.items():
        flow0 = sin(2 * p + s) * flow
        key(
            f"Veil.{s}",
            Q(
                R,
                -0.126 * flow0
                + 0.241 * pull
                - 0.186 * bindback
                - 0.273 * cast
                + 0.132 * jerk
                + 0.194 * settle
                - 0.388 * hit
                - 0.171 * surge
                + 0.377 * fountain
                - 0.332 * dissolve,
            )
            @ Q(
                F,
                s
                * (
                    0.11 * flow0
                    + 0.129 * bindback
                    + 0.181 * cast
                    + 0.227 * hit
                    + 0.196 * fountain
                    + 0.284 * dissolve
                ),
            ),
        )
        key(
            f"Fall.{s}",
            Q(
                F,
                s
                * (
                    0.146 * flow0
                    + 0.233 * cast
                    - 0.181 * settle
                    - 0.241 * hit
                    + 0.369 * fountain
                    + 0.332 * drown
                ),
            ),
        )
        origin = hub + torso @ (a - chest)
        if s == -1:
            goal = points[8]
        else:
            goal = origin + P(
                0.403
                + 0.071 * sway
                - 0.237 * pull
                - 0.074 * bindback
                + 0.123 * cast
                - 0.19 * settle
                - 0.19 * hit
                + 0.122 * rush
                - 0.184 * surge
                + 0.21 * fountain
                - 0.166 * unravel,
                0.147
                + 0.101 * peer
                + 0.349 * pull
                - 0.44 * bindback
                - 0.451 * cast
                + 0.153 * settle
                - 0.227 * hit
                + 0.16 * rush
                + 0.319 * surge
                + 0.081 * fountain
                + 0.263 * dissolve,
                -0.745
                + 0.064 * flow0
                + 0.393 * pull
                + 0.654 * bindback
                + 0.438 * cast
                + 0.18 * settle
                + 0.417 * hit
                + 0.214 * rush
                + 0.31 * surge
                + 1.217 * fountain
                + 0.327 * falter
                + 0.268 * unravel
                + 0.536 * dissolve
                + 0.311 * drown,
            )
        l, r, extra = solve(a, k, h, origin, goal, P(0.64 * s, -0.713, 0.19))
        key(n, torso.inverted() @ l, torso.inverted() @ extra)
        key(n + ".Wrist", l.inverted() @ r)
        hand = Q(
            Z,
            0.179 * sway
            - 0.188 * pull
            + 0.262 * bindback
            + 0.128 * cast
            - 0.171 * hit
            + 0.271 * surge
            + 0.214 * fountain
            + 0.137 * unravel,
        ) @ Q(
            R,
            0.133 * flow0
            - 0.178 * pull
            - 0.331 * bindback
            - 0.214 * cast
            + 0.173 * settle
            - 0.291 * hit
            - 0.39 * fountain
            - 0.121 * unravel
            - 0.984 * dissolve,
        )
        key(n + ".Hand", r.inverted() @ hand)
        key(
            n + ".Digits",
            Q(
                R,
                -0.262 * flow0
                - 0.741 * pull
                - 0.813 * bindback
                - 0.382 * cast
                + 0.219 * settle
                - 0.819 * hit
                + 0.517 * fountain
                - 0.476 * unravel
                + 0.416 * dissolve,
            ),
        )
        key(
            f"Drops.{s}",
            Q(
                R,
                0.116 * flow0
                + 0.177 * bindback
                - 0.231 * cast
                + 0.281 * hit
                + 0.186 * fountain,
            ),
            Z * (0.044 * flow0 + 0.081 * cast - 0.04 * settle + 0.096 * dissolve),
        )


bake(rig, counts, pose)
