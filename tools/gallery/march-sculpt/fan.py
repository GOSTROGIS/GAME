"""Gravel Fan Moth. Grey flint, lichens and paired bone-white combs."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
import harbor_mesh as m
from harbor_mesh import P, grid, path, tube, oval, group, joint, material, uv, ease
from performance import bake, Q, X, Y, Z

m.begin("gravel_fan_moth", 0, 853, "The Graven Road")
r = m.rng.uniform
pick = m.rng.choice
sides = (-1, 1)
root = P(0, 0.178, 0.433)
head = P(0, 0.561, 0.482)
m.root_at(root, head)
F = -Y
joint("Abdomen", root, root - F * 0.81, "Root")
for s in sides:
    a = head + P(s * 0.058, 0.057, 0.086)
    joint(f"Antenna.{s}", a, a + P(s * 0.262, 0.146, 0.331), "Head")
    for j in range(2):
        a = P(0.115 * s, 0.369 - 0.23 * j, 0.531 - 0.072 * j)
        joint(f"Fan.{s}.{j}", a, a + P(0.83 * s, -1.25, 0.25), "Root")
    for j in range(3):
        a = P(s * 0.123, 0.392 - j * 0.21, 0.391)
        joint(f"Leg.{s}.{j}", a, a + P(0.31 * s, 0.37 - 0.36 * j, -0.36), "Root")
m.sculpt()
flint = material("Flint", (0.111, 0.085, 0.07))
lichen = material("Lichen", (0.316, 0.159, 0.034))
chalk = material("Chalk", (0.56, 0.503, 0.449))
pale = material("Ivory comb", (0.728, 0.639, 0.545))
cinder = material("Smoked glass", (0.028, 0.014, 0.009))
cinder.roughness = 0.121
patch = uv(294, 431)
for j in range(9):
    v = j / 9
    oval(
        root + P(0, -0.11 * j, -0.093 * v),
        X * (0.178 - 0.081 * v),
        F * 0.178,
        Z * (0.149 - 0.064 * v),
        m.back,
        group("Abdomen"),
        20,
        10,
        uv(356, 421),
    )
oval(root, X * 0.232, F * 0.366, Z * 0.203, m.front, group("Root"), 32, 20, patch)
oval(head, X * 0.164, F * 0.146, Z * 0.145, m.umber, group("Head"), 28, 18)
for i in range(1190):
    a = r(0, tau)
    d = r(-0.78, 0.427)
    h = 0.113 + 0.065 * ease((d + 0.45) / 0.46)
    o = root + P(h * cos(a), d, h * sin(a) - 0.041)
    delta = P(0.071 * cos(a), -r(0.071, 0.235), 0.069 * sin(a) - 0.066)
    w = group("Abdomen" if d < -0.08 else "Root")
    tube(
        lambda u: o + delta * u + Z * sin(u * pi) * 0.023,
        lambda u: 0.008 * (1 - 0.98 * u),
        w,
        pick([m.umber, m.mink, m.rust, flint, m.charcoal, m.silt]),
        4,
        3,
    )
for s in sides:
    w = group("Head")
    eye = head + P(s * 0.118, 0.088, 0.014)
    oval(eye, X * 0.081, F * 0.077, Z * 0.088, cinder, w, 24, 15)
    for i in range(100):
        a = r(-1.17, 1.17)
        b = r(-0.94, 0.94)
        pt = eye + P(
            0.081 * s * cos(a) * cos(b), 0.077 * sin(a) * cos(b), 0.088 * sin(b)
        )
        oval(
            pt, X * 0.006, F * 0.006, Z * 0.006, pick([m.jet, m.honey, cinder]), w, 6, 3
        )
    oval(eye + P(s * 0.048, 0.045, 0.059), X * 0.009, F * 0.009, Z * 0.009, m.shine, w)
    w = group(f"Antenna.{s}")

    def comb(t):
        return head + P(
            s * (0.058 + 0.308 * t**1.38 + 0.076 * t**7),
            0.057 + 0.192 * t,
            0.086 + 0.525 * t - 0.098 * t**3 - 0.061 * t**8,
        )

    tube(comb, lambda u: 0.014 - 0.0134 * u, w, pale, 25, 8)
    for j in range(46):
        t = 0.07 + 0.91 * j / 46
        for side in sides:
            length = (0.006 + 0.098 * sin(pi * t) ** 0.79) * side
            tube(
                lambda u: comb(t)
                + P(
                    s * length * u,
                    0.036 * u,
                    (0.056 + 0.011 * sin(j * 2.41)) * u * u * (1 - 0.73 * t**3)
                    - 0.64 * length * u,
                ),
                lambda u: 0.0031 * (1 - 0.9 * u),
                w,
                pale,
                6,
                4,
            )
    for j in range(3):
        w = group(f"Leg.{s}.{j}")
        A = P(s * 0.123, 0.392 - j * 0.21, 0.391)
        B = A + P(0.201 * s, 0.112 - 0.138 * j, 0.041)
        C = P((0.509 + 0.073 * j) * s, 0.758 - 0.534 * j, 0.043)
        D = C + P(0.092 * s, 0.144 - 0.105 * j, -0.031)
        for k, (a, b) in enumerate([(A, B), (B, C), (C, D)]):
            tube(
                lambda u: a.lerp(b, u),
                lambda u: (0.047 - 0.022 * u) * (1 - 0.36 * k),
                w,
                m.front,
                14,
                10,
                lambda u, v: uv(451 + 20 * v, 428 + 61 * u),
            )
            oval(
                b,
                X * 0.021,
                F * 0.023,
                Z * 0.021 if k < 2 else Z * 0.0116,
                m.charcoal,
                w,
            )
            for h in range(28):
                pt = a.lerp(b, r(0, 0.95))
                delta = P(r(-0.044, 0.044), r(-0.064, 0.064), r(0.018, 0.053))
                tube(
                    lambda u: pt + delta * u,
                    lambda u: 0.005 * (1 - 0.97 * u),
                    w,
                    pick([chalk, flint, m.umber]),
                    3,
                    3,
                )
    for j in range(2):
        w = group(f"Fan.{s}.{j}")

        def blade(u, v):
            x = 0.115 + u * (0.782 - 0.354 * j + 0.297 * v) + 0.022 * sin(pi * v) * u
            d = (
                0.369
                - 0.23 * j
                - u * (1.135 - 0.26 * j + 0.607 * v)
                + 0.018 * sin(v * 28) * u**4
            )
            z = (
                0.531
                - 0.072 * j
                + u * (0.81 - 0.362 * j - (1.088 - 0.301 * j) * v)
                + 0.064 * sin(pi * u)
                + 0.054 * sin(pi * v) * u
            )
            return P(s * x, d, z)

        def mark(u, v):
            return uv(466 - 172 * u - 232 * u * v, 369 - 278 * u + 355 * u * v)

        grid(44, 32, lambda u, v: (blade(u, v), w, mark(u, v)), m.front, s < 0)
        grid(
            44, 32, lambda u, v: (blade(u, v) - Z * 0.009, w, mark(u, v)), m.back, s > 0
        )
        for k in range(8):
            t = k / 7
            tube(
                lambda u: blade(u, t),
                lambda u: 0.013 - 0.009 * u,
                w,
                pick([flint, m.umber, m.mink]),
                26,
                6,
            )
        tube(lambda u: blade(1, u), 0.01, w, flint, 36, 6)
        # Clusters of shallow, irregular scales break the outer silhouette.
        for i in range(587 if j == 0 else 277):
            u = r(0.12, 1) ** 0.54
            v = r(0.006, 0.994)
            pt = blade(u, v)
            axis = (blade(u + 0.001, v) - pt).normalized()
            normal = axis.cross(blade(u, v + 0.001) - pt).normalized() * s
            if normal.x * s < 0:
                normal = -normal
            side = normal.cross(axis)
            rad = r(0.008, 0.046) * u
            q = r(0, tau)

            def shard(t, a):
                b = q + tau * a
                o = pt + normal * rad * (0.31 * t - 0.044)
                return (
                    o
                    + (axis * cos(b) + side * sin(b))
                    * (rad * (1 + 0.19 * cos(b * 3)) * (1 - t**4)),
                    w,
                    mark(u + 0.019 * cos(b), v + 0.021 * sin(b)),
                )

            grid(2, 6, shard, pick([m.front] * 9 + [lichen, chalk, m.charcoal]))
m.finish("The roadside fan")
counts = (88, 32, 74, 17, 76, 54)


def pose(name, t, p, key, beat):
    wake = beat("Attack", 0.04, 0.23, 0.39, 0.52)
    fly = beat("Attack", 0.28, 0.429, 0.702, 0.918)
    hit = beat("Hit", 0, 0.21, 0.28, 0.936)
    strike = beat("Attack", 0.403, 41 / 74, 41 / 74, 0.835)
    call = beat("Victory", 0.051, 0.31, 0.58, 0.94)
    move = float(name == "Move")
    fall = beat("Yield", 0.09, 0.842)
    air = fly + move + call
    wing = sin(7 * p) * air
    key(
        "Root",
        Q(X, 0.14 * strike - 0.105 * fly) @ Q(Z, 0.062 * move * sin(p)),
        P(
            0.112 * sin(p) * move,
            1.249 * strike - 0.138 * hit,
            0.793 * fly + 0.61 * move + 0.651 * call + 0.054 * wing,
        ),
    )
    key(
        "Head",
        Q(X, 0.077 * sin(p) + 0.46 * wake - 0.103 * strike - 0.23 * hit + 0.274 * fall),
    )
    key("Abdomen", Q(X, 0.053 * sin(2 * p) + 0.25 * air - 0.056 * hit - 0.061 * fall))
    for s in sides:
        key(
            f"Antenna.{s}",
            Q(
                X,
                -0.288
                - 0.093 * sin(p * 2)
                - 0.851 * wake
                + 0.53 * strike
                - 0.258 * hit
                + 1.034 * fall,
            )
            @ Q(Z, s * (0.127 * sin(3 * p + s) + 0.49 * wake)),
        )
        for j in range(2):
            key(
                f"Fan.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.029 * sin(p + s)
                        + 0.163 * wake
                        + 0.156 * hit
                        + 0.16 * fall
                        + (0.158 + 0.235 * sin(7 * p - 0.5 * j)) * air
                    ),
                )
                @ Q(Z, -s * ((0.924 - 0.32 * j) * air + 0.061 * wake - 0.096 * fall)),
            )
        for j in range(3):
            key(
                f"Leg.{s}.{j}",
                Q(X, air * (0.632 + 0.181 * cos(p * 3 + j + s)) + 0.164 * strike),
            )


bake(m.rig, counts, pose)
