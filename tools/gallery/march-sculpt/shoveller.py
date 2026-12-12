"""Wayside Shoveller. Run on the restored Graven Road blend at 24 fps."""

import sys
from pathlib import Path
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
import harbor_mesh as quay

quay.begin("wayside_shoveller", 41, 52534, "The Graven Road")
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
root = P(0, -0.076, 0.721)
collar = P(0, 0.274, 0.973)
head = P(0, 0.614, 1.071)
jaw = P(0, 1.027, 0.849)
tail = P(0, -0.857, 0.822)
quay.root_at(root, head)
joint("Ruff", collar, head, "Root")
quay.bones["Head"].parent = quay.bones["Ruff"]
joint("Jaw", jaw, jaw + P(0, 0.233, -0.104), "Head")
joint("Plume", tail, P(0, -1.112, 0.372), "Root")
limbs = {}
gravel = {}
for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    c = A(0.193, 0.761, 1.192)
    joint(f"Ear.{s}", c, c + A(0.074, 0.051, 0.102), "Head")
    c = A(0.171, 0.961, 1.001)
    joint(f"Lid.{s}", c, c + A(0.036, 0.032, -0.054), "Head")
    joint(f"Cheek.{s}", c, c + A(0.112, -0.177, -0.154), "Head")
    for j, (a, k, h, q) in enumerate(
        [
            (
                A(0.339, 0.361, 0.848),
                A(0.532, 0.453, 0.596),
                A(0.539, 0.813, 0.223),
                A(0.576, 1.214, 0),
            ),
            (
                A(0.264, -0.562, 0.672),
                A(0.396, -0.738, 0.372),
                A(0.422, -0.726, 0.134),
                A(0.444, -0.475, 0),
            ),
        ]
    ):
        n = f"Leg.{s}.{j}"
        joint(n, a, k, "Root" if j else "Ruff")
        joint(n + ".Wrist", k, h, n)
        joint(n + ".Paw", h, q, n + ".Wrist")
        joint(n + ".Claw", h.lerp(q, 0.472), q, n + ".Paw")
        limbs[n] = s, j, a, k, h, q
for i in range(15):
    c = P(-0.45 + rng.uniform(-0.148, 0.138), 1.091 + rng.uniform(-0.072, 0.076), 0.041)
    n = f"Gravel.{i}"
    joint(n, c, c + Z * 0.071, "Root")
    gravel[n] = c
quay.sculpt()
ruff = group("Ruff")
streak = material("Black mask", (0.018, 0.012, 0.011))
salt = material("Grey guard", (0.143, 0.116, 0.089))
cream = material("Honeysuckle", (0.449, 0.331, 0.249))
blaze = material("Winter white", (0.613, 0.487, 0.392))
oxide2 = material("Orange keratin", (0.199, 0.071, 0.041))
rooted = material("Root", (0.081, 0.036, 0.021))
snuff = material("Lip", (0.113, 0.048, 0.034))


# The undercoat carries the value pattern. Coarse clumps and long,
# differently coloured guard hairs sweep back over it in staggered rows.
def lock(p, d, r, w, m):
    axis = d.normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def hair(t, v):
        b = v * tau
        return (
            p
            + d * t
            + r * (0.62 * sin(pi * t) * x + (x * cos(b) + y * sin(b)) * (1 - t * t)),
            w,
            (v, t),
        )

    grid(3, 3, hair, m)


sections = [
    (-0.963, 0.739, 0.031, 0.063),
    (-0.823, 0.776, 0.249, 0.319),
    (-0.634, 0.762, 0.396, 0.43),
    (-0.397, 0.787, 0.458, 0.478),
    (-0.091, 0.828, 0.492, 0.511),
    (0.157, 0.876, 0.464, 0.513),
    (0.371, 0.916, 0.421, 0.434),
    (0.536, 0.987, 0.361, 0.336),
    (0.712, 1.023, 0.239, 0.196),
]


def coat(t, a):
    d, z, x, h = profile(sections, t)
    ripple = 0.012 * cos(16 * a - 17 * t) + 0.009 * sin(9 * a + 41 * t)
    p = P((x + ripple) * sin(a), d, z + (h + ripple) * cos(a))
    return p, mix("Root", "Ruff", quay.ease((t - 0.572) / 0.349))


def skin(t, v):
    p, w = coat(t, v * tau)
    return p, w, uv(296 + 103 * sin(tau * v), 314 - 148 * t - 43 * cos(v * tau))


