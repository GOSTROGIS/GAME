"""Grate Shadow. The shadow slips through the grating before the cat moves."""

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

m.begin("grate_shadow", 0, 509, "Hearthmere Underways")
rng = m.rng
r = rng.uniform
sides = (-1, 1)
body = group("Root")
head = group("Head")
root = P(0, 0, 0.569)
m.bones["Root"].head = root
m.bones["Root"].tail = root + Z * 0.1
joint("Ruff", P(0, 0.305, 0.615), P(0, 0.486, 0.852), "Root")
joint("Head", P(0, 0.499, 0.848), P(0, 0.672, 0.865), "Ruff")
joint("Mandible", P(0, 0.591, 0.817), P(0, 0.723, 0.781), "Head")
joint("Shade", root, P(0, 0.2, 0.569), "Root")
legs = {}
for s in sides:
    joint(f"Ear.{s}", P(0.093 * s, 0.532, 0.952), P(0.15 * s, 0.512, 1.126), "Head")
    joint(f"Fan.{s}", P(0.058 * s, 0.695, 0.808), P(0.349 * s, 0.762, 0.803), "Head")
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = P(
            (0.119 if fore else 0.127) * s,
            0.337 if fore else -0.356,
            0.565 if fore else 0.592,
        )
        k = P(0.134 * s, 0.273 if fore else -0.164, 0.327)
        h = P(0.136 * s, (0.362 if fore else -0.414) + 0.035 * s, 0.065)
        toe = h + P(0, 0.133, -0.036)
        legs[n] = (a, k, h, toe)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
