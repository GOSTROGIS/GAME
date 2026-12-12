"""Understep Flitter. Run on the restored Hearthmere Underways blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("understep_flitter", 37, 37903, "Hearthmere Underways")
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
root = P(0, 0, 0.953)
neck = P(0, 0.152, 1.303)
head = P(0, 0.267, 1.507)
jaw = P(0, 0.432, 1.469)
quay.root_at(root, head)
joint("Collar", neck, head, "Root")
quay.bones["Head"].parent = quay.bones["Collar"]
joint("Jaw", jaw, P(0, 0.653, 1.448), "Head")
joint("Train", P(0, -0.178, 0.912), P(0, -0.463, 0.434), "Root")
arms = {}
legs = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    joint(f"Ear.{s}", A(0.128, 0.332, 1.607), A(0.271, 0.231, 1.963), "Head")
    joint(f"Ruff.{s}", A(0.134, 0.243, 1.418), A(0.209, 0.129, 1.091), "Collar")
    a = A(0.101, -0.055, 0.875)
    k = A(0.231, 0.153, 0.583)
    h = A(0.319, -0.133, 0.259)
    q = A(0.373, 0.046, 0)
    n = f"Leg.{s}"
    legs[s] = (n, a, k, h, q)
    joint(n, a, k, "Root")
    joint(n + ".Calf", k, h, n)
    joint(n + ".Foot", h, q, n + ".Calf")
    arm = A(0.171, 0.099, 1.321)
    elbow = A(0.562, -0.196, 1.567)
    wrist = A(0.731, -0.069, 2.027)
    arms[s] = (arm, elbow, wrist)
    joint(f"Arm.{s}", arm, elbow, "Collar")
    joint(f"Wrist.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Thumb.{s}", wrist, wrist + A(0.137, 0.163, -0.164), f"Wrist.{s}")
    for j in range(3):
        joint(
            f"Ray.{s}.{j}",
            wrist,
            wrist + A(0.113 + j * 0.24, 0.136, -0.53),
            f"Wrist.{s}",
        )
        base = A(
            *[(0.718, -0.278, 1.366), (1.067, 0.029, 1.358), (1.329, 0.204, 1.32)][j]
        )
        joint(f"Splint.{s}.{j}", base, base + A(-0.064, 0.176, -0.933), f"Ray.{s}.{j}")
quay.sculpt()
fur = material("Seal brown", (0.104, 0.076, 0.06))
soft = material("Lock", (0.212, 0.151, 0.112))
pink = material("Rosewood", (0.176, 0.092, 0.079))
lip = material("Dried berry", (0.183, 0.047, 0.041))
nail = material("Claw", (0.251, 0.131, 0.074))
tissue = material("Vessel", (0.109, 0.04, 0.023))
milk = material("Clouded iris", (0.494, 0.453, 0.409))
milk.roughness = 0.316


# Tapered hairs gathered in locks. Some project well beyond the silhouette.
def lock(p, d, width, w):
    q = rng.choice([chestnut, soft, soft, mink, gloss, fur])
    side = d.orthogonal().normalized()
    v = d.cross(side).normalized()
    amount = rng.uniform(0.56, 1.43) * width

    def core(t):
        return (
            p
            + t * d
            + amount * sin(1.362 * pi * t) * side
            + 0.36 * amount * v * sin(7 * t)
        )

    tube(core, lambda t: width * (1 - t**1.3), w, q, 6, 5)
    for j in range(2):
        off = side * width * rng.uniform(-1.72, 1.72) + v * width * rng.uniform(
            -1.14, 1.14
        )
        tube(
            lambda t: core(t) + off * (0.51 + t),
            lambda t: 0.244 * width * (1 - t),
            w,
            rng.choice([mink, gloss, soft]),
            5,
            3,
        )


for w, p, d, x, y, count in [
    (body, P(0, -0.159, 0.757), P(0, 0.378, 0.656), 0.202, 0.19, 121),
    (group("Collar"), P(0, 0.074, 1.245), P(0, 0.291, 0.318), 0.232, 0.213, 108),
    (group("Train"), P(0, -0.158, 0.956), P(0, -0.274, -0.473), 0.121, 0.085, 45),
]:
    z = d.normalized()
    v = z.cross(R)
    oval(p + d * 0.49, R * x, v * y, d * 0.694, back, w, 20, 14, uv(301, 265))
    for i in range(count):
        t = rng.uniform(0.083, 0.944)
        a = tau * i * 1.618
        e = R * cos(a) + v * sin(a)
        base = p + d * t + e * x * (0.85 - 0.83 * (t - 0.5) ** 2)
        lock(
            base,
            P(0, -0.065, -rng.uniform(0.077, 0.283)) + e * rng.uniform(0.036, 0.117),
            rng.uniform(0.009, 0.035),
            w,
        )
for s in sides:
    w = group(f"Ruff.{s}")
    for j in range(44):
        a = rng.uniform(0.419, 2.591)
        d = P(s * sin(a), cos(a), -0.461)
        lock(
            P(0, 0.207, 1.417) + d * rng.uniform(0.117, 0.205),
            d * rng.uniform(0.073, 0.174) - Z * rng.uniform(0.031, 0.196),
            rng.uniform(0.012, 0.032),
            w,
        )
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    n, a, k, h, q = legs[s]
    arm, elbow, wrist = arms[s]
    for i, (name, start, end, width, paint) in enumerate(
        [
            (n, a, k, 0.093, front),
            (n + ".Calf", k, h, 0.051, front),
            (n + ".Foot", h, q + Z * 0.044, 0.034, back),
            (f"Arm.{s}", arm, elbow, 0.061, front),
            (f"Wrist.{s}", elbow, wrist, 0.042, back),
        ]
    ):
        w = group(name)
        f = (end - start).normalized()
        d = f.orthogonal().normalized()
        c = f.cross(d)
        curve = lambda t: start.lerp(end, t) + A(0.017, 0.026, 0.014) * sin(pi * t)
        thick = lambda t: width * (
            1 - 0.38 * t + 0.197 * sin(pi * t) + 0.044 * cos(26 * t)
        )
        tube(
            curve, thick, w, paint, 16, 10, lambda t, v: uv(205 + 31 * v, 366 + 67 * t)
        )
        oval(start, c * width, d * width, f * width, pink, w, 11, 7)
        oval(
            end, c * width * 0.716, d * width * 0.716, f * width * 0.716, fur, w, 11, 7
        )
        for j in range(5):
            e = d * cos(j * 1.29) + c * sin(j * 1.29)
            tube(
                lambda t: curve(t) + thick(t) * e * 0.966,
                lambda t: 0.009 * sin(pi * t),
                w,
                soft if j % 2 else pink,
                9,
                5,
            )
        if i == 0:
            for j in range(17):
                lock(
                    curve(rng.uniform(0.05, 0.64)) + R * s * 0.067,
                    A(0.018, -0.057, -0.144),
                    0.016,
                    w,
                )
    w = group(n + ".Foot")
    for j in range(-2, 3):
        toe = q + A(0.072 * j, 0.163 - 0.029 * j * j, 0)
        pad = q + A(0.063 * j, 0.083 - 0.013 * j * j, 0.057)
        tube(
            lambda t: (q + Z * 0.042).lerp(pad, t) + Z * 0.018 * sin(pi * t),
            lambda t: 0.021 - 0.005 * t,
            w,
            pink,
            8,
            6,
        )
        oval(pad, R * 0.018, F * 0.022, Z * 0.017, fur, w, 8, 6)
        tube(
            lambda t: pad.lerp(toe, t) + Z * 0.022 * sin(pi * t),
            lambda t: 0.016 * (1 - t),
            w,
            nail,
            9,
            6,
        )
    thumb = group(f"Thumb.{s}")
    hook = lambda t: wrist + A(
        0.118 * t, 0.173 * t, 0.081 * sin(t * pi) - 0.145 * t * t
    )
    tube(hook, lambda t: 0.042 * (1 - t**1.7), thumb, nail, 16, 10)
    tube(
        lambda t: hook(t) + R * s * 0.036 * (1 - t * t),
        lambda t: 0.007 * (1 - t),
        thumb,
        rust,
        9,
        5,
    )
    # Inner edge follows the forearm, then the flank. The three suspended
    # panels share vertices along finger contours and bend between joints.
    routes = [
        [wrist, elbow, arm, A(0.153, -0.041, 1.097), A(0.148, -0.115, 0.895)],
        [
            wrist,
            A(0.758, -0.209, 1.719),
            A(0.718, -0.278, 1.366),
            A(0.663, -0.421, 0.985),
            A(0.598, -0.47, 0.542),
        ],
        [
            wrist,
            A(0.928, -0.023, 1.731),
            A(1.067, 0.029, 1.358),
            A(1.153, 0.107, 0.82),
            A(1.071, 0.184, 0.244),
        ],
        [
            wrist,
            A(1.089, 0.117, 1.724),
            A(1.329, 0.204, 1.32),
            A(1.411, 0.289, 0.891),
            A(1.347, 0.327, 0.548),
        ],
    ]

    def weight(i, t):
        if i == 0:
            if t < 0.25:
                return mix(f"Wrist.{s}", f"Arm.{s}", quay.ease(t * 4))
            if t < 0.5:
                return mix(f"Arm.{s}", "Collar", quay.ease(t * 4 - 1))
            return mix("Collar", "Root", quay.ease(t * 2 - 1))
        return mix(
            f"Ray.{s}.{i-1}", f"Splint.{s}.{i-1}", quay.ease((t - 0.397) / 0.206)
        )

    for j in range(3):
        route = routes[j + 1]
        fiber = lambda t: path(route, t)
        ray = lambda t: weight(j + 1, t)
        tube(
            fiber,
            lambda t: 0.032 * (1 - t**3),
            ray,
            front,
            28,
            9,
            lambda t, v: uv(84 + 12 * v, 132 + 236 * t),
        )
        tube(
            lambda t: fiber(t) + F * 0.028 * (1 - t**3),
            lambda t: 0.009 * (1 - t),
            ray,
            nail,
            18,
            5,
        )
        for t in (0.25, 0.5, 0.75):
            oval(fiber(t), R * 0.038, F * 0.033, Z * 0.039, bronze, ray(t), 9, 6)

        def sheet(t, v):
            # The stretched edge lies above the joint tips.
            g = sin(v * pi) * (1 - 0.28 * cos(3 * v * pi))
            a = path(routes[j], t)
            b = path(routes[j + 1], t)
            p = (
                a.lerp(b, v)
                + Z * (0.312 * g * t**4)
                - F * (0.061 * g * sin(t * pi) + 0.012 * sin(v * pi * 8) * t)
            )
            w = tuple((m, z * (1 - v)) for m, z in weight(j, t)) + tuple(
                (m, z * v) for m, z in ray(t)
            )
            return p, w, uv(174 - 54 * (j + v) * t, 77 + 229 * t - 43 * g * t**4)

        grid(22, 17, sheet, front, s < 0)
        grid(
            22,
            17,
            lambda t, v: (
                sheet(t, v)[0] - F * 0.007,
                sheet(t, v)[1],
                uv(217 - 53 * (j + v) * t, 64 + 241 * t),
            ),
            back,
            s > 0,
        )
        for i in range(9):
            u = rng.uniform(0.17, 0.614)
            v = 0.032 if i % 2 else 0.969

            def branch(t):
                return sheet(
                    u + t * (0.982 - u), v + (0.39 - v) * t + 0.051 * sin(t * 18 + i)
                )

            tube(
                lambda t: branch(t)[0] + F * 0.003,
                lambda t: 0.004 * (1 - 0.781 * t),
                lambda t: branch(t)[1],
                tissue,
                13,
                4,
            )
        tube(lambda v: sheet(1, v)[0], 0.006, lambda v: sheet(1, v)[1], fur, 20, 5)
oval(
    head + F * 0.084 + Z * 0.063,
    R * 0.171,
    F * 0.212,
    Z * 0.159,
    front,
    skull,
    21,
    16,
    uv(376, 189),
)
oval(
    head + F * 0.267 + Z * 0.086,
    R * 0.101,
    F * 0.149,
    Z * 0.082,
    front,
    skull,
    19,
    11,
    uv(395, 184),
)
chin = group("Jaw")
oval(jaw + F * 0.109 - Z * 0.038, R * 0.083, F * 0.152, Z * 0.038, pink, chin, 17, 9)
oval(jaw + F * 0.122 - Z * 0.013, R * 0.063, F * 0.129, Z * 0.024, lip, chin, 16, 8)
oval(jaw + Z * 0.05, R * 0.087, F * 0.057, Z * 0.082, ink, skull, 16, 8)
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    # The tall, folded pinna has a shaded bowl and irregular scalloped rim.
    w = group(f"Ear.{s}")

    def ear(t, v):
        width = (0.078 * (1 - t) + 0.103 * sin(t * pi) ** 0.81) * (
            0.96 + 0.044 * cos(27 * t)
        )
        return A(
            0.132 + 0.165 * t + width * (2 * v - 1),
            0.326
            - 0.137 * t
            + 0.113 * cos(t) * sin(pi * t) * (2 * v - 1) ** 2
            - 0.044 * sin(pi * v),
            1.559 + 0.446 * t - 0.054 * sin(t * pi) * (1 - v),
        )

    grid(
        19,
        19,
        lambda t, v: (ear(t, v), w, uv(321 + 42 * v, 196 - 96 * t)),
        front,
        s < 0,
    )
    grid(
        19,
        19,
        lambda t, v: (ear(t, v) - 0.014 * F, w, uv(243 + 46 * v, 158 - 99 * t)),
        back,
        s > 0,
    )
    for v in (0, 1):
        tube(
            lambda t: ear(t, v) - F * 0.007,
            lambda t: 0.016 * (1 - 0.66 * t),
            w,
            fur,
            21,
            6,
        )
    for i in range(6):
        tube(
            lambda t: ear(0.071 + 0.087 * i + 0.132 * t, 0.07 + 0.787 * t),
            lambda t: 0.012 * sin(pi * t),
            w,
            pink,
            12,
            5,
        )
    for j in range(17):
        lock(
            ear(rng.uniform(0.012, 0.441), rng.uniform(0.511, 0.921)),
            A(0.068, 0.038, -0.074),
            rng.uniform(0.007, 0.018),
            w,
        )
    # Sightless eyes under soft brow fur and a split, wrinkled nose.
    axis = A(0.765, 0.647, 0.164).normalized()
    side = axis.cross(Z).normalized()
    c = A(0.128, 0.492, 1.626)
    for m, r, u in [(fur, 0.054, -0.012), (pink, 0.043, 0.004), (milk, 0.031, 0.018)]:
        oval(c + axis * u, side * r, axis * r * 0.716, Z * r * 0.869, m, skull, 15, 10)
    bead(c + axis * 0.038 + Z * 0.012, 0.005, skull, shine)
    for i in (-1, 1):
        tube(
            lambda t: c
            + axis * 0.026
            + side * 0.081 * (t - 0.5)
            + Z * i * 0.028 * sin(pi * t),
            lambda t: 0.009 * sin(pi * t),
            skull,
            pink,
            12,
            5,
        )
    nostril = A(0.037, 0.667, 1.611)
    oval(nostril, R * 0.038, F * 0.039, Z * 0.026, pink, skull, 13, 8)
    oval(
        nostril + A(0.008, 0.031, 0.009),
        R * 0.018,
        F * 0.011,
        Z * 0.012,
        jet,
        skull,
        11,
        6,
    )
    for i in range(8):
        t = i / 8
        for sign, w in [(1, chin), (-1, skull)]:
            base = A(
                0.081 - 0.039 * t,
                0.503 + 0.171 * t,
                (1.411 + 0.022 * t) if sign == 1 else (1.54 - 0.012 * t),
            )
            tube(
                lambda u: base
                + A(
                    -0.012 * u,
                    0.009 * u - 0.027 * u * u,
                    sign * (0.038 + 0.026 * (i == 6)) * u,
                ),
                lambda u: 0.013 * (1 - u),
                w,
                ivory,
                6,
                6,
            )
    for i in range(11):
        d = A(
            rng.uniform(0.126, 0.287),
            rng.uniform(0.067, 0.23),
            rng.uniform(-0.168, 0.131),
        )
        tube(
            lambda t: A(0.066, 0.588 + 0.002 * i, 1.557 + 0.0037 * i)
            + d * t
            + Z * 0.063 * sin(pi * t),
            lambda t: 0.0027 * (1 - t),
            skull,
            mink,
            13,
            4,
        )
    for i in range(55):
        a = rng.uniform(-0.83, 1.611)
        v = A(cos(a), sin(a), rng.uniform(-0.52, 0.92)).normalized()
        lock(
            head + F * 0.067 + Z * 0.064 + v * 0.159,
            A(0.059, -0.112, rng.uniform(-0.102, 0.039)),
            0.013,
            skull,
        )
    # Close guard hairs on the temples, forehead and lower cheek.
    for j in range(54):
        a = rng.uniform(0.411, 1.47)
        c = A(
            0.174 * sin(a), 0.374 + rng.uniform(-0.084, 0.084), 1.573 + 0.161 * cos(a)
        )
        lock(c, A(0.059, -0.109, 0.063 - 0.054 * a), 0.011, skull)
    for j in range(27):
        a = rng.uniform(0.117, 1.349)
        c = A(0.103 * sin(a), 0.489 + 0.088 * cos(a), 1.643 + 0.044 * sin(a))
        lock(c, A(0.032, -0.091, 0.069), 0.009, skull)
    for j in range(19):
        c = A(0.069, 0.468 + 0.099 * rng.random(), 1.443)
        lock(c, A(0.037, -0.083, -0.047), 0.007, chin)
    for i in range(3):
        tube(
            lambda t: A(
                0.013 + 0.067 * t,
                0.65 - 0.027 * i - 0.04 * t,
                1.631 + 0.019 * i + 0.009 * sin(pi * t),
            ),
            lambda t: 0.011 * sin(pi * t),
            skull,
            pink,
            8,
            6,
        )
quay.finish("Understep Flitter")
counts = (80, 24, 58, 16, 62, 50)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    fly = move * sin(p)
    wind = 1 if idle or move else 0.5 - 0.5 * cos(p)
    breathe = idle * sin(2 * p)
    listen = beat("Idle", 0.018, 0.186, 0.267, 0.471) - beat(
        "Idle", 0.461, 0.67, 0.729, 0.945
    )

    def drop(a, b, c, d):
        return beat("Attack", a / 58, b / 58, c / 58, d / 58)

    reach = drop(0, 12, 16, 22)
    tap = drop(8, 12, 13, 16)
    tense = drop(12, 21, 24, 28)
    load = drop(14, 24, 26, 33)
    flap = drop(21, 28, 29, 37)
    swoop = drop(24, 36, 36, 51)
    bite = drop(31, 36, 38, 44)
    pull = drop(37, 43, 45, 55)
    hit = beat("Hit", 0, 0.208, 0.236, 0.49)
    recoil = beat("Hit", 0.219, 0.484, 0.603, 0.991)
    dance = beat("Victory", 0, 0.211, 0.347, 0.592)
    screech = beat("Victory", 0.32, 0.597, 0.747, 0.971)
    shudder = beat("Yield", 0, 0.23, 0.321, 0.563)
    sink = beat("Yield", 0.198, 0.531)
    fold = beat("Yield", 0.421, 0.769)
    sag = beat("Yield", 0.624, 0.973)
    shift = P(
        0.043 * fly
        + 0.037 * listen
        + 0.093 * reach
        - 0.078 * load
        - 0.084 * pull
        + 0.09 * hit
        + 0.046 * dance * sin(4 * p)
        + 0.146 * shudder
        + 0.096 * fold,
        0.023 * breathe
        - 0.082 * reach
        - 0.113 * load
        + 0.451 * swoop
        + 0.091 * bite
        - 0.113 * hit
        + 0.067 * recoil
        + 0.111 * dance
        - 0.051 * screech
        + 0.073 * sink
        + 0.166 * sag,
        0.031 * breathe
        - 0.046 * fly * fly
        + 0.097 * reach
        - 0.179 * load
        + 0.057 * flap
        - 0.241 * swoop
        - 0.021 * bite
        - 0.061 * pull
        + 0.039 * hit
        - 0.177 * recoil
        + 0.033 * dance
        + 0.067 * screech
        - 0.059 * shudder
        - 0.288 * sink
        - 0.138 * fold
        - 0.054 * sag,
    )
    rot = (
        Q(
            Z,
            0.079 * fly
            + 0.087 * listen
            + 0.138 * reach
            - 0.176 * load
            - 0.218 * pull
            + 0.23 * hit
            + 0.116 * recoil
            + 0.184 * dance * sin(4 * p)
            - 0.235 * shudder
            + 0.269 * fold,
        )
        @ Q(
            R,
            0.051 * breathe
            + 0.124 * move * sin(p) ** 2
            - 0.117 * reach
            + 0.128 * load
            + 0.611 * swoop
            + 0.046 * bite
            + 0.123 * pull
            - 0.178 * hit
            + 0.214 * recoil
            - 0.117 * dance
            - 0.081 * screech
            + 0.212 * shudder
            + 0.189 * sink
            + 0.277 * fold
            + 0.168 * sag,
        )
        @ Q(
            F,
            0.061 * fly
            + 0.128 * reach
            - 0.062 * load
            + 0.086 * pull
            + 0.172 * hit
            + 0.105 * dance
            + 0.261 * fold,
        )
    )
    collar = Q(
        R,
        0.036 * breathe
        - 0.044 * reach
        + 0.115 * load
        + 0.173 * swoop
        - 0.156 * pull
        - 0.119 * hit
        + 0.082 * recoil
        - 0.174 * screech
        + 0.204 * fold,
    ) @ Q(
        Z,
        0.063 * listen
        + 0.118 * load
        - 0.183 * pull
        - 0.193 * hit
        + 0.171 * dance
        - 0.173 * fold,
    )
    look = (
        Q(
            Z,
            0.422 * listen
            - 0.113 * fly
            + 0.223 * reach
            - 0.113 * load
            + 0.11 * pull
            - 0.131 * hit
            + 0.222 * dance * sin(4 * p)
            + 0.206 * shudder
            - 0.41 * fold,
        )
        @ Q(
            R,
            0.067 * breathe
            - 0.206 * reach
            - 0.171 * load
            - 0.146 * swoop
            - 0.157 * bite
            - 0.18 * pull
            + 0.132 * hit
            - 0.044 * recoil
            - 0.251 * screech
            + 0.116 * shudder
            + 0.236 * sag,
        )
        @ Q(
            F,
            0.214 * listen
            + 0.064 * fly
            - 0.184 * reach
            + 0.163 * hit
            + 0.172 * screech
            + 0.519 * sag,
        )
    )
    key("Root", rot, shift)
    key("Collar", collar)
    key("Head", look)
    key(
        "Jaw",
        Q(
            R,
            0.078 * wind * sin(3 * p)
            + 0.086 * listen
            + 0.19 * reach
            + 0.233 * load
            + 0.171 * flap
            - 0.408 * bite
            + 0.164 * pull
            + 0.217 * hit
            - 0.292 * recoil
            + 0.134 * dance
            + 0.198 * screech * (1 + 0.35 * cos(9 * p))
            - 0.317 * sink,
        ),
    )
    key(
        "Train",
        Q(
            R,
            0.123 * wind * sin(2 * p - 0.66)
            + 0.14 * reach
            - 0.296 * load
            - 0.281 * flap
            - 0.479 * swoop
            + 0.184 * hit
            - 0.261 * recoil
            + 0.171 * screech
            + 0.271 * fold,
        )
        @ Q(Z, 0.178 * fly + 0.184 * pull + 0.244 * hit + 0.364 * sag),
    )
    trunk = rot @ collar
    for s in sides:
        flick = beat(
            "Idle",
            0.226 + 0.188 * s,
            0.289 + 0.188 * s,
            0.318 + 0.188 * s,
            0.454 + 0.188 * s,
        )
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.067 * wind * sin(3 * p + s)
                    + 0.296 * flick
                    - 0.113 * reach
                    + 0.122 * tap
                    - 0.423 * load
                    - 0.318 * swoop
                    + 0.128 * pull
                    - 0.364 * hit
                    + 0.143 * recoil
                    + 0.139 * screech
                    - 0.315 * fold
                ),
            )
            @ Q(
                R,
                0.232 * listen * s
                - 0.337 * flick
                + 0.119 * reach
                - 0.39 * swoop
                - 0.43 * hit
                - 0.242 * fold,
            ),
        )
        key(
            f"Ruff.{s}",
            Q(
                F,
                s
                * (
                    0.089 * wind * sin(3 * p + s)
                    + 0.218 * load
                    + 0.134 * pull
                    + 0.172 * hit
                    + 0.251 * screech
                    + 0.206 * fold
                ),
            )
            @ Q(
                R,
                0.17 * fly + 0.241 * flap - 0.338 * swoop - 0.18 * hit + 0.239 * recoil,
            ),
        )
        # Counter-rotate the long span as the body dives. The right
        # thumb taps overhead. The opposing shoulder balances its reach.
        active = 1 if s == 1 else 0
        touch = reach * active
        thrust = (
            fly * 0.269
            + 0.256 * flap
            + 0.199 * load
            + 0.289 * dance * sin(4 * p)
            + 0.251 * screech
        )
        rake = (
            0.073 * wind * sin(2 * p + s)
            + 0.22 * move
            + 0.413 * load
            + 0.754 * swoop
            - 0.149 * pull
            + 0.218 * hit
            + 0.192 * recoil
            + 0.284 * shudder
            + 0.719 * sink
            + 0.347 * fold
            - 0.392 * sag
        )
        bank = (
            0.029 * breathe
            + 0.478 * touch
            - 0.142 * reach * (1 - active)
            + thrust
            + 0.286 * swoop
            - 0.029 * hit
            + 0.212 * recoil
            + 0.178 * sink
            + 0.326 * fold
            - 0.898 * sag
        )
        arm = (
            Q(Z, -s * rake)
            @ Q(F, s * bank)
            @ Q(
                R,
                -0.068 * fly
                + 0.106 * tap
                + 0.18 * load
                + 0.197 * flap
                - 0.111 * swoop
                + 0.134 * hit
                + 0.267 * fold,
            )
        )
        key(f"Arm.{s}", trunk.inverted() @ arm)
        wrist = Q(
            F,
            s
            * (
                0.067 * breathe
                + 0.137 * fly
                + 0.272 * touch
                + 0.103 * tap
                - 0.304 * load
                - 0.191 * swoop
                + 0.169 * pull
                - 0.168 * hit
                + 0.241 * recoil
                + 0.19 * screech
                + 0.376 * sink
                + 0.233 * sag
            ),
        ) @ Q(
            R, 0.087 * fly + 0.071 * touch - 0.317 * swoop - 0.237 * hit - 0.192 * fold
        )
        key(f"Wrist.{s}", wrist)
        key(
            f"Thumb.{s}",
            Q(
                F,
                s
                * (
                    0.161 * wind * sin(3 * p)
                    + 0.773 * touch
                    + 0.473 * tap
                    - 0.226 * load
                    + 0.36 * flap
                    + 0.248 * pull
                    + 0.344 * hit
                    + 0.311 * screech
                    + 0.267 * fold
                ),
            ),
        )
        for j in range(3):
            flutter = 0.073 * move * sin(p - 0.274 * j) + 0.036 * idle * sin(
                2 * p - 0.291 * j
            )
            flex = (
                flutter
                - 0.417 * touch
                - 0.123 * tap
                + 0.433 * load
                + 0.151 * flap
                + 0.147 * swoop
                + 0.189 * hit
                + 0.112 * screech
                + 0.264 * fold
                - 0.019 * sag
            )
            spread = (j - 1) * (
                0.058 * breathe
                + 0.112 * fly
                - 0.166 * touch
                - 0.121 * load
                + 0.061 * flap
                - 0.136 * swoop
                - 0.177 * recoil
                + 0.111 * screech
                - 0.108 * fold
            )
            key(
                f"Ray.{s}.{j}",
                Q(F, s * (flex + spread))
                @ Q(
                    R,
                    0.142 * fly
                    + 0.273 * load
                    + 0.471 * swoop
                    + 0.139 * pull
                    + 0.249 * hit
                    + 0.413 * fold
                    + 0.037 * sag,
                ),
            )
            key(
                f"Splint.{s}.{j}",
                Q(
                    F,
                    s
                    * (
                        0.073 * wind * sin(2 * p - 0.461 * j)
                        + 0.241 * load
                        + 0.144 * flap
                        - 0.151 * swoop
                        + 0.246 * recoil
                        + 0.172 * screech
                        + 0.297 * fold
                    ),
                )
                @ Q(
                    R,
                    0.197 * fly
                    - 0.314 * load
                    + 0.217 * swoop
                    - 0.184 * hit
                    + 0.217 * shudder
                    + 0.29 * sink,
                ),
            )
        n, a, k, h, q = legs[s]
        up = move * max(0, s * sin(p)) ** 2
        stride = drop(23, 34, 40, 55) if s == 1 else 0
        stagger = sink if s == 1 else sag
        dancehop = 0.5 * dance * (1 - cos(6 * p)) if s == -1 else 0
        offset = P(
            0.026 * s * up - 0.061 * stride + 0.193 * s * stagger,
            -s * 0.173 * move * cos(p) + 0.379 * stride - 0.113 * stagger,
            0.153 * up
            + 0.184 * 4 * stride * (1 - stride)
            + 0.091 * dancehop
            + 0.112 * 4 * stagger * (1 - stagger),
        )
        foot = Q(R, -0.248 * up - 0.113 * dancehop) @ Q(Z, 0.216 * s * stagger)
        target = q + offset + foot @ (h - q)
        origin = root + shift + rot @ (a - root)
        axis = (h - a).normalized()
        left, right, extra = solve(
            a, k, h, origin, target, k - a - axis * (k - a).dot(axis)
        )
        key(n, rot.inverted() @ left, rot.inverted() @ extra)
        key(n + ".Calf", left.inverted() @ right)
        key(n + ".Foot", right.inverted() @ foot)


bake(rig, counts, pose)