grid(45, 44, skin, back, True)
gray = [streak, umber, chestnut, gloss, salt, rust, mink]
white = [mink, silt, cream, ivory, blaze]
black = [ink, streak, seal, umber]
for j in range(1241):
    t = rng.uniform(0.052, 0.976)
    a = rng.uniform(-pi, pi)
    p, w = coat(t, a)
    n = R * sin(a) + Z * cos(a)
    length = rng.uniform(0.086, 0.239)
    d = (
        n * rng.uniform(0.018, 0.079)
        - F * length
        - Z * rng.uniform(0.033, 0.138)
        + R * 0.024 * sin(3 * a + 34 * t)
    )
    if n.z < -0.341:
        d.z = max(d.z, -0.057)
    shade = (
        black
        if abs(a) > 2.151
        else white if t > 0.728 and 0.923 < abs(a) < 1.839 else gray
    )
    lock(p - n * 0.009, d, rng.uniform(0.011, 0.032), w, rng.choice(shade))
    lock(p + n * 0.011, d * 1.21, 0.003, w, rng.choice(shade))
plume = group("Plume")
tip = P(0, -1.119, 0.391)
d = tip - tail
oval(
    tail + 0.41 * d,
    R * 0.139,
    d * 0.637,
    R.cross(d).normalized() * 0.116,
    back,
    plume,
    14,
    10,
    uv(327, 365),
)
for i in range(136):
    t = rng.uniform(0.043, 0.927)
    a = i * 2.399
    e = R * cos(a) + d.normalized().cross(R) * sin(a)
    lock(
        tail + d * t + e * (0.103 - 0.036 * t),
        0.283 * d + 0.059 * e,
        0.018,
        plume,
        rng.choice(white if cos(a) > 0.158 else gray),
    )
for n, (s, j, a, k, h, q) in limbs.items():
    for l, p, end, width in [
        (n, a, k, 0.162 if j else 0.204),
        (n + ".Wrist", k, h, 0.118 if j else 0.164),
    ]:
        w = group(l)
        d = (end - p).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        curve = lambda t: p.lerp(end, t) + R * s * 0.037 * sin(pi * t)
        thick = lambda t: width * (1 - 0.267 * t + 0.154 * sin(t * pi))
        tube(
            curve, thick, w, front, 15, 12, lambda t, v: uv(203 + 41 * v, 302 + 96 * t)
        )
        oval(p, x * width, y * width, d * width, back, w, 13, 9, uv(214, 353))
        for i in range(139):
            t = rng.uniform(0.069, 0.979)
            b = i * 2.399
            e = x * cos(b) + y * sin(b)
            u = (
                e * rng.uniform(0.031, 0.081)
                + d * rng.uniform(0.051, 0.139)
                - F * 0.029
            )
            if l.endswith(".Wrist"):
                u *= 1 - (0.79 if j else 0.55) * t**2
            lock(
                curve(t) + e * thick(t) * 0.957,
                u,
                rng.uniform(0.009, 0.028),
                w,
                rng.choice(black if j else gray),
            )
    paw = group(n + ".Paw")
    nails = group(n + ".Claw")
    scale = 0.63 if j else 1
    line = lambda t: h.lerp(q, t) + Z * 0.036 * scale * sin(t * pi)
    oval(
        line(0.244),
        R * 0.181 * scale,
        F * 0.162 * scale,
        Z * 0.128 * scale,
        front,
        paw,
        16,
        9,
        uv(251, 421),
    )
    # Fluted overlapping scales on the wrist lead into separate digits.
    for u in range(4):
        for i in range(5):
            g = i - 2
            c = (
                line(0.043 + u * 0.126)
                + P(g * 0.065, 0.033 * cos(g), 0.122 - 0.013 * g * g) * scale
            )

            def shield(t, v):
                a = tau * v
                size = (1 - 0.87 * t**3) * scale
                return (
                    c
                    + P(
                        0.047 * cos(a) * size,
                        0.131 * scale * t,
                        0.038 * sin(a) * size - 0.067 * scale * t,
                    ),
                    paw,
                    uv(238 + 46 * v, 382 + 39 * t),
                )

            grid(5, 7, shield, front, True)
            tube(
                lambda t: c
                + P(0.021 * sin(5 * t), 0.128 * t, 0.038 * (1 - t * t) - 0.068 * t)
                * scale,
                lambda t: 0.008 * scale * (1 - t),
                paw,
                rng.choice([oxide2, rooted, bronze]),
                6,
                5,
            )
    for i in range(5):
        g = i - 2
        b = line(0.381) + P(0.066 * g, -0.009 * g * g, 0.004) * scale
        end = q + P(0.091 * g, -0.019 * g * g, 0) * scale
        oval(
            b,
            R * 0.048 * scale,
            F * 0.087 * scale,
            Z * 0.061 * scale,
            front,
            paw,
            10,
            7,
            uv(292, 451),
        )
        arc = lambda t: b.lerp(end, t) + Z * 0.044 * scale * sin(pi * t)
        tube(
            arc,
            lambda t: 0.046 * scale * (1 - t**1.566),
            nails,
            front,
            13,
            8,
            lambda t, v: uv(286 + 21 * v, 437 + 73 * t),
        )
        for j1 in sides:
            tube(
                lambda t: arc(t) + P(0.023 * j1, 0, 0.033) * scale * (1 - t**1.566),
                lambda t: 0.007 * scale * (1 - t),
                nails,
                oxide2 if j1 > 0 else rust,
                9,
                4,
            )
        for u in (0.053, 0.218):
            oval(
                arc(u),
                R * 0.047 * scale,
                F * 0.033 * scale,
                Z * 0.044 * scale,
                rooted if u < 0.1 else oxide2,
                nails,
                9,
                5,
            )