tail = [
    P(*p)
    for p in [
        (0, -0.435, 0.649),
        (-0.018, -0.571, 0.586),
        (-0.078, -0.679, 0.472),
        (-0.149, -0.768, 0.359),
        (-0.215, -0.827, 0.254),
        (-0.314, -0.856, 0.211),
        (-0.431, -0.823, 0.217),
        (-0.522, -0.746, 0.26),
        (-0.563, -0.643, 0.337),
        (-0.557, -0.529, 0.431),
        (-0.512, -0.467, 0.535),
    ]
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{i}", a, b, "Root" if i == 0 else f"Tail.{i-1}")
m.sculpt()
front = m.front
coal = m.ink
wheat = m.silt
fur = [m.seal, m.umber, m.charcoal, m.mink, m.chestnut, m.rust]
gold = material("Lamp iris", (0.62, 0.421, 0.103))
pink = material("Nose leather", (0.333, 0.112, 0.076))


def rod(ps, rad, w, mat, n=8, k=5):
    tube(lambda t: path(ps, t), lambda t: rad * (1 - 0.93 * t), w, mat, n, k)


def tuft(p, d, w, col, width):
    a = d.orthogonal().normalized() * width
    b = d.cross(a).normalized() * width * 0.39
    grid(
        2,
        4,
        lambda t, v: (
            p + d * t + (0.04 + 1 - t) * (a * cos(tau * v) + b * sin(tau * v)),
            w,
            (0.4, 0.4),
        ),
        col,
    )


def coat(t, v):
    d, z, x, h = profile(
        [
            (-0.512, 0.562, 0.022, 0.036),
            (-0.448, 0.586, 0.143, 0.162),
            (-0.337, 0.609, 0.184, 0.209),
            (-0.129, 0.623, 0.161, 0.163),
            (0.114, 0.572, 0.155, 0.184),
            (0.308, 0.571, 0.183, 0.214),
            (0.418, 0.638, 0.136, 0.159),
            (0.492, 0.753, 0.123, 0.127),
            (0.528, 0.85, 0.093, 0.096),
        ],
        t,
    )
    a = tau * v
    return (
        P(x * cos(a), d, z + h * sin(a)),
        mix("Root", "Ruff", ease((t - 0.532) / 0.392)),
        uv(174 + 277 * t - 11 * cos(2 * a), 231 - 65 * sin(a) - 31 * t**6),
    )


grid(72, 52, coat, front)
# Clumped shoulder guard hairs rise between the blades, fading into the tabby bars.
state = rng.getstate()
for i in range(156):
    station = r(0.49, 0.89)
    angle = r(0.108, 0.392)
    bar = sin(16 * pi * station + 1.52 * sin(tau * 2 * angle))
    height = (
        (0.03 + 0.087 * sin((station - 0.49) * pi / 0.4))
        * sin(tau * angle) ** 2
        * r(0.78, 1.27)
    )
    sweep = r(0.075, 0.147)
    for j in range(5):
        p, w, _ = coat(station + r(-0.009, 0.009), angle + r(-0.016, 0.016))
        d = P(
            0.061 * cos(tau * angle) + r(-0.008, 0.008), -sweep, height * r(0.8, 1.13)
        )
        tuft(
            p - Z * 0.005,
            d,
            w,
            rng.choice(fur[:3] if bar < 0 else fur[1:5]),
            r(0.003, 0.008),
        )
rng.setstate(state)
for _ in range(3380):
    t = r(0.014, 0.98)
    a = r(0, tau)
    p, w, _ = coat(t, a / tau)
    bar = sin(16 * pi * t + 1.52 * sin(a * 2) + 0.39 * sin(7 * a))
    col = rng.choice(fur[:3] if bar < -0.18 else fur[1:])
    tuft(
        p,
        P(0.023 * cos(a), -0.062, 0.031 * sin(a) - 0.044 * t**4) * r(0.57, 1.5),
        w,
        col,
        r(0.002, 0.007),
    )
for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    for j, b, c, rad in [
        (n, a, k, 0.076 if fore else 0.122),
        (n + ".Lower", k, h, 0.048 if fore else 0.063),
    ]:
        w = group(j)
        ps = (
            [b, c]
            if fore or b == a
            else [b, b.lerp(c, 0.599) + Y * 0.069 + Z * 0.021, c]
        )
        tube(
            lambda t: path(ps, t),
            lambda t: rad * (1 + 0.188 * sin(pi * t) - 0.339 * t),
            w,
            front,
            22,
            20,
            lambda t, v: uv(387 + 24 * cos(tau * v), 267 + t * 109),
        )
        oval(b, X * rad, Y * rad, Z * rad * 1.16, front, w, 20, 14, uv(379, 259))
        for _ in range(330 if b == a else 186):
            t = r(0.02, 0.86 if b == a else 0.715)
            a1 = r(0, tau)
            q = path(ps, t) + rad * (0.987 + 0.161 * sin(pi * t) - 0.334 * t) * (
                X * cos(a1) + Y * sin(a1)
            )
            tuft(
                q,
                P(0.021 * cos(a1), -0.026, -0.054 if b == a else -0.038),
                w,
                rng.choice(fur),
                0.005,
            )
    w = group(n + ".Foot")
    oval(
        h + P(0, 0.041, -0.012),
        X * 0.054,
        Y * 0.083,
        Z * 0.047,
        m.back,
        w,
        20,
        14,
        uv(276, 276),
    )
    for i in [-1.5, -0.5, 0.5, 1.5]:
        p = h + P(0.024 * i, 0.105 - 0.011 * abs(i), -0.036)
        oval(p, X * 0.017, Y * 0.039, Z * 0.029, front, w, 14, 10, uv(391 + 7 * i, 426))
        rod(
            [p + P(0, 0.028, 0.007), p + P(0, 0.043, 0), p + P(0, 0.047, -0.015)],
            0.004,
            w,
            m.ivory,
        )


def tw(t):
    i = min(9, int(10 * t))
    return mix(f"Tail.{i}", f"Tail.{min(9,i+1)}", ease(10 * t - i))


tube(
    lambda t: path(tail, t),
    lambda t: (0.046 + 0.019 * sin(pi * t)) * (1 - 0.93 * ease((t - 0.927) / 0.073)),
    tw,
    front,
    86,
    21,
    lambda t, v: uv(172 - 106 * t + 15 * sin(tau * v), 247 + 190 * t),
)
for _ in range(1536):
    t = r(0.01, 0.999)
    d = (path(tail, t + 0.001) - path(tail, t)).normalized()
    a = d.orthogonal().normalized()
    v = r(0, tau)
    b = a * cos(v) + d.cross(a) * sin(v)
    tuft(
        path(tail, t) + b * (0.041 + 0.017 * sin(pi * t)),
        d * 0.076 + 0.033 * b,
        tw(t),
        rng.choice(fur[:3] if sin(t * 13 * pi) < 0 else fur[2:]),
        r(0.003, 0.008),
    )


# The temples narrow into two whisker pads. Tilt the eye rims up at the outer canthi.
def skull(t, v):
    z, d, x, h = profile(
        [
            (0.747, 0.617, 0.012, 0.015),
            (0.785, 0.603, 0.086, 0.083),
            (0.834, 0.574, 0.151, 0.119),
            (0.914, 0.559, 0.149, 0.128),
            (0.973, 0.543, 0.119, 0.107),
            (1.006, 0.54, 0.022, 0.039),
        ],
        t,
    )
    a = tau * v
    return P(x * cos(a), d - h * sin(a), z), head, uv(473 + 41 * cos(a), 165 - 73 * t)


grid(38, 52, skull, front, True)
jaw = group("Mandible")
oval(P(0, 0.67, 0.775), X * 0.055, Y * 0.056, Z * 0.027, m.mink, jaw)
rod([P(-0.059, 0.7, 0.79), P(0, 0.734, 0.781), P(0.059, 0.7, 0.79)], 0.006, jaw, coal)
for s in sides:
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        return (
            P(
                s * (0.096 + 0.061 * t) + 0.068 * (1 - 0.966 * t) * cos(a),
                0.532
                - 0.023 * t
                + 0.018 * (1 - t) * sin(a)
                + 0.031 * (1 - t) * cos(a) ** 2,
                0.923 + 0.215 * t,
            ),
            w,
            uv(476 + 44 * s + 18 * cos(a), 110 - 62 * t),
        )

    grid(22, 18, ear, front, True)
    for i in range(60):
        t = r(0.087, 0.94)
        q = ear(t, r(0.57, 0.94))[0]
        tuft(
            q, P(-s * 0.026, 0.018, 0.037) * r(0.23, 1), w, rng.choice(fur[2:]), 0.0031
        )
    for i in range(170):
        q = skull(r(0.23, 0.78), r(0.86, 1.065) if s > 0 else r(0.443, 0.617))[0]
        tuft(
            q,
            P(s * 0.046, -0.023, -0.036) * r(0.44, 1.14),
            head,
            rng.choice(fur),
            0.004,
        )
    eye = P(0.065 * s, 0.675, 0.881)
    u = X * s * 0.039 + Z * 0.009
    oval(eye, u * 1.23, Y * 0.017, Z * 0.033, coal, head, 26, 18)
    oval(eye - Y * 0.006, u, Y * 0.02, Z * 0.026, gold, head, 24, 16)
    for i in range(23):
        a = tau * i / 23
        ray = u * cos(a) + Z * 0.026 * sin(a)
        rod(
            [eye - Y * 0.024 + ray * 0.365, eye - Y * 0.018 + ray * 0.79],
            0.0018,
            head,
            rng.choice([m.honey, m.silt, m.ivory]),
            3,
            4,
        )
    oval(eye - Y * 0.024, X * 0.008, Y * 0.005, Z * 0.023, m.jet, head, 16, 13)
    oval(eye + P(-0.008, 0.031, 0.012), X * 0.008, Y * 0.003, Z * 0.006, m.shine, head)
    rod(
        [
            eye - u - Y * 0.009,
            eye + P(0, 0.022, 0.027),
            eye + u + P(0, 0, 0.004),
            eye + u * 1.51 + Z * 0.01,
        ],
        0.007,
        head,
        coal,
    )
    for i in range(3):
        p = P(s * (0.022 + 0.021 * i), 0.672 - 0.009 * i, 0.925)
        rod(
            [p, p + P(0.017 * s, -0.009, 0.041), p + P(0.033 * s, -0.057, 0.073)],
            0.009,
            head,
            coal,
        )
        rod(
            [
                eye + P(0.01 * s, 0.005, -0.03),
                eye + P(0.051 * s, -0.017, -0.04 - 0.014 * i),
                eye + P(0.097 * s, -0.09, -0.029 - 0.029 * i),
            ],
            0.005,
            head,
            m.umber,
        )
    oval(
        P(0.041 * s, 0.688, 0.808),
        X * 0.049,
        Y * 0.049,
        Z * 0.033,
        front,
        head,
        22,
        12,
        uv(486 + 16 * s, 142),
    )
    rod(
        [P(0, 0.74, 0.797), P(s * 0.016, 0.738, 0.786), P(s * 0.059, 0.724, 0.791)],
        0.003,
        head,
        coal,
    )
    for i in range(17):
        p = P(s * r(0.027, 0.071), 0.731 - r(0.001, 0.009), r(0.795, 0.829))
        oval(p, X * 0.003, Y * 0.004, Z * 0.003, coal, head, 8, 5)
        reach = r(0.243, 0.441)
        lift = 0.135 - i * 0.017
        rod(
            [
                p,
                p + P(s * 0.079, 0.045, lift * 0.497),
                p + P(s * reach * 0.689, 0.114, lift * 0.864 - 0.018),
                p + P(s * reach, 0.14 + r(-0.08, 0.09), lift - 0.107),
            ],
            0.0021,
            group(f"Fan.{s}"),
            rng.choice([wheat, m.ivory, m.sand]),
            18,
        )
    for i in range(3):
        q = eye + P(0.018 * s, -0.016, 0.038)
        rod(
            [
                q,
                q + P(0.069 * s, 0.016, 0.039),
                q + P(s * (0.171 + 0.067 * i), -0.014, 0.072 - 0.026 * i),
            ],
            0.0019,
            head,
            m.silt,
        )
oval(
    P(0, 0.691, 0.847),
    X * 0.025,
    Y * 0.033,
    Z * 0.052,
    m.chestnut,
    head,
    18,
    11,
    uv(462, 111),
)
for i in range(75):
    q = r(-0.019, 0.019)
    z = r(0.843, 0.892)
    p = P(
        q,
        0.692
        + 0.032 * max(0.001, 1 - (q / 0.025) ** 2 - ((z - 0.847) / 0.052) ** 2) ** 0.5,
        z,
    )
    tuft(
        p, P(q * 0.16, -0.004, 0.012), head, rng.choice([wheat, m.umber, m.rust]), 0.002
    )

for s in sides:
    rod(
        [P(s * 0.019, 0.733, 0.839), P(s * 0.011, 0.741, 0.833), P(0, 0.743, 0.818)],
        0.011,
        head,
        pink,
    )
    oval(P(s * 0.012, 0.747, 0.834), X * 0.006, Y * 0.002, Z * 0.003, coal, head)
# A low cat silhouette, split by the bars into strips of unequal length.
shade = material("Fugitive shadow", (0.004, 0.003, 0.004))
for i in range(-4, 5):
    x = i * 0.044
    a = 0.52 - 0.061 * abs(i)
    b = 0.476 - 0.058 * abs(i)
    if abs(i) == 2:
        a += 0.253
    if i in (0, 1):
        b += 0.36
    if abs(i) == 3:
        b += 0.176

    def strip(t, v):
        return (
            P(x + 0.018 * cos(tau * v), -b + t * (a + b), 0.008 + 0.002 * sin(tau * v)),
            group("Shade"),
            (0.2, 0.2),
        )

    grid(2, 8, strip, shade)
m.finish("Shadow under nine bars")
counts = (92, 30, 68, 18, 70, 54)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 68, b / 68, c / 68, d / 68)

    hit = beat("Hit", 0, 0.28, 0.39, 1)
    fall = beat("Yield", 0.041, 0.921)
    cry = beat("Victory", 0.087, 0.391, 0.656, 0.988)
    run = float(name == "Move")
    f = 68 * t
    stalk = atk(1, 21, 23, 34)
    tuck = atk(19, 25, 26, 32)
    fan = atk(13, 23, 31, 45)
    leap = atk(25, 36, 39, 65)
    arc = max(0, 1 - ((f - 34) / 7) ** 2) if name == "Attack" else 0
    wave = sin(p) * (1 - stalk)
    shift = P(
        0.007 * wave,
        0.827 * leap - 0.084 * tuck - 0.042 * hit,
        -0.017 + 0.009 * wave - 0.102 * tuck + 0.309 * arc - 0.097 * hit - 0.136 * fall,
    )
    key("Root", Q(), shift)
    key("Shade", Q(), P(0.043 * wave, 1.195 * stalk + 0.821 * leap, 0) - shift)
    key(
        "Ruff",
        Q(X, 0.056 * wave + 0.24 * tuck + 0.126 * leap - 0.168 * cry + 0.497 * fall),
    )
    key(
        "Head",
        Q(Z, 0.182 * wave + 0.366 * hit)
        @ Q(X, -0.052 * wave - 0.165 * leap - 0.261 * cry + 0.24 * fall),
    )
    key("Mandible", Q(X, 0.391 * cry + 0.16 * hit + 0.271 * atk(25, 31, 34, 38)))
    for s in sides:
        key(
            f"Ear.{s}",
            Q(Y, s * (0.097 * sin(p * 3 + s) + 0.619 * fan + 0.51 * hit + 0.47 * fall)),
        )
        key(
            f"Fan.{s}",
            Q(Z, -s * (0.043 * wave + 0.71 * fan - 0.361 * hit))
            @ Q(Y, s * (0.1 * wave - 0.115 * fan + 0.184 * fall)),
        )
    for n in legs:
        fore = n.startswith("Fore")
        side = (1 if n.endswith(".1") else -1) * (1 if fore else -1)
        step = 0.141 * run * side * cos(p)
        lift = 0.108 * run * max(0, side * sin(p)) ** 2
        first = 42 if side > 0 else 47
        for j in (first, first + 10):
            step += 0.408 * atk(27, 37, j, j + 5)
            lift += 0.131 * atk(j, j + 2, j + 3, j + 5)
        lift += arc * (0.419 if fore else 0.386)
        step += arc * (0.402 if fore else -0.223)
        plant(legs, key, n, P(0, step, lift) - shift)
    for i in range(10):
        key(
            f"Tail.{i}",
            Q(
                Z,
                0.108 * sin(2 * p - 0.412 * i) * (1 - stalk)
                + 0.091 * run * sin(p - 0.32 * i)
                + 0.104 * fan,
            )
            @ Q(
                X,
                0.068 * cry
                + 0.032 * wave
                + 0.044 * leap
                + (0.48 * tuck + 0.215 * hit + 0.53 * fall if i == 0 else 0),
            ),
        )


bake(m.rig, counts, pose)
