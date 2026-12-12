"""Chainclaw Lobster. Run on the restored Gloamharbor blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("chainclaw_lobster", 29, 31253)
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
root = P(0, 0, 0.818)
head = P(0, 0.394, 0.824)
quay.root_at(root, head)
tail = [
    P(0, -0.171, 0.937),
    P(0, -0.398, 1.022),
    P(0.018, -0.609, 1.044),
    P(0.039, -0.835, 1.012),
    P(0.057, -1.037, 0.911),
    P(0.086, -1.208, 0.773),
    P(0.099, -1.326, 0.598),
    P(0.133, -1.459, 0.273),
]
for j, (p, q) in enumerate(zip(tail, tail[1:])):
    joint(f"Plate.{j}", p, q, f"Plate.{j-1}" if j else "Root")
limbs = {}
claws = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    for j in range(4):
        n = f"Leg.{s}.{j}"
        a = A(0.208, 0.269 - 0.193 * j, 0.811)
        k = A(0.608 + 0.088 * sin(j), 0.177 - 0.302 * j, 0.784 - 0.05 * j)
        h = A(0.823 + 0.096 * sin(j), 0.244 - 0.416 * j, 0.371 - 0.036 * j)
        q = A(0.926 + 0.047 * sin(j), 0.274 - 0.478 * j, 0)
        limbs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Tibia", k, h, n)
        joint(n + ".Tip", h, q, n + ".Tibia")
    a = A(0.231, 0.281, 0.764)
    k = A(0.494, 0.564, 0.818)
    h = A(0.647, 0.938, 0.571)
    q = A(0.287, 1.427, 0.104)
    claws[s] = a, k, h, q
    n = f"Chela.{s}"
    joint(n, a, k, "Root")
    joint(n + ".Carpus", k, h, n)
    joint(n + ".Loop", h, q, n + ".Carpus")
    joint(n + ".Thumb", h + P(0, 0.019, -0.037), q, n + ".Loop")
    c = A(0.112, 0.659, 0.861)
    joint(f"Eye.{s}", c, c + F * 0.059, "Head")
    c = A(0.037, 0.606, 0.957)
    for j, d in enumerate(
        [A(0.293, 0.164, 0.189), A(0.339, 0.086, -0.004), A(0.281, 0.071, -0.263)]
    ):
        joint(f"Whip.{s}.{j}", c, c + d, f"Whip.{s}.{j-1}" if j else "Head")
        c += d
    c = A(0.063, 0.625, 0.731)
    joint(f"Barb.{s}", c, c + F * 0.121 - Z * 0.214, "Head")
quay.sculpt()
navy = material("Cured blue", (0.024, 0.029, 0.054))
blue = material("Night enamel", (0.043, 0.057, 0.094))
scarlet = material("Cray red", (0.161, 0.034, 0.023))
bistre = material("Pitted steel", (0.112, 0.096, 0.076))
for m in [navy, blue, scarlet, bistre]:
    m.roughness = 0.368
    m.metallic = 0.203
# Each enamel course has a deep scalloped lip and a central spine.
for j, (p, q) in enumerate(zip(tail, tail[1:])):
    w = group(f"Plate.{j}")
    d = (q - p).normalized()
    out = d.cross(R).normalized()
    width = 0.334 - 0.018 * j
    if j == 6:
        for i in range(7):
            u = (i - 3) / 3

            def fan(t, v):
                a = tau * v
                r = (0.025 + 0.076 * sin(pi * t * 0.86)) * (1 - t**8)
                ray = (q - p) * t * (1 - 0.137 * abs(u)) + R * (u * 0.296 * t)
                c = p + ray + out * (0.039 * sin(pi * t) + 0.034 * u * u)
                return (
                    c + r * (R * cos(a) + out * sin(a) * 0.387),
                    w,
                    uv(309 + 122 * u * t + 34 * cos(a), 392 + 131 * t),
                )

            grid(21, 14, fan, back)
            tube(lambda t: fan(t, 0.25)[0], 0.008, w, bronze, 19, 4)
            for k in (0.091, 0.411):
                tube(lambda t: fan(t, k)[0], 0.0038, w, slate, 15, 4)
        continue

    def section(t, v):
        a = tau * v
        end = 0.047 * cos(3 * a) + 0.028 * abs(cos(a)) ** 7
        c = p.lerp(q, t * 1.311 - 0.214) + d * end * t
        m = width * (0.859 + 0.146 * sin(0.493 + t * 2.27) + 0.041 * cos(9 * a) * t)
        return (
            c + m * (sin(a) * R + 0.776 * cos(a) * out),
            w,
            uv(313 + 94 * sin(a), 93 + j * 58 + 79 * t - 23 * cos(a)),
        )

    oval(p, R * width * 0.823, d * 0.213, out * width * 0.68, navy, w)
    grid(22, 42, section, back)
    for v in (0.049, 0.946, 1):
        tube(
            lambda t: section(v, t)[0],
            0.012 if v == 1 else 0.006,
            w,
            bronze if v == 1 else navy,
            41,
            5,
        )
    for i in range(10):
        v = (i + 0.1) / 10
        a = section(0.876, v)[0]
        thorn(a, d * 0.071 + (a - q).normalized() * 0.048, 0.025, w, slate)
        bead(a, 0.021, w, bronze)
    for i in range(48):
        t, v = rng.random(), rng.random()
        a = section(t, v)[0]
        bead(
            a, rng.uniform(0.003, 0.013), w, rng.choice([blue, navy, bronze, chestnut])
        )
    for v in (-0.109, 0, 0.109):
        tube(lambda t: section(t, v)[0], 0.01, w, iron, 16, 4)
# A high brow of iron scales shelters two separate eye stalks.
oval(
    root + Z * 0.049, R * 0.352, F * 0.484, Z * 0.307, front, body, 32, 23, uv(341, 198)
)


def shell(t, v):
    a = tau * v
    size = 0.302 + 0.069 * sin(t * pi) - 0.033 * t + 0.013 * cos(a * 9)
    c = P(0, -0.191 + 0.734 * t, 0.94 - 0.097 * t)
    return (
        c + size * (R * sin(a) + Z * 0.812 * cos(a)) + F * (0.018 * cos(11 * a) * t),
        body,
        uv(358 + 92 * sin(a) - 47 * t, 182 - 72 * cos(a) + 47 * t),
    )


grid(31, 52, shell, front)
for t in (0.047, 0.953, 0.992):
    tube(lambda v: shell(t, v)[0], 0.009, body, iron if t < 0.967 else bronze, 52)
for i in range(175):
    t, v = rng.random(), rng.random()
    c = shell(t, v)[0]
    bead(c, rng.uniform(0.004, 0.018), body, rng.choice([slate, honey, umber, blue]))
    if i % 6 == 0:
        thorn(
            c,
            F * 0.031 + (R * sin(tau * v) + Z * cos(tau * v)) * 0.069,
            0.031,
            body,
            rng.choice([navy, iron, rust]),
        )


def limb(p, q, r, w, tip=False, arm=False):
    d = q - p
    x = d.orthogonal().normalized()
    y = d.cross(x).normalized()

    def shell(t, v):
        a = tau * v
        rad = r * (
            (1 - t) ** 0.691
            if tip
            else (0.941 + 0.093 * sin(4 * t) + 0.031 * cos(t * 31))
        )
        e = x * cos(a) + y * sin(a)
        return (
            p.lerp(q, t)
            + e * rad * (0.953 + 0.081 * cos(a * 5))
            + x * 0.024 * sin(pi * t),
            w,
            uv(
                (179 if arm else 455) + 24 * cos(a),
                (201 if arm else 216) + 116 * t + 12 * sin(a),
            ),
        )

    grid(19, 16, shell, front if arm else scarlet)
    for t in (0.059, 0.174, 0.817):
        tube(lambda v: shell(t, v)[0], r * 0.061, w, bronze if arm else oxide, 17, 5)
    for j in range(9 if arm else 4):
        t = 0.267 + 0.24 * cos(j)
        c = shell(t, j * 0.391)[0]
        thorn(
            c,
            (c - p.lerp(q, t)) * 0.671 - d * 0.122,
            0.221 * r,
            w,
            oxide if j % 2 else bronze,
        )
        bead(c, 0.183 * r, w, rust)
    oval(p, X * r * 1.03, Y * r * 1.044, Z * r * 1.031, front, w, 13, 8, uv(230, 278))


for n, (a, k, h, q) in limbs.items():
    limb(a, k, 0.053, group(n))
    limb(k, h, 0.039, group(n + ".Tibia"))
    limb(h, q, 0.031, group(n + ".Tip"), True)
for s, (a, k, h, q) in claws.items():
    n = f"Chela.{s}"
    side = R * s
    limb(a, k, 0.139, group(n), arm=True)
    limb(k, h, 0.157, group(n + ".Carpus"), arm=True)
    # The rings on the fixed claw run back to twin hasps on the carpus.
    for thumb in (False, True):
        w = group(n + (".Thumb" if thumb else ".Loop"))
        line = (
            [
                h,
                h + P(-s * 0.124, 0.043, -0.159),
                q + P(0.041 * s, -0.239, 0.204),
                q + P(0.012 * s, -0.067, 0.049),
            ]
            if thumb
            else [
                h,
                h + P(s * 0.041, 0.206, -0.148),
                q + P(0.237 * s, -0.039, 0.042),
                q,
            ]
        )

        def plate(t, v):
            d = (path(line, t + 0.001) - path(line, t - 0.001)).normalized()
            x = d.cross(Z).normalized()
            y = d.cross(x).normalized()
            r = (0.122 if thumb else 0.167) * (1 - t) ** 0.752
            m = 0.88 + 0.133 * cos(t * 22) + 0.033 * sin(v * tau * 8)
            return (
                path(line, t) + r * m * (x * cos(v * tau) + y * sin(v * tau)),
                w,
                uv(
                    (198 if thumb else 414) + 33 * sin(v * tau),
                    301 + 137 * t + 24 * cos(v * tau),
                ),
            )

        grid(41, 24, plate, front)
        for j in range(8):
            t = 0.116 + j * 0.097
            c = path(line, t)
            d = (path(line, t + 0.007) - path(line, t - 0.007)).normalized()
            out = (q - h).cross(Z).normalized() * s * (1 if thumb else -1)
            r = (0.116 if thumb else 0.158) * (1 - t) ** 0.824
            thorn(
                c + out * r * 0.746,
                out * r * 0.861 - d * 0.016,
                0.036 * (1 - t),
                w,
                bronze if j % 2 else iron,
            )
            c = plate(t, 0.31)[0]
            bead(c, r * 0.147, w, bronze)
            thorn(c, (c - path(line, t)) * 0.48 - d * r * 0.288, r * 0.187, w, iron)
        for v in (0.05, 0.461, 0.747):
            tube(
                lambda u: plate(0.883 * u, v)[0],
                lambda t: 0.007 - 0.005 * t,
                w,
                oxide,
                22,
                5,
            )
        if not thumb:
            for j in (-1, 1):

                def seam(t):
                    c = path(line, t)
                    d = (path(line, t + 0.004) - path(line, t - 0.004)).normalized()
                    axis = d.cross(Z).normalized()
                    out = d.cross(axis)
                    return c + (0.177 - 0.157 * t) * (axis * 0.43 * j - out)

                lash(seam, w, 0.078)
                bead(seam(0.016), 0.056, w, iron)
                bead(seam(0.956), 0.023, w, bronze)
            for v in (0.114, 0.214):
                tube(
                    lambda u: plate(v, u)[0],
                    0.017,
                    w,
                    bronze if v > 0.2 else iron,
                    24,
                    6,
                )
    lash(lambda t: k.lerp(h, t) + side * 0.164, group(n + ".Carpus"), 0.082)
    lash(lambda t: a.lerp(k, t) + Z * 0.137, group(n), 0.082)
oval(
    head + F * 0.089,
    R * 0.248,
    F * 0.227,
    Z * 0.201,
    front,
    skull,
    31,
    20,
    uv(328, 219),
)
oval(head + F * 0.225 - Z * 0.074, R * 0.114, F * 0.073, Z * 0.074, ink, skull)
for s in sides:
    side = R * s
    e = P(0.112 * s, 0.659, 0.861)
    w = group(f"Eye.{s}")
    out = (side * 0.491 + F + 0.266 * Z).normalized()
    x = out.cross(Z).normalized()
    y = out.cross(x)
    oval(e, x * 0.062, y * 0.06, out * 0.061, bronze, w, 15, 10)
    for depth, r, m in [
        (0.021, 0.061, oxide),
        (0.039, 0.057, iron),
        (0.057, 0.047, bronze),
    ]:
        tube(
            lambda u: e + out * depth + r * (x * cos(tau * u) + y * sin(tau * u)),
            0.008,
            w,
            m,
            21,
            6,
        )
    oval(e + out * 0.064, x * 0.043, y * 0.041, out * 0.043, jet, w, 21, 13)
    bead(e + out * 0.104 + Z * 0.011, 0.008, w, shine)
    for j in range(5):
        c = e + Z * 0.059 + side * 0.023 * j - F * 0.036 * j
        thorn(c, F * 0.047 + Z * (0.056 + j * 0.009), 0.021, skull, slate)
    c = P(0.037 * s, 0.606, 0.957)
    for j, d in enumerate(
        [
            P(0.293 * s, 0.164, 0.189),
            P(0.339 * s, 0.086, -0.004),
            P(0.281 * s, 0.071, -0.263),
        ]
    ):
        w = group(f"Whip.{s}.{j}")
        radius = [0.023, 0.013, 0.009, 0.002]

        def whip(t):
            return c + d * t + Z * (0.017 + 0.011 * j) * sin(pi * t)

        tube(whip, lambda t: radius[j] * (1 - t) + radius[j + 1] * t, w, scarlet, 24, 8)
        for i in range(11):
            bead(
                whip(i / 12),
                1.14 * (radius[j] + (radius[j + 1] - radius[j]) * i / 12),
                w,
                oxide if i % 2 else scarlet,
            )
        c += d
    w = group(f"Barb.{s}")
    for i in range(4):
        p = P(s * (0.029 + 0.039 * i), 0.664 - 0.019 * i, 0.761)
        d = P(s * (0.044 + 0.028 * i), 0.252 - 0.014 * i, -0.303 + 0.039 * i)
        bead(p, 0.041, w, scarlet)
        tube(
            lambda t: p + t * d + F * 0.104 * sin(t * pi),
            lambda t: (0.031 - 0.0061 * i) * (1 - 0.964 * t),
            w,
            scarlet if i < 2 else iron,
            18,
            7,
        )
        for j in range(6):
            t = 0.129 + 0.105 * j
            c = p + d * t + F * 0.104 * sin(t * pi)
            thorn(c, -Z * 0.032 + F * 0.019, 0.009, w, bronze)
for s in sides:
    socket = P(s * 0.037, 0.606, 0.957)
    bead(socket, 0.041, skull, iron)
    bead(socket + Z * 0.015, 0.029, skull, bronze)
    for j in range(4):
        c = P(s * (0.034 + 0.026 * j), 0.693 - 0.006 * j, 0.799 - 0.008 * j)
        thorn(c, F * 0.041 - Z * 0.013, 0.016, skull, iron)
        bead(c, 0.013, skull, bronze)
    for i in range(24):
        a = tau * i / 24
        c = P(
            s * (0.122 + 0.071 * cos(a)), 0.651 - 0.031 * cos(a), 0.864 + 0.062 * sin(a)
        )
        bead(c, 0.009, skull, bronze if i % 3 else slate)
quay.finish("Chainclaw Lobster")
counts = (96, 30, 66, 18, 68, 56)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    gait = walk * sin(p)
    breathe = idle * sin(2 * p)
    sense = beat("Idle", 0.13, 0.274, 0.38, 0.568) - beat(
        "Idle", 0.557, 0.694, 0.732, 0.944
    )

    def snap(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    raiseup = snap(0, 13, 17, 26)
    lock = snap(9, 21, 32, 43)
    crouch = snap(20, 32, 34, 42)
    advance = snap(22, 37, 51, 64)
    fire = snap(33, 43, 43, 59)
    split = snap(36, 47, 49, 61)
    recover = snap(44, 52, 54, 65)
    hit = beat("Hit", 0, 0.213, 0.242, 0.583)
    brace = beat("Hit", 0.217, 0.531, 0.591, 0.97)
    parade = beat("Victory", 0.017, 0.204, 0.361, 0.567)
    rear = beat("Victory", 0.318, 0.526, 0.687, 0.96)
    dip = beat("Yield", 0, 0.196, 0.233, 0.51)
    fold = beat("Yield", 0.13, 0.481)
    collapse = beat("Yield", 0.508, 0.906)
    shift = P(
        0.047 * gait
        + 0.051 * sense
        - 0.034 * lock
        + 0.112 * hit
        - 0.094 * brace
        + 0.114 * dip
        + 0.069 * collapse,
        0.028 * breathe
        - 0.089 * crouch
        + 0.237 * fire
        + 0.053 * recover
        - 0.126 * hit
        + 0.082 * brace
        - 0.098 * rear
        - 0.081 * fold,
        -0.031 * gait * gait
        + 0.039 * raiseup
        - 0.117 * crouch
        + 0.035 * fire
        - 0.093 * recover
        + 0.051 * hit
        - 0.143 * brace
        + 0.109 * rear
        - 0.136 * dip
        - 0.183 * fold
        - 0.197 * collapse,
    )
    rot = (
        Q(
            Z,
            0.092 * gait
            + 0.049 * sense
            + 0.128 * lock
            - 0.072 * recover
            + 0.281 * hit
            - 0.247 * brace
            + 0.116 * parade * sin(5 * p)
            - 0.199 * fold,
        )
        @ Q(
            R,
            0.036 * breathe
            - 0.094 * raiseup
            + 0.118 * crouch
            + 0.051 * fire
            + 0.139 * recover
            - 0.166 * hit
            + 0.144 * brace
            - 0.284 * rear
            + 0.126 * fold
            + 0.084 * collapse,
        )
        @ Q(
            F,
            0.051 * gait
            + 0.07 * raiseup
            - 0.149 * hit
            + 0.16 * parade * sin(4 * p)
            + 0.147 * fold,
        )
    )
    key("Root", rot, shift)
    key(
        "Head",
        Q(
            Z,
            0.138 * sense
            - 0.074 * gait
            + 0.127 * lock
            - 0.087 * recover
            - 0.264 * hit
            + 0.173 * parade * sin(6 * p)
            + 0.317 * dip,
        )
        @ Q(
            R,
            0.058 * breathe
            - 0.097 * lock
            - 0.168 * crouch
            + 0.067 * fire
            - 0.187 * rear
            - 0.113 * brace
            - 0.322 * collapse,
        ),
    )
    for i in range(7):
        follow = snap(2 * i + 4, 16 + 2 * i, 25 + i, 36 + i)
        rush = snap(28 + i, 39 + i, 41 + i, 53 + i)
        key(
            f"Plate.{i}",
            Q(
                Z,
                0.079 * wind * sin(p - 0.566 * i)
                + 0.058 * follow
                - 0.111 * rush
                + 0.049 * hit
                + 0.072 * parade * sin(4 * p - 0.6 * i)
                + 0.144 * fold,
            )
            @ Q(
                R,
                0.031 * wind * sin(2 * p - 0.811 * i)
                + 0.056 * follow
                + 0.053 * rush
                + 0.059 * hit
                + 0.042 * parade
                + (0.36 * rear if i == 0 else 0.036 * rear)
                + 0.059 * fold
                + 0.056 * collapse,
            ),
        )
    for s, (a, k, h, q) in claws.items():
        key(
            f"Eye.{s}",
            Q(Z, 0.119 * sense + 0.164 * s * lock - 0.117 * hit)
            @ Q(R, -0.113 * breathe + 0.166 * fire + 0.216 * brace + 0.308 * fold),
        )
        key(
            f"Barb.{s}",
            Q(
                Z,
                s
                * (
                    0.088 * wind * sin(p * 4 + 0.23 * s)
                    + 0.091 * lock
                    + 0.299 * fire
                    + 0.192 * brace
                    + 0.241 * rear
                    + 0.336 * fold
                ),
            )
            @ Q(
                R, 0.078 * breathe - 0.114 * recover - 0.183 * brace - 0.394 * collapse
            ),
        )
        for i in range(3):
            key(
                f"Whip.{s}.{i}",
                Q(
                    Z,
                    s
                    * (
                        0.124 * wind * sin(2 * p - 0.53 * i + s)
                        + 0.133 * lock
                        - 0.186 * crouch
                        + 0.282 * fire
                        - 0.163 * recover
                        + 0.112 * hit
                        + 0.157 * parade * sin(p * 5)
                        + 0.161 * fold
                    ),
                )
                @ Q(
                    R,
                    0.117 * wind * sin(p - 0.67 * i)
                    + 0.146 * lock
                    - 0.159 * fire
                    + 0.127 * recover
                    + 0.22 * hit
                    - 0.192 * rear
                    - 0.318 * collapse,
                ),
            )
        n = f"Chela.{s}"
        # Bring both chain tips together first. The wrists then rotate
        # away from one another as the hooked inner digits release.
        offset = P(
            s
            * (
                -0.109 * lock
                + 0.069 * split
                - 0.123 * recover
                + 0.093 * hit
                + 0.107 * brace
                + 0.098 * parade
                + 0.101 * fold
            ),
            0.051 * gait * s
            + 0.134 * lock
            - 0.123 * crouch
            + 0.046 * fire
            - 0.189 * recover
            - 0.13 * hit
            - 0.156 * rear
            - 0.209 * fold,
            0.027 * breathe
            + 0.036 * gait * s
            + 0.216 * raiseup
            + 0.291 * lock
            - 0.088 * crouch
            + 0.055 * fire
            + 0.147 * recover
            + 0.201 * hit
            + 0.069 * brace
            + 0.318 * parade
            + 0.541 * rear
            + 0.141 * dip
            + 0.088 * fold
            - 0.146 * collapse,
        )
        tilt = (
            0.027 * breathe
            + 0.027 * gait * s
            + 0.194 * raiseup
            + 0.149 * lock
            + 0.062 * crouch
            + 0.323 * fire
            + 0.12 * recover
            + 0.189 * hit
            + 0.133 * brace
            + 0.237 * parade
            + 0.653 * rear
            + 0.181 * fold
            + 0.059 * collapse
        )
        swing = (
            -0.214 * lock
            + 0.052 * fire
            + 0.206 * recover
            + 0.21 * hit
            + 0.16 * parade
            + 0.226 * fold
        )
        wrist = h + offset
        orient = (
            Q(Z, s * swing)
            @ Q(R, -tilt)
            @ Q(
                F, -s * (0.286 * raiseup + 0.143 * crouch + 0.238 * fire + 0.336 * rear)
            )
        )
        origin = root + shift + rot @ (a - root)
        left, right, extra = solve(a, k, h, origin, wrist, P(0.419 * s, -0.116, 1))
        key(n, rot.inverted() @ left, rot.inverted() @ extra)
        key(n + ".Carpus", left.inverted() @ right)
        key(n + ".Loop", right.inverted() @ orient)
        spread = (
            0.064 * idle * (1 - cos(p * 3))
            + 0.051 * walk
            + 0.244 * raiseup
            + 0.842 * split
            + 0.218 * hit
            + 0.206 * brace
            + 0.262 * parade * (1 - cos(4 * p))
            + 0.442 * rear
            + 0.196 * dip
        )
        key(n + ".Thumb", Q(Z, -s * spread))
    for n, (a, k, h, q) in limbs.items():
        _, s, j = n.split(".")
        s = int(s)
        j = int(j)
        phase = s * (-1 if j % 2 else 1)
        cycle = p - 0.217 * j
        up = walk * max(0, sin(cycle) * phase) ** 2
        stride = advance if phase > 0 else 0
        tap = parade * (1 - cos(5 * p)) * 0.5 if phase < 0 else 0
        slump = fold if phase > 0 else collapse
        offset = P(
            0.028 * walk * sin(cycle) * phase - 0.171 * s * slump,
            -0.183 * walk * cos(cycle) * phase + 0.174 * stride,
            0.121 * up
            + 0.117 * 4 * stride * (1 - stride)
            + 0.131 * tap
            + 0.104 * 4 * slump * (1 - slump),
        )
        foot = Q(F, s * (0.143 * up + 0.318 * slump)) @ Q(
            R, 0.142 * up - 0.134 * stride
        )
        target = q + offset + foot @ (h - q)
        origin = root + shift + rot @ (a - root)
        axis = (h - a).normalized()
        normal = k - a - axis * (k - a).dot(axis)
        left, right, extra = solve(a, k, h, origin, target, normal)
        key(n, rot.inverted() @ left, rot.inverted() @ extra)
        key(n + ".Tibia", left.inverted() @ right)
        key(n + ".Tip", right.inverted() @ foot)


bake(rig, counts, pose)