for i, (n, c) in enumerate(gravel.items()):
    g = rng.uniform(0.017, 0.041)
    oval(
        c,
        R * g,
        F * g * 0.873,
        Z * g * 0.683,
        rng.choice([chestnut, gloss, sand, rust]),
        group(n),
        7,
        5,
    )
# Hand-fit the cream blaze, dark eye stripes, and lower cheek patch
# to successive sections of the skull. The tapered muzzle drops as
# it narrows, keeping the black nose distinct in silhouette.
rings = [
    (0.509, 1.04, 0.239, 0.208),
    (0.674, 1.07, 0.303, 0.261),
    (0.799, 1.048, 0.289, 0.241),
    (0.944, 0.996, 0.221, 0.193),
    (1.072, 0.917, 0.164, 0.149),
    (1.181, 0.856, 0.124, 0.102),
    (1.264, 0.821, 0.084, 0.069),
    (1.297, 0.817, 0.047, 0.034),
]


def muzzle(t, a):
    d, z, x, h = profile(rings, t)
    return P(x * sin(a), d + 0.123 * h * cos(a), z + h * cos(a))


def paint(t, a):
    p = muzzle(t, a * tau)
    return (
        p,
        skull,
        uv(311 + 145 * t + 19 * sin(tau * a), 177 + 119 * t - 59 * cos(tau * a)),
    )


grid(29, 37, paint, front, True)


def bounds(t):
    return [
        0,
        0.253 + 0.467 * t + 0.021 * sin(19 * t),
        0.881 + 0.631 * t - 0.054 * cos(9 * t),
        1.896 + 0.334 * t,
        pi,
    ]


