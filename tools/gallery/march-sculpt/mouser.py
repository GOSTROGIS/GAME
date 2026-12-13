"""Threadbare Mouser. A fox of old tow and cloth with brass buttons for eyes."""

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

m.begin("threadbare_mouser", 0, 432, "Hearthmere Underways")
r = m.rng.uniform
pick = m.rng.choice
head = group("Head")
sides = (-1, 1)
m.bones["Root"].head = P(0, 0, 0.74)
m.bones["Root"].tail = P(0, 0, 0.88)
joint("Nape", P(0, 0.357, 0.861), P(0, 0.579, 0.72), "Root")
joint("Head", P(0, 0.609, 0.719), P(0, 0.822, 0.666), "Nape")
joint("Jaw", P(0, 0.709, 0.638), P(0, 0.949, 0.536), "Head")
legs = {}
for s in sides:
    joint(f"Ear.{s}", P(0.107 * s, 0.646, 0.829), P(0.215 * s, 0.571, 1.093), "Head")
    joint(f"Brow.{s}", P(0.094 * s, 0.796, 0.762), P(0.094 * s, 0.89, 0.762), "Head")
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = P(0.162 * s, 0.384 if fore else -0.424, 0.71 if fore else 0.84)
        k = P(0.207 * s, 0.208 if fore else -0.156, 0.379 if fore else 0.487)
        h = P(0.182 * s, (0.496 if fore else -0.565) + s * 0.088, 0.076)
        toe = h + P(0, 0.172, -0.043)
        legs[n] = a, k, h, toe
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
tail = [
    P(*q)
    for q in [
        (0, -0.526, 0.919),
        (-0.014, -0.678, 0.861),
        (-0.052, -0.791, 0.767),
        (-0.089, -0.866, 0.623),
        (-0.161, -0.909, 0.502),
        (-0.262, -0.943, 0.391),
        (-0.381, -0.951, 0.309),
        (-0.522, -0.922, 0.236),
        (-0.62, -0.832, 0.219),
    ]
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Brush.{i}", a, b, "Root" if not i else f"Brush.{i-1}")
m.sculpt()
flax = material("Gutter flax", (0.436, 0.301, 0.187))
red = material("Frayed madder", (0.19, 0.034, 0.019))
brass = material("Button brass", (0.684, 0.322, 0.079))
brass.metallic = 0.46
brass.roughness = 0.33
stitch = material("Black stitch", (0.009, 0.004, 0.002))
tow = [m.chestnut, m.silt, m.umber, m.rust, flax, m.mink, m.oxide]


def string(pts, rad, w, col, n=6, k=4):
    tube(lambda t: path(pts, t), lambda t: rad * (1 - 0.91 * t), w, col, n, k)


def fibre(q, d, w, col, rad):
    # Guard fibres wind around the heavier lengths of twisted tow.
    u = d.orthogonal().normalized()
    v = d.normalized().cross(u)
    phase = r(0, tau)
    bend = r(-0.46, 0.46)

    def point(t):
        return (
            q
            + d * t
            + (u * cos(phase + 5 * t) + v * sin(phase + 5 * t)) * rad * (0.8 + t)
            + Z * bend * d.length * t * t
        )

    tube(point, lambda t: rad * (1 - 0.952 * t), w, col, 5, 3)


def hide(t, v):
    d, z, x, h = profile(
        [
            (-0.651, 0.829, 0.041, 0.093),
            (-0.499, 0.85, 0.207, 0.229),
            (-0.255, 0.869, 0.185, 0.172),
            (-0.041, 0.805, 0.159, 0.158),
            (0.177, 0.782, 0.191, 0.233),
            (0.356, 0.776, 0.212, 0.269),
            (0.49, 0.771, 0.174, 0.198),
            (0.633, 0.741, 0.123, 0.144),
        ],
        t,
    )
    a = tau * v
    return (
        P(x * cos(a), d, z + h * sin(a)),
        mix("Root", "Nape", ease((t - 0.68) / 0.31)),
        uv(190 + 234 * t, 196 - 57 * sin(a) + 49 * t**4),
    )


grid(54, 44, hide, m.front)
for _ in range(1270):
    t = r(0.026, 0.97)
    a = r(0, tau)
    q, w, _ = hide(t, a / tau)
    fibre(
        q,
        P(0.044 * cos(a), -0.149, 0.058 * sin(a) - 0.068) * r(0.44, 1.23),
        w,
        pick(tow),
        r(0.003, 0.012),
    )
# Clumps of damp tow spill out behind the last strap.
state = m.rng.getstate()
for i in range(82):
    t = r(0.047, 0.188)
    a = r(-0.57, pi + 0.57)
    fall = r(0.041, 0.175)
    drag = r(0.111, 0.217)
    for j in range(6):
        q, w, _ = hide(t + r(-0.011, 0.011), (a + r(-0.071, 0.071)) / tau)
        fibre(
            q,
            P(0.091 * cos(a), -drag, 0.119 * sin(a) - fall) * r(0.72, 1.23),
            w,
            pick(tow),
            r(0.004, 0.009),
        )
m.rng.setstate(state)
# Salvaged lifting straps cross the back in four places, with loose yarn at the hems.
for i, (mid, col) in enumerate(
    [(0.226, red), (0.345, m.back), (0.569, red), (0.684, m.front)]
):

    def band(u, v):
        t = mid + 0.038 * (2 * u - 1) + 0.039 * sin(tau * v + i)
        q, w, _ = hide(t, v)
        return (
            q + P(cos(v * tau), 0, sin(v * tau)) * (0.027 + 0.011 * sin(pi * u)),
            w,
            uv(269 + u * 32, 199 + 33 * sin(tau * v)),
        )

    grid(9, 40, band, col)
    for u in (0.039, 0.963):
        tube(lambda t: band(u, t)[0], 0.004, lambda t: band(u, t)[1], m.umber, 48, 5)
        for j in range(21):
            q, w, _ = band(u, (j + 0.5) / 21)
            tube(
                lambda t: band(
                    u + (0.11 if u < 0.5 else -0.11) * t, (j + 0.16 + 0.52 * t) / 21
                )[0]
                + P(cos(tau * j / 21), 0, sin(tau * j / 21)) * 0.002,
                0.0025,
                w,
                flax,
                4,
                4,
            )
    for j in range(36):
        q, w, _ = band(0.04, j / 36)
        fibre(
            q,
            P(0.011, -0.067, -0.061) * r(0.4, 1.39),
            w,
            pick([flax, m.umber, red]),
            0.004,
        )
for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    for b, c, w, rad in [
        (a, k, group(n), 0.096 if fore else 0.152),
        (k, h, group(n + ".Lower"), 0.043 if fore else 0.066),
    ]:
        pts = (
            [b, c]
            if b == a
            else [b, b.lerp(c, 0.57) + P(0, -0.07 if fore else -0.109, 0.013), c]
        )
        tube(
            lambda t: path(pts, t),
            lambda t: rad * (1 + 0.146 * sin(t * pi) - 0.599 * t),
            w,
            m.front,
            16,
            12,
            lambda u, v: uv(224 + 21 * cos(v * tau), 251 + 132 * u),
        )
        oval(b, X * rad, Y * rad, Z * rad, m.back, w, 14, 11, uv(284, 261))
        for i in range(13):
            angle = i * tau / 13

            def strand(t):
                v = angle + 4.6 * t
                return path(pts, t) + (X * cos(v) + Y * sin(v)) * rad * (
                    0.933 - 0.55 * t
                )

            tube(strand, lambda t: rad * (0.107 - 0.045 * t), w, pick(tow), 13, 4)
            for _ in range(6):
                q = strand(r(0.03, 0.88 if b == a else 0.588))
                fibre(
                    q,
                    P(0.029 * cos(angle), -0.051, -0.092 if b == a else -0.034)
                    * r(0.5, 1.27),
                    w,
                    pick(tow),
                    0.004,
                )
    w = group(n + ".Foot")
    oval(
        h + P(0, 0.049, -0.018),
        X * 0.061,
        Y * 0.098,
        Z * 0.051,
        m.front,
        w,
        18,
        12,
        uv(437, 488),
    )
    for j in range(4):
        q = h + P((j - 1.5) * 0.029, 0.119 - 0.016 * abs(j - 1.5), -0.043)
        oval(q, X * 0.021, Y * 0.053, Z * 0.033, m.umber, w)
        string(
            [q + P(0, 0.029, 0.022), q + P(0, 0.059, 0.012), q + P(0, 0.068, -0.022)],
            0.011,
            w,
            m.charcoal,
        )


def brush(t):
    i = min(7, int(t * 8))
    return mix(f"Brush.{i}", f"Brush.{min(i+1,7)}", ease(t * 8 - i))


tube(
    lambda t: path(tail, t),
    lambda t: 0.053 + 0.032 * sin(t * pi),
    brush,
    m.front,
    42,
    16,
    lambda t, v: uv(176 - 91 * t + 22 * cos(tau * v), 223 + 194 * t),
)
for i in range(22):

    def cord(t):
        a = i * tau / 22 + 4 * t
        return path(tail, t) + (0.047 + 0.058 * sin(pi * t)) * (cos(a) * X + sin(a) * Y)

    tube(cord, 0.011, brush, pick(tow + [red]), 28, 6)
    for j in range(27):
        t = r(0.061, 0.976)
        a = i * tau / 22 + 4 * t
        fibre(
            cord(t),
            P(-0.112 + 0.086 * cos(a), 0.081 * sin(a), -0.113)
            * (1 - 0.54 * t**3)
            * r(0.65, 1.25),
            brush(t),
            pick(tow + [flax]),
            r(0.004, 0.015),
        )


def snout(t, v):
    d, z, x, h = profile(
        [
            (0.541, 0.732, 0.074, 0.082),
            (0.642, 0.733, 0.191, 0.16),
            (0.749, 0.705, 0.178, 0.144),
            (0.825, 0.668, 0.135, 0.091),
            (0.912, 0.618, 0.062, 0.056),
            (0.991, 0.596, 0.034, 0.038),
        ],
        t,
    )
    a = v * tau
    return (
        P(x * cos(a), d, z + h * sin(a)),
        head,
        uv(447 + 37 * cos(a), 281 + 86 * t - 24 * sin(a)),
    )


grid(48, 40, snout, m.front)
for i in range(706):
    t = r(0.02, 0.717)
    a = r(0, tau)
    q, w, _ = snout(t, a / tau)
    if 0.273 < t < 0.67 and sin(a) > 0.015:
        continue
    fibre(
        q,
        P(0.109 * cos(a), -0.103, 0.079 * sin(a)) * r(0.43, 1.39),
        w,
        pick(tow),
        r(0.003, 0.009),
    )
oval(P(0, 0.866, 0.568), X * 0.064, Y * 0.117, Z * 0.036, m.umber, group("Jaw"))
oval(P(0, 0.995, 0.599), X * 0.041, Y * 0.026, Z * 0.029, m.jet, head)
for s in sides:
    ear = group(f"Ear.{s}")

    def shell(t, v):
        a = v * tau
        return (
            P(
                s * (0.099 + 0.129 * t) + 0.087 * (1 - 0.959 * t) * cos(a),
                0.671
                - 0.091 * t
                + 0.026 * sin(a) * (1 - t)
                + 0.044 * cos(a) ** 2 * (1 - t),
                0.768 + 0.327 * t,
            ),
            ear,
            uv(451 + s * (46 + 24 * t) + 24 * cos(a), 298 - 105 * t),
        )

    grid(22, 18, shell, m.front, True)
    for j in range(61):
        t = r(0.037, 0.91)
        q = shell(t, r(0.59, 0.998))[0]
        fibre(q, P(0.037 * s, -0.016, 0.074) * r(0.37, 1.4), ear, pick(tow), 0.005)
    center = P(0.092 * s, 0.846, 0.711)
    for d, rad, col in [
        (-0.016, 0.068, m.seal),
        (0, 0.054, m.oxide),
        (0.009, 0.045, brass),
    ]:
        oval(center - Y * d, X * rad, Y * 0.014, Z * rad, col, head, 32, 12)
    tube(
        lambda t: center + P(0.048 * cos(t * tau), 0.013, 0.048 * sin(t * tau)),
        0.004,
        head,
        m.gold,
        34,
        6,
    )
    for x in (-1, 1):
        for z in (-1, 1):
            oval(
                center + P(0.014 * x, 0.023, 0.014 * z),
                X * 0.007,
                Y * 0.003,
                Z * 0.007,
                stitch,
                head,
            )
        tube(
            lambda t: center
            + P(
                0.014 * (2 * t - 1),
                0.025 + 0.003 * sin(pi * t),
                0.014 * (2 * t - 1) * x,
            ),
            0.004,
            head,
            stitch,
            6,
            5,
        )
    w = group(f"Brow.{s}")
    for i in range(49):
        q = center + P(r(-0.074, 0.074), -0.021, 0.065 + r(0, 0.027))
        fibre(
            q, P(s * 0.061, 0.045, 0.051) * r(0.45, 1.11), w, pick(tow), r(0.004, 0.008)
        )
    for i in range(7):
        q = P(0.051 * s, 0.913, 0.615 + r(-0.022, 0.022))
        string(
            [
                q,
                q + P(0.085 * s, 0.013, 0.017),
                q + P(s * r(0.123, 0.222), -0.047, r(-0.079, 0.037)),
            ],
            0.0016,
            head,
            pick([flax, m.mink]),
        )
    for i in range(3):
        q = P(0.046 * s, 0.868 + 0.023 * i, 0.585 - 0.006 * i)
        string(
            [q, q - Z * 0.029 + Y * 0.003, q - Z * 0.039 + Y * 0.014],
            0.008,
            head,
            m.ivory,
        )
m.finish("Patches of tow")


def pose(name, t, p, key, beat):
    def leap(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    f = t * 72
    crouch = leap(2, 18, 27, 34)
    snap = leap(29, 39, 42, 70)
    arc = max(0, 1 - ((f - 38) / 8) ** 2) if name == "Attack" else 0
    hit = beat("Hit", 0.01, 0.266, 0.342, 0.987)
    howl = beat("Victory", 0.12, 0.405, 0.622, 0.98)
    fall = beat("Yield", 0.03, 0.918)
    run = float(name == "Move")
    shift = P(
        0.017 * sin(p),
        1.026 * snap - 0.064 * crouch - 0.064 * hit,
        -0.041
        + 0.018 * sin(2 * p)
        - 0.093 * crouch
        + 0.343 * arc
        - 0.079 * hit
        - 0.169 * fall,
    )
    key("Root", Q(), shift)
    key(
        "Nape",
        Q(X, 0.09 * sin(p) + 0.47 * crouch - 0.334 * arc - 0.78 * howl + 0.39 * fall),
    )
    key(
        "Head",
        Q(Z, 0.151 * sin(2 * p) * (1 - snap) + 0.45 * hit)
        @ Q(X, 0.58 * crouch + 0.193 * arc - 0.16 * howl + 0.266 * fall),
    )
    key(
        "Jaw",
        Q(X, 0.075 * cos(p) + 0.562 * leap(26, 33, 36, 39) + 0.41 * howl + 0.193 * hit),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (0.082 * sin(2 * p + s) + 0.412 * crouch + 0.275 * hit + 0.48 * fall),
            ),
        )
        key(f"Brow.{s}", Q(X, 0.12 * sin(p * 2) + 1.39 * crouch + 0.83 * fall))
    for n in legs:
        fore = n.startswith("Fore")
        side = (1 if n.endswith(".1") else -1) * (1 if fore else -1)
        step = 0.162 * run * side * cos(p)
        lift = 0.181 * run * max(0, side * sin(p)) ** 2
        first = 47 if side > 0 else 52
        for j in (first, first + 10):
            step += 0.51 * leap(30, 39, j, j + 5)
            lift += 0.175 * leap(j, j + 2, j + 3, j + 5)
        lift += arc * (0.536 if fore else 0.428)
        step += arc * (0.317 if fore else -0.337)
        plant(legs, key, n, P(0, step, lift) - shift)
    for i in range(8):
        flick = leap(16 + 0.57 * i, 19 + 0.57 * i, 20 + 0.57 * i, 23 + 0.57 * i) - leap(
            21 + 0.57 * i, 24 + 0.57 * i, 25 + 0.57 * i, 29 + 0.57 * i
        )
        key(
            f"Brush.{i}",
            Q(Z, 0.083 * sin(2 * p - 0.515 * i) + 0.145 * flick + 0.092 * arc)
            @ Q(
                X,
                0.024 * run * sin(p - 0.336 * i)
                + (0.127 * run if i == 0 else 0)
                + (
                    0.661 * crouch + 0.588 * fall + 0.196 * hit + 0.24 * howl
                    if not i
                    else 0
                ),
            ),
        )


bake(m.rig, (104, 34, 72, 19, 80, 60), pose)
