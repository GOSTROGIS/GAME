"""Copper Pipe Crawler. Run on the restored Hearthmere Underways blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("copper_pipe_crawler", -28, 37901, "Hearthmere Underways")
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
root = P(0, 0, 0.295)
head = P(0, 1.252, 0.309)
quay.root_at(root, head)
# Individual plate pivots follow a double bend. Each pair of legs
# reaches the floor independently as the plate lifts and banks.
rings = {}
legs = {}


def bend(i):
    return P(
        -0.389 * sin(pi * (i - 1) / 7) ** 2 * (1 if i < 8 else -1) if i > 1 else 0,
        1.062 - 0.212 * i,
        0.294 + 0.029 * sin(0.563 * i),
    )


for i in range(13):
    c = bend(i)
    f = bend(i - 0.3) - bend(i + 0.3)
    f.z = 0
    f.normalize()
    r = Z.cross(f)
    n = f"Ring.{i}"
    joint(n, c, c + 0.137 * f, "Root")
    scale = 0.842 + 0.176 * sin(pi * i / 12) - 0.18 * (i == 12)
    rings[i] = (c, r, f, scale)
    for s in sides:
        r1 = R.lerp(r, 0.19).normalized() * s
        sweep = 0.077 * cos(pi * i / 12)
        a = c + r1 * 0.217 * scale - 0.033 * Z
        k = c + r1 * 0.411 * scale + f * sweep * 0.71 - 0.044 * Z
        q = c + r1 * 0.541 * scale + f * sweep - Z * c.z
        l = f"Pipe.{s}.{i}"
        joint(l, a, k, n)
        joint(l + ".Needle", k, q, l)
        legs[l] = (i, s, a, k, q)
for s in sides:
    c = P(0.157 * s, 1.346, 0.33)
    joint(f"Whisker.{s}", c, c + P(0.377 * s, 0.187, 0.19), "Head")
    a = P(0.579 * s, 1.528, 0.519)
    joint(f"Filament.{s}", a, a + P(0.354 * s, 0.143, -0.296), f"Whisker.{s}")
    c = P(0.081 * s, 1.413, 0.249)
    joint(f"Fang.{s}", c, c + P(-0.014 * s, 0.278, -0.111), "Head")
quay.sculpt()
patina = material("Malachite", (0.043, 0.098, 0.077))
sea = material("Chrysocolla", (0.078, 0.143, 0.124))
tarnish = material("Tarnish", (0.073, 0.041, 0.023))
copper = material("Drawn copper", (0.304, 0.13, 0.062))
rim = material("Rolled edge", (0.503, 0.251, 0.103))
for m in (front, back, copper, rim, oxide):
    m.roughness = 0.362
    m.metallic = 0.476


def casing(c, r, f, h, w, m, patch, neck=False):
    # Fold back the trailing lip, leaving a raised spine and a cutaway above each leg.
    def plate(u, v):
        a = 2.442 * (v - 0.5)
        x = sin(a)
        lip = 0.031 * cos(4 * a) + 0.051 * abs(x) ** 5
        y = 0.182 - 0.37 * u + lip * (1 - u) + 0.024 * u * cos(a * 3)
        scale = 1 - 0.238 * (1 - u) ** 2 - 0.244 * neck * (1 - u) ** 2
        crown = 0.028 * sin(pi * u) + 0.012 * abs(cos(a * 5)) ** 8
        z = 0.272 * cos(a) + crown - 0.051 * (1 - u) ** 2 - 0.087 * neck * (1 - u)
        return c + h * (r * x * 0.337 * scale + y * f + Z * z)

    def coord(u, v):
        return uv(
            patch[0] + (v - 0.5) * 91, patch[1] + (u - 0.5) * 47 + 8 * abs(v - 0.5)
        )

    grid(9, 20, lambda u, v: (plate(u, v), w, coord(u, v)), m)
    grid(6, 16, lambda u, v: (plate(u, v) - Z * 0.02, w, (u, v)), tarnish, True)
    for curve in (
        lambda t: plate(0.99, t),
        lambda t: plate(0.01, t),
        lambda t: plate(t, 0.003),
        lambda t: plate(t, 0.997),
    ):
        tube(lambda t: curve(t) - Z * 0.008, 0.014 * h, w, bronze, 18, 6)
    tube(lambda t: plate(0.916, t) + Z * 0.002, 0.004 * h, w, rim, 19, 4)
    for v in (0.079, 0.921):
        for u in (0.223, 0.741):
            p = plate(u, v)
            bead(p, 0.019 * h, w, tarnish)
            bead(p + Z * 0.009, 0.014 * h, w, rim)
    for j in range(40):
        u = rng.uniform(0.02, 0.96)
        v = rng.random()
        g = rng.uniform(0.007, 0.03)
        oval(
            plate(u, v),
            r * g,
            f * (g * 0.536),
            Z * g * 0.225,
            rng.choice([sea, oxide, patina, tarnish, bronze]),
            w,
            5,
            3,
        )


for i, (c, r, f, h) in rings.items():
    w = group(f"Ring.{i}")
    oval(c, r * 0.258 * h, f * 0.226, Z * 0.185 * h, umber, w, 14, 9)
    for u in (-0.117, 0.101):
        tube(
            lambda t: c
            + f * u
            + h * (r * 0.241 * cos(t * tau) + Z * 0.171 * sin(t * tau)),
            0.019,
            w,
            tarnish,
            18,
            6,
        )
    casing(
        c,
        r,
        f,
        h,
        w,
        front if i % 3 == 0 else back,
        (340, 315) if i % 3 == 0 else [(393, 433), (336, 389), (280, 355)][i % 3],
    )
    for s in sides:
        p = c + r * s * 0.231 * h
        oval(p, r * 0.057, f * 0.092, Z * 0.134 * h, iron, w, 10, 6)
        tube(
            lambda t: p
            + 0.035 * r * s
            + (0.094 * f * cos(t * tau) + Z * 0.115 * sin(t * tau)) * h,
            0.016,
            w,
            oxide,
            13,
            5,
        )
        if i == 12:
            tube(
                lambda t: c
                + r * s * (0.072 + 0.089 * t)
                - f * (0.127 + 0.334 * t)
                - Z * (0.061 + 0.114 * t * t),
                lambda t: 0.063 * (1 - 0.98 * t),
                w,
                copper,
                13,
                8,
            )


def ferrule(curve, t, r, w, m):
    axis = (curve(t + 0.01) - curve(t - 0.01)).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    tube(
        lambda u: curve(t) + r * (x * cos(u * tau) + y * sin(u * tau)),
        r * 0.151,
        w,
        m,
        10,
        5,
    )


for l, (i, s, a, k, q) in legs.items():
    w = group(l)
    u = group(l + ".Needle")
    start = lambda t: a.lerp(k, t) + Z * 0.021 * sin(pi * t)
    tube(start, lambda t: 0.048 - 0.018 * t + 0.004 * cos(13 * t), w, copper, 8, 8)
    for t in (0.166, 0.278, 0.92):
        ferrule(start, t, 0.051 - 0.017 * t, w, rim if t != 0.278 else tarnish)
    oval(k, X * 0.036, Y * 0.036, Z * 0.036, oxide, w, 9, 6)
    end = (
        lambda t: k.lerp(q, t)
        + (q - k + Z * k.z) * 0.258 * sin(t * pi)
        + Z * 0.051 * sin(pi * t)
    )
    tube(end, lambda t: 0.036 * (1 - t**1.5), u, copper, 13, 8)
    for t in (0.131, 0.571):
        ferrule(end, t, 0.036 * (1 - t**1.5), u, rim)
    tube(lambda u: end(0.62 + 0.38 * u), lambda t: 0.019 * (1 - t), u, umber, 8, 6)
oval(
    head + F * 0.067,
    R * 0.203,
    F * 0.247,
    Z * 0.152,
    front,
    skull,
    24,
    16,
    uv(223, 417),
)
casing(head + F * 0.064, R, F, 0.818, skull, back, (368, 444), True)
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    axis = A(0.53, 0.76, 0.168).normalized()
    side = axis.cross(Z).normalized()
    c = A(0.139, 1.451, 0.334)
    for r, m, u in (
        (0.069, umber, 0),
        (0.058, bronze, 0.011),
        (0.044, rim, 0.019),
        (0.039, jet, 0.031),
    ):
        oval(c + axis * u, side * r, Z * r, axis * r * 0.716, m, skull, 15, 10)
    bead(c + axis * 0.059 + Z * 0.018 - R * 0.011, 0.008, skull, shine)
    tube(
        lambda t: A(
            0.028 + 0.164 * t,
            1.535 - 0.111 * t,
            0.331 + 0.062 * sin(t * pi) + 0.013 * t,
        ),
        lambda t: 0.021 - 0.008 * t,
        skull,
        oxide,
        14,
        7,
    )
    for j in range(3):
        tube(
            lambda t: A(
                0.028 + 0.033 * j + 0.017 * sin(pi * t),
                1.476 + 0.107 * t,
                0.301 - 0.085 * t - 0.029 * j,
            ),
            lambda t: 0.028 * (1 - t),
            skull,
            gold if j == 0 else umber,
            8,
            6,
        )
    w = group(f"Fang.{s}")
    jaw = lambda t: A(
        0.081 + 0.067 * sin(t * pi) - 0.046 * t,
        1.413 + 0.32 * t,
        0.249 + 0.026 * sin(pi * t) - 0.154 * t * t,
    )
    tube(jaw, lambda t: 0.073 * (1 - t**1.32), w, copper, 20, 10)
    for t in (0.09, 0.257, 0.521, 0.693):
        ferrule(jaw, t, 0.073 * (1 - t**1.32), w, rim)
    for j in range(4):
        thorn(
            jaw(0.498 + 0.112 * j),
            A(-0.048, 0.034, 0.003),
            0.016 - 0.002 * j,
            w,
            tarnish,
        )

    def antenna(t):
        return A(
            0.157 + 0.844 * t, 1.346 + 0.364 * t, 0.33 + 0.257 * sin(pi * t) - 0.136 * t
        )

    for j in range(14):
        w = group(f"Whisker.{s}" if j < 7 else f"Filament.{s}")
        f = lambda u: antenna((j + u) / 14)
        width = 0.028 - 0.00197 * j
        tube(f, lambda t: width * (1 - 0.25 * t), w, copper, 5, 6)
        ferrule(f, 0.071, width, w, gold)
        bead(f(0), width * 0.914, w, oxide)
    # Soften the transition into the eye socket with overlapping cheek scales.
    for j in range(3):
        tube(
            lambda t: A(
                0.084 + 0.098 * t, 1.506 - 0.112 * t, 0.301 + 0.047 * t - 0.021 * j
            ),
            lambda t: 0.018 * (1 - 0.6 * t),
            skull,
            bronze if j == 0 else tarnish,
            10,
            7,
        )
    for j in range(2):
        tube(
            lambda t: A(
                0.027 + 0.142 * t, 1.42 - 0.077 * t, 0.437 + 0.01 * t - 0.015 * j
            ),
            lambda t: 0.014 * (1 - 0.59 * t),
            skull,
            rim if j == 0 else oxide,
            10,
            6,
        )
    tube(
        lambda t: A(
            0.022 + 0.058 * (1 - t), 1.315 + 0.251 * t, 0.509 - 0.204 * t**1.45
        ),
        lambda t: 0.018 * (1 - 0.6 * t),
        skull,
        bronze,
        16,
        6,
    )


# A patinated nasal keel over the central teeth.
def keel(u, v):
    return (
        P(
            (2 * v - 1) * (0.073 - 0.055 * u),
            1.321 + 0.245 * u + 0.019 * sin(pi * v),
            0.511 - 0.221 * u**1.48 + 0.016 * sin(pi * v),
        ),
        skull,
        uv(201 + 39 * v, 389 + 49 * u),
    )


grid(16, 9, keel, front, True)
for j in range(6):
    bead(keel(0.111 + 0.137 * j, 0.50)[0], 0.012 - 0.001 * j, skull, gold)
quay.finish("Copper Pipe Crawler")
counts = (96, 30, 66, 18, 68, 56)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    idle = name == "Idle"
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    listen = beat("Idle", 0.014, 0.167, 0.239, 0.431) - beat(
        "Idle", 0.401, 0.616, 0.706, 0.978
    )

    def cue(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    tower = cue(10, 33, 35, 42)
    drive = cue(32, 42, 42, 62)
    shunt = cue(40, 42, 44, 53)
    lift = cue(44, 50, 53, 62)
    hit = beat("Hit", 0, 0.22, 0.254, 0.612)
    kick = beat("Hit", 0.228, 0.572, 0.639, 0.986)
    wave = beat("Victory", 0, 0.281, 0.673, 0.936)
    rattle = beat("Victory", 0.157, 0.452, 0.751, 0.99)
    buckle = beat("Yield", 0, 0.213, 0.291, 0.569)
    curl = beat("Yield", 0.17, 0.55)
    die = beat("Yield", 0.463, 0.946)
    key("Root")
    transforms = {}
    for i, (c, r, f, h) in rings.items():
        # One pressure wave travels across each pair of copper sockets.
        phase = p - 0.86 * i
        walkbend = walk * sin(phase)
        tau0 = 1 + 2 * (12 - i)
        signal = cue(tau0, tau0 + 3, tau0 + 4, tau0 + 8)
        rise = max(0, 1 - i / 6.4)
        weight = rise**1.61
        twist = sin(2 * p - 0.49 * i)
        scale = cos(pi * i / 12)
        shift = P(
            0.036 * walkbend
            + 0.076 * listen * weight
            + 0.061 * tower * weight
            - 0.038 * lift * scale
            + 0.12 * hit * scale
            - 0.042 * kick
            + 0.121 * rattle * twist
            - 0.091 * buckle * scale
            + 0.218 * curl * scale**3,
            0.018 * idle * twist
            - 0.276 * weight * tower
            + 0.297 * rise * drive
            - 0.085 * hit * rise
            + 0.06 * kick
            - 0.218 * wave * weight
            - 0.151 * curl * scale
            - 0.081 * die * scale,
            0.019 * idle * twist
            + 0.022 * walk * cos(phase)
            + 0.075 * signal
            + 0.654 * weight * tower
            - 0.051 * rise * shunt
            + 0.048 * rise * lift
            + 0.063 * hit * rise
            - 0.045 * kick
            + 0.417 * weight * wave
            + 0.046 * wave * twist
            + 0.052 * buckle
            - 0.052 * curl
            - 0.019 * die,
        )
        rot = (
            Q(
                Z,
                0.097 * walkbend
                + 0.047 * signal
                + 0.117 * rise * listen
                + 0.084 * tower * weight
                - 0.117 * lift * rise
                + 0.174 * hit * scale
                + 0.193 * rattle * twist
                - 0.289 * curl,
            )
            @ Q(
                R,
                0.046 * idle * twist
                - 0.716 * rise * tower
                + 0.246 * signal
                + 0.091 * shunt
                - 0.433 * rise * wave
                - 0.124 * hit
                - 0.055 * buckle,
            )
            @ Q(
                F,
                0.058 * wind * twist
                + 0.14 * signal * scale
                + 0.172 * hit
                - 0.094 * kick
                + 0.17 * rattle
                + 0.182 * curl
                - 0.225 * die,
            )
        )
        transforms[i] = (c + shift, rot)
        key(f"Ring.{i}", rot, shift)
    hub, rot = transforms[0]
    pos = hub + rot @ (head - rings[0][0])
    look = (
        rot
        @ Q(
            Z,
            0.16 * listen
            - 0.162 * tower
            + 0.175 * hit
            - 0.201 * kick
            + 0.162 * rattle * sin(5 * p)
            + 0.327 * curl,
        )
        @ Q(
            R,
            0.061 * idle * sin(3 * p)
            + 0.252 * tower
            - 0.17 * drive
            - 0.124 * lift
            + 0.109 * kick
            + 0.142 * wave
            - 0.09 * die,
        )
    )
    key("Head", look, pos - head)
    for s in sides:
        explore = sin(3 * p + s) * wind
        key(
            f"Whisker.{s}",
            Q(
                Z,
                s
                * (
                    0.213 * explore
                    + 0.192 * listen
                    - 0.316 * tower
                    + 0.849 * drive
                    + 0.381 * hit
                    + 0.212 * wave
                    - 0.288 * curl
                ),
            )
            @ Q(
                R,
                -0.077 * explore
                - 0.114 * tower
                - 0.169 * drive
                - 0.23 * hit
                - 0.185 * kick
                - 0.071 * wave
                - 0.174 * curl
                - 0.093 * die,
            ),
        )
        key(
            f"Filament.{s}",
            Q(
                Z,
                s
                * (
                    0.251 * wind * sin(3 * p + s - 0.879)
                    + 0.177 * lift
                    - 0.229 * tower
                    + 0.353 * hit
                    + 0.42 * rattle
                    + 0.29 * curl
                ),
            )
            @ Q(
                R,
                0.078 * wind * sin(3 * p + s - 1.7)
                - 0.143 * shunt
                - 0.123 * hit
                - 0.26 * curl,
            ),
        )
        key(
            f"Fang.{s}",
            Q(
                Z,
                s
                * (
                    0.077 * wind * (1 - cos(5 * p))
                    + 0.494 * tower
                    - 0.037 * shunt
                    + 0.285 * lift
                    + 0.341 * hit
                    + 0.174 * rattle * (1 - cos(8 * p))
                    + 0.231 * curl
                ),
            )
            @ Q(
                R,
                -0.062 * listen
                + 0.099 * tower
                - 0.119 * hit
                - 0.113 * kick
                - 0.112 * curl,
            ),
        )
    for n, (i, s, a, k, q) in legs.items():
        hub, rot = transforms[i]
        origin = hub + rot @ (a - rings[i][0])
        phase = p - 0.993 * i
        up = walk * max(0, s * sin(phase)) ** 2
        rise = max(0, 1 - i / 6.4)
        stick = rise**1.61
        pickup = max(0, 1 - i / 5)
        advance = cue(31 + min(i, 4), 41, 48, 61) * pickup
        offset = P(
            0.036 * s * up
            - 0.081 * s * stick * tower
            + 0.085 * s * advance
            + 0.188 * curl * cos(pi * i / 12)
            + 0.072 * s * die,
            -0.118 * s * walk * cos(phase)
            - 0.163 * stick * tower
            + 0.284 * advance
            - 0.083 * stick * wave
            - 0.165 * curl * cos(pi * i / 12),
            0.089 * up
            + 0.581 * stick * tower
            + 0.128 * rise * lift
            + 0.376 * stick * wave
            + 0.059 * buckle * max(0, 1 + cos(i - 5 * p)) * (i % 4 != 2),
        )
        axis = (q - a).normalized()
        normal = k - a - axis * (k - a).dot(axis)
        left, right, extra = solve(a, k, q, origin, q + offset, normal)
        key(n, rot.inverted() @ left, rot.inverted() @ extra)
        key(n + ".Needle", left.inverted() @ right)


bake(rig, counts, pose)