for s in sides:

    def A(x, d, z):
        return P(x * s, d, z)

    cheek = group(f"Cheek.{s}")
    for i in range(4):

        def band(t, v):
            u = 0.951 * t
            line = bounds(u)
            a = line[i] + v * (line[i + 1] - line[i])
            p = muzzle(u, s * a) + A(sin(a), 0.033, cos(a)) * 0.004
            if i == 1:
                return p, skull, uv(322 + 98 * u + 11 * v, 172 + 108 * u + 17 * v)
            return p, skull, uv(241 + 103 * u + 11 * v, 205 + 67 * u + 26 * v)

        grid(27, 8, band, [cream, streak, silt, seal][i], s == 1)
    for j in range(454):
        t = rng.uniform(0.017, 0.967)
        a = rng.uniform(0.013, 2.613)
        b = bounds(t)
        normal = A(sin(a), 0.019, cos(a))
        d = (
            normal * rng.uniform(0.012, 0.044)
            - F * rng.uniform(0.046, 0.112)
            - Z * rng.uniform(0.009, 0.046)
        )
        mat = rng.choice(black if b[1] < a < b[2] or a > b[3] else white)
        lock(
            muzzle(t, s * a) + normal * 0.003,
            d * (1.29 - t),
            rng.uniform(0.002, 0.012),
            skull,
            mat,
        )
    # Layer longer cream whisker pads over a black cheek.
    for i in range(101):
        t = rng.uniform(0.014, 0.479)
        a = rng.uniform(1.13, 2.246)
        c = muzzle(t, s * a)
        d = A(0.044, -rng.uniform(0.123, 0.274), -0.061 - 0.116 * (a - 1.13))
        lock(
            c,
            d,
            rng.uniform(0.007, 0.024),
            cheek,
            rng.choice(black if a > 1.847 else white),
        )
    c = A(0.213, 0.734, 1.196)
    w = group(f"Ear.{s}")
    oval(c, R * 0.086, F * 0.051, Z * 0.103, streak, w, 14, 9)
    oval(c + F * 0.044, R * 0.067, F * 0.019, Z * 0.066, ink, w, 13, 8)
    for j in range(74):
        t = rng.uniform(-1.727, 1.729)
        d = A(0.081 * sin(t), 0, 0.087 * cos(t))
        lock(
            c + d,
            d * 0.369 - F * 0.033,
            0.007,
            w,
            rng.choice(white if j % 4 == 1 else gray),
        )
    c = A(0.187, 1.011, 1.032)
    axis = A(0.553, 0.814, 0.118).normalized()
    side = axis.cross(Z).normalized()
    for depth, r, m in (
        (-0.029, 0.052, seal),
        (-0.011, 0.053, ink),
        (0.014, 0.041, honey),
        (0.023, 0.029, honey),
        (0.03, 0.02, jet),
    ):
        oval(
            c + depth * axis,
            side * r,
            axis * r * 0.668,
            Z * 0.827 * r,
            m,
            skull,
            15,
            10,
        )
    bead(c + axis * 0.044 + Z * 0.011 - R * 0.004, 0.006, skull, shine)
    for j in sides:
        lid = group(f"Lid.{s}") if j > 0 else skull
        tube(
            lambda t: c
            + axis * 0.033
            + side * 0.114 * (t - 0.5)
            + Z * (j * 0.031 * sin(pi * t) - s * 0.019 * (t - 0.5)),
            lambda t: 0.006 + 0.003 * sin(pi * t),
            lid,
            streak,
            14,
            6,
        )
    brow = lambda t: c + A(0.047 - 0.121 * t, -0.121 + 0.226 * t, 0.079 - 0.076 * t)
    tube(brow, lambda t: 0.019 * sin(pi * t) ** 0.563, group(f"Lid.{s}"), seal, 14, 7)
    for i in range(14):
        c1 = A(
            0.084 + 0.024 * sin(i), 1.172 + 0.076 * rng.random(), 0.821 + 0.031 * cos(i)
        )
        d = A(
            rng.uniform(0.071, 0.179),
            rng.uniform(0.021, 0.122),
            rng.uniform(-0.079, 0.048),
        )
        bead(c1, 0.006, skull, snuff)
        tube(
            lambda t: c1 + d * t + Z * 0.016 * sin(pi * t),
            lambda t: 0.002 * (1 - t),
            skull,
            ivory,
            7,
            3,
        )
    nostril = A(0.039, 1.324, 0.843)
    oval(nostril, R * 0.021, F * 0.014, Z * 0.014, jet, skull, 11, 7)
    tube(
        lambda t: nostril + A(0.023 * cos(pi * t), 0.009, 0.016 * sin(pi * t)),
        0.005,
        skull,
        gloss,
        10,
        5,
    )
    tube(
        lambda t: A(0.076 + 0.068 * t, 1.247 - 0.189 * t, 0.769 + 0.059 * t),
        lambda t: 0.011 * sin(pi * t),
        skull,
        ink,
        11,
        6,
    )
    for j in range(4):
        thorn(
            A(0.071 + 0.012 * j, 1.213 - 0.031 * j, 0.767 + 0.011 * j),
            A(-0.011, 0.007, -0.031),
            0.011,
            skull,
            sand,
        )
