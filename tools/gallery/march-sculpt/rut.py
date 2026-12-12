"""Rut Antler. The long outside tine scrapes once before the crossing turn."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
import harbor_mesh as m
from performance import bake, Q, X, Y, Z
from stride import plant
from harbor_mesh import (
    P,
    grid,
    tube,
    oval,
    path,
    profile,
    group,
    mix,
    uv,
    joint,
    ease,
    material,
)

m.begin("rut_antler", 0, 1085, "The Graven Road")
r = m.rng.uniform
pick = m.rng.choice
head = group("Head")
sides = (-1, 1)
F = -Y
root = P(0, 0, 1.227)
m.bones["Root"].head = root
m.bones["Root"].tail = root + 0.11 * Z
joint("Withers", P(0, 0.376, 1.257), P(0, 0.639, 1.625), "Root")
pivot = P(0, 0.677, 1.795)
joint("Head", pivot, pivot + P(0, 0.228, -0.102), "Withers")
joint("Tine", P(0.056, 0.829, 1.917), P(0.871, 0.861, 2.209), "Head")
joint("Beard", P(0, 0.733, 1.637), P(0, 0.778, 1.374), "Head")
joint("Flag", P(0, -0.692, 1.402), P(0, -0.83, 1.143), "Root")
legs = {}
for s in sides:
    joint(f"Ear.{s}", P(0.104 * s, 0.678, 1.876), P(0.314 * s, 0.582, 2.035), "Head")
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = P(0.151 * s, 0.479 if fore else -0.519, 1.182 if fore else 1.239)
        k = P(0.18 * s, 0.32 if fore else -0.317, 0.631 if fore else 0.743)
        h = P(
            0.176 * s,
            (0.49 if fore else -0.697) + s * (0.064 if fore else 0.155),
            0.108,
        )
        toe = h + P(0, 0.127, -0.071)
        legs[n] = a, k, h, toe
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
m.sculpt()
dark = material("Old hoof", (0.034, 0.022, 0.016))
velvet = material("Ridge velvet", (0.149, 0.097, 0.058))
tip = material("Polished tine", (0.445, 0.314, 0.197))
scar = material("Rosewood welt", (0.174, 0.044, 0.029))
tawny = material("Autumn iris", (0.217, 0.117, 0.033))
fur = [m.umber, m.chestnut, m.charcoal, m.mink, m.rust, velvet]


def lock(q, d, w, col, rad):
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    b = r(-0.25, 0.26)

    def at(t, v):
        a = tau * v + 0.776 * t
        o = q + t * d + sin(pi * t) * (b * x * d.length + Z * 0.011)
        return (
            o + rad * (1 - 0.994 * t) * (x * cos(a) + y * 0.418 * sin(a)),
            w,
            uv(211 + 7 * sin(a), 222 + 27 * t),
        )

    grid(3, 4, at, col)


def flank(t, v):
    d, z, x, h = profile(
        [
            (-0.795, 1.253, 0.031, 0.061),
            (-0.685, 1.256, 0.193, 0.196),
            (-0.526, 1.241, 0.248, 0.299),
            (-0.284, 1.235, 0.243, 0.308),
            (-0.042, 1.218, 0.239, 0.315),
            (0.232, 1.236, 0.276, 0.359),
            (0.428, 1.267, 0.262, 0.354),
            (0.573, 1.333, 0.193, 0.291),
            (0.664, 1.496, 0.151, 0.237),
            (0.698, 1.681, 0.124, 0.139),
            (0.712, 1.804, 0.082, 0.081),
        ],
        t,
    )
    a = tau * v
    return (
        P(x * cos(a), d, z + h * sin(a)),
        mix("Root", "Withers", ease((t - 0.563) / 0.364)),
        uv(155 + 267 * t, 233 - 51 * sin(a) - 84 * t**5),
    )


grid(70, 46, flank, m.front)
for _ in range(2350):
    t = r(0.022, 0.979)
    a = r(0, tau)
    q, w, _ = flank(t, a / tau)
    mane = ease((t - 0.54) / 0.29)
    lock(
        q,
        P(0.047 * cos(a), -0.113 + 0.119 * mane, 0.051 * sin(a) - 0.032 - 0.149 * mane)
        * r(0.59, 1.35),
        w,
        pick(fur + [m.front, m.front]),
        r(0.003, 0.012),
    )
for s in sides:
    ps = [
        flank(0.294 + t * 0.079, (0.5 if s < 0 else 0) + 0.093 * (t - 0.5))[0]
        + X * s * 0.007
        for t in (0, 0.15, 0.26, 0.47, 0.5, 0.64, 0.91, 1)
    ]
    tube(
        lambda t: path(ps, t),
        lambda t: 0.013 * (0.38 + sin(t * pi)),
        group("Root"),
        scar,
        21,
        7,
    )
for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    for b, c, w, rad in [
        (a, k, group(n), 0.094 if fore else 0.142),
        (k, h, group(n + ".Lower"), 0.044 if fore else 0.053),
    ]:
        pts = (
            [b, b.lerp(c, 0.42) + P(0, -0.037 if fore else 0.039, 0.038), c]
            if b == a
            else [
                b,
                b.lerp(c, 0.326) + P(0, 0.032 if fore else -0.145, 0.038),
                b.lerp(c, 0.85) + P(0, -0.021, 0.048),
                c,
            ]
        )

        def width(t):
            return (
                rad * (1 - 0.752 * t + 0.212 * sin(pi * t))
                if b == a
                else rad * (0.985 - 0.29 * sin(pi * t))
            )

        tube(
            lambda t: path(pts, t),
            width,
            w,
            m.front,
            21,
            14,
            lambda t, v: uv(
                336 + 18 * cos(tau * v), 254 + t * 91 + (0 if b == a else 102)
            ),
        )
        oval(b, X * rad, Y * rad, Z * rad * 1.65, m.back, w, 18, 14, uv(259, 232))
        for i in range(179 if b == a else 59):
            t = r(0, 0.877)
            v = r(0, tau)
            q = path(pts, t) + width(t) * 0.953 * (X * cos(v) + Y * sin(v))
            lock(
                q,
                P(0.021 * cos(v), -0.034, -0.091) * r(0.62, 1.21),
                w,
                pick(fur),
                0.005,
            )
    w = group(n + ".Foot")
    oval(h, X * 0.048, Y * 0.06, Z * 0.063, m.chestnut, w)
    for s in sides:

        def cloven(t, v):
            d, z, x, y = profile(
                [
                    (0.068, 0, 0.031, 0.099),
                    (0.071, 0.026, 0.032, 0.092),
                    (0.04, 0.061, 0.027, 0.078),
                    (0.009, 0.112, 0.018, 0.028),
                ],
                t,
            )
            return (
                h + P(0.028 * s + x * cos(v * tau), d + y * sin(v * tau), z - 0.108),
                w,
                uv(352, 496),
            )

        grid(12, 15, cloven, dark, True)
        oval(h + P(0.029 * s, 0.069, -0.099), X * 0.03, Y * 0.096, Z * 0.009, dark, w)
for _ in range(139):
    q = P(r(-0.053, 0.053), r(-0.797, -0.739), r(1.31, 1.442))
    lock(
        q,
        P(r(-0.041, 0.041), -0.073, r(-0.239, -0.116)),
        group("Flag"),
        pick(fur + [m.ivory]),
        0.016,
    )


def skull(t, v):
    d, z, x, h = profile(
        [
            (0.588, 1.814, 0.077, 0.11),
            (0.68, 1.816, 0.144, 0.144),
            (0.789, 1.799, 0.143, 0.153),
            (0.9, 1.74, 0.095, 0.115),
            (1.026, 1.658, 0.077, 0.074),
            (1.088, 1.664, 0.057, 0.049),
        ],
        t,
    )
    a = tau * v
    return (
        P(x * cos(a), d, z + h * sin(a)),
        head,
        uv(424 + 31 * cos(a), 81 + 53 * t - 15 * sin(a)),
    )


grid(45, 42, skull, m.front)
for i in range(450):
    t = r(0.02, 0.81)
    v = r(0.006, 0.994)
    q, w, _ = skull(t, v)
    if 0.392 < t < 0.671 and q.z > 1.752:
        continue
    lock(
        q,
        P(0.057 * cos(tau * v), -0.057, 0.081 * sin(tau * v) - 0.03) * r(0.37, 1.31),
        w,
        pick(fur),
        0.005,
    )
for i in range(238):
    q = P(r(-0.092, 0.092), r(0.681, 0.814), r(1.564, 1.726))
    lock(
        q,
        P(r(-0.081, 0.081), r(0.03, 0.116), r(-0.281, -0.126)),
        group("Beard"),
        pick(fur),
        r(0.005, 0.014),
    )
oval(P(0, 1.086, 1.669), X * 0.071, Y * 0.031, Z * 0.042, dark, head, 28, 15)
for s in sides:
    oval(P(s * 0.041, 1.111, 1.677), X * 0.022, Y * 0.012, Z * 0.013, m.jet, head)
    oval(P(s * 0.016, 1.058, 1.615), X * 0.049, Y * 0.046, Z * 0.019, m.mink, head)
    n = P(0.666 * s, 0.746, 0.027)
    x = P(0.746 * s, -0.666, 0.144)
    eye = P(0.114 * s, 0.856, 1.826)
    oval(eye, x * 0.049, n * 0.018, Z * 0.032, m.seal, head, 26, 13)
    oval(eye + n * 0.009, x * 0.034, n * 0.018, Z * 0.021, tawny, head, 23, 13)
    oval(eye + n * 0.025, x * 0.025, n * 0.005, Z * 0.009, m.jet, head)
    oval(
        eye + n * 0.029 + Z * 0.008 - X * 0.009,
        X * 0.005,
        Y * 0.005,
        Z * 0.005,
        m.shine,
        head,
    )
    arch = [
        eye - x * 0.053 + Z * 0.002,
        eye - x * 0.036 + Z * 0.034,
        eye + Z * 0.042,
        eye + x * 0.065 + Z * 0.023,
    ]
    tube(
        lambda t: path(arch, t), lambda t: 0.012 * (1 - 0.866 * t), head, m.mink, 15, 7
    )
    w = group(f"Ear.{s}")

    def ear(t, v):
        k = 1 if s < 0 else 0.647
        b = sin(pi * t) ** 0.7
        a = v * tau
        return (
            P(
                (0.091 + 0.251 * t * k) * s + 0.041 * b * cos(a),
                0.672 - 0.124 * t + 0.041 * b * sin(a) + 0.041 * b * cos(a) ** 2,
                1.868 + 0.199 * k * t - 0.073 * b * s * cos(a),
            ),
            w,
            uv(403 - 31 * t, 79 - 28 * t + 11 * cos(a)),
        )

    grid(24, 18, ear, m.back, True)
    for i in range(81):
        q = ear(r(0.062, 0.88), r(0.528, 0.962))[0]
        lock(q, P(0.048 * s, 0.013, 0.025), w, pick(fur + [m.silt]), 0.006)
    for i in range(19):
        q = eye + x * r(-0.038, 0.044) + Z * 0.026
        lock(q, P(0.024 * s, -0.038, 0.021), head, pick(fur), 0.004)
for i in range(17):
    q = P(r(-0.089, 0.069), r(0.671, 0.79), r(1.908, 1.94))
    wire = [
        q,
        q + P(0.025, -0.047, 0.068),
        q + P(0.057, -0.109, 0.073),
        q + P(0.082, -0.143, 0.031),
    ]
    tube(
        lambda t: path(wire, t),
        lambda t: 0.007 * (1 - 0.949 * t),
        head,
        pick(fur),
        10,
        5,
    )
# One weathered beam growing laterally above the nearer orbit.
w = group("Tine")
for j, (pts, rad) in enumerate(
    [
        (
            [
                (0.051, 0.804, 1.909),
                (0.156, 0.828, 1.983),
                (0.357, 0.855, 2.005),
                (0.583, 0.861, 2.052),
                (0.755, 0.87, 2.134),
                (0.82, 0.876, 2.211),
                (0.801, 0.907, 2.31),
            ],
            0.064,
        ),
        (
            [
                (0.508, 0.868, 2.031),
                (0.634, 0.917, 2.156),
                (0.611, 0.976, 2.246),
                (0.484, 1.031, 2.317),
            ],
            0.042,
        ),
        ([(0.599, 0.865, 2.054), (0.724, 0.943, 2.045), (0.776, 1.022, 2.013)], 0.026),
        ([(0.121, 0.811, 1.965), (0.158, 0.751, 2.05), (0.202, 0.683, 2.073)], 0.023),
    ]
):
    ps = [P(*a) for a in pts]

    def width(t):
        return (
            rad
            * (1 - 0.62 * t - 0.345 * ease((t - 0.76) / 0.24))
            * (1 + 0.052 * sin(t * 88))
        )

    def seam(t):
        n = (path(ps, t + 0.0002) - path(ps, t - 0.0002)).normalized()
        x = n.cross(Y).normalized()
        return x, n.cross(x)

    tube(
        lambda t: path(ps, t),
        width,
        w,
        m.front,
        61,
        19,
        lambda t, v: uv(357 + 81 * t, 84 - 38 * t + 7 * cos(v * tau)),
    )
    for i in range(12):
        angle = tau * i / 12

        def line(t):
            x, y = seam(t)
            a = angle + 0.057 * sin(t * 21 + i) + 0.252 * t
            return path(ps, t) + width(t) * 0.966 * (x * cos(a) + y * sin(a))

        tube(
            line, lambda t: width(t) * 0.064, w, pick([m.umber, velvet, m.rust]), 38, 4
        )
    tube(
        lambda t: path(ps, 0.833 + t * 0.167),
        lambda t: width(0.833 + t * 0.167) * 1.074,
        w,
        tip,
        12,
        11,
    )
    for t in (0.05, 0.09, 0.131, 0.181):
        x, y = seam(t)
        tube(
            lambda v: path(ps, t) + width(t) * (x * cos(v * tau) + y * sin(v * tau)),
            0.006,
            w,
            velvet,
            23,
            6,
        )
m.finish("The ditch stag")


def pose(name, t, p, key, beat):
    def act(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    bank = act(4, 17, 24, 36)
    cross = act(25, 39, 41, 69)
    thrust = act(29, 44, 47, 56)
    fall = beat("Yield", 0.037, 0.93)
    hit = beat("Hit", 0, 0.28, 0.37, 0.96)
    call = beat("Victory", 0.05, 0.33, 0.557, 0.94)
    run = float(name == "Move")
    shift = P(
        0.019 * sin(p) + 0.103 * bank,
        0.348 * cross - 0.086 * bank - 0.084 * hit,
        -0.046
        + 0.016 * sin(2 * p)
        - 0.149 * bank
        - 0.159 * cross
        - 0.108 * hit
        - 0.311 * fall,
    )
    key("Root", Q(), shift)
    key(
        "Withers",
        Q(
            X,
            0.063 * sin(p) + 0.769 * bank + 0.436 * cross - 0.327 * call + 0.82 * fall,
        ),
    )
    key(
        "Head",
        Q(X, 0.177 * bank + 0.264 * cross - 0.208 * call + 0.244 * hit + 0.24 * fall)
        @ Q(
            Z,
            0.135 * sin(p) * (1 - cross)
            + 0.329 * bank
            - 0.927 * cross
            - 0.502 * thrust
            + 0.391 * hit,
        )
        @ Q(Y, 0.958 * bank + 0.083 * hit),
    )
    key("Tine", Q(X, 0.006 * sin(2 * p) + 0.021 * bank))
    key(
        "Flag",
        Q(Y, 0.262 * sin(p * 2) + 0.622 * hit) @ Q(X, 0.287 * call + 0.161 * run),
    )
    key("Beard", Q(X, 0.113 * sin(2 * p) - 0.376 * bank + 0.232 * cross + 0.251 * hit))
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (0.123 * sin(p * 3 + s) + 0.266 * cross + 0.347 * hit + 0.366 * fall),
            ),
        )
    for n in legs:
        fore = n.startswith("Fore")
        side = (1 if n.endswith(".1") else -1) * (1 if fore else -1)
        step = 0.184 * run * side * cos(p)
        lift = 0.147 * run * max(0, side * sin(p)) ** 2
        start = 26 if side > 0 else 32
        end = 49 if side > 0 else 56
        step += 0.354 * act(start, start + 6, end, end + 7)
        lift += 0.166 * (
            act(start, start + 3, start + 4, start + 6)
            + act(end, end + 3, end + 4, end + 7)
        )
        plant(legs, key, n, P(0, step, lift) - shift)


bake(m.rig, (118, 38, 76, 21, 90, 66), pose)
