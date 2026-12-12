"""Sump Jaw. Run on the restored Hearthmere Underways blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("sump_jaw", 50, 37902, "Hearthmere Underways")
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
root = P(0, 0, 0.611)
head = P(0, 0.694, 0.629)
jaw = P(0, 0.918, 0.577)
quay.root_at(root, head)
joint("Jaw", jaw, P(0, 1.983, 0.29), "Head")
joint("Hip", P(0, -0.278, 0.661), P(0, -0.825, 0.595), "Root")
joint("Withers", P(0, 0.062, 0.646), head, "Root")
quay.bones["Head"].parent = quay.bones["Withers"]
# The body narrows continuously into the bent tail.
spine = [
    (0, 0.866, 0.611, 0.173, 0.141),
    (0, 0.624, 0.628, 0.244, 0.225),
    (0, 0.313, 0.658, 0.342, 0.303),
    (0, 0.009, 0.636, 0.367, 0.324),
    (0.03, -0.314, 0.658, 0.33, 0.28),
    (0.059, -0.601, 0.688, 0.346, 0.292),
    (0.027, -0.893, 0.599, 0.279, 0.267),
    (-0.082, -1.182, 0.471, 0.213, 0.227),
    (-0.282, -1.409, 0.313, 0.186, 0.196),
    (-0.535, -1.478, 0.197, 0.137, 0.151),
    (-0.819, -1.41, 0.138, 0.104, 0.108),
    (-1.062, -1.243, 0.108, 0.075, 0.073),
    (-1.183, -1.028, 0.087, 0.043, 0.041),
    (-1.232, -0.77, 0.083, 0.002, 0.002),
]
section = [P(*v[:3]) for v in spine]
bones = ["Withers"] * 3 + ["Root"] + ["Hip"] * 2 + [f"Tail.{j}" for j in range(7)]
for i in range(6, 13):
    joint(bones[i], section[i], section[i + 1], bones[i - 1])
limbs = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    for j, (a, k, h, q) in enumerate(
        [
            (
                A(0.26, 0.363, 0.632),
                A(0.574, 0.138, 0.431),
                A(0.531, 0.545, 0.118),
                A(0.622, 0.783, 0),
            ),
            (
                A(0.277, -0.563, 0.672),
                A(0.61, -0.349, 0.412),
                A(0.656, -0.781, 0.113),
                A(0.798, -0.606, 0),
            ),
        ]
    ):
        l = f"Leg.{s}.{j}"
        limbs[l] = (s, j, a, k, h, q)
        joint(l, a, k, "Hip" if j else "Withers")
        joint(l + ".Shank", k, h, l)
        joint(l + ".Foot", h, q, l + ".Shank")
    c = A(0.192, 1.103, 0.764)
    joint(f"Lid.{s}", c, c + F * 0.095, "Head")
quay.sculpt()
pale = material("Bleached hide", (0.397, 0.306, 0.201))
bone = material("Hinge", (0.216, 0.164, 0.111))
obsidian = material("Wet tooth", (0.018, 0.012, 0.008))
obsidian.roughness = 0.246
obsidian.metallic = 0.334
amber = material("Amber", (0.618, 0.395, 0.081))
blood = material("Mouth", (0.127, 0.035, 0.027))
scar = material("Scab", (0.174, 0.063, 0.041))


def vertebra(t):
    p = path(section, t / 13)
    f = path(section, (t - 0.001) / 13) - path(section, (t + 0.001) / 13)
    f.z = 0
    f.normalize()
    i = max(1, min(int(t + 0.5), len(bones) - 1))
    w = (
        group(bones[i])
        if bones[i] == bones[i - 1]
        else mix(bones[i - 1], bones[i], quay.ease(t - i + 0.5))
    )
    _, _, _, width, height = profile(spine, t / 13)
    return p, f, Z.cross(f), width, height, w


def hide(t, a):
    c, f, r, x, z, w = vertebra(t)
    fold = 1 + 0.017 * sin(t * 16.62 + sin(a * 3)) + 0.014 * cos(12 * a + 1.51 * t)
    p = c + (r * x * sin(a) + Z * z * cos(a)) * fold
    return p, w


def skin(t, a):
    u = 13 * t
    v = tau * a
    p, w = hide(u, v)
    x, y = profile(
        [
            (274, 203),
            (232, 214),
            (181, 221),
            (164, 202),
            (178, 173),
            (181, 138),
            (178, 96),
            (135, 91),
            (92, 127),
            (84, 179),
            (119, 244),
            (181, 279),
            (255, 287),
            (308, 303),
        ],
        t,
    )
    return p, w, uv(x + 37 * sin(v), y + 21 * cos(v))


grid(114, 36, skin, back)
for j in range(38):
    t = 0.221 + j * 0.321
    c, f, r, x, z, w = vertebra(t)
    h = min(1, z / 0.23)
    for k in range(-4, 5):
        a = 0.328 * (k + 0.11 * sin(j * 1.7))
        p = hide(t, a)[0]
        d = Z * cos(a) + r * sin(a)
        u = r * cos(a) - Z * sin(a)
        large = abs(k) < 2 and j % 2 == 0
        size = h * (0.096 if large else 0.03)
        span = 0.149 - 0.041 * (abs(k) > 2)

        def scute(b, v):
            s = sin(pi * b) ** 0.681
            return (
                p
                + u * (cos(tau * v) * x * 0.158 * s)
                + d * (sin(tau * v) * size * s * 0.45 + size * s * 0.346)
                + f * span * (0.51 - b),
                w,
                uv(211 + 31 * v, 194 + 23 * b + 13 * sin(j)),
            )

        grid(5, 6, scute, front, (u.cross(d)).dot(-f) < 0)
        if k == 0 or large:

            def tusk(b):
                return (
                    p
                    - f * 0.061 * b
                    + d * (size * 0.24 + h * (0.137 if k == 0 else 0.091) * b**0.7)
                )

            tube(
                tusk,
                lambda b: h * 0.053 * (1 - 0.956 * b),
                w,
                charcoal if k else iron,
                7,
                6,
            )
            tube(
                lambda b: tusk(b) + (0.044 * f - 0.022 * u) * h * (1 - b),
                lambda b: h * 0.014 * (1 - 0.951 * b),
                w,
                chestnut,
                6,
                4,
            )
        if (j + k) % 3 == 0:
            bead(p + d * size * 0.57 + u * 0.016 * h, 0.015 * h, w, rust)
# Scar tissue interrupts the ribs behind the shoulders.
for j in range(3):

    def nick(t):
        return hide(
            3.141 + 0.046 * j + 0.17 * t + 0.017 * sin(18 * t), 1.933 * (2 * t - 1)
        )[0]

    tube(
        nick,
        lambda t: 0.019 * sin(pi * t) ** 0.4,
        body,
        scar if j == 1 else gloss,
        28,
        6,
    )
for s in sides:
    for j in range(64):
        t = rng.uniform(0.533, 7.966)
        a = s * rng.uniform(1.352, 2.48)
        c, f, r, x, z, w = vertebra(t)
        p = hide(t, a)[0]
        size = rng.uniform(0.014, 0.047)
        oval(
            p,
            r * size * 0.567,
            f * size,
            Z * size * 0.733,
            rng.choice([iron, gloss, umber, rust, chestnut]),
            w,
            6,
            4,
        )
for n, (s, j, a, k, h, q) in limbs.items():

    def A(x, d, z):
        return P(s * x, d, z)

    for m, p, r, width in [
        (n, a, k, 0.145 + 0.039 * j),
        (n + ".Shank", k, h, 0.088 + 0.015 * j),
    ]:
        w = group(m)
        d = (r - p).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)

        def line(t):
            return p.lerp(r, t) + A(0.046, -0.031, 0.044) * sin(pi * t)

        def radius(t):
            return width * (
                1 - 0.49 * t + 0.261 * sin(pi * t) ** 1.7 + 0.036 * cos(29 * t)
            )

        tube(
            line, radius, w, front, 27, 14, lambda t, v: uv(181 + 47 * v, 211 + 61 * t)
        )
        oval(p, x * width, y * width, d * width, back, w, 13, 8, uv(154, 207))
        for i in range(11):
            t = 0.064 + i * 0.084
            u = x * cos(12 * t) + y * sin(12 * t)
            for b in (0, 1, 2):
                e = Q(d, b * 2.397) @ u
                c = line(t) + e * radius(t)
                size = 0.032 + 0.013 * j
                oval(
                    c,
                    e * 0.523 * size,
                    d * 0.931 * size,
                    d.cross(e) * size,
                    rng.choice([umber, charcoal, iron, gloss, chestnut]),
                    w,
                    6,
                    4,
                )
        for i in range(4):
            e = Q(d, i * pi / 2) @ x
            tube(
                lambda t: line(t) + e * radius(t) * 0.982,
                lambda t: sin(t * pi) * 0.008,
                w,
                gloss,
                11,
                5,
            )
    foot = group(n + ".Foot")
    oval(
        h + A(0.024, 0.048, -0.036),
        R * 0.107,
        F * 0.132,
        Z * 0.074,
        front,
        foot,
        13,
        9,
        uv(204, 333),
    )
    for i in range(4):
        g = i - 1.5
        base = h + A(0.032 + 0.047 * g, 0.066, -0.039)
        finger = q + A(0.11 * g, -0.065 * g * g, 0.041)

        def pad(t):
            return base.lerp(finger, t) + Z * 0.021 * sin(t * pi)

        tube(
            pad,
            lambda t: 0.041 - 0.011 * t + 0.006 * cos(4 * pi * t),
            foot,
            back,
            13,
            7,
            lambda t, v: uv(433 + 26 * v, 217 + 33 * t),
        )
        for t in (0.32, 0.81):
            oval(pad(t) + Z * 0.021, R * 0.029, F * 0.031, Z * 0.019, gloss, foot, 8, 5)
        nail = A(0.041 + 0.028 * g, 0.076, -0.041)
        tube(
            lambda t: finger + t * nail + Z * 0.029 * sin(t * pi),
            lambda t: 0.032 * (1 - t),
            foot,
            obsidian,
            8,
            8,
        )
        tube(
            lambda t: finger + t * nail + Z * (0.029 * sin(t * pi) + 0.023 * (1 - t)),
            lambda t: 0.009 * (1 - t),
            foot,
            iron,
            7,
            4,
        )
mandible = group("Jaw")
oval(
    P(0, 0.891, 0.654),
    R * 0.229,
    F * 0.328,
    Z * 0.197,
    front,
    skull,
    23,
    17,
    uv(356, 296),
)
# Profile the upper jaw and lower jaw in the closed position so the
# rows of teeth interleave after rotation about the hinge.
hinge = 0.339


def point(x, d, z, low=False):
    v = P(x, d, z)
    return jaw + Q(R, hinge) @ (v - jaw) if low else v


def muzzle(t):
    return profile(
        [
            (0.792, 0.178, 0.606, 0.167),
            (0.939, 0.211, 0.617, 0.209),
            (1.146, 0.213, 0.631, 0.168),
            (1.324, 0.173, 0.614, 0.143),
            (1.546, 0.163, 0.597, 0.128),
            (1.824, 0.143, 0.583, 0.117),
            (1.986, 0.146, 0.576, 0.114),
            (2.071, 0.082, 0.587, 0.097),
            (2.093, 0.003, 0.59, 0.014),
        ],
        t,
    )


for low, w, sign in [(True, mandible, -1), (False, skull, 1)]:

    def jawskin(t, v):
        d, x, z, h = muzzle(t)
        a = tau * v
        h *= 0.71 if low else 1
        z += sign * (0.472 * h + 0.004)
        # Heavier squared lip than the bridge of the nose.
        side = sin(a) * (0.956 - 0.104 * cos(a))
        p = point(x * side, d, z + sign * h * 0.551 * cos(a), low)
        return p, w, uv(350 + 189 * t, 301 + 16 * sin(1.5 * a) + 52 * low * t)

    grid(38, 23, jawskin, front, not low)
    for s in sides:

        def lip(t):
            d, x, z, h = muzzle(t)
            return point(s * x * 0.853, d, z + sign * h * 0.171, low)

        tube(lip, lambda t: 0.033 * (1 - t**6), w, pale, 27, 8)
        for i in range(13):
            t = 0.151 + 0.058 * i + 0.024 * low
            d, x, z, h = muzzle(t)
            c = point(s * x * 0.866, d, z + 0.013 * sign, low)
            size = (
                (0.08 + 0.092 * abs(cos(2.372 * i)) ** 3)
                * (0.88 if low else 1)
                * min(1, 0.59 + 0.17 * i)
            )
            rot = Q(R, hinge if low else 0)
            oval(c, R * 0.034, F * 0.051, Z * 0.031, bone, w, 10, 6)
            tip = lambda u: c + rot @ P(
                s * (0.017 * sin(pi * u) + 0.017 * u), -0.033 * u * u, -sign * size * u
            )
            tube(tip, lambda u: 0.032 * (1 - u**1.49), w, obsidian, 9, 7)
            tube(
                lambda u: tip(u) + R * s * 0.029 * (1 - u**1.49),
                lambda u: 0.006 * (1 - u),
                w,
                iron,
                7,
                4,
            )
        for j in range(28):
            t = 0.136 + 0.0275 * j
            d, x, z, h = muzzle(t)
            v = (0.131 + 0.106 * rng.random()) * s
            oval(
                jawskin(t, v)[0],
                R * 0.018,
                F * 0.03,
                Z * 0.018,
                rng.choice([bone, gloss, silt, chestnut]),
                w,
                6,
                4,
            )
    tube(
        lambda t: point(0, 0.998 + t * 0.961, 0.594 - 0.022 * t + sign * 0.024, low),
        lambda t: 0.081 * sin(pi * t) ** 0.44,
        w,
        blood,
        18,
        9,
    )
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    # Deep-set eye with pale iris, vertical pupil, retracting brow.
    c = A(0.192, 1.103, 0.764)
    axis = A(0.668, 0.728, 0.143).normalized()
    side = axis.cross(Z).normalized()
    w = group(f"Lid.{s}")
    for u, r, m in (
        (-0.021, 0.086, gloss),
        (0.003, 0.065, ink),
        (0.023, 0.046, honey),
        (0.038, 0.035, amber),
    ):
        oval(c + u * axis, axis * r * 0.628, side * r, Z * r * 0.831, m, skull, 14, 9)
    oval(c + 0.058 * axis, axis * 0.009, side * 0.008, Z * 0.026, jet, skull, 11, 7)
    bead(c + 0.066 * axis + 0.007 * side + 0.013 * Z, 0.006, skull, shine)
    for direction in (-1, 1):
        tube(
            lambda t: c
            + 0.047 * axis
            + (0.5 - t) * 0.12 * side
            + Z * direction * (0.028 * sin(pi * t) + 0.003),
            lambda t: 0.012 + 0.006 * t,
            skull if direction < 0 else w,
            umber,
            13,
            7,
        )
    tube(
        lambda t: A(
            0.15 + 0.067 * sin(t * pi),
            0.893 + 0.349 * t,
            0.821 + 0.029 * sin(t * pi) - 0.038 * t,
        ),
        lambda t: 0.004 + 0.043 * sin(pi * t) ** 0.51,
        w,
        front,
        14,
        9,
        lambda t, v: uv(366 + 28 * t, 289 + 21 * v),
    )
    for i in range(3):
        thorn(
            A(0.192 + 0.015 * i, 0.964 + 0.049 * i, 0.829),
            A(0.043, -0.148 + 0.034 * i, 0.056),
            0.043 - 0.005 * i,
            w,
            charcoal,
        )
    oval(A(0.211, 1.069, 0.806), R * 0.048, F * 0.121, Z * 0.034, umber, w, 16, 8)
    tube(
        lambda t: A(
            0.186 + 0.065 * sin(t * pi),
            0.941 + 0.27 * t,
            0.805 + 0.031 * sin(t * pi) - 0.02 * t,
        ),
        lambda t: 0.019 * sin(t * pi) ** 0.4,
        w,
        iron,
        17,
        7,
    )
    # Nostril rims and contracted folds at the bridge.
    a = A(0.071, 1.967, 0.676)
    oval(a, R * 0.041, F * 0.062, Z * 0.03, bone, skull, 12, 6)
    oval(a + Z * 0.018 + F * 0.011, R * 0.025, F * 0.039, Z * 0.016, ink, skull, 11, 6)
    for j in range(9):
        t = 0.244 + 0.067 * j
        d, x, z, h = muzzle(t)
        tube(
            lambda u: point(
                s * x * (0.061 + 0.79 * u),
                d - 0.063 * u,
                z + h * (1.044 - 0.398 * u * u),
            ),
            lambda u: 0.018 * sin(pi * u) ** 0.59,
            skull,
            rng.choice([gloss, iron, bone, chestnut]),
            8,
            6,
        )
    for j in range(3):
        tube(
            lambda t: A(
                0.143 + 0.068 * sin(pi * t),
                0.732 + 0.294 * t,
                0.597 + 0.042 * j - 0.058 * sin(pi * t),
            ),
            lambda t: 0.031 * sin(pi * t) ** 0.54,
            skull,
            gloss if j else bone,
            10,
            6,
        )
quay.finish("Sump Jaw")
counts = (94, 32, 70, 19, 72, 54)
# Keep a local support hull for the jaw impact. The lower tooth row
# rotates separately, so the floor is sampled after hinge closure.
support = {
    n: [v - o for v, w in zip(quay.verts, quay.weights) if len(w) == 1 and w[0][0] == n]
    for n, o in (("Head", head), ("Jaw", jaw))
}


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    gait = walk * sin(p)
    breath = idle * sin(2 * p)
    flow = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    scan = beat("Idle", 0.121, 0.277, 0.356, 0.536) - beat(
        "Idle", 0.519, 0.658, 0.764, 0.982
    )
    blink = beat("Idle", 0.321, 0.356, 0.363, 0.412) + beat(
        "Idle", 0.686, 0.714, 0.746, 0.79
    )

    def snap(a, b, c, d):
        return beat("Attack", a / 70, b / 70, c / 70, d / 70)

    coil = snap(0, 17, 23, 39)
    pin = snap(9, 17, 26, 35)
    press = snap(11, 18, 24, 31)
    pivot = snap(16, 32, 33, 44) - snap(44, 52, 55, 68)
    rise = snap(25, 37, 39, 44)
    lunge = snap(28, 44, 44, 65)
    shut = snap(38, 44, 51, 62)
    follow = snap(44, 51, 53, 65)
    hit = beat("Hit", 0, 0.176, 0.214, 0.521)
    recover = beat("Hit", 0.176, 0.481, 0.636, 0.968)
    bark = beat("Victory", 0, 0.213, 0.256, 0.362) + beat(
        "Victory", 0.326, 0.463, 0.572, 0.711
    )
    hold = beat("Victory", 0.428, 0.656, 0.819, 0.936)
    tip = beat("Yield", 0, 0.217, 0.261, 0.5)
    kneel = beat("Yield", 0.167, 0.454)
    roll = beat("Yield", 0.372, 0.747)
    rest = beat("Yield", 0.641, 0.953)
    shift = P(
        0.044 * gait
        + 0.071 * coil
        + 0.131 * pivot
        + 0.113 * hit
        - 0.067 * recover
        + 0.093 * tip
        - 0.139 * roll,
        0.023 * breath
        - 0.136 * coil
        + 0.27 * lunge
        + 0.012 * snap(40, 44, 44, 48)
        + 0.033 * shut
        - 0.117 * hit
        + 0.036 * recover
        - 0.091 * bark
        + 0.158 * kneel,
        -0.028 * gait * gait
        + 0.021 * breath
        - 0.124 * coil
        + 0.041 * rise
        - 0.057 * lunge
        - 0.056 * follow
        + 0.044 * hit
        - 0.134 * recover
        + 0.022 * hold
        - 0.137 * kneel
        - 0.082 * roll
        - 0.051 * rest,
    )
    R0 = (
        Q(
            Z,
            0.061 * gait
            + 0.089 * coil
            + 0.144 * pivot
            + 0.178 * hit
            - 0.084 * recover
            + 0.104 * bark
            - 0.141 * roll,
        )
        @ Q(
            R,
            0.023 * breath
            + 0.034 * coil
            - 0.03 * rise
            + 0.047 * follow
            - 0.121 * hit
            + 0.086 * recover
            - 0.045 * bark
            - 0.031 * kneel,
        )
        @ Q(F, 0.036 * gait - 0.098 * coil + 0.121 * pivot + 0.083 * hit + 0.162 * roll)
    )
    key("Root", R0, shift)
    # The two halves of the spine counter-rotate as the jaw sweeps across.
    hip = Q(
        Z,
        -0.115 * gait
        - 0.143 * coil
        - 0.186 * pivot
        - 0.177 * hit
        + 0.132 * recover
        + 0.139 * hold
        - 0.143 * tip
        + 0.163 * roll,
    )
    withers = Q(
        Z,
        0.048 * scan
        - 0.047 * gait
        + 0.126 * coil
        + 0.179 * pivot
        + 0.088 * hit
        - 0.061 * recover
        - 0.13 * bark
        + 0.161 * roll,
    ) @ Q(
        R,
        0.059 * pin
        - 0.104 * rise
        + 0.032 * follow
        - 0.036 * hit
        + 0.037 * recover
        - 0.151 * bark
        + 0.082 * kneel,
    )

    shoulder = P(0, 0.062, 0.646)
    key("Hip", hip)
    key("Withers", withers)
    # Isolate the roll of the descending rump from the tail lying on the deck.
    wave = (
        0.132 * gait
        + 0.081 * breath
        - 0.177 * coil
        - 0.168 * pivot
        - 0.159 * hit
        + 0.114 * recover
        + 0.18 * bark
        + 0.132 * roll
    )
    for i in range(7):
        q = Q(
            Z,
            0.037 * flow * sin(2 * p - 0.592 * i)
            + wave * cos(i * 0.32)
            + 0.114 * follow * sin(i * 0.84),
        )
        if i == 0:
            tip0 = (
                root
                + shift
                + R0
                @ (
                    P(0, -0.278, 0.661)
                    - root
                    + hip @ (section[6] - P(0, -0.278, 0.661))
                )
            )
            key(
                "Tail.0",
                (R0 @ hip).inverted() @ q,
                (R0 @ hip).inverted() @ Z * max(0, section[6].z - 0.016 - tip0.z),
            )
        else:
            key(f"Tail.{i}", q)
    frontpose = R0 @ withers
    socket = root + shift + R0 @ (shoulder - root + withers @ (head - shoulder))
    jawroll = (
        -hinge * (0.746 * pin + shut)
        + 0.046 * breath
        + 0.041 * gait
        + 0.161 * rise
        - 0.214 * hit
        + 0.034 * recover
        + 0.217 * bark
        - 0.311 * hold
        + 0.131 * tip
        - 0.168 * kneel
        - 0.16 * rest
    )
    lower = Q(R, jawroll)
    yaw = (
        0.165 * scan
        - 0.054 * gait
        + 0.071 * coil
        + 0.357 * pivot
        + 0.266 * hit
        - 0.149 * recover
        + 0.216 * bark
        - 0.187 * hold
        + 0.216 * tip
        + 0.365 * roll
    )
    look = (
        Q(Z, yaw)
        @ Q(
            R,
            0.024 * breath
            - 0.031 * gait
            + 0.16 * pin
            - 0.127 * rise
            - 0.079 * lunge
            + 0.061 * follow
            - 0.077 * hit
            - 0.102 * bark
            + 0.036 * kneel,
        )
        @ Q(
            F,
            0.054 * scan
            - 0.124 * pivot
            - 0.091 * follow
            + 0.153 * hit
            - 0.127 * tip
            + 0.149 * roll,
        )
    )
    matrix = frontpose @ look
    low = socket.z + min(((matrix.inverted() @ Z).dot(v) for v in support["Head"]))
    j0 = socket + matrix @ (jaw - head)
    normal = (matrix @ lower).inverted() @ Z
    low = min(low, j0.z + min(normal.dot(v) for v in support["Jaw"]))
    offset = max(0, 0.002 - low) + press * min(0, 0.002 - low)
    key("Head", look, frontpose.inverted() @ Z * offset)
    key("Jaw", lower)
    for s in sides:
        lid = blink + hit + rest
        key(
            f"Lid.{s}",
            Q(
                F,
                s
                * (
                    0.097 * flow * sin(p * 3)
                    + 0.141 * pin
                    - 0.184 * rise
                    + 0.153 * hit
                    + 0.235 * rest
                ),
            ),
            Z * (-0.061 * lid + 0.014 * rise + 0.012 * bark),
        )
    for n, (s, j, a, k, h, q) in limbs.items():
        hub = P(0, -0.278, 0.661) if j else shoulder
        parent = hip if j else withers
        origin = root + shift + R0 @ (hub - root + parent @ (a - hub))
        phase = p + 0.364 * j
        sign = s * (1 - 2 * j)
        swing = walk * max(0, sin(phase) * sign) ** 2
        step = snap(24, 39, 51, 66) if not j and s == 1 else 0
        shiftpaw = beat("Yield", 0.482, 0.768) if j else kneel
        move = P(
            0.042 * s * swing + 0.227 * step + 0.119 * s * shiftpaw,
            -0.167 * sign * walk * cos(phase) + 0.302 * step + 0.059 * kneel,
            0.116 * swing
            + 0.149 * 4 * step * (1 - step)
            + 0.076 * 4 * shiftpaw * (1 - shiftpaw),
        )
        foot = Q(Z, 0.331 * step + 0.264 * s * shiftpaw) @ Q(R, 0.21 * swing)
        goal = q + move + foot @ (h - q)
        axis = (h - a).normalized()
        left, right, extra = solve(
            a, k, h, origin, goal, k - a - axis * (k - a).dot(axis)
        )
        key(n, (R0 @ parent).inverted() @ left, (R0 @ parent).inverted() @ extra)
        key(n + ".Shank", left.inverted() @ right)
        key(n + ".Foot", right.inverted() @ foot)


bake(rig, counts, pose)
