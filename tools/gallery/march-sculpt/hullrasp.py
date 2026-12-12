"""Hull Rasp. Run on the restored Gloamharbor blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("hull_rasp", 32, 21378)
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
root = P(0, 0, 0.643)
head = P(0, 0.463, 0.613)
quay.root_at(root, head)
limbs = {}
for s in sides:

    def A(x, d, z):
        return P(s * x, d, z)

    for j in range(4):
        n = f"Leg.{s}.{j}"
        a = A(0.296, 0.324 - 0.229 * j, 0.517)
        k = A(0.602 + 0.169 * sin(j), 0.661 - 0.468 * j, 0.485 + 0.086 * sin(j * 2))
        h = A(0.821 + 0.184 * sin(j), 0.795 - 0.547 * j, 0.221 + 0.041 * cos(j))
        q = A(0.869 + 0.144 * sin(j), 0.858 - 0.589 * j, 0)
        limbs[n] = a, k, h, q
        joint(n, a, k, "Root")
        joint(n + ".Tibia", k, h, n)
        joint(n + ".Tip", h, q, n + ".Tibia")
    c = A(0.207, 0.757, 0.497)
    joint(f"Rasp.{s}", c, c + P(s * 0.083, 0.342, -0.166), "Head")
    joint(f"Hook.{s}", A(0.263, 1.014, 0.276), A(0.101, 1.204, 0.208), f"Rasp.{s}")
    c = A(0.263, 0.738, 0.537)
    joint(f"Feeler.{s}", c, c + P(s * 0.463, 0.218, 0.042), "Head")
    c = A(0.057, 0.802, 0.504)
    joint(f"Tooth.{s}", c, c + F * 0.18 - Z * 0.173, "Head")
    c = A(0.43, 0.097, 0.701)
    joint(f"Skirt.{s}", c, c + P(s * 0.153, -0.065, -0.231), "Root")
for j in range(5):
    c = P(0, 0.272 - j * 0.202, 0.663 - 0.031 * j)
    joint(f"Scute.{j}", c, c - F * 0.238, "Root")
joint("Abdomen", P(0, -0.583, 0.548), P(0, -1.094, 0.284), "Root")
quay.sculpt()
blue = material("Scale", (0.064, 0.063, 0.071))
ash = material("Burnished ash", (0.131, 0.123, 0.121))
tin = material("Tin", (0.284, 0.241, 0.204))
blood = material("Claret", (0.163, 0.027, 0.021))
scarlet = material("Red shell", (0.293, 0.061, 0.043))
wine = material("Tooth root", (0.081, 0.016, 0.014))
pearl = material("Pinpoint", (0.773, 0.69, 0.574))
for m in [blue, ash, tin, scarlet, wine]:
    m.roughness = 0.422
    m.metallic = 0.143
# Cast iron dorsal scutes overlap like shingles, wrapping down
# beside the legs and forming a narrow ridge over the abdomen.
oval(
    root - Z * 0.079, R * 0.519, F * 0.797, Z * 0.281, back, body, 32, 18, uv(274, 221)
)
for i in range(5):
    w = group(f"Scute.{i}")

    def scale(t, v):
        a = (v - 0.5) * 2.864
        width = 0.637 + 0.046 * sin(i * 0.917) - 0.063 * max(0, i - 2)
        r = width * (0.91 + 0.101 * sin(t * 1.873) + 0.019 * cos(a * 11 + t * 6))
        d = 0.49 - 0.231 * i - 0.338 * t - 0.064 * abs(a) - 0.045 * cos(a * 6) * t**3
        z = 0.409 + 0.061 * sin(i * 0.865) - 0.123 * max(0, i - 2) - 0.048 * t
        h = (
            0.592
            + 0.077 * sin(i * 0.753)
            + 0.012 * cos(a * 19 + t * 9)
            + 0.007 * sin(a * 32)
        )
        point = P(r * sin(a), d, z + h * cos(a) + 0.064 * (1 - abs(sin(a))) ** 5)
        uvp = uv(313 + 174 * sin(a), 161 + i * 47 + 69 * t - 54 * cos(a))
        return point, w, uvp

    grid(21, 63, scale, back, True)
    for t in (0.063, 0.894, 0.992):
        tube(
            lambda v: scale(t, v)[0],
            0.012 if t > 0.9 else 0.006,
            w,
            iron if t < 0.95 else tin,
            51,
            6,
        )
    for x in (0.041, 0.266, 0.5, 0.734, 0.959):
        tube(lambda t: scale(t, x + 0.006 * sin(31 * t))[0], 0.007, w, blue, 19, 5)
        p = scale(0.774, x)[0]
        thorn(p, P((x - 0.5) * 0.09, -0.092, 0.051), 0.025, w, bronze)
        bead(p, 0.024, w, iron)
    for j in range(69):
        p = scale(rng.uniform(0.244, 0.953), rng.random())[0]
        bead(p, rng.uniform(0.004, 0.014), w, rng.choice([iron, ash, bronze, mink]))
    for j in range(6):
        v = 0.12 + 0.146 * j
        tube(
            lambda t: scale(0.961 - 0.362 * t, v + 0.031 * sin(t * 9))[0],
            0.003,
            w,
            ink,
            13,
            4,
        )
for s in sides:
    w = group(f"Skirt.{s}")
    for i in range(6):
        c = P(s * 0.518, 0.451 - 0.177 * i, 0.591 - 0.027 * i)
        d = P(0.149 * s, -0.213, -0.167)

        def scale(t, v):
            a = v * tau
            r = (1 - t) ** 0.684
            return (
                c
                + t * d
                + P(s * 0.03 * cos(a) * r, 0.116 * sin(a) * r, 0.129 * cos(a) * r),
                w,
                uv(291 + 49 * cos(a), 164 + 72 * t),
            )

        grid(11, 11, scale, front)
        tube(lambda t: scale(t, 0.018)[0], 0.006, w, bronze)
abd = group("Abdomen")
for i in range(5):
    r = 0.381 - 0.071 * i
    c = P(0, -0.662 - 0.119 * i, 0.473 - 0.034 * i)
    oval(c, R * r, F * 0.236, Z * r * 0.746, back, abd, 19, 13, uv(337, 342 + 25 * i))
    tube(
        lambda t: c
        - F * 0.132
        + (R * cos(tau * t) + Z * 0.738 * sin(tau * t)) * r * 0.853,
        0.013,
        abd,
        bronze,
        22,
        6,
    )
    for j in range(11):
        d = R * cos(j * tau / 11) + Z * 0.738 * sin(j * tau / 11)
        p = c - F * 0.115 + d * r * 0.883
        thorn(p, d * 0.053 - F * 0.081, 0.027, abd, rust)
for n, (a, k, h, q) in limbs.items():
    for i, (p, b, suffix) in enumerate([(a, k, ""), (k, h, ".Tibia"), (h, q, ".Tip")]):
        w = group(n + suffix)
        d = (b - p).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        radius = [0.086, 0.074, 0.049][i]

        def leg(t, v):
            angle = tau * v
            size = radius * ((1 - t) ** 0.603 if i == 2 else 1 - 0.319 * t)
            size *= 1 + 0.11 * sin(27 * t) + 0.052 * cos(angle * 7)
            c = p.lerp(b, t) + x * 0.024 * sin(pi * t)
            return (
                c + size * (x * cos(angle) + y * sin(angle)),
                w,
                uv(222 + 21 * cos(angle), 274 + 43 * i + 47 * t),
            )

        grid(21, 13, leg, front)
        for j in range(4):
            u = 0.127 + j * 0.233
            tube(lambda v: leg(u, v)[0], 0.006, w, iron if j % 2 else bronze, 14, 5)
            c = leg(u, 0.317 * j)[0]
            thorn(c, (c - p.lerp(b, u)) * 0.618 - d * 0.047, radius * 0.217, w, slate)
        oval(
            p,
            X * radius * 1.051,
            Y * radius * 1.093,
            Z * radius,
            front,
            w,
            14,
            8,
            uv(227, 312),
        )
        for j in range(12):
            c = leg(rng.uniform(0.081, 0.662), rng.random())[0]
            bead(c, 0.007, w, rng.choice([slate, tin, rust, ink]))
# A split brow under the front shield. Blocks beside the eye seats
# ride above a second, smaller pair of independently scraping palps.
oval(
    head + F * 0.102,
    R * 0.298,
    F * 0.253,
    Z * 0.206,
    front,
    skull,
    31,
    21,
    uv(407, 261),
)
oval(P(0, 0.773, 0.491), R * 0.143, F * 0.079, Z * 0.093, ink, skull)
for j in range(2):

    def hood(t, v):
        a = (v - 0.5) * 2.644
        x = (0.436 - 0.093 * t - 0.066 * j) * sin(a)
        d = 0.381 + 0.212 * j + 0.251 * t + 0.034 * cos(9 * a) * t
        z = (
            0.569
            + 0.071 * (1 - j)
            - 0.049 * t
            + (0.333 - 0.093 * j - 0.047 * t) * cos(a)
            + 0.016 * cos(a * 7)
        )
        return (
            P(x, d, z),
            skull,
            uv(376 + 86 * sin(a), 186 + 37 * t + 22 * j - 36 * cos(a)),
        )

    grid(17, 43, hood, front)
    tube(lambda v: hood(1, v)[0], 0.013, skull, bronze if j else iron, 41, 6)
    for v in (0.04, 0.279, 0.5, 0.721, 0.96):
        tube(lambda t: hood(t, v)[0], 0.009, skull, tin if j else ash)
        c = hood(0.746, v)[0]
        thorn(c, P(0.096 * (v - 0.5), 0.081, 0.023), 0.019, skull, bronze)
for s in sides:
    side = R * s
    p = P(0.144 * s, 0.781, 0.589)
    out = (F + side * 0.482 + Z * 0.125).normalized()
    dx = Z.cross(out).normalized()
    up = out.cross(dx)
    oval(p, dx * 0.061, up * 0.044, out * 0.038, ink, skull)
    oval(p + out * 0.014, dx * 0.044, up * 0.038, out * 0.042, jet, skull, 21, 13)
    for i in range(2):
        tube(
            lambda v: p
            + out * (0.011 + i * 0.016)
            + (dx * 0.062 * cos(tau * v) + up * 0.048 * sin(tau * v)) * (1 - 0.226 * i),
            0.009,
            skull,
            bronze if i else iron,
            23,
            6,
        )
    bead(p + out * 0.052 + up * 0.016, 0.008, skull, pearl)
    c = P(0.255 * s, 0.679, 0.496)
    w = group(f"Feeler.{s}")

    def feel(t):
        return c + P(s * 0.522 * t, 0.346 * t, 0.096 * sin(pi * t) - 0.106 * t * t)

    tube(feel, lambda t: 0.022 - 0.016 * t, w, iron, 23, 7)
    for i in range(14):
        c0 = feel(i / 14)
        bead(c0, 0.017, w, bronze)
        thorn(c0, -side * 0.019 + Z * 0.033, 0.008, w, ash)
    for i in range(4):
        c = P(s * (0.021 + 0.027 * i), 0.804 - 0.013 * i, 0.507)
        d = P(s * 0.036, 0.113, -0.123 - 0.018 * i)
        w = group(f"Tooth.{s}")
        tube(
            lambda t: c + d * t + F * 0.063 * sin(t * pi),
            lambda t: 0.023 * (1 - 0.989 * t),
            w,
            wine if i % 2 else blood,
            14,
            8,
        )
    # Deep ridges, sockets and two grades of enamel on each red rasp.
    a = P(0.207 * s, 0.757, 0.497)
    k = P(0.263 * s, 1.014, 0.276)
    end = P(0.101 * s, 1.204, 0.208)
    for tip in [False, True]:
        w = group(("Hook." if tip else "Rasp.") + str(s))
        line = (
            [k, k + P(-s * 0.043, 0.122, -0.068), end]
            if tip
            else [a, a + P(s * 0.072, 0.144, -0.097), k]
        )

        def jaw(t, v):
            d = (path(line, t + 0.003) - path(line, t - 0.003)).normalized()
            x = d.cross(Z).normalized()
            y = d.cross(x)
            r = (0.081 * (1 - t) ** 0.723 if tip else 0.109 - 0.041 * t) * (
                1 + 0.063 * sin(t * 22) + 0.071 * cos(7 * v * tau)
            )
            return (
                path(line, t) + r * (x * cos(tau * v) + y * sin(tau * v)),
                w,
                uv(415 + 16 * cos(tau * v), 296 + 59 * t),
            )

        grid(24, 19, jaw, scarlet if tip else blood)
        for j in range(5):
            t = 0.094 + 0.163 * j
            p = path(line, t)
            tube(lambda v: jaw(t, v)[0], 0.006, w, wine if j % 2 else oxide, 17, 5)
            d = P(-s * 0.122, 0.053, 0.014) if not tip else P(-s * 0.086, -0.071, 0.027)
            p += d * (0.369 - 0.186 * t)
            thorn(p, d * (1 - t * 0.32), 0.024 - 0.009 * t, w, scarlet)
            thorn(p + d * 0.691, d * (0.339 - 0.219 * t), 0.011, w, mink)
        for v in (0.125, 0.292, 0.468, 0.694, 0.83):
            tube(
                lambda t: jaw(t, v + 0.009 * sin(t * 21))[0],
                lambda t: 0.0053 - 0.0047 * t,
                w,
                bronze if v > 0.4 else oxide,
                21,
                4,
            )
        for j in range(46):
            p = jaw(rng.uniform(0.032, 0.806), rng.random())[0]
            bead(
                p,
                rng.uniform(0.004, 0.009),
                w,
                rng.choice([rust, iron, oxide, scarlet]),
            )
quay.finish("Hull Rasp")
counts = (88, 28, 60, 18, 64, 50)
# Retain the actual shape of both saw edges for the surface pass.
cutters = {}
for s in sides:
    name = f"Hook.{s}"
    center = P(0.263 * s, 1.014, 0.276)
    cutters[s] = [
        v - center for v, w in zip(quay.verts, quay.weights) if w[0][0] == name
    ]


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    gait = walk * sin(p)
    breathe = idle * sin(2 * p)
    tap = beat("Idle", 0.113, 0.284, 0.329, 0.481) - beat(
        "Idle", 0.446, 0.577, 0.731, 0.903
    )

    def bite(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    mark = bite(0, 9, 18, 24)
    scrape = bite(8, 18, 23, 31)
    recoil = bite(14, 26, 28, 38)
    advance = bite(19, 32, 44, 57)
    spring = bite(27, 38, 38, 54)
    gather = bite(18, 30, 33, 38)
    clamp = bite(33, 38, 42, 49)
    settle = bite(41, 47, 48, 58)
    hit = beat("Hit", 0, 0.22, 0.247, 0.541)
    brace = beat("Hit", 0.211, 0.677, 0.732, 0.983)
    parade = beat("Victory", 0, 0.209, 0.337, 0.573)
    rear = beat("Victory", 0.337, 0.591, 0.751, 0.949)
    chew = rear * (0.5 - 0.5 * cos(7 * p))
    dip = beat("Yield", 0, 0.194, 0.293, 0.486)
    fold = beat("Yield", 0.21, 0.48)
    collapse = beat("Yield", 0.514, 0.887)
    shift = P(
        0.032 * gait
        + 0.038 * tap
        + 0.064 * mark
        - 0.122 * scrape
        + 0.081 * recoil
        - 0.066 * settle
        + 0.137 * hit
        - 0.076 * brace
        + 0.047 * parade * sin(5 * p)
        + 0.089 * dip
        - 0.094 * fold,
        -0.019 * breathe
        + 0.069 * mark
        - 0.141 * scrape
        - 0.094 * recoil
        + 0.394 * spring
        + 0.049 * bite(35, 38, 38, 41)
        - 0.012 * settle
        - 0.121 * hit
        + 0.062 * brace
        - 0.086 * rear
        + 0.069 * fold,
        -0.031 * gait * gait
        - 0.053 * mark
        - 0.062 * recoil
        - 0.025 * spring
        - 0.082 * settle
        + 0.051 * hit
        - 0.116 * brace
        + 0.048 * rear
        - 0.074 * dip
        - 0.096 * fold
        - 0.086 * collapse,
    )
    rot = (
        Q(
            Z,
            0.061 * gait
            + 0.051 * tap
            + 0.099 * mark
            - 0.148 * scrape
            + 0.118 * recoil
            - 0.123 * settle
            + 0.287 * hit
            - 0.167 * brace
            + 0.174 * parade * sin(5 * p)
            - 0.19 * fold,
        )
        @ Q(
            R,
            0.027 * breathe
            + 0.061 * mark
            - 0.079 * recoil
            - 0.024 * spring
            + 0.043 * settle
            - 0.162 * hit
            + 0.11 * brace
            - 0.257 * rear
            + 0.129 * dip
            + 0.049 * fold,
        )
        @ Q(
            F,
            0.05 * gait
            + 0.07 * scrape
            - 0.092 * recoil
            + 0.165 * hit
            + 0.106 * brace
            - 0.111 * fold
            + 0.167 * collapse,
        )
    )
    look = Q(
        Z,
        0.164 * tap
        - 0.07 * gait
        + 0.14 * mark
        - 0.211 * scrape
        + 0.17 * recoil
        - 0.181 * hit
        + 0.24 * brace
        + 0.167 * parade * sin(6 * p)
        + 0.241 * fold,
    ) @ Q(
        R,
        0.047 * breathe
        + 0.026 * mark
        + 0.124 * recoil
        - 0.119 * spring
        - 0.113 * settle
        + 0.211 * hit
        - 0.129 * brace
        - 0.277 * rear
        - 0.178 * fold
        + 0.044 * collapse,
    )
    key("Head", look)
    key(
        "Abdomen",
        Q(
            Z,
            0.074 * gait
            - 0.131 * scrape
            + 0.113 * spring
            + 0.233 * hit
            + 0.332 * collapse,
        )
        @ Q(
            R,
            0.067 * breathe
            + 0.147 * recoil
            + 0.146 * spring
            + 0.127 * settle
            + 0.226 * hit
            + 0.139 * brace
            + 0.239 * rear
            + 0.328 * fold
            + 0.226 * collapse,
        ),
    )
    for i in range(5):
        ripple = bite(11 + i * 2, 18 + i * 2, 23 + i * 2, 29 + i * 2)
        key(
            f"Scute.{i}",
            Q(
                R,
                0.049 * wind * sin(2 * p - 0.6 * i)
                + 0.211 * ripple
                - 0.044 * spring
                + 0.14 * hit
                + 0.231 * rear
                + 0.159 * collapse,
            ),
            Z
            * (
                0.019 * wind * sin(2 * p - 0.52 * i)
                + 0.051 * ripple
                + 0.033 * hit
                + 0.051 * rear
                + 0.023 * collapse
            ),
        )
    lowest = 999
    for s in sides:
        key(
            f"Skirt.{s}",
            Q(
                F,
                s
                * (
                    0.14 * gait
                    + 0.166 * recoil
                    + 0.069 * spring
                    + 0.231 * hit
                    + 0.151 * parade
                    + 0.392 * collapse
                ),
            ),
        )
        key(
            f"Feeler.{s}",
            Q(
                Z,
                s
                * (
                    0.148 * wind * sin(3 * p + s)
                    + 0.173 * mark
                    - 0.161 * recoil
                    + 0.379 * spring
                    - 0.219 * settle
                    + 0.266 * hit
                    + 0.196 * parade
                    + 0.277 * fold
                ),
            )
            @ Q(
                F,
                s
                * (
                    0.123 * gait
                    + 0.112 * scrape
                    + 0.173 * recoil
                    - 0.111 * spring
                    + 0.219 * brace
                    + 0.36 * fold
                ),
            ),
        )
        key(
            f"Tooth.{s}",
            Q(
                Z,
                s
                * (
                    0.131 * wind * sin(6 * p)
                    + 0.163 * mark * sin(p * 8)
                    + 0.239 * gather
                    + 0.139 * brace
                    + 0.341 * chew
                    + 0.171 * fold
                ),
            )
            @ Q(R, -0.157 * settle + 0.129 * hit - 0.141 * collapse),
        )
        # Bring the inner teeth down, plane a stripe on withdrawal,
        # then open wide and hook back across that mark.
        flare = (
            0.064 * idle * (1 - cos(3 * p))
            + 0.077 * gait
            + 0.122 * mark
            - 0.096 * scrape
            + 0.421 * gather
            - 0.067 * clamp
            + 0.16 * settle
            + 0.37 * hit
            + 0.147 * brace
            + 0.261 * parade
            + 0.291 * chew
            + 0.087 * dip
            + 0.283 * fold
        )
        roll = (
            0.029 * idle * sin(3 * p + s)
            + 0.051 * mark
            + 0.031 * scrape * sin(p * 7)
            - 0.112 * gather
            - 0.171 * spring
            - 0.114 * settle
            - 0.122 * brace
            - 0.13 * rear
            - 0.183 * fold
            - 0.219 * collapse
        )
        outer = Q(Z, s * flare) @ Q(R, roll)
        key(f"Rasp.{s}", outer)
        inner = Q(
            Z,
            s
            * (
                0.063 * breathe
                + 0.131 * mark * sin(8 * p)
                + 0.231 * gather
                - 0.207 * clamp
                + 0.09 * hit
                + 0.274 * chew
                + 0.151 * collapse
            ),
        ) @ Q(R, 0.047 * mark - 0.154 * spring - 0.134 * brace)
        key(f"Hook.{s}", inner)
        # Follow the lowest tooth for a controlled scrape rather than
        # letting the jaw rotate below the deck. The legs solve after it.
        shoulder = P(0.207 * s, 0.757, 0.497)
        hook = P(0.263 * s, 1.014, 0.276)
        pos = (
            root
            + shift
            + rot @ (head - root + look @ (shoulder - head + outer @ (hook - shoulder)))
        )
        normal = (rot @ look @ outer @ inner).inverted() @ Z
        lowest = min(lowest, pos.z + min(normal.dot(v) for v in cutters[s]))
    shift.z += max(0, 0.002 - lowest) + mark * min(0, 0.002 - lowest)
    key("Root", rot, shift)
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