oval(P(0, 1.275, 0.839), R * 0.081, F * 0.054, Z * 0.046, seal, skull, 18, 11)
chin = group("Jaw")
oval(P(0, 1.123, 0.744), R * 0.096, F * 0.144, Z * 0.046, snuff, chin, 15, 9)
oval(
    P(0, 1.122, 0.721),
    R * 0.102,
    F * 0.143,
    Z * 0.034,
    front,
    chin,
    17,
    9,
    uv(429, 338),
)
for s in sides:
    # Fine fur follows each stripe over the changing muzzle section.
    for j in range(482):
        t = rng.uniform(0.139, 0.914)
        a = rng.uniform(0.019, 1.78)
        b = bounds(t)
        hue = rng.choice(black if b[1] < a < b[2] else white)
        u = t - rng.uniform(0.038, 0.139)
        r = R * s * sin(a) + Z * cos(a)
        start = muzzle(t, s * a) + r * 0.005
        end = muzzle(u, s * (a + 0.046 * sin(j * 7))) + r * rng.uniform(0.011, 0.026)
        if (start - P(s * 0.187, 1.011, 1.032)).length < 0.064:
            continue
        lock(start, end - start, rng.uniform(0.002, 0.008), skull, hue)
    for j in range(38):
        c = P(s * 0.208, 0.765, 1.21) + P(s * 0.067 * cos(j), 0.039, 0.069 * sin(j))
        lock(
            c, P(s * 0.047, -0.053, 0.021), 0.006, group(f"Ear.{s}"), rng.choice(white)
        )
quay.finish("Wayside Shoveller")
counts = (92, 30, 66, 18, 70, 54)
support = {}
for n, (s, j, a, k, h, q) in limbs.items():
    support[n] = [
        [v - p for v, w in zip(quay.verts, quay.weights) if w[0][0] == n + suffix]
        for p, suffix in ((h, ".Paw"), (h.lerp(q, 0.472), ".Claw"))
    ]
stones = {}


