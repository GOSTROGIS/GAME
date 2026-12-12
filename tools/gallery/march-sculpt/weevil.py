"""Wheelcap Weevil. Run on the restored Graven Road blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("wheelcap_weevil", -48, 52531, "The Graven Road")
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
import numpy as np

root = P(0, -0.024, 0.539)
head = P(0, 0.509, 0.587)
cap = P(0, -0.038, 1.039)
nose = P(0, 0.829, 0.478)
normal = P(0.151, 0.114, 1).normalized()
quay.root_at(root, head)
joint("Wheel", cap, cap + 0.181 * normal, "Root")
joint("Rostrum", nose, P(0, 1.194, 0.049), "Head")
limbs = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    c = A(0.069, 0.91, 0.427)
    joint(f"Scape.{s}", c, c + A(0.274, 0.201, -0.061), "Rostrum")
    joint(f"Club.{s}", A(0.358, 1.106, 0.388), A(0.419, 1.275, 0.288), f"Scape.{s}")
    joint(f"Shield.{s}", A(0.042, -0.028, 0.953), A(0.483, -0.177, 0.621), "Root")
    for j, (a, k, h, q) in enumerate(
        [
            (
                A(0.264, 0.402, 0.458),
                A(0.497, 0.637, 0.593),
                A(0.673, 0.873, 0.091),
                A(0.673, 1.048, 0),
            ),
            (
                A(0.321, 0.068, 0.422),
                A(0.689, 0.161, 0.581),
                A(0.891, 0.346, 0.071),
                A(0.937, 0.507, 0),
            ),
            (
                A(0.321, -0.289, 0.391),
                A(0.661, -0.498, 0.459),
                A(0.748, -0.838, 0.067),
                A(0.797, -0.986, 0),
            ),
        ]
    ):
        n = f"Stilt.{s}.{j}"
        joint(n, a, k, "Root")
        joint(n + ".Shin", k, h, n)
        joint(n + ".Talon", h, q, n + ".Shin")
        limbs[n] = s, j, a, k, h, q
quay.sculpt()
clay = material("Iron oxide", (0.122, 0.047, 0.019))
nut = material("Shell", (0.082, 0.036, 0.02))
tin = material("Iron", (0.068, 0.066, 0.062))
scrape = material("Bare metal", (0.179, 0.162, 0.147))
for m in [front, back, tin, scrape]:
    m.roughness = 0.456
    m.metallic = 0.316
oval(
    root - F * 0.079, R * 0.482, F * 0.687, Z * 0.346, front, body, 27, 16, uv(389, 294)
)
# Sculpt overlapping pleats against the paired painted shell halves.
for s in sides:
    w = group(f"Shield.{s}")
    for j in range(7):

        def plate(t, v):
            d = 0.611 - 0.189 * j - 0.244 * t
            a = (1.547 + 0.176 * t) * v
            d += 0.089 * cos(a * 3) * sin(v * pi) ** 2 + 0.058 * (1 - t) ** 5 * sin(
                pi * v
            )
            scale = max(0.057, 1 - ((d + 0.099) / 0.889) ** 2) ** 0.54
            bulge = scale * (1 + 0.031 * sin(pi * t) + 0.018 * cos(a * 11))
            return P(
                s * (0.006 + 0.557 * bulge * sin(a)),
                d,
                0.491 + 0.583 * bulge * cos(a) + 0.046 * cos(v * pi * 0.5) * t,
            )

        def piece(t, v):
            x, y = [
                (244, 264),
                (348, 304),
                (327, 316),
                (309, 342),
                (337, 277),
                (329, 294),
                (302, 277),
            ][j]
            return (
                plate(t, v),
                w,
                uv(x + (v - 0.5) * 102 * s, y + (t - 0.5) * 48 - 18 * cos(v * 3)),
            )

        grid(9, 21, piece, front if j < 3 else back, s == -1)
        grid(
            6,
            15,
            lambda t, v: (plate(t, v) - P(s * 0.017, 0, 0.021), w, (v, t)),
            nut,
            s == 1,
        )
        for curve in (
            lambda t: plate(0.998, t),
            lambda t: plate(t, 1),
            lambda t: plate(t, 0),
        ):
            tube(curve, 0.012, w, clay, 18, 6)
        tube(lambda t: plate(0.927, t), 0.006, w, bronze, 19, 5)
        for i in range(21):
            t = rng.uniform(0.071, 0.996)
            v = rng.uniform(0.141, 0.979)
            p = plate(t, v)
            radius = rng.uniform(0.004, 0.026)
            oval(
                p,
                R * radius,
                F * radius * 0.621,
                Z * radius * 0.713,
                rng.choice([chestnut, nut, clay, oxide]),
                w,
                6,
                4,
            )
            if i % 4 == 0:
                thorn(p, P(s * 0.011, -0.054, -0.02), 0.014, w, bronze)
    for i in range(9):
        c = P(s * 0.366, 0.379 - 0.119 * i, 0.409 + 0.05 * sin(i * 0.412))
        oval(c, R * 0.106, F * 0.124, Z * 0.137, back, body, 10, 7, uv(332, 322))
        tube(
            lambda t: c + R * s * 0.099 * sin(t * pi) + Z * 0.129 * cos(t * pi),
            0.014,
            body,
            umber,
            11,
            5,
        )
# The loose iron boss runs on a fixed spindle. Octagonal lugs
# and a single filed notch make its acceleration visible.
ex = normal.cross(F).normalized()
ey = normal.cross(ex)
wheel = group("Wheel")


def disk(c, axis, x, y, pairs, w, m, n):
    for (r, h), (r1, h1) in zip(pairs, pairs[1:]):

        def surf(u, v):
            return (
                c
                + axis * (h + (h1 - h) * u)
                + (r + (r1 - r) * u) * (x * cos(tau * v) + y * sin(tau * v)),
                w,
                uv(271 + 47 * cos(tau * v), 162 + 21 * sin(tau * v)),
            )

        grid(1, n, surf, m)


disk(
    cap,
    normal,
    ex,
    ey,
    [(0.29, -0.12), (0.344, 0.032), (0.324, 0.071), (0.001, 0.071)],
    body,
    tin,
    36,
)
disk(
    cap,
    normal,
    ex,
    ey,
    [
        (0.001, 0.067),
        (0.337, 0.067),
        (0.351, 0.084),
        (0.338, 0.124),
        (0.165, 0.123),
        (0.138, 0.158),
        (0.092, 0.171),
        (0.092, 0.222),
        (0.001, 0.227),
    ],
    wheel,
    front,
    46,
)
for r, h in [(0.337, 0.117), (0.253, 0.124), (0.169, 0.131), (0.091, 0.221)]:
    tube(
        lambda t: cap + normal * h + r * (ex * cos(t * tau) + ey * sin(t * tau)),
        0.007,
        wheel,
        oxide,
        40,
        6,
    )
for j in range(8):
    x = Q(normal, j * pi / 4) @ ex
    y = normal.cross(x)
    p = cap + x * 0.297 + normal * 0.124
    disk(
        p,
        normal,
        x,
        y,
        [(0.041, 0), (0.042, 0.023), (0.035, 0.034), (0.001, 0.034)],
        wheel,
        iron if j else bronze,
        7,
    )
    tube(lambda t: p + x * (t - 0.5) * 0.043 + normal * 0.034, 0.005, wheel, ink, 4, 5)
    if j == 0:
        tube(
            lambda t: p - x * (0.046 + 0.106 * t) + normal * 0.003,
            0.009,
            wheel,
            scrape,
            6,
            5,
        )
for j in range(54):
    a = rng.random() * tau
    c = cap + normal * 0.123 + rng.uniform(0.159, 0.328) * (ex * cos(a) + ey * sin(a))
    bead(c, rng.uniform(0.003, 0.011), wheel, rng.choice([oxide, tin, scrape]))
# Smaller transverse scutes cover the taper beyond the final saddle.
oval(
    P(0, -0.695, 0.613),
    R * 0.269,
    F * 0.217,
    Z * 0.224,
    back,
    body,
    18,
    11,
    uv(322, 282),
)
for j in range(3):

    def fold(t):
        return P(
            0.262 * sin(pi * (t - 0.5)),
            -0.712 - (0.167 + 0.016 * j) * sin(pi * t),
            0.773 - 0.047 * j - 0.129 * (1 - sin(pi * t)),
        )

    tube(fold, 0.024, body, nut, 22, 7)
    tube(lambda t: fold(t) - F * 0.021, 0.009, body, clay, 22, 6)
for j in range(5):
    base = P(0, -0.746 - 0.036 * j, 0.611 - 0.071 * j)

    def lip(t, v):
        a = (v - 0.5) * pi
        h = 1 - 0.156 * j
        return base + P(
            0.321 * h * sin(a),
            -0.125 * h * cos(a) - 0.043 * t,
            -0.097 * t + 0.065 * cos(a) + 0.057 * (1 - t) ** 2,
        )

    grid(
        6,
        18,
        lambda t, v: (lip(t, v), body, uv(234 + 136 * v, 246 + j * 19 + 26 * t)),
        back,
    )
    tube(lambda v: lip(0.995, v), 0.012, body, clay, 18, 6)
    for i in range(11):
        bead(lip(0.909, rng.random()), rng.uniform(0.004, 0.013), body, bronze)
thorn(P(0, -0.85, 0.313), P(0, -0.058, -0.153), 0.063, body, clay)
for n, (s, j, a, k, h, q) in limbs.items():
    for m, p, end, width in [(n, a, k, 0.077), (n + ".Shin", k, h, 0.051)]:
        w = group(m)
        d = (end - p).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        line = lambda t: p.lerp(end, t) + R * s * 0.046 * sin(pi * t)
        thick = lambda t: width * (1 - 0.478 * t + 0.086 * cos(6 * pi * t))
        tube(line, thick, w, front, 16, 10, lambda t, v: uv(311 + 51 * v, 339 + 54 * t))
        oval(p, x * width, y * width, d * width, back, w, 11, 8, uv(244, 304))
        for i in range(4):
            t = 0.121 + 0.226 * i
            tube(
                lambda u: line(t) + thick(t) * (x * cos(tau * u) + y * sin(tau * u)),
                0.008,
                w,
                clay,
                12,
                6,
            )
            for b in (0, 2, 4):
                e = x * cos(b + i) + y * sin(b + i)
                thorn(
                    line(t) + e * 0.94 * thick(t),
                    d * 0.083 + e * 0.033,
                    width * 0.243,
                    w,
                    rng.choice([bronze, chestnut, clay]),
                )
    w = group(n + ".Talon")
    toe = h.lerp(q, 0.559) + Z * 0.015
    tube(lambda t: h.lerp(toe, t), lambda t: 0.039 - 0.008 * t, w, umber, 7, 7)
    for i in (-1, 0, 1):
        pt = q + R * 0.053 * i
        tube(
            lambda t: toe.lerp(pt, t) + Z * 0.029 * sin(pi * t),
            lambda t: 0.019 * (1 - t),
            w,
            tin,
            9,
            6,
        )
        bead(toe + R * 0.024 * i, 0.022, w, nut)
oval(
    head + F * 0.179, R * 0.24, F * 0.267, Z * 0.22, front, skull, 22, 14, uv(211, 314)
)
for i in range(4):
    c = head + F * (0.083 + 0.077 * i)
    tube(
        lambda t: c + R * 0.232 * sin(t * tau) + Z * 0.218 * cos(t * tau),
        0.012,
        skull,
        nut if i else bronze,
        23,
        6,
    )
snout = group("Rostrum")


def drill(t):
    return nose + P(0, 0.384 * t - 0.044 * t * t, -0.051 * t - 0.371 * t * t)


tube(
    drill,
    lambda t: 0.124 - 0.116 * t**0.676,
    snout,
    front,
    27,
    15,
    lambda t, v: uv(157 + 29 * v, 372 + 59 * t),
)
for i in range(7):
    t = 0.106 + 0.121 * i
    d = (drill(t + 0.001) - drill(t - 0.001)).normalized()
    tube(
        lambda v: drill(t)
        + (0.124 - 0.116 * t**0.676) * (R * cos(tau * v) + d.cross(R) * sin(tau * v)),
        0.006,
        snout,
        clay,
        14,
        5,
    )
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    c = A(0.151, 0.867, 0.561)
    axis = A(0.71, 0.721, 0.169).normalized()
    side = axis.cross(Z).normalized()
    for r, u, m in ((0.092, 0, umber), (0.078, 0.026, bronze), (0.068, 0.041, jet)):
        oval(c + axis * u, side * r, Z * r * 1.09, axis * r * 0.739, m, skull, 18, 11)
    bead(c + axis * 0.086 + Z * 0.029 - R * 0.019, 0.011, skull, shine)
    tube(
        lambda t: c + 0.046 * axis + 0.075 * (side * cos(t * pi) + Z * sin(t * pi)),
        0.012,
        skull,
        nut,
        14,
        6,
    )
    for i in range(17):
        t = rng.uniform(0.161, 0.921)
        c1 = A(
            0.181 + 0.021 * cos(t * pi), 0.662 + 0.191 * t, 0.614 + 0.099 * sin(pi * t)
        )
        thorn(
            c1,
            A(0.021, 0.054, -0.033),
            0.009,
            skull,
            rng.choice([clay, rust, chestnut]),
        )
    base = A(0.069, 0.91, 0.427)
    middle = A(0.358, 1.106, 0.388)
    for m, p, q in [
        (f"Scape.{s}", base, middle),
        (f"Club.{s}", middle, A(0.419, 1.275, 0.288)),
    ]:
        w = group(m)
        antenna = lambda t: p.lerp(q, t) + Z * 0.032 * sin(pi * t)
        tube(antenna, lambda t: 0.015 + 0.004 * cos(t * 10 * pi), w, clay, 19, 7)
        for i in range(5):
            bead(antenna(0.2 * i), 0.018, w, bronze)
    oval(q, R * 0.031, F * 0.041, Z * 0.054, nut, w, 11, 7)
    tube(
        lambda t: c
        + A(0.023, -0.033, 0.107)
        + A(-0.154 * t, 0.084 * t, 0.113 * sin(pi * t) - 0.121 * t),
        lambda t: 0.031 * (1 - 0.77 * t),
        skull,
        clay,
        13,
        7,
    )
quay.finish("Wheelcap Weevil")
counts = (94, 28, 72, 20, 68, 58)
# Keep the lowest actual vertex on the road throughout the rollover,
# including the first and last contacts on the hub's rim.
rests = {b.name: b.head_local.copy() for b in rig.data.bones}
clouds = {n: [] for n in rests}
for v, w in zip(quay.verts, quay.weights):
    clouds[w[0][0]].append(v - rests[w[0][0]])
clouds = {n: np.asarray(v, dtype=np.float32) for n, v in clouds.items()}


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    sway = move * sin(p)
    flow = 1 if idle or move else 0.5 - 0.5 * cos(p)
    wind = idle * sin(2 * p)
    peek = beat("Idle", 0.029, 0.149, 0.269, 0.437) - beat(
        "Idle", 0.53, 0.661, 0.793, 0.938
    )

    def spin(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    ratchet = spin(0, 12, 21, 25)
    lean = spin(6, 18, 19, 28)
    tuck = spin(14, 23, 37, 44)
    strike = spin(37, 44, 44, 58)
    settle = spin(44, 49, 52, 66)
    revolve = beat("Attack", 20 / 72, 44 / 72)
    hub = beat("Attack", 0, 31 / 72)
    hit = beat("Hit", 0, 0.176, 0.263, 0.52)
    press = beat("Hit", 0.234, 0.573, 0.691, 0.97)
    lift = beat("Victory", 0, 0.189, 0.312, 0.443) + beat(
        "Victory", 0.317, 0.566, 0.779, 0.941
    )
    boast = beat("Victory", 0.072, 0.919)
    buckle = beat("Yield", 0, 0.154, 0.281, 0.54)
    stagger = beat("Yield", 0.149, 0.463)
    collapse = beat("Yield", 0.371, 0.758)
    rest = beat("Yield", 0.667, 0.977)
    backing = beat("Attack", 2 / 72, 22 / 72)
    recovery = beat("Attack", 44 / 72, 69 / 72)
    shift = P(
        0.036 * sway
        + 0.047 * peek
        + 0.041 * ratchet * sin(p * 7)
        - 0.084 * lean
        + 0.047 * settle
        + 0.133 * hit
        - 0.069 * press
        + 0.077 * lift * sin(4 * p)
        - 0.123 * buckle
        + 0.068 * stagger,
        0.019 * wind
        - 0.958 * backing
        + 1.948 * revolve
        - 0.990 * recovery
        + 0.052 * strike
        - 0.147 * hit
        + 0.064 * press
        + 0.079 * lift
        + 0.051 * collapse,
        -0.029 * sway * sway
        - 0.036 * ratchet
        + 0.033 * lean
        - 0.016 * strike
        - 0.048 * settle
        + 0.041 * hit
        - 0.112 * press
        + 0.041 * lift
        - 0.087 * stagger
        - 0.074 * collapse,
    )
    upright = (
        Q(
            Z,
            0.043 * sway
            + 0.106 * peek
            - 0.086 * lean
            + 0.093 * settle
            + 0.269 * hit
            - 0.091 * press
            + 0.207 * lift * sin(3 * p)
            + 0.08 * buckle
            - 0.161 * stagger,
        )
        @ Q(
            R,
            0.031 * wind
            + 0.048 * ratchet
            - 0.121 * lean
            - 0.047 * strike
            + 0.083 * settle
            - 0.142 * hit
            + 0.044 * press
            - 0.238 * lift
            + 0.086 * stagger,
        )
        @ Q(
            F,
            0.059 * sway
            + 0.064 * lean
            - 0.082 * settle
            + 0.177 * hit
            + 0.126 * buckle
            + 0.374 * collapse,
        )
    )
    rot = upright @ Q(R, tau * revolve)
    transforms = {"Root": (root + shift, rot)}

    def joint_pose(n, q, delta=V((0, 0, 0))):
        parent = rig.data.bones[n].parent.name
        c, rot0 = transforms[parent]
        transforms[n] = (c + rot0 @ (rests[n] - rests[parent] + delta), rot0 @ q)
        key(n, q, delta)

    look = Q(
        Z,
        0.223 * peek
        - 0.062 * sway
        - 0.137 * lean
        + 0.192 * settle
        + 0.283 * hit
        - 0.172 * press
        + 0.192 * lift * sin(4 * p)
        - 0.204 * collapse,
    ) @ Q(
        R,
        0.044 * wind
        + 0.054 * ratchet
        - 0.031 * lean
        + 0.866 * tuck
        - 0.084 * strike
        - 0.151 * press
        + 0.124 * settle
        - 0.121 * hit
        - 0.149 * lift
        - 0.113 * collapse,
    )
    joint_pose("Head", look)
    joint_pose(
        "Rostrum",
        Q(
            R,
            0.063 * wind
            - 0.103 * ratchet
            - 0.041 * lean
            + 1.223 * tuck
            - 0.059 * strike
            - 0.239 * settle
            + 0.091 * hit
            - 0.176 * press
            + 0.073 * lift
            - 0.098 * stagger
            - 0.19 * collapse,
        ),
    )
    wheel = Q(
        normal,
        0.134 * wind
        + 0.377 * sway
        + tau * (3 * hub + 4 * boast)
        - 0.644 * hit
        + 0.424 * press
        + 1.326 * buckle
        - 0.429 * collapse,
    ) @ Q(
        R,
        0.137 * ratchet * sin(11 * p)
        + 0.076 * lift * sin(6 * p)
        + 0.147 * hit
        + 0.164 * collapse,
    )
    joint_pose(
        "Wheel",
        wheel,
        normal
        * (
            0.013 * wind
            + 0.034 * ratchet
            + 0.011 * hit
            + 0.042 * lift
            + 0.017 * collapse
        ),
    )
    for s in sides:
        joint_pose(
            f"Shield.{s}",
            Q(
                F,
                s
                * (
                    -0.019 * wind
                    + 0.084 * ratchet * sin(7 * p)
                    + 0.076 * lean
                    + 0.116 * settle
                    + 0.209 * hit
                    + 0.184 * lift
                    + 0.097 * buckle
                    + 0.287 * collapse
                ),
            ),
        )
        joint_pose(
            f"Scape.{s}",
            Q(
                Z,
                s
                * (
                    0.184 * flow * sin(p * 3 + s)
                    - 0.106 * ratchet
                    + 0.223 * lean
                    + 0.971 * tuck
                    + 0.361 * strike
                    + 0.471 * settle
                    + 0.343 * hit
                    + 0.391 * lift
                    + 0.082 * stagger
                ),
            )
            @ Q(
                R,
                -0.096 * wind
                - 0.117 * ratchet
                + 0.121 * tuck
                - 0.156 * press
                - 0.266 * stagger,
            ),
        )
        joint_pose(
            f"Club.{s}",
            Q(
                Z,
                s
                * (
                    0.229 * flow * sin(4 * p + 0.35 * s)
                    + 0.171 * lean
                    + 0.84 * tuck
                    + 0.353 * strike
                    + 0.212 * settle
                    - 0.128 * press
                    + 0.273 * hit
                    - 0.222 * collapse
                ),
            ),
        )
    for n, (s, j, a, k, h, q) in limbs.items():
        phase = p + 0.827 * j
        u = move * max(0, s * sin(phase)) ** 2
        step = s * (-1 if j % 2 else 1)
        skitter = spin(0, 6, 16, 21) + spin(45, 52, 61, 71)
        scuff = skitter * max(0, step * sin(7 * p)) ** 2
        tap = lift * max(0, s * sin(6 * p)) ** 2 if j == 0 else 0
        slide = stagger if step > 0 else collapse
        offset = P(
            0.04 * s * u - 0.174 * s * slide,
            (
                -0.137 * move * cos(phase) * s
                + 0.124 * skitter * step * cos(7 * p)
                + shift.dot(F)
                if name == "Attack"
                else -0.137 * move * cos(phase) * s
            ),
            0.101 * u + 0.116 * scuff + 0.161 * tap + 0.118 * 4 * slide * (1 - slide),
        )
        foot = Q(R, -0.111 * u - 0.076 * scuff) @ Q(Z, s * 0.243 * slide)
        origin = root + shift + upright @ (a - root)
        axis = (h - a).normalized()
        left, right, extra = solve(
            a,
            k,
            h,
            origin,
            q + offset + foot @ (h - q),
            k - a - axis * (k - a).dot(axis),
        )
        # Fold each knee under the rim with claws pointing back into the shell.
        b = a + P(0.043 * s, 0.013, -0.244)
        L = (k - a).rotation_difference((b - a).normalized())
        U = (h - k).rotation_difference(P(-s * 0.381, -0.126 * (1 - j), 0.186))
        T = (q - h).rotation_difference(P(-s * 0.072, 0.011, 0.122))
        joint_pose(
            n,
            (upright.inverted() @ left).slerp(L, tuck),
            upright.inverted() @ extra * (1 - tuck),
        )
        joint_pose(n + ".Shin", (left.inverted() @ right).slerp(L.inverted() @ U, tuck))
        joint_pose(
            n + ".Talon", (right.inverted() @ foot).slerp(U.inverted() @ T, tuck)
        )
    low = 999
    for n, (c, r) in transforms.items():
        axis = np.array(r.inverted() @ Z, dtype=np.float32)
        low = min(low, c.z + float(np.min(np.einsum("ij,j->i", clouds[n], axis))))
    key("Root", rot, shift - Z * low)


bake(rig, counts, pose)
