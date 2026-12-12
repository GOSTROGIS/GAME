"""Ballast Brawler. Run on the restored Gloamharbor blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("ballast_brawler", 25, 12931)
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
root = P(0, 0, 1.238)
waist = P(0, 0.016, 1.581)
head = P(0, 0.098, 2.322)
quay.root_at(root, head)
joint("Chest", waist, head, "Root")
quay.bones["Head"].parent = quay.bones["Chest"]
chest = group("Chest")
limbs = {}
hands = {}
for s in sides:
    n = f"Leg.{s}"
    a = P(0.192 * s, 0.031 * s, 1.256)
    k = P(0.329 * s, 0.187 + 0.201 * s, 0.819)
    h = P(0.425 * s, -0.056 + 0.247 * s, 0.262)
    limbs[n] = a, k, h
    joint(n, a, k, "Root")
    joint(n + ".Shin", k, h, n)
    joint(n + ".Foot", h, h + F * 0.162 - Z * 0.151, n + ".Shin")
    n = f"Arm.{s}"
    a = P(0.538 * s, 0.031 * s, 2.291)
    k = P(0.957 * s, 0.101 + 0.06 * s, 1.714)
    h = P(0.791 * s, 0.472 + 0.074 * s, 1.084)
    hands[s] = a, k, h
    joint(n, a, k, "Chest")
    joint(n + ".Forearm", k, h, n)
    joint(n + ".Fist", h, h - Z * 0.119, n + ".Forearm")
    for i in range(3):
        c = h + P(s * (i - 1) * 0.092, 0.061, -0.067)
        joint(n + f".Knuckle.{i}", c, c - Z * 0.121, n + ".Fist")

# An exact discrete circular arc. Constant chord length prevents links
# from stretching as the two fists take up the slack.
pitch = 0.094
count = 20


def span(a, b, pull):
    d = b - a
    axis = d.normalized()
    sag = (pull - axis * pull.dot(axis)).normalized()
    lo, hi = 0.000001, pi / count
    for _ in range(24):
        u = (lo + hi) * 0.5
        if pitch * sin(u * count) > d.length * sin(u):
            lo = u
        else:
            hi = u
    result = [a]
    for i in range(count):
        angle = (count - 1 - i * 2) * u
        result.append(result[-1] + pitch * (axis * cos(angle) + sag * sin(angle)))
    return result


grip = {s: P(-s * 0.126, 0.154, -0.031) for s in sides}
rest = span(*(hands[s][2] + grip[s] for s in sides), -Z)
for i, (a, b) in enumerate(zip(rest, rest[1:])):
    joint(f"Span.{i}", a, b, "Root")
quay.sculpt()
kelp = material("Dry kelp", (0.081, 0.07, 0.026))
moss = material("Yellow lichen", (0.211, 0.124, 0.026))
quartz = material("Salt quartz", (0.411, 0.324, 0.219))


# Cut angular planes into each piece of ballast. Every block has its
# own cleave, roughened edges, seams of quartz and patches of tide moss.
def rock(c, dims, w, tex, angles=(0, 0, 0), foot=False, source=front):
    rot = Q(R, angles[0]) @ Q(F, angles[1]) @ Q(Z, angles[2])
    seed = rng.uniform(0, tau)
    x, y, z = dims

    def at(t, v):
        a = tau * v + 0.22 * cos(t * pi + seed) * sin(t * pi)
        local = V((cos(a) * sin(t * pi), sin(a) * sin(t * pi), -cos(t * pi)))
        m = (
            1
            / (abs(local.x) ** 3.54 + abs(local.y) ** 3.54 + abs(local.z) ** 3.54)
            ** 0.2825
        )
        m *= (
            0.974
            + 0.042 * cos(5 * a + seed) * sin(t * pi)
            + 0.051 * sin(13 * t + seed)
            + 0.048 * sin(7 * a + 7 * t) * sin(t * pi)
            + 0.033 * cos(19 * a + 7 * t) * sin(t * pi)
        )
        p = c + rot @ P(local.x * x, local.y * y, local.z * z) * m
        if foot:
            p.z = max(p.z, 0)
        return (
            p,
            w,
            uv(
                tex[0] + 37 * local.x + 19 * local.y,
                tex[1] - 38 * local.z - 13 * local.y,
            ),
        )

    start = len(quay.faces)
    grid(15, 19, at, source, True)
    quay.flat.update(range(start, len(quay.faces)))
    for j in range(4):
        k = rng.random()
        p = rng.uniform(0.24, 0.53)
        delta = rng.uniform(-0.214, 0.199)

        def seam(t):
            return at(p + 0.281 * t, k + delta * t + 0.013 * sin(17 * t + seed))[0]

        if foot and min(seam(0).z, seam(0.5).z) < 0.087:
            continue
        tube(seam, 0.0038, w, ink, 12, 4)
        for i in range(5):
            q = seam(rng.random())
            if q.z > 0.069:
                bead(q, rng.uniform(0.003, 0.012), w, rng.choice([quartz, moss, iron]))
    for j in range(32 if max(dims) > 0.2 else 9):
        t = rng.uniform(0.151, 0.891)
        v = rng.random()
        p = at(t, v)[0]
        if p.z < 0.064:
            continue
        rusting = rng.choice([moss, kelp, quartz, ochre, slate])
        bead(p, rng.uniform(0.005, 0.021), w, rusting)
        if j % 6 == 0:
            for k in range(5):
                q = at(t + 0.04 * sin(k), v + 0.017 * cos(k))[0]
                if q.z > 0.024:
                    bead(q, 0.011, w, rusting)
        if j % 11 == 0 and t < 0.542 and p.z > 0.42:
            for i in range(3):
                d = P(rng.uniform(-0.036, 0.045), -0.023, -rng.uniform(0.056, 0.176))
                tube(
                    lambda u: p + d * u + F * 0.011 * sin(i + 7 * u),
                    lambda u: 0.007 - 0.006 * u,
                    w,
                    kelp,
                    8,
                    4,
                )


ochre = material("Ochre sand", (0.311, 0.206, 0.109))
rock(P(0, 0, 1.263), (0.404, 0.313, 0.278), body, (286, 286))
rock(
    P(0.016, 0.042, 1.576),
    (0.371, 0.281, 0.219),
    body,
    (281, 221),
    (0.067, 0.138, 0.052),
)
rock(
    P(-0.134, 0.011, 1.928),
    (0.333, 0.289, 0.325),
    chest,
    (307, 164),
    (0.128, -0.241, 0.042),
)
rock(
    P(0.191, 0.111, 2.089),
    (0.261, 0.291, 0.341),
    chest,
    (299, 145),
    (0.122, 0.317, -0.12),
)
rock(
    P(-0.04, -0.125, 2.253),
    (0.38, 0.231, 0.302),
    chest,
    (330, 133),
    (-0.08, 0.04, 0.181),
    source=back,
)
rock(
    P(-0.053, 0.234, 2.483),
    (0.231, 0.222, 0.213),
    skull,
    (348, 76),
    (0.177, -0.219, 0.14),
)
# A tiny recess between unequal stone brows suggests a face without
# breaking the original painting's unbroken boulder silhouette.
for s in sides:
    p = P(0.087 * s, 0.424, 2.478)
    oval(p, R * 0.078, F * 0.027, Z * 0.032, ink, skull)
    bead(p + F * 0.027, 0.026, skull, gold)
    bead(p + F * 0.044, 0.012, skull, sand)
    rock(
        p + Z * 0.065,
        (0.103, 0.051, 0.055),
        skull,
        (267, 116),
        (0.052, s * 0.233, 0.051),
    )
    p = P(0.514 * s, 0.012, 2.298 + 0.046 * s)
    rock(
        p,
        (0.28, 0.339, 0.254),
        chest,
        (224 if s < 0 else 389, 109),
        (-0.115, s * 0.334, -s * 0.163),
    )


def wrap(c, x, y, slant, w, thickness=0.084):
    lash(
        lambda t: c
        + P(
            x * cos(tau * t),
            y * sin(tau * t),
            slant * cos(tau * t) + 0.019 * sin(t * 3 * tau),
        ),
        w,
        thickness,
    )


wrap(P(0, 0, 1.37), 0.44, 0.353, -0.093, body)
wrap(P(0, 0.023, 1.44), 0.43, 0.344, -0.105, body)
wrap(P(0, 0.068, 1.94), 0.491, 0.358, 0.221, chest, 0.093)
for s in sides:
    lash(
        lambda t: P(
            0.229 * s + 0.116 * s * cos(tau * t),
            0.042 + 0.413 * sin(tau * t),
            2.19 + 0.438 * cos(tau * t),
        ),
        chest,
        0.09,
    )
    lash(
        lambda t: P(
            0.431 * s + 0.209 * sin(tau * t),
            0.271 * cos(tau * t),
            2.312 + 0.218 * sin(tau * t),
        ),
        chest,
        0.087,
    )
for n, (a, k, h) in limbs.items():
    s = 1 if a.dot(R) > 0 else -1
    thigh = group(n)
    shin = group(n + ".Shin")
    foot = group(n + ".Foot")
    rock(
        a.lerp(k, 0.515),
        (0.215, 0.216, 0.304),
        thigh,
        (244, 314),
        (-0.294, s * 0.259, 0.173),
    )
    rock(k, (0.181, 0.19, 0.171), shin, (236, 381), (0.218, 0.287, 0.17))
    rock(
        k.lerp(h, 0.541),
        (0.231, 0.226, 0.309),
        shin,
        (202, 427),
        (0.286, s * 0.198, 0.18),
    )
    rock(h, (0.178, 0.163, 0.144), foot, (207, 484))
    rock(
        h + P(0, 0.096, -0.129),
        (0.262, 0.297, 0.19),
        foot,
        (178, 529),
        (0.011, 0.039, -0.219 * s),
        True,
    )
    for j in range(2):
        rock(
            h + P(0.11 * (2 * j - 1), 0.271, -0.146),
            (0.125, 0.162, 0.159),
            foot,
            (204, 528),
            foot=True,
        )
    if s < 0:
        wrap(a.lerp(k, 0.591), 0.25, 0.241, 0.067, thigh, 0.081)
        wrap(h + Z * 0.18, 0.243, 0.264, 0.118, shin, 0.083)
        lash(
            lambda t: k.lerp(h, t) + P(-0.206, 0.141 + 0.05 * sin(3 * t), 0),
            shin,
            0.081,
        )
for s, (a, k, h) in hands.items():
    n = f"Arm.{s}"
    upper = group(n)
    lower = group(n + ".Forearm")
    fist = group(n + ".Fist")
    rock(
        a.lerp(k, 0.564),
        (0.166, 0.197, 0.383),
        upper,
        (152, 211),
        (-0.164, 0.565 * s, 0.076),
    )
    rock(k, (0.196, 0.202, 0.183), lower, (142, 241), (0.163, -0.19, 0.309))
    rock(
        k.lerp(h, 0.394),
        (0.212, 0.226, 0.296),
        lower,
        (117, 261),
        (-0.511, -0.204 * s, 0.213),
    )
    rock(
        k.lerp(h, 0.831),
        (0.186, 0.19, 0.198),
        lower,
        (124, 289),
        (-0.457, -0.172 * s, -0.091),
    )
    rock(h, (0.206, 0.166, 0.171), fist, (106, 324), (-0.149, 0.159 * s, 0.053))
    for j in range(3):
        rock(
            h + P(s * (j - 1) * 0.117, 0.121, -0.073 + 0.018 * sin(j)),
            (0.076, 0.103, 0.124),
            group(n + f".Knuckle.{j}"),
            (126, 319),
            (-0.236, 0.084 * j, 0.02),
        )
    rock(
        h + P(-s * 0.164, 0.04, 0.015),
        (0.091, 0.128, 0.087),
        fist,
        (96, 292),
        (-0.113, 0.239, 0.146),
    )
    for j in range(2):
        wrap(a.lerp(k, 0.363 + j * 0.091), 0.228, 0.232, 0.093 * s, upper, 0.079)
        wrap(k.lerp(h, 0.684 + j * 0.102), 0.229, 0.226, -0.076 * s, lower, 0.081)
    wrap(h, 0.226, 0.222, 0.062 * s, fist, 0.079)
for i, (a, b) in enumerate(zip(rest, rest[1:])):
    link((a + b) * 0.5, b - a, F, pitch, i, group(f"Span.{i}"))
quay.finish("Ballast Brawler")
counts = (102, 40, 78, 21, 74, 64)


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    walk = name == "Move"
    gait = walk * sin(p)
    wind = 1 if idle or walk else 0.5 - 0.5 * cos(p)
    breathe = idle * sin(p * 2)
    listen = beat("Idle", 0.021, 0.246, 0.34, 0.59) - beat(
        "Idle", 0.551, 0.704, 0.817, 0.964
    )

    def blow(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    gather = blow(0, 16, 18, 29)
    stretch = blow(13, 30, 49, 67)
    load = blow(22, 35, 37, 47)
    slam = blow(36, 47, 47, 61)
    sink = blow(51, 58, 59, 73)
    step = blow(21, 37, 56, 75)
    hit = beat("Hit", 0, 0.231, 0.278, 0.524)
    brace = beat("Hit", 0.212, 0.598, 0.641, 0.961)
    pump = beat("Victory", 0, 0.182, 0.204, 0.34) + beat(
        "Victory", 0.232, 0.38, 0.406, 0.564
    )
    hoist = beat("Victory", 0.392, 0.628, 0.752, 0.947)
    rock = beat("Yield", 0, 0.18, 0.234, 0.496)
    knee = beat("Yield", 0.187, 0.521)
    fall = beat("Yield", 0.491, 0.857)
    shift = P(
        0.086 * gait
        - 0.096 * gather
        + 0.083 * load
        - 0.049 * slam
        - 0.117 * sink
        + 0.117 * hit
        - 0.065 * brace
        + 0.076 * rock
        - 0.146 * knee,
        -0.026 * walk * sin(2 * p)
        - 0.069 * load
        + 0.248 * slam
        + 0.046 * sink
        - 0.129 * hit
        + 0.113 * brace
        - 0.099 * hoist
        - 0.098 * rock
        - 0.129 * knee,
        -0.056 * gait * gait
        - 0.054 * gather
        - 0.111 * load
        - 0.126 * slam
        - 0.186 * sink
        - 0.064 * hit
        - 0.174 * brace
        - 0.104 * pump
        - 0.14 * rock
        - 0.342 * knee
        - 0.229 * fall,
    )
    hip = (
        Q(
            Z,
            0.123 * gait
            - 0.093 * gather
            + 0.166 * load
            - 0.061 * slam
            - 0.104 * sink
            + 0.146 * hit
            - 0.201 * knee,
        )
        @ Q(F, 0.037 * gait + 0.126 * rock - 0.184 * knee)
        @ Q(
            R,
            0.034 * wind * sin(2 * p)
            + 0.069 * slam
            + 0.128 * sink
            - 0.117 * hit
            + 0.174 * brace
            + 0.148 * fall,
        )
    )
    key("Root", hip, shift)
    chestrot = Q(
        Z,
        0.057 * listen
        - 0.212 * gait
        - 0.09 * gather
        + 0.238 * load
        - 0.078 * slam
        - 0.233 * sink
        + 0.319 * hit
        - 0.224 * brace
        + 0.126 * pump
        - 0.103 * rock
        + 0.134 * fall,
    ) @ Q(
        R,
        0.029 * breathe
        + 0.146 * gather
        - 0.211 * load
        + 0.319 * slam
        + 0.214 * sink
        - 0.167 * hit
        + 0.183 * brace
        + 0.131 * pump
        - 0.194 * hoist
        + 0.279 * knee
        + 0.271 * fall,
    )
    upper = hip @ chestrot
    key("Chest", chestrot)
    key(
        "Head",
        Q(
            Z,
            0.345 * listen
            + 0.094 * gait
            + 0.127 * gather
            - 0.19 * load
            + 0.113 * sink
            - 0.246 * hit
            + 0.146 * brace
            - 0.122 * hoist
            + 0.112 * fall,
        )
        @ Q(
            R,
            0.06 * breathe
            + 0.218 * gather
            - 0.114 * stretch
            - 0.121 * slam
            + 0.276 * sink
            - 0.138 * hit
            - 0.322 * hoist
            + 0.319 * fall,
        ),
    )
    for n, (a, k, h) in limbs.items():
        s = 1 if a.dot(R) > 0 else -1
        rise = max(0, s * gait) ** 2
        size = 0.192 if s < 0 else 0.364
        advance = step if s > 0 else blow(37, 46, 48, 56)
        offset = P(
            0.027 * s * rise,
            -0.212 * walk * cos(p) * s + size * advance,
            0.201 * rise + 0.123 * 4 * advance * (1 - advance),
        )
        if s < 0:
            offset += P(-0.132 * knee, -0.247 * knee, 0.165 * 4 * knee * (1 - knee))
        else:
            offset += P(0.126 * fall, 0.173 * fall, 0.084 * 4 * fall * (1 - fall))
        origin = root + shift + hip @ (a - root)
        left, right, extra = solve(a, k, h, origin, h + offset, F + R * 0.163 * s)
        key(n, hip.inverted() @ left, hip.inverted() @ extra)
        key(n + ".Shin", left.inverted() @ right)
        key(n + ".Foot", right.inverted() @ Q(R, 0.147 * rise))
    # Grips are targets for both the arm IK and the chain. The chain is
    # taut before the forward step lands and sags again on recovery.
    ends = []
    for s in sides:
        n = f"Arm.{s}"
        a, k, h = hands[s]
        half = (
            0.665
            + 0.023 * breathe
            - 0.168 * gather
            + 0.271 * stretch
            - 0.217 * sink
            - 0.099 * hit
            - 0.112 * brace
            - 0.202 * pump
            + 0.216 * hoist
            + 0.081 * knee
        )
        end = P(
            s * half
            + 0.053 * gait
            - 0.079 * gather
            + 0.08 * load
            - 0.087 * sink
            + 0.072 * hit
            - 0.081 * knee,
            0.626
            + 0.074 * s
            + 0.037 * breathe
            - 0.178 * s * gait
            + 0.19 * gather
            + 0.164 * stretch
            - 0.074 * s * stretch
            - 0.152 * load
            + 0.849 * slam
            + 0.483 * sink
            + 0.171 * hit
            + 0.219 * brace
            + 0.337 * pump
            + 0.522 * hoist
            + 0.151 * rock
            + 0.312 * knee
            + 0.327 * fall,
            1.053
            + 0.048 * breathe
            + 0.091 * gait * s
            + 0.151 * gather
            + 0.393 * stretch
            + 0.233 * load
            - 0.278 * slam
            + 0.112 * sink
            + 0.446 * hit
            + 0.111 * brace
            + 0.319 * pump
            + 1.414 * hoist
            + 0.203 * rock
            - 0.094 * knee
            - 0.129 * fall,
        )
        ends.append(end)
        punch = Q(
            R,
            -0.121 * gait * s
            - 0.314 * gather
            - 0.596 * stretch
            - 0.304 * slam
            + 0.104 * sink
            - 0.227 * hit
            - 0.898 * hoist
            + 0.234 * fall,
        ) @ Q(
            F,
            s
            * (
                0.111 * stretch
                + 0.168 * slam
                + 0.136 * hit
                + 0.211 * pump
                - 0.231 * knee
            ),
        )
        wrist = end - punch @ grip[s]
        origin = root + shift + hip @ (waist - root) + upper @ (a - waist)
        left, right, extra = solve(a, k, h, origin, wrist, P(s * 0.662, -1, -0.421))
        key(n, upper.inverted() @ left, upper.inverted() @ extra)
        key(n + ".Forearm", left.inverted() @ right)
        key(n + ".Fist", right.inverted() @ punch)
        for i in range(3):
            key(
                n + f".Knuckle.{i}",
                Q(
                    R,
                    0.043 * wind * sin(3 * p + 0.561 * i)
                    + 0.268 * stretch
                    + 0.144 * slam
                    - 0.194 * sink
                    - 0.177 * hit
                    + 0.316 * pump
                    + 0.112 * hoist
                    - 0.391 * fall,
                ),
            )
    pull = -Z + F * (
        0.083 * breathe
        + 0.131 * gait
        + 0.274 * gather
        + 0.197 * slam
        + 0.036 * sink
        + 0.216 * brace
        + 0.346 * fall
    )
    points = span(*ends, pull)
    for i in range(count):
        q = (rest[i + 1] - rest[i]).rotation_difference(points[i + 1] - points[i])
        key(
            f"Span.{i}",
            hip.inverted() @ q,
            hip.inverted() @ (points[i] - root - shift) - (rest[i] - root),
        )


bake(rig, counts, pose)