def pose(name, t, p, key, beat):
    move = name == "Move"
    idle = name == "Idle"
    gait = move * sin(p)
    breath = idle * sin(2 * p)
    flow = 1 if idle or move else 0.5 - 0.5 * cos(p)
    listen = beat("Idle", 0.057, 0.177, 0.279, 0.441) - beat(
        "Idle", 0.428, 0.576, 0.678, 0.961
    )
    blink = beat("Idle", 0.144, 0.18, 0.193, 0.23) + beat(
        "Idle", 0.616, 0.651, 0.663, 0.693
    )

    def scoop(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    shiftweight = scoop(0, 10, 16, 28)
    plant = scoop(3, 11, 11, 16)
    drag = scoop(14, 27, 29, 38)
    tuck = scoop(19, 29, 32, 41)
    load = scoop(13, 17, 29, 36)
    fling = scoop(28, 41, 41, 59)
    impact = scoop(36, 41, 41, 47)
    swing = scoop(41, 48, 51, 62)
    hit = beat("Hit", 0, 0.177, 0.258, 0.489)
    brace = beat("Hit", 0.24, 0.531, 0.657, 0.973)
    growl = beat("Victory", 0, 0.277, 0.374, 0.519)
    rear = beat("Victory", 0.317, 0.56, 0.731, 0.961)
    buckle = beat("Yield", 0, 0.201, 0.237, 0.421)
    slump = beat("Yield", 0.178, 0.477)
    drop = beat("Yield", 0.406, 0.751)
    rest = beat("Yield", 0.681, 0.953)
    shift = P(
        0.056 * gait
        + 0.046 * listen
        + 0.104 * shiftweight
        - 0.118 * drag
        - 0.081 * tuck
        + 0.071 * fling
        + 0.161 * swing
        + 0.165 * hit
        - 0.089 * brace
        + 0.097 * growl
        - 0.087 * rear
        + 0.131 * buckle
        - 0.162 * slump,
        0.021 * breath
        + 0.049 * shiftweight
        - 0.137 * drag
        - 0.073 * tuck
        + 0.232 * fling
        + 0.047 * impact
        - 0.033 * swing
        - 0.124 * hit
        + 0.081 * brace
        + 0.067 * growl
        - 0.139 * rear
        + 0.071 * slump
        + 0.064 * drop,
        0.016 * breath
        - 0.047 * gait * gait
        - 0.042 * shiftweight
        - 0.143 * drag
        + 0.014 * fling
        - 0.029 * impact
        - 0.098 * swing
        + 0.041 * hit
        - 0.176 * brace
        - 0.121 * growl
        + 0.064 * rear
        - 0.114 * buckle
        - 0.126 * slump
        - 0.062 * drop
        - 0.034 * rest,
    )
    rot = (
        Q(
            Z,
            0.068 * gait
            + 0.092 * listen
            + 0.127 * shiftweight
            - 0.228 * drag
            + 0.161 * fling
            + 0.17 * swing
            + 0.211 * hit
            - 0.139 * brace
            + 0.121 * growl
            - 0.197 * rear
            - 0.161 * buckle
            + 0.186 * drop,
        )
        @ Q(
            R,
            0.037 * breath
            + 0.068 * shiftweight
            + 0.091 * drag
            - 0.091 * fling
            + 0.148 * swing
            - 0.087 * hit
            + 0.112 * brace
            + 0.143 * growl
            - 0.24 * rear
            + 0.081 * slump
            + 0.047 * drop,
        )
        @ Q(
            F,
            0.061 * gait
            - 0.061 * shiftweight
            + 0.121 * drag
            - 0.171 * fling
            - 0.127 * swing
            + 0.161 * hit
            + 0.134 * slump
            + 0.126 * rest,
        )
    )
    upper = Q(
        Z,
        0.047 * listen
        - 0.096 * gait
        + 0.123 * shiftweight
        - 0.231 * drag
        + 0.163 * fling
        + 0.159 * swing
        + 0.166 * hit
        - 0.098 * brace
        + 0.223 * growl
        + 0.196 * buckle
        - 0.178 * drop,
    ) @ Q(
        R,
        0.047 * breath
        + 0.118 * shiftweight
        + 0.089 * drag
        - 0.116 * fling
        + 0.047 * swing
        - 0.087 * hit
        + 0.097 * brace
        - 0.069 * growl
        - 0.094 * rear
        + 0.073 * slump,
    )
    look = (
        Q(
            Z,
            0.331 * listen
            - 0.113 * gait
            - 0.361 * shiftweight
            + 0.171 * drag
            - 0.326 * fling
            - 0.131 * swing
            + 0.226 * hit
            - 0.176 * brace
            + 0.197 * growl * sin(3 * p)
            - 0.239 * slump
            + 0.17 * rest,
        )
        @ Q(
            R,
            -0.061 * breath
            - 0.048 * shiftweight
            + 0.119 * tuck
            + 0.076 * fling
            - 0.144 * impact
            + 0.108 * swing
            - 0.163 * hit
            + 0.054 * brace
            - 0.189 * growl
            - 0.264 * rear
            + 0.087 * slump
            + 0.039 * rest,
        )
        @ Q(
            F,
            0.079 * listen
            - 0.124 * drag
            + 0.138 * fling
            - 0.12 * hit
            + 0.307 * drop
            + 0.157 * rest,
        )
    )
    key("Root", rot, shift)
    key("Ruff", upper)
    key("Head", look)
    key(
        "Jaw",
        Q(
            R,
            0.052 * flow * (1 - cos(3 * p))
            + 0.128 * shiftweight
            + 0.071 * tuck
            + 0.216 * fling
            - 0.024 * impact
            + 0.24 * hit
            + 0.316 * growl
            + 0.279 * rear
            + 0.11 * buckle
            - 0.053 * rest,
        ),
    )
    key(
        "Plume",
        Q(
            Z,
            0.222 * gait
            + 0.181 * listen
            + 0.35 * drag
            - 0.213 * fling
            + 0.19 * hit
            + 0.342 * rear
            - 0.229 * drop,
        )
        @ Q(
            R,
            0.066 * breath
            + 0.151 * shiftweight
            + 0.092 * drag
            + 0.173 * fling
            + 0.229 * swing
            + 0.119 * hit
            + 0.179 * brace
            + 0.249 * growl
            + 0.411 * rear
            + 0.317 * slump
            + 0.31 * drop,
        ),
    )
    for s in sides:
        ear = beat(
            "Idle",
            0.326 + 0.189 * s,
            0.417 + 0.189 * s,
            0.49 + 0.189 * s,
            0.618 + 0.189 * s,
        )
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.126 * breath
                    + 0.201 * ear
                    - 0.276 * shiftweight
                    - 0.297 * drag
                    - 0.398 * fling
                    - 0.316 * hit
                    + 0.188 * brace
                    + 0.179 * growl
                    - 0.297 * slump
                ),
            )
            @ Q(
                R,
                -0.151 * gait
                - 0.294 * ear
                - 0.16 * shiftweight
                - 0.286 * fling
                - 0.196 * hit
                + 0.214 * rear
                - 0.317 * rest,
            ),
        )
        lid = blink + hit + drop
        key(
            f"Lid.{s}",
            Q(F, s * (0.078 * listen + 0.141 * fling - 0.107 * growl + 0.118 * slump)),
            Z * (-0.036 * lid - 0.014 * drag + 0.006 * rear),
        )
        key(
            f"Cheek.{s}",
            Q(
                R,
                0.063 * flow * sin(3 * p + s)
                + 0.144 * drag
                - 0.197 * fling
                + 0.164 * hit
                + 0.178 * growl
                + 0.273 * rear
                - 0.133 * drop,
            ),
        )
    for n, (s, j, a, k, h, q) in limbs.items():
        sign = s * (1 - 2 * j)
        u = move * max(0, sin(p) * sign) ** 2
        active = s == -1 and j == 0
        sink = slump if sign == 1 else beat("Yield", 0.481, 0.821)
        lift = rear if not j else 0
        toe = Q(R, -0.119 * u - 0.352 * lift) @ Q(Z, s * (0.099 * u + 0.147 * sink))
        nail = Q(R, 0.123 * u + 0.046 * lift)
        delta = P(
            0.043 * s * u + 0.123 * s * sink,
            -0.18 * move * sign * cos(p) - 0.148 * sink,
            0.131 * u + 0.133 * 4 * sink * (1 - sink) + 0.245 * lift,
        )
        if active:
            delta += P(
                -0.088 * shiftweight - 0.041 * drag + 0.582 * fling + 0.166 * swing,
                0.156 * shiftweight
                - 0.249 * drag
                + 0.614 * fling
                + 0.113 * impact
                - 0.241 * swing,
                0.204 * plant + 0.387 * fling + 0.053 * impact + 0.186 * swing,
            )
            toe = (
                toe
                @ Q(
                    Z,
                    -0.19 * shiftweight + 0.094 * drag + 0.319 * fling + 0.156 * swing,
                )
                @ Q(R, 0.167 * plant + 0.116 * drag - 0.296 * fling + 0.118 * swing)
            )
            nail = nail @ Q(
                R, 0.072 * load - 0.141 * drag - 0.21 * fling + 0.153 * swing
            )
        else:
            if j:
                step = scoop(20, 36, 44, 58) if s < 0 else 0
                delta += P(
                    0.033 * s * step, 0.169 * step, 0.117 * 4 * step * (1 - step)
                )
        c = h.lerp(q, 0.472)
        heel = q + delta + toe @ (h - c + nail @ (c - q))
        pad = heel + toe @ (c - h)
        normal = toe.inverted() @ Z
        low = min(
            heel.z + min(normal.dot(v) for v in support[n][0]),
            pad.z + min((nail.inverted() @ normal).dot(v) for v in support[n][1]),
        )
        heel.z -= min(0, low)
        if active:
            pad = heel + toe @ (c - h)
            palm = toe @ nail
        hip = (
            root
            + shift
            + rot @ (a - root if j else collar - root + upper @ (a - collar))
        )
        axis = (h - a).normalized()
        left, right, extra = solve(a, k, h, hip, heel, k - a - axis * (k - a).dot(axis))
        parent = rot if j else rot @ upper
        key(n, parent.inverted() @ left, parent.inverted() @ extra)
        key(n + ".Wrist", left.inverted() @ right)
        key(n + ".Paw", right.inverted() @ toe)
        key(n + ".Claw", nail)
    for i, (n, c0) in enumerate(gravel.items()):
        age = t * 66 - (33 + i % 5)
        if name == "Attack" and -13 <= age <= 24:
            offset = P(-0.124 + 0.018 * i, 0.163 + 0.037 * cos(i), 0.043)
            c = pad + palm @ offset
            if age <= 0:
                stones[n] = c
            else:
                c = stones.get(n, c) + P(
                    (0.029 + 0.03 * sin(i * 6.9)) * age,
                    (0.046 + 0.012 * cos(i)) * age,
                    0.138 * age - 0.00851 * age * age,
                )
            scale = quay.ease((age + 12) / 7) * quay.ease((c.z - 0.037) / 0.11)
            c.z = max(0.038, c.z)
            key(
                n,
                rot.inverted() @ Q(R, 0.314 * age) @ Q(F, 0.262 * age),
                rot.inverted() @ (c - root - shift) - (c0 - root),
            )
        else:
            key(n, Q(), root - c0)
            scale = 0
        bone = rig.pose.bones[n]
        bone.scale = (max(scale, 0.001),) * 3
        bone.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )


bake(rig, counts, pose)
