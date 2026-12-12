"""Pulley Widow. Run on the restored Gloamharbor blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("pulley_widow", 37, 73404)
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
root = P(0, 0, 1.021)
head = P(0, 0.416, 0.966)
hub = P(0, -0.329, 1.424)
quay.root_at(root, head)
joint("Reel", hub, hub + R * 0.17, "Root")
joint("Spindle", P(0, -0.343, 0.986), P(0, -0.831, 0.814), "Root")
limbs = {}
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    for j in range(4):
        n = f"Leg.{s}.{j}"
        a = A(0.216, 0.291 - 0.172 * j, 0.996 - 0.039 * sin(j))
        k = A(0.758 + 0.166 * sin(j), 0.822 - 0.556 * j, 1.307 - 0.089 * sin(j * 2))
        h = A(1.055 + 0.146 * sin(j), 1.017 - 0.688 * j, 0.493 + 0.096 * sin(j * 2))
        q = A(1.125 + 0.161 * sin(j), 1.145 - 0.742 * j, 0)
        limbs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Tibia", k, h, n)
        joint(n + ".Tip", h, q, n + ".Tibia")
    c = A(0.163, 0.524, 0.904)
    joint(f"Palp.{s}", c, c + P(0.04 * s, 0.224, -0.139), "Head")
    c = A(0.055, 0.596, 0.916)
    joint(f"Fang.{s}", c, c + F * 0.103 - Z * 0.181, "Head")
    c = A(0.081, 0.613, 0.991)
    joint(f"Glass.{s}", c, c + F * 0.052, "Head")
guide = P(0, 0.762, 1.214)
weight = P(0, 0.886, 0.382)


def cord(u, start, end, bow):
    return start.lerp(end, u) + bow * sin(pi * u)


rest = [cord(j / 12, guide, weight, -F * 0.017) for j in range(13)]
for i, p in enumerate(rest):
    joint(f"Cord.{i}", p, p - Z * 0.07, "Root")
quay.sculpt()
hemp = material("Tarred hemp", (0.169, 0.087, 0.044))
oakum = material("Oakum", (0.266, 0.164, 0.083))
pitch = material("Black pitch", (0.038, 0.026, 0.019))
stain = material("Shipwright oak", (0.092, 0.038, 0.018))
orange = material("Fresh rust", (0.378, 0.123, 0.043))
brass = material("Smoked brass", (0.287, 0.147, 0.052))
dark = material("Cold iron", (0.042, 0.038, 0.041))
for m in (brass, dark, orange):
    m.metallic = 0.534
    m.roughness = 0.423


def rigging(a, b, r, w, twist=1, fray=False):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.cross(x).normalized()
    turns = min(6, max(1, d.length / (r * 3.714)))

    def strand(u, j):
        angle = tau * (turns * u * twist + j / 4)
        return cos(angle) * x + sin(angle) * y

    for j in range(4):

        def lay(t, v):
            direction = strand(t, j)
            across = direction.cross(d).normalized()
            p = a.lerp(b, t) + r * (
                direction * (0.497 + 0.436 * cos(v * tau))
                + across * 0.432 * sin(v * tau)
            )
            return p, w, (t, v)

        grid(int(turns * 9), 6, lay, [oakum, mink, hemp, chestnut][j])
        if fray:
            for i in range(3):
                c = rng.random()
                p = a.lerp(b, c) + r * 0.81 * strand(c, j)
                delta = strand(c, j) * 0.031 - Z * rng.uniform(0.057, 0.147)
                if p.z > 0.229:
                    tube(
                        lambda t: p + delta * t + F * 0.012 * sin(t * 11),
                        lambda t: 0.003 - 0.0026 * t,
                        w,
                        oakum,
                        7,
                        3,
                    )


def collar(c, axis, r, w, m=iron):
    d = axis.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    for j in (-1, 0, 1):
        tube(
            lambda t: c
            + d * (j * 0.29 * r)
            + (x * cos(t * tau) + y * sin(t * tau)) * r,
            0.152 * r,
            w,
            m if j else bronze,
            17,
            5,
        )


# Gummed iron tyres are held to two offset oak rims by paired rivets.
reel = group("Reel")


def radial(t):
    return F * cos(t * tau) + Z * sin(t * tau)


def rim(x, r, width, depth, w, m):
    def at(t, v):
        a = v * tau
        return (
            hub + R * (x + width * cos(a)) + radial(t) * (r + depth * sin(a)),
            w,
            uv(
                418 + 114 * cos(t * tau) + 16 * cos(a),
                147 - 103 * sin(t * tau) + 18 * sin(a),
            ),
        )

    grid(54, 8, at, m)


tube(lambda t: hub + R * (t - 0.5) * 0.798, 0.082, body, iron, 8, 21)
for s in sides:
    side = R * s
    c = hub + side * 0.268
    for j in range(8):
        d = radial(j / 8)
        x = d.cross(R)

        def spoke(t, v):
            b = v * tau + pi * 0.25
            return (
                c
                + d * (0.066 + 0.423 * t)
                + x * 0.054 * cos(b)
                + side * 0.057 * sin(b),
                reel,
                uv(418 + 18 * cos(b), 149 - 79 * t),
            )

        grid(11, 4, spoke, front)
        for k in (-1, 1):
            tube(
                lambda t: c + d * (0.089 + 0.395 * t) + x * 0.034 * k + side * 0.039,
                0.006,
                reel,
                bronze,
                5,
                4,
            )
        for r in (0.133, 0.417, 0.462):
            bead(c + d * r + side * 0.051, 0.016, reel, brass)
    rim(0.26 * s, 0.474, 0.062, 0.057, reel, front)
    for r in (0.417, 0.501):
        rim(0.313 * s, r, 0.021, 0.024, reel, iron)
        rim(0.322 * s, r - 0.016, 0.013, 0.011, reel, bronze)
    for j in range(36):
        d = radial(j / 36)
        bead(hub + side * 0.324 + d * 0.467, 0.017, reel, brass if j % 3 else dark)
        if j % 3 == 0:
            tube(
                lambda t: hub + side * 0.333 + d * (0.426 + 0.071 * t),
                0.009,
                reel,
                dark,
                4,
                5,
            )
    tube(lambda t: c + side * 0.081 * t, 0.126, reel, stain, 5, 21)
    for r in (0.141, 0.096):
        rim(0.341 * s, r, 0.021, 0.023, reel, brass)
    bead(hub + side * 0.387, 0.062, body, bronze)
    # The saddle stays fixed to the thorax while the rim rotates.
    d = P(0.234 * s, -0.161, 0.939)
    rigging(hub + side * 0.382, d, 0.048, body, s, True)
    collar(d, Z, 0.057, body)
for j in range(5):
    x = 0.08 * (j - 2)
    for i in range(3):

        def strand(t):
            a = t * tau * 26 + i * tau / 3
            return hub + R * (x + 0.017 * cos(a)) + radial(t) * (0.432 + 0.016 * sin(a))

        tube(strand, 0.022, reel, [hemp, oakum, mink][i], 143, 6)
# Constrained rope leaves a brass fairlead, passes in front of the
# mouth and terminates in a dense knot with iron ferrules.
rim(0.006, 0.391, 0.194, 0.032, reel, pitch)
rigging(P(0, 0.082, 1.497), guide, 0.033, body)
collar(guide, Z, 0.059, body, brass)
for s in sides:
    tube(
        lambda t: guide.lerp(P(0.169 * s, 0.481, 1.069), t) + Z * 0.063 * sin(pi * t),
        0.016,
        body,
        bronze,
    )


def ropeweights(t):
    i = min(11, int(t * 12))
    return mix(f"Cord.{i}", f"Cord.{i+1}", 12 * t - i)


for i in range(3):
    tube(
        lambda t: cord(t, guide, weight, -F * 0.017)
        + 0.016
        * (cos(14 * t * tau + i * tau / 3) * R + sin(14 * t * tau + i * tau / 3) * F),
        0.016,
        ropeweights,
        [oakum, mink, hemp][i],
        147,
        6,
    )
w = group("Cord.12")
bead(weight, 0.096, w, pitch)
for j in range(3):
    q = Q(Z, j * pi / 3)
    for i in (-1, 0, 1):
        tube(
            lambda t: weight
            + q
            @ (R * (0.029 * i) + Z * 0.109 * cos(t * tau) + F * 0.103 * sin(t * tau)),
            0.019,
            w,
            [oakum, hemp, mink][j],
            25,
            6,
        )
collar(weight + Z * 0.107, Z, 0.047, w, brass)
for n, (a, k, h, q) in limbs.items():
    w = group(n)
    rigging(a, k, 0.058, w, 1, True)
    collar(a, (k - a), 0.072, w, bronze)
    collar(a.lerp(k, 0.19), k - a, 0.064, w, hemp)
    w = group(n + ".Tibia")
    rigging(k, h, 0.054, w, -1, True)
    collar(k, (k - h), 0.081, w, hemp)
    collar(k.lerp(h, 0.14), k - h, 0.062, w, pitch)
    collar(k.lerp(h, 0.81), k - h, 0.053, w, iron)
    w = group(n + ".Tip")
    rigging(h, h.lerp(q, 0.664), 0.035, w, 1, True)
    collar(h, q - h, 0.059, w, hemp)
    collar(h.lerp(q, 0.643), q - h, 0.033, w, iron)
    tube(
        lambda t: h.lerp(q, 0.574 + 0.426 * t),
        lambda t: 0.029 * (1 - t) ** 0.67,
        w,
        dark,
    )
oval(root, R * 0.327, F * 0.464, Z * 0.277, front, body, 31, 19, uv(334, 223))
spindle = group("Spindle")
for j in range(7):
    x = 0.265 - 0.033 * j
    c = P(0, -0.347 - 0.081 * j, 1.019 - 0.043 * j)
    oval(c, R * x, F * 0.171, Z * x, back, spindle, 23, 15, uv(282, 276 + 18 * j))
    tube(
        lambda t: c - F * 0.061 + (R * cos(t * tau) + Z * sin(t * tau)) * x,
        0.014,
        spindle,
        iron,
        29,
        6,
    )
    for k in range(9):
        d = R * cos(tau * k / 9) + Z * sin(tau * k / 9)
        bead(c - F * 0.057 + d * x, 0.018, spindle, bronze)
        thorn(c + d * x, -F * 0.052 + d * 0.037, 0.021, spindle, chestnut)
oval(
    head + F * 0.036,
    R * 0.238,
    F * 0.197,
    Z * 0.198,
    front,
    skull,
    27,
    21,
    uv(347, 243),
)
for j in range(4):
    c = P(0, 0.156 + 0.071 * j, 1.091 - 0.022 * j)

    def scale(t, v):
        d = R * cos(pi * v) + Z * sin(pi * v)
        return (
            c + F * 0.117 * t + d * (0.259 - 0.021 * j + 0.011 * sin(7 * pi * v)),
            skull,
            uv(312 + 37 * cos(v * pi), 183 + 16 * j + 12 * t - 26 * sin(v * pi)),
        )

    grid(6, 27, scale, front)
    tube(lambda v: scale(1, v)[0], 0.009, skull, bronze, 27, 5)
    for i in range(9):
        bead(scale(0.71, (0.5 + i) / 9)[0], 0.013, skull, bronze if i % 2 else iron)
oval(head + F * 0.173 - Z * 0.055, R * 0.116, F * 0.036, Z * 0.092, pitch, skull)
for s in sides:
    side = R * s
    for i, (x, d, z, r) in enumerate(
        [
            (0.082, 0.617, 0.993, 0.044),
            (0.169, 0.567, 1.041, 0.028),
            (0.191, 0.554, 0.972, 0.022),
            (0.048, 0.605, 1.067, 0.021),
        ]
    ):
        c = P(s * x, d, z)
        w = group(f"Glass.{s}") if not i else skull
        axis = (F + side * x * 3.682 + Z * 0.247).normalized()
        lateral = Z.cross(axis).normalized()
        up = axis.cross(lateral)
        oval(c, lateral * r * 1.399, up * r * 1.349, axis * r * 1.19, dark, w, 15, 11)
        for j, m in enumerate([bronze, stain, brass]):
            tube(
                lambda t: c
                + axis * (0.189 + j * 0.331) * r
                + (lateral * cos(tau * t) + up * sin(tau * t))
                * r
                * (1.344 - 0.138 * j),
                r * 0.153,
                w,
                m,
                21,
                6,
            )
        oval(c + axis * r * 0.867, lateral * r, up * r, axis * r, jet, w, 19, 11)
        bead(c + axis * r * 1.761 + up * r * 0.344, r * 0.166, w, shine)
        bead(c + axis * r * 1.745 - lateral * r * 0.326, r * 0.071, w, orange)
    for j in range(3):
        c = P(0.189 * s, 0.398 + 0.064 * j, 0.936 - 0.02 * j)
        bead(c, 0.072, skull, stain)
        tube(
            lambda t: c + side * 0.038 + 0.059 * (F * cos(t * tau) + Z * sin(t * tau)),
            0.009,
            skull,
            bronze,
            18,
            6,
        )
    w = group(f"Palp.{s}")
    a = P(0.178 * s, 0.504, 0.924)
    b = P(0.223 * s, 0.713, 0.866)
    c = P(0.141 * s, 0.831, 0.662)
    rigging(a, b, 0.043, w)
    collar(b, c - b, 0.056, w, bronze)
    tube(
        lambda t: b.lerp(c, t) + side * 0.054 * sin(t * pi),
        lambda t: 0.047 * (1 - 0.979 * t),
        w,
        front,
        21,
        9,
        lambda t, v: uv(263 + 9 * sin(v * tau), 274 + 61 * t),
    )
    w = group(f"Fang.{s}")
    p = P(0.067 * s, 0.604, 0.919)
    oval(p, F * 0.06, R * 0.056, Z * 0.074, front, w, 19, 11, uv(319, 267))
    tube(
        lambda t: p + P(s * (0.051 * sin(t * pi) - 0.013 * t), 0.113 * t, -0.211 * t),
        lambda t: 0.044 * (1 - 0.978 * t),
        w,
        stain,
        18,
        9,
    )
    for i in range(23):
        c = P(
            s * rng.uniform(0.124, 0.194),
            rng.uniform(0.493, 0.563),
            rng.uniform(0.914, 0.96),
        )
        d = P(s * 0.056, 0.043, rng.uniform(-0.091, -0.022))
        thorn(c, d, 0.005, skull, rng.choice([hemp, mink, pitch]))
quay.finish("Pulley Widow")
counts = (98, 34, 72, 17, 70, 54)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    gait = walk * sin(p)
    breathe = idle * sin(2 * p)
    listen = beat("Idle", 0.124, 0.239, 0.401, 0.627) - beat(
        "Idle", 0.601, 0.694, 0.804, 0.943
    )

    def cast(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    windup = cast(0, 17, 23, 36)
    rear = cast(14, 30, 34, 46)
    launch = cast(22, 40, 40, 46)
    drop = cast(35, 46, 46, 59)
    rebound = cast(46, 54, 56, 69)
    advance = cast(21, 37, 52, 68)
    hit = beat("Hit", 0, 0.144, 0.237, 0.586)
    brace = beat("Hit", 0.19, 0.498, 0.591, 0.963)
    parade = beat("Victory", 0.054, 0.213, 0.398, 0.631)
    rise = beat("Victory", 0.319, 0.533, 0.716, 0.952)
    dip = beat("Yield", 0, 0.154, 0.261, 0.594)
    fold = beat("Yield", 0.152, 0.49)
    collapse = beat("Yield", 0.506, 0.911)
    shift = P(
        0.046 * gait
        - 0.085 * windup
        + 0.076 * rear
        - 0.037 * drop
        + 0.147 * hit
        - 0.097 * brace
        + 0.064 * parade * sin(p * 4)
        + 0.081 * dip
        - 0.176 * fold,
        0.021 * breathe
        - 0.119 * windup
        + 0.153 * drop
        + 0.086 * rebound
        - 0.144 * hit
        + 0.071 * brace
        - 0.122 * rise
        - 0.09 * collapse,
        0.023 * breathe
        - 0.052 * gait * gait
        - 0.092 * windup
        + 0.158 * rear
        - 0.136 * drop
        - 0.16 * rebound
        + 0.026 * hit
        - 0.191 * brace
        + 0.159 * rise
        - 0.159 * dip
        - 0.294 * fold
        - 0.253 * collapse,
    )
    rot = (
        Q(
            Z,
            0.072 * gait
            + 0.067 * listen
            - 0.139 * windup
            + 0.08 * rear
            - 0.151 * rebound
            + 0.253 * hit
            - 0.139 * brace
            + 0.137 * parade * sin(p * 4)
            + 0.162 * fold,
        )
        @ Q(
            F,
            0.036 * gait
            + 0.083 * windup
            - 0.082 * rear
            + 0.167 * hit
            - 0.24 * brace
            + 0.233 * fold,
        )
        @ Q(
            R,
            0.027 * breathe
            - 0.094 * windup
            - 0.161 * rear
            + 0.14 * drop
            + 0.098 * rebound
            - 0.193 * hit
            + 0.168 * brace
            - 0.194 * rise
            + 0.086 * collapse,
        )
    )
    key("Root", rot, shift)
    key(
        "Head",
        Q(
            Z,
            0.257 * listen
            - 0.036 * gait
            + 0.126 * windup
            - 0.127 * rear
            + 0.189 * rebound
            - 0.215 * hit
            + 0.143 * parade * sin(6 * p)
            + 0.233 * fold,
        )
        @ Q(
            R,
            0.058 * idle * sin(3 * p)
            - 0.166 * windup
            - 0.21 * rear
            + 0.184 * drop
            + 0.11 * rebound
            + 0.186 * brace
            - 0.159 * rise
            + 0.221 * collapse,
        ),
    )
    key(
        "Spindle",
        Q(
            F,
            0.053 * wind * sin(3 * p)
            + 0.237 * windup
            - 0.216 * launch
            + 0.149 * hit
            + 0.235 * rise
            + 0.168 * collapse,
        )
        @ Q(
            R,
            0.069 * gait
            + 0.118 * rear
            + 0.174 * rebound
            - 0.221 * rise
            + 0.328 * collapse,
        ),
    )
    # Turn the wheel by the actual amount of rope paid out through
    # the fixed guide. The knot rises, clears the face and drops.
    start = root + shift + rot @ (guide - root)
    end = weight + P(
        0.116 * idle * sin(p)
        + 0.114 * gait
        - 0.138 * windup
        + 0.089 * launch
        + 0.126 * rebound
        - 0.13 * hit
        + 0.095 * parade * sin(p * 4)
        + 0.162 * collapse,
        0.033 * breathe
        + 0.069 * walk * (1 - cos(p))
        + 0.032 * windup
        + 0.357 * launch * (1 - drop)
        + 0.737 * drop
        + 0.299 * rebound * (1 - drop)
        + 0.261 * hit
        + 0.197 * brace
        + 0.368 * parade
        + 0.213 * rise
        + 0.061 * dip
        + 0.092 * fold,
        0.042 * breathe
        + 0.058 * gait * gait
        + 0.362 * windup
        + 0.727 * launch
        - 0.206 * drop
        + 0.217 * rebound
        + 0.292 * hit
        - 0.077 * brace
        + 0.192 * parade
        + 0.499 * rise
        + 0.041 * dip
        - 0.124 * fold
        - 0.114 * collapse,
    )
    bow = P(
        0.037 * gait + 0.069 * launch + 0.045 * hit,
        -0.017
        + 0.013 * breathe
        + 0.023 * windup
        + 0.052 * drop
        + 0.061 * rebound
        + 0.026 * fold,
        -0.047 * launch - 0.071 * rebound - 0.091 * parade,
    )
    points = [cord(i / 12, start, end, bow) for i in range(13)]
    measure = lambda row: sum((b - a).length for a, b in zip(row, row[1:]))
    key("Reel", Q(R, (measure(points) - measure(rest)) / 0.432))
    for i, c in enumerate(points):
        key(
            f"Cord.{i}",
            rot.inverted()
            @ Q(
                Z,
                0.169 * wind * sin(p + i * 0.093)
                + 0.361 * launch
                - 0.62 * drop
                + 0.281 * hit
                + 0.343 * rise,
            ),
            rot.inverted() @ (c - root - shift) - (rest[i] - root),
        )
    for s in sides:
        key(
            f"Glass.{s}",
            Q(Z, 0.189 * listen + 0.116 * s * windup - 0.261 * hit + 0.237 * brace)
            @ Q(R, 0.18 * rear - 0.168 * launch + 0.215 * collapse),
        )
        key(
            f"Palp.{s}",
            Q(
                Z,
                s
                * (
                    0.122 * wind * sin(2 * p + 0.497 * s)
                    + 0.333 * windup
                    + 0.462 * rear
                    + 0.174 * drop
                    + 0.227 * brace
                    + 0.283 * rise
                    + 0.332 * fold
                ),
            )
            @ Q(
                R,
                0.121 * breathe
                - 0.214 * rear
                + 0.172 * drop
                - 0.232 * hit
                - 0.353 * rise
                - 0.497 * collapse,
            ),
        )
        key(
            f"Fang.{s}",
            Q(
                Z,
                s
                * (
                    0.082 * wind * sin(p * 5)
                    + 0.151 * windup
                    + 0.459 * launch
                    + 0.088 * rebound
                    + 0.234 * hit
                    + 0.29 * parade
                    + 0.173 * fold
                ),
            )
            @ Q(R, -0.212 * launch + 0.268 * drop + 0.09 * brace - 0.211 * rise),
        )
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
