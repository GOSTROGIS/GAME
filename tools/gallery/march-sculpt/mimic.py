"""Milepost Mimic. Run on the restored Graven Road blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("milepost_mimic", 32, 52532, "The Graven Road")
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
root = P(0, -0.091, 1.204)
chest = P(0, -0.016, 1.623)
head = P(0, 0.172, 2.264)
quay.root_at(root, head)
joint("Truss", chest, head, "Root")
quay.bones["Head"].parent = quay.bones["Truss"]
joint("Marker", head + F * 0.164, head + P(0.074, 0.223, 0.51), "Head")
marker = group("Marker")
frame = group("Truss")
legs = {}
arms = {}
dust = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    a = A(0.219, -0.098, 1.147)
    k = A(0.533, 0.366, 0.736)
    h = A(0.381, -0.037, 0.149)
    q = A(0.456, 0.311, 0)
    n = f"Leg.{s}"
    joint(n, a, k, "Root")
    joint(n + ".Shin", k, h, n)
    joint(n + ".Heel", h, q, n + ".Shin")
    legs[s] = (n, a, k, h, q)
    b = A(0.311, 0.102, 2.181)
    k = A(0.704, 0.116, 1.396)
    h = A(0.913, 0.544, 0.508)
    q = A(0.941, 0.698, 0.164)
    n = f"Arm.{s}"
    joint(n, b, k, "Truss")
    joint(n + ".Beam", k, h, n)
    joint(n + ".Palm", h, q, n + ".Beam")
    joint(n + ".Digits", q, q - F * 0.112 - Z * 0.164, n + ".Palm")
    arms[s] = (n, b, k, h, q)
for i in range(14):
    n = f"Chalk.{i}"
    c = P(
        rng.uniform(-0.144, 0.144) + 0.073 - 0.057 * (i % 4),
        0.542 - 0.046 * (i % 4),
        2.717 - 0.392 * (i % 4) + rng.uniform(-0.123, 0.087),
    )
    joint(n, c, c + Z * 0.056, "Marker")
    dust[n] = c
quay.sculpt()
gray = material("Grit", (0.166, 0.162, 0.158))
stone = material("Flint", (0.091, 0.083, 0.069))
rock = material("Sandstone", (0.239, 0.218, 0.174))
chalk = material("Chalk", (0.654, 0.608, 0.481))
moss = material("Ochre lichen", (0.141, 0.101, 0.016))
pollen = material("Spore", (0.254, 0.178, 0.046))
straw = material("Hemp", (0.221, 0.159, 0.091))
birch = material("White oak", (0.197, 0.113, 0.067))
coal = material("Rot", (0.019, 0.011, 0.006))


def block(c, x, y, z, w, m=front, patch=(268, 206), sole=False):
    # Eight chipped sides with a smaller ring on each cap.
    octagon = [
        (-0.729, -1),
        (0.705, -1),
        (1, -0.667),
        (1, 0.678),
        (0.714, 1),
        (-0.764, 1),
        (-1, 0.638),
        (-1, -0.705),
    ]
    shape = [
        (a * rng.uniform(0.886, 1.09), b * rng.uniform(0.912, 1.07)) for a, b in octagon
    ]
    levels = [
        (0, -1),
        (0.817, -1),
        (0.997, -0.743),
        (1, 0.712),
        (0.814, 0.966),
        (0, 0.966),
    ]

    def at(t, v):
        scale, height = levels[round(5 * t)]
        a, b = shape[round(8 * v) % 8]
        p = c + x * a * scale + y * b * scale + z * height
        if sole and t < 0.31:
            p.z = 0
        return (
            p,
            w,
            uv(patch[0] + 45 * a * scale + 17 * b, patch[1] - 21 * height + 7 * b),
        )

    first = len(quay.faces)
    grid(5, 8, at, m, x.cross(y).dot(z) < 0)
    quay.flat.update(range(first, len(quay.faces)))


def stonepiece(c, x, y, z, w, m=back):
    block(c, x, y, z, w, m, (317, 91))
    for i in range(26):
        u = rng.uniform(-0.95, 0.95)
        v = rng.uniform(-0.82, 0.81)
        p = c + x * u - y * (1.026 - 0.16 * abs(u) ** 4) + z * v
        g = rng.uniform(0.008, 0.028)
        oval(
            p,
            X * g,
            Y * g * 0.431,
            Z * g * 0.746,
            rng.choice([gray, stone, rock, gloss, moss, pollen]),
            w,
            5,
            3,
        )
    for j in range(3):
        a = rng.uniform(-0.83, 0.81)
        tube(
            lambda t: c
            + x * (a + 0.073 * sin(t * 17))
            - y * 0.991
            + z * (0.96 - 0.981 * t),
            lambda t: 0.006 * (1 - t),
            w,
            gloss,
            11,
            4,
        )
    for j in range(7):
        t = rng.uniform(-0.713, 0.653)
        c0 = c + x * t - y * 0.773 - z * 0.876
        length = min(c0.z - 0.037, rng.uniform(0.061, 0.194))
        tube(
            lambda u: c0 + Z * (-length * u) + x * 0.047 * sin(6 * u),
            lambda u: 0.019 * (1 - u),
            w,
            moss,
            7,
            5,
        )


def tie(center, d, width, w, turns=2):
    a = d.normalized()
    x = a.orthogonal().normalized()
    y = a.cross(x)

    def base(t):
        return (
            center
            + width * (x * cos(t * tau) + y * sin(t * tau))
            + a * 0.041 * (t - 0.5 * turns)
        )

    tube(lambda t: base(t * turns), 0.023, w, straw, 24 * turns, 6)
    for j in range(2):

        def fiber(t):
            phase = t * tau * 13 * turns + j * pi
            radial = x * cos(tau * t * turns) + y * sin(tau * t * turns)
            return base(t * turns) + 0.021 * (a * sin(phase) + radial * cos(phase))

        tube(fiber, 0.008, w, chestnut if j else silt, 44 * turns, 4)


def beam(a, b, width, w, paint=front):
    axis = (b - a).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    block(
        (a + b) * 0.5,
        x * width,
        y * width,
        (b - a) * 0.56,
        w,
        paint,
        (122, 396) if paint == front else (183, 346),
    )
    for j in range(5):
        d = x * cos(j * tau / 5) + y * sin(j * tau / 5)
        p0 = a + width * d + axis * rng.uniform(-0.116, 0.077)
        p1 = b + width * d + axis * rng.uniform(-0.066, 0.134)
        block(
            (p0 + p1) * 0.5,
            d * width * 0.463,
            axis.cross(d) * width * 0.513,
            (p1 - p0) * 0.55,
            w,
            paint,
            (111, 372) if paint == front else (194, 346),
        )
        for k in (-1, 1):
            off = width * (1.37 * d + 0.263 * k * axis.cross(d))
            tube(
                lambda t: a.lerp(b, t) + off + d * 0.005 * sin(t * 19),
                lambda t: 0.011 * sin(pi * t),
                w,
                coal if k < 0 else birch,
                10,
                4,
            )
        thorn(
            p0 - d * 0.011,
            d * 0.047 - axis * rng.uniform(0.043, 0.199),
            width * 0.177,
            w,
            chestnut,
        )


def rune(c, x, z, n, w):
    glyphs = {
        "0": [
            (-0.38, -0.28),
            (-0.44, 0.68),
            (-0.09, 1),
            (0.31, 0.86),
            (0.41, 0.24),
            (0.32, -0.66),
            (0.041, -1),
            (-0.279, -0.812),
            (-0.38, -0.28),
        ],
        "1": [(-0.28, 0.61), (0.035, 1), (0.047, -0.96)],
        "2": [
            (-0.377, 0.593),
            (-0.141, 0.956),
            (0.217, 0.9),
            (0.392, 0.573),
            (0.21, -0.093),
            (-0.383, -0.922),
            (0.386, -0.944),
        ],
        "9": [
            (0.329, 0.641),
            (0.083, 0.979),
            (-0.292, 0.93),
            (-0.415, 0.487),
            (-0.274, 0.097),
            (0.073, 0.023),
            (0.312, 0.399),
            (0.329, 0.641),
            (0.266, -0.247),
            (-0.257, -0.96),
        ],
    }
    for j, g in enumerate(str(n)):
        col = j - (len(str(n)) - 1) / 2
        pts = [c + x * (u + col * 1.153) + z * v for u, v in glyphs[g]]
        tube(
            lambda t: path(pts, t),
            lambda t: 0.008 + 0.002 * sin(19 * t + n),
            w,
            chalk,
            22,
            6,
        )
        for i in range(11):
            bead(
                path(pts, rng.random()) + R * rng.uniform(-0.019, 0.019),
                rng.uniform(0.002, 0.005),
                w,
                ivory,
            )


# Paired sets of numbers can be read from either direction.
for s in sides:
    for j in range(4):
        tilt = [-0.289, -0.131, 0.163, -0.086][j]
        r = Q(F, tilt) @ (R * s)
        z = Q(F, tilt) @ Z
        c = P(0.073 - 0.057 * j, (0.413 - 0.046 * j) * s, 2.707 - j * 0.389)
        stonepiece(c, r * 0.239, -F * s * 0.125, z * 0.206, marker)
        rune(c + F * s * 0.138, r * 0.109, z * 0.116, 12 - j, marker)
    beam(P(0.174 * s, -0.118, 1.489), P(0.171 * s, 0.084, 2.411), 0.081, frame, back)
    for j in range(4):
        beam(
            P(0.347 * s, 0.056, 2.279 - j * 0.127),
            P(-0.163 * s, 0.069, 1.81 - j * 0.134),
            0.053,
            frame,
            back,
        )
    beam(P(-0.082 * s, -0.05, 1.263), P(0.486 * s, 0.066, 2.207), 0.058, frame)
    stonepiece(P(0.461 * s, 0.109, 2.063), R * 0.133, -F * 0.129, Z * 0.257, frame)
    # Crustose lichen colonises the damp upper corner and creeps onto the front.
    state = rng.getstate()
    for j in range(9 if s < 0 else 6):
        center = P(s * rng.uniform(0.412, 0.531), 0.214, rng.uniform(2.105, 2.26))
        for k in range(11):
            ang = k * 2.4
            p = center + P(
                s * 0.011 * k**0.6 * cos(ang), 0.01, 0.014 * k**0.6 * sin(ang)
            )
            size = rng.uniform(0.012, 0.033)
            oval(p, R * size, -F * 0.021, Z * size * 0.9, moss, frame, 9, 5)
            oval(
                p + F * 0.019,
                R * size * 0.62,
                -F * 0.005,
                Z * size * 0.53,
                pollen if k % 3 == 0 else stone,
                frame,
                7,
                4,
            )
    rng.setstate(state)
    tie(P(0.293 * s, 0.093, 2.186), R, 0.141, frame)
beam(P(-0.344, -0.06, 1.173), P(0.344, -0.06, 1.173), 0.124, body)
tie(P(0, -0.03, 1.281), Z, 0.278, body)
for n, c in dust.items():
    r = rng.uniform(0.016, 0.031)
    block(c, R * r, -F * r * 0.571, Z * r * 0.624, group(n), chalk)
for s, (n, a, k, h, q) in legs.items():

    def A(x, d, z):
        return P(s * x, d, z)

    thigh = group(n)
    shin = group(n + ".Shin")
    foot = group(n + ".Heel")
    beam(a, k, 0.099, thigh, back)
    tie(a.lerp(k, 0.31), k - a, 0.151, thigh)
    stonepiece(k + A(0.027, 0.096, 0), R * 0.116, -F * 0.112, Z * 0.163, shin)
    beam(k, h.lerp(k, 0.119), 0.096, shin, back)
    for t in (0.231, 0.759):
        tie(k.lerp(h, t), k - h, 0.138, shin)
    for j in range(4):
        p = h + A(0.093 * (j - 1.5), 0.159 - 0.031 * abs(j - 1.5), -0.068)
        length = ([0.19, 0.148, 0.2, 0.125] if s < 0 else [0.133, 0.203, 0.174, 0.182])[
            j
        ]
        block(
            p - F * (0.196 - length) * 0.36,
            R * 0.083,
            -F * length,
            Z * (0.08 + 0.011 * cos(j + s)),
            foot,
            back,
            (254, 551),
            True,
        )
        block(
            p + A(0, -0.091, 0.097),
            R * 0.077,
            -F * 0.083,
            Z * 0.096,
            foot,
            front,
            (199, 459),
        )
    tie(h + Z * 0.054, Z, 0.151, foot, 1)
for s, (n, b, k, h, q) in arms.items():

    def A(x, d, z):
        return P(s * x, d, z)

    top = group(n)
    beam0 = group(n + ".Beam")
    palm = group(n + ".Palm")
    digits = group(n + ".Digits")
    beam(b, k, 0.068, top)
    beam(k, h, 0.095, beam0)
    for j in range(2):
        p = b.lerp(k, 0.157 + 0.592 * j)
        tie(p, k - b, 0.109, top, 1)
    tie(k.lerp(h, 0.212), h - k, 0.141, beam0)
    tie(k.lerp(h, 0.854), h - k, 0.151, beam0)
    stonepiece(k + A(0.011, 0.068, 0.013), R * 0.148, -F * 0.099, Z * 0.171, beam0)
    beam(h, q, 0.083, palm)
    for j in range(3):
        d = j - 1
        p = q + A(d * 0.116, 0.034, 0.061)
        beam(h + A(0.068 * d, 0.016, 0), p, 0.039, palm)
        end = p + A(0.023 * d, -0.096, -0.147)
        block(
            (p + end) / 2,
            R * 0.052,
            -F * 0.061,
            (p - end) * 0.566,
            digits,
            back,
            (115, 411),
        )
        thorn(end, A(0.006, -0.061, -0.032), 0.037, digits, umber)
    beam(h + A(-0.082, 0, -0.027), q + A(-0.196, -0.036, 0.136), 0.033, palm)
    if s == -1:
        stonepiece(q + A(0.004, 0.074, 0.081), R * 0.179, -F * 0.093, Z * 0.132, palm)
# A slit in the headstone, with the eyes deep in the split wood.
for s in sides:
    c = P(0.119 * s, 0.536, 2.513)
    oval(c, R * 0.089, F * 0.041, Z * 0.043, coal, skull, 13, 7)
    oval(c + F * 0.037, R * 0.046, F * 0.013, Z * 0.019, honey, skull, 10, 6)
    bead(c + F * 0.051, 0.011, skull, ivory)
    block(
        P(0.112 * s, 0.523, 2.562),
        R * 0.108,
        -F * 0.067,
        Z * 0.026,
        marker,
        back,
        (301, 117),
    )
    beam(P(0.185 * s, -0.107, 2.169), P(0.244 * s, 0.273, 2.627), 0.056, skull)
    block(P(0.173 * s, 0.281, 2.354), R * 0.072, -F * 0.109, Z * 0.12, skull, front)
    for i in range(21):
        p = P(
            (0.149 + 0.069 * sin(i)) * s, 0.527 - 0.007 * i, 2.789 - 0.091 * i * 0.673
        )
        if i % 2:
            bead(p, rng.uniform(0.01, 0.03), marker, moss)
        if i % 3 == 0:
            tube(
                lambda t: p + P(0.027 * s * sin(pi * t), 0.033 * t, -0.137 * t),
                lambda t: 0.009 * (1 - t),
                marker,
                pollen,
                8,
                5,
            )
for j in range(4):
    u = 0.071 - 0.057 * j
    z = 2.707 - 0.389 * j
    for s in sides:
        beam(
            P(u + 0.104 * s, -0.306 + 0.051 * j, z),
            P(u + 0.104 * s, 0.316 - 0.051 * j, z - 0.047),
            0.058,
            marker,
            back,
        )
        p = P(u + 0.136 * s, 0.044, z - 0.031)
        block(p, R * 0.06, -F * 0.137, Z * 0.123, marker, front, (296, 227))
    tie(P(u, 0, z), F, 0.176, marker)
for s in sides:
    c = P(0.128 * s, 0.57, 2.517)
    oval(c, R * 0.057, F * 0.027, Z * 0.021, coal, skull, 10, 6)
    bead(c + F * 0.022, 0.013, skull, bronze)
quay.finish("Milepost Mimic")
counts = (108, 38, 74, 20, 72, 64)
cloud = {}
for s, (n, b, k, h, q) in arms.items():
    cloud[s] = [
        [v - p for v, w in zip(quay.verts, quay.weights) if w[0][0] == n + suffix]
        for p, suffix in ((h, ".Palm"), (q, ".Digits"))
    ]
eject = {}


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    gait = move * sin(p)
    flow = 1 if idle or move else 0.5 - 0.5 * cos(p)
    teeter = idle * sin(2 * p)
    turn = beat("Idle", 0.041, 0.199, 0.251, 0.439) - beat(
        "Idle", 0.497, 0.693, 0.761, 0.947
    )

    def slam(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    hunch = slam(0, 13, 21, 32)
    tic = slam(4, 11, 15, 22) * sin(13 * p)
    unpin = slam(16, 29, 34, 45)
    drive = slam(29, 47, 47, 70)
    crash = slam(41, 47, 49, 58)
    hang = slam(47, 53, 55, 66)
    hit = beat("Hit", 0, 0.213, 0.257, 0.467)
    catch = beat("Hit", 0.196, 0.511, 0.683, 0.968)
    vault = beat("Victory", 0, 0.193, 0.367, 0.534)
    acclaim = beat("Victory", 0.29, 0.576, 0.713, 0.936)
    rock = beat("Yield", 0, 0.194, 0.281, 0.463)
    sink = beat("Yield", 0.204, 0.496)
    knuckle = beat("Yield", 0.387, 0.683)
    split = beat("Yield", 0.57, 0.868)
    shift = P(
        0.082 * gait
        + 0.022 * turn
        + 0.082 * hunch
        - 0.077 * unpin
        + 0.126 * hang
        + 0.173 * hit
        - 0.113 * catch
        + 0.112 * vault
        - 0.077 * acclaim
        - 0.137 * rock
        + 0.193 * sink
        - 0.102 * split,
        0.022 * teeter
        - 0.094 * hunch
        - 0.056 * unpin
        + 0.169 * drive
        + 0.056 * crash
        - 0.078 * hang
        - 0.117 * hit
        + 0.063 * catch
        - 0.138 * vault
        + 0.091 * acclaim
        + 0.118 * sink
        + 0.162 * knuckle,
        -0.068 * gait * gait
        + 0.032 * teeter
        - 0.216 * hunch
        + 0.087 * unpin
        - 0.176 * drive
        - 0.074 * crash
        + 0.033 * hit
        - 0.226 * catch
        - 0.189 * vault
        + 0.064 * acclaim
        - 0.114 * rock
        - 0.319 * sink
        - 0.126 * knuckle
        - 0.141 * split,
    )
    rot = (
        Q(
            Z,
            0.094 * gait
            + 0.113 * hunch
            - 0.195 * unpin
            + 0.113 * drive
            + 0.238 * hit
            - 0.187 * catch
            - 0.164 * vault
            + 0.177 * acclaim
            - 0.226 * rock
            + 0.214 * sink,
        )
        @ Q(
            R,
            0.024 * teeter
            + 0.086 * hunch
            - 0.083 * unpin
            + 0.114 * drive
            + 0.086 * crash
            - 0.131 * hit
            + 0.179 * catch
            + 0.094 * vault
            - 0.075 * acclaim
            + 0.187 * sink
            + 0.124 * knuckle,
        )
        @ Q(
            F,
            0.048 * gait
            + 0.061 * hunch
            - 0.081 * unpin
            + 0.058 * drive
            + 0.163 * hit
            + 0.271 * knuckle,
        )
    )
    bow = Q(
        Z,
        0.153 * turn
        - 0.153 * gait
        + 0.138 * hunch
        + 0.019 * tic
        - 0.269 * unpin
        + 0.181 * drive
        + 0.197 * hang
        + 0.243 * hit
        - 0.163 * catch
        + 0.224 * vault
        - 0.283 * acclaim
        - 0.163 * rock
        + 0.366 * split,
    ) @ Q(
        R,
        0.05 * teeter
        + 0.23 * hunch
        - 0.163 * unpin
        + 0.218 * drive
        + 0.193 * crash
        + 0.126 * hang
        - 0.164 * hit
        + 0.073 * catch
        + 0.261 * vault
        - 0.142 * acclaim
        + 0.216 * sink
        + 0.338 * split,
    )
    look = Q(
        Z,
        0.195 * turn
        - 0.046 * gait
        - 0.092 * hunch
        + 0.167 * unpin
        - 0.142 * drive
        + 0.176 * hang
        - 0.237 * hit
        + 0.153 * catch
        - 0.236 * vault
        + 0.137 * acclaim
        + 0.221 * rock
        - 0.331 * split,
    ) @ Q(
        R,
        -0.021 * teeter
        + 0.116 * hunch
        - 0.054 * unpin
        - 0.143 * drive
        - 0.19 * crash
        + 0.231 * hit
        - 0.118 * catch
        - 0.184 * vault
        + 0.097 * acclaim
        + 0.17 * knuckle,
    )
    markerTilt = Q(
        F,
        0.038 * teeter
        + 0.061 * gait
        + 0.053 * tic
        + 0.064 * unpin
        - 0.082 * crash
        - 0.137 * hit
        + 0.097 * vault
        + 0.18 * rock
        - 0.274 * split,
    ) @ Q(R, 0.056 * tic + 0.081 * hang + 0.081 * hit - 0.144 * split)
    key("Root", rot, shift)
    key("Truss", bow)
    key("Head", look)
    key("Marker", markerTilt)
    hub = root + shift + rot @ (chest - root)
    rib = rot @ bow
    pivot = head + F * 0.164
    stone0 = hub + rib @ (head - chest + look @ (pivot - head))
    stoneR = rib @ look @ markerTilt
    for i, (n, c) in enumerate(dust.items()):
        # Release from the actual moving stone, then integrate gravity
        # in world space. Shrink the last flecks as they hit the road.
        dt = t * 74 - 7 - i % 9
        if name == "Attack" and 0 <= dt < 35:
            if dt < 1 or n not in eject:
                eject[n] = stone0 + stoneR @ (c - pivot)
            pos = eject[n] + P(
                0.0087 * dt * sin(i * 3.72),
                (0.013 + 0.012 * abs(sin(i * 4))) * dt,
                0.017 * dt - 0.00851 * dt * dt,
            )
            scale = quay.ease(dt / 1.5) * quay.ease((pos.z - 0.027) / 0.21)
            pos.z = max(0.032, pos.z)
            key(
                n,
                stoneR.inverted() @ Q(R, dt * 0.382) @ Q(F, dt * 0.193),
                stoneR.inverted() @ (pos - stone0) - (c - pivot),
            )
        else:
            scale = 0
            key(n)
        b = rig.pose.bones[n]
        b.scale = (max(0.001, scale),) * 3
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )
    for s, (n, a, k, h, q) in legs.items():
        up = move * max(0, s * sin(p)) ** 2
        step = slam(22, 39, 53, 69) if s < 0 else 0
        slip = sink if s < 0 else split
        move0 = P(
            0.032 * s * up - 0.124 * step + 0.187 * s * slip,
            -0.249 * s * move * cos(p) + 0.376 * step + 0.212 * slip,
            0.164 * up + 0.153 * 4 * step * (1 - step) + 0.112 * 4 * slip * (1 - slip),
        )
        foot = Q(Z, -0.136 * step + 0.422 * s * slip)
        target = q + move0 + foot @ (h - q)
        base = root + shift + rot @ (a - root)
        axis = (h - a).normalized()
        left, right, extra = solve(
            a, k, h, base, target, k - a - axis * (k - a).dot(axis)
        )
        key(n, rot.inverted() @ left, rot.inverted() @ extra)
        key(n + ".Shin", left.inverted() @ right)
        key(n + ".Heel", right.inverted() @ foot)
    for s, (n, b, k, h, q) in arms.items():
        active = 1 if s < 0 else 0
        brace = 1 - active
        up = move * max(0, -s * sin(p)) ** 2
        palm = Q(
            Z,
            -0.094 * turn
            - 0.066 * gait
            + 0.248 * s * hunch
            - 0.271 * unpin
            + 0.429 * active * drive
            + 0.162 * hit
            + 0.229 * s * vault
            + 0.316 * s * split,
        ) @ Q(
            R,
            -0.082 * teeter
            - 0.131 * up
            - 0.163 * unpin * active
            - 0.349 * drive * active
            + 0.213 * hang
            - 0.212 * hit
            + 0.127 * catch
            - 0.311 * acclaim
            + 0.092 * knuckle,
        )
        bend = Q(
            R,
            -0.161 * flow * sin(3 * p + s)
            - 0.318 * hunch
            + 0.241 * unpin
            - 0.46 * drive * active
            + 0.236 * hang
            - 0.381 * hit
            - 0.297 * vault
            + 0.17 * acclaim
            - 0.281 * knuckle,
        )
        base = hub + rib @ (b - chest)
        target = q + P(
            0.101 * s * up
            - 0.124 * hunch
            + 0.167 * s * unpin
            + 0.956 * active * drive
            - 0.138 * hang
            + 0.149 * hit
            - 0.097 * catch
            + 0.186 * s * vault
            - 0.426 * s * acclaim
            - 0.123 * s * rock
            + 0.167 * s * knuckle,
            0.307 * move * s * cos(p)
            - 0.061 * hunch
            + 0.22 * unpin
            + active * (1.319 * drive + 0.13 * crash)
            + 0.167 * brace * drive
            - 0.083 * hang
            - 0.114 * hit
            + 0.156 * catch
            + 0.146 * vault
            + 0.628 * acclaim
            + 0.112 * sink
            + 0.413 * knuckle,
            0.026 * teeter
            + 0.223 * up
            - 0.068 * hunch
            + active * (1.361 * unpin + 0.221 * drive - 0.586 * crash)
            + 0.238 * hit
            - 0.119 * catch
            + 0.867 * vault
            + 1.231 * acclaim
            + 0.187 * rock
            - 0.117 * knuckle,
        )
        wrist = target + palm @ (h - q)
        axis = palm.inverted() @ Z
        low = min(
            wrist.z + min(axis.dot(v) for v in cloud[s][0]),
            target.z + min((bend.inverted() @ axis).dot(v) for v in cloud[s][1]),
        )
        wrist.z += max(0, 0.002 - low)
        left, right, extra = solve(b, k, h, base, wrist, P(0.781 * s, -0.914, 0.331))
        key(n, rib.inverted() @ left, rib.inverted() @ extra)
        key(n + ".Beam", left.inverted() @ right)
        key(n + ".Palm", right.inverted() @ palm)
        key(n + ".Digits", bend)


bake(rig, counts, pose)
