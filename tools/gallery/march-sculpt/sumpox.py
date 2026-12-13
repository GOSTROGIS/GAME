"""Sump Ox of the Drowning Font. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from math import sin, cos, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as abbey
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    umber,
    bronze,
    iron,
    ease,
)

front = abbey.front = paint(
    "Brindled coat",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/sump_ox.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = abbey.rig = bpy.data.objects.new(
    "Ninth Hour", bpy.data.armatures.new("Blind aurochs")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = abbey.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 29 * pi / 180)
R = abbey.R = turn @ X
F = abbey.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(903)


def uv(x, y):
    return x / 740, 1 - y / 493.333333


def tex(x, y, w, h):
    return lambda t, v: uv(x + w * t, y + v * h)


black = material("Matted sable", (0.016, 0.011, 0.009))
rust = material("Dried peat", (0.067, 0.038, 0.021))
flax = material("Cream", (0.361, 0.243, 0.162))
dun = material("Burr", (0.136, 0.082, 0.049))
rat = material("Ash brown", (0.062, 0.051, 0.042))
bone = material("Ghost", (0.54, 0.481, 0.365))
age = material("Patinated brass", (0.103, 0.126, 0.086))
green = material("Bottle rim", (0.138, 0.199, 0.071))
pool = material("Deep green", (0.006, 0.018, 0.016))
tide = material("Waterline", (0.075, 0.111, 0.064))
spark = material("Window light", (0.437, 0.57, 0.448))
ivory = material("Rolled linen", (0.756, 0.671, 0.52))
sack = material("Sleeve", (0.628, 0.531, 0.419))
fog = material("Cataract", (0.704, 0.656, 0.531))
for m in [pool, tide, spark, fog, green]:
    m.roughness = 0.143
    m.metallic = 0.314
glass = material("Cloister glass", (0.079, 0.178, 0.067))
glass.use_nodes = True
bs = glass.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.063, 0.127, 0.029, 1)
bs.inputs["Alpha"].default_value = 0.197
bs.inputs["Metallic"].default_value = 0.136
bs.inputs["Roughness"].default_value = 0.179
glass.surface_render_method = "BLENDED"


def tuft(a, b, c, w, r, m, patch=(223, 231)):
    # Taper each wet lock around its own spine so it reads edge on too.
    d = (c - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def fiber(t, u):
        v = (a.lerp(b, t)).lerp(b.lerp(c, t), t)
        p = v + (x * cos(tau * u) + y * 0.661 * sin(tau * u)) * r * (1 - 0.942 * t * t)
        return p, w, uv(patch[0] + u * 9, patch[1] + t * 21)

    grid(3, 4, fiber, m)


def ring(c, u, v, w, r, m, n=26):
    tube(lambda t: c + u * cos(t * tau) + v * sin(t * tau), r, w, m, n, 6)


def coatlock(p, d, w, r, patch, lean):
    tuft(p, p + d * 0.546 + lean, p + d, w, r, front, patch)


body = group("Root")
face = group("Head")
origin = P(0, 0, 1.26)
neck = P(0, 0.841, 1.756)
skull = P(0, 1.274, 1.779)
nose = P(0, 1.541, 1.269)
drain = P(0, 1.039, 0.931)
abbey.root_at(origin, neck)
joint("Muzzle", nose, nose + F * 0.128, "Head")
joint("Drain", drain, drain - Z * 0.264, "Root")
joint("Splash", P(0, 1.088, 0.018), P(0, 1.088, 0.09), "Root")
for s in sides:
    p = skull + P(s * 0.247, -0.035, -0.065)
    joint(f"Ear.{s}", p, p + R * s * 0.247, "Head")
    p = skull + P(s * 1.081, 0.049, -0.176)
    joint(f"Flood.{s}", p, p + Z * 0.29, "Head")
joint(
    "Sleeve", skull + P(-1.12, 0.049, -0.138), skull + P(-1.337, 0.074, -0.073), "Head"
)
joint("Withers", P(0, 0.36, 1.78), P(0, 0.36, 2.104), "Root")
tail = [
    P(0, -1.499, 1.354),
    P(-0.071, -1.753, 0.963),
    P(-0.211, -1.857, 0.514),
    P(-0.272, -1.844, 0.196),
]
for j in range(3):
    joint(f"Tail.{j}", tail[j], tail[j + 1], "Root")
legs = []
for s in sides:
    for j in range(2):
        if j == 0:
            p = P(0.407 * s, 0.483, 1.297)
            k = P(0.509 * s, 0.584, 0.669)
            h = P(0.632 * s, 0.61 - 0.118 * s, 0.186)
        else:
            p = P(0.347 * s, -1.021, 1.215)
            k = P(0.395 * s, -1.335, 0.661)
            h = P(0.515 * s, -1.321 + 0.128 * s, 0.186)
        n = f"Leg.{j}.{s}"
        joint(n, p, k, "Root")
        joint(n + ".Lower", k, h, "Root")
        joint(n + ".Foot", h, h + F * 0.227, "Root")
        legs.append((n, p, k, h, j, s))
abbey.sculpt()
# The shoulder rises well above the hips. Keep a hollow above the knee.
profile_body = [
    (1.185, 1.616, 0.091, 0.139),
    (1.03, 1.403, 0.354, 0.579),
    (0.731, 1.476, 0.583, 0.855),
    (0.367, 1.571, 0.626, 0.883),
    (0.019, 1.461, 0.544, 0.833),
    (-0.428, 1.311, 0.524, 0.653),
    (-0.931, 1.236, 0.502, 0.543),
    (-1.249, 1.228, 0.438, 0.474),
    (-1.491, 1.247, 0.251, 0.308),
    (-1.617, 1.318, 0.021, 0.047),
]


def pelt(t, v):
    a = tau * (v - 0.5)
    d, z, x, h = profile(profile_body, t)
    w = (
        1
        + 0.012 * sin(32 * t + 8 * a)
        + 0.009 * sin(66 * t + 15 * a)
        + 0.007 * sin(91 * t - 5 * a)
    )
    p = P(x * sin(a) * w, d, z + h * w * cos(a))
    # Sample only brindled skin, outside the silhouette of the horns.
    x = 336 - 204 * t + 9 * sin(3 * a + t * 4) + 7 * cos(13 * t)
    y = 196 + 39 * (1 - cos(a)) + 6 * sin(t * 19 + a * 3) + 4 * cos(6 * a)
    return (
        p,
        mix("Root", "Withers", ease((p.z - 1.24) / 0.75) * ease((0.64 - t) / 0.261)),
        uv(x, y),
    )


grid(54, 44, pelt, front)
for i in range(621):
    t = rng.uniform(0.021, 0.928)
    a = rng.uniform(0.009, 0.991)
    p, w, st = pelt(t, a)
    length = 0.079 + rng.random() * 0.147
    if p.z > 1.78:
        direction = P(0.037 * sin(17 * a), -length, 0.009)
    else:
        direction = P(0.018 * cos(39 * t), -0.021, -length)
    patch = (st[0] * 740, (1 - st[1]) * 493 - 9)
    coatlock(
        p - direction * 0.115,
        direction,
        w,
        length * 0.124,
        patch,
        R * 0.016 * sin(24 * t) + Z * 0.016,
    )
# Brisket fringe, patinated circular grate and running water.
oval(
    P(0, 0.792, 1.134),
    R * 0.336,
    -F * 0.286,
    Z * 0.502,
    front,
    body,
    23,
    16,
    uv(380, 251),
)
for i in range(128):
    s = rng.choice(sides)
    x = rng.uniform(0.135, 0.339)
    p = P(s * x, 1.026 - 0.852 * x * x, 0.841 + rng.uniform(-0.058, 0.392))
    coatlock(
        p,
        P(0.041 * s, 0.038, -rng.uniform(0.188, 0.386)),
        body,
        0.027,
        (341 + rng.uniform(-34, 35), 264),
        F * 0.027,
    )
oval(drain, R * 0.191, -F * 0.042, Z * 0.196, age, body, 22, 12)
ring(drain + F * 0.039, R * 0.178, Z * 0.179, body, 0.022, bronze)
ring(drain + F * 0.05, R * 0.15, Z * 0.15, body, 0.009, age)
for i in range(10):
    bead(
        drain + P(0.174 * cos(tau * i / 10), 0.063, 0.174 * sin(tau * i / 10)),
        0.012,
        body,
        iron,
    )
for j in (-1, 0, 1):
    c = drain + Z * j * 0.068 + F * 0.054
    oval(c, R * (0.117 - 0.023 * j * j), -F * 0.009, Z * 0.021, pool, body, 16, 6)
    tube(
        lambda t: c
        + P((t - 0.5) * (0.192 - 0.059 * j * j), 0.006, 0.019 + 0.009 * sin(pi * t)),
        0.008,
        body,
        iron,
        12,
        5,
    )
for i in range(14):
    x = rng.uniform(-0.077, 0.077)
    y = rng.uniform(0.046, 0.093)
    length = rng.uniform(0.654, 0.856)

    def stream(t):
        return drain + P(
            x + 0.01 * sin(22 * t + i), y + 0.043 * sin(pi * t), -0.067 - length * t
        )

    tube(
        stream,
        lambda t: (0.006 + 0.003 * sin(24 * t + i)) * (1 - 0.63 * t),
        group("Drain"),
        pool if i % 4 else tide,
        15,
        5,
    )
    for j in range(2):
        c = stream(rng.uniform(0.21, 0.983))
        oval(
            c,
            R * 0.006,
            F * 0.007,
            Z * 0.025,
            rng.choice([pool, tide]),
            group("Drain"),
            6,
            4,
        )
for i in range(27):
    a = tau * i / 27
    c = P(0.121 * sin(a), 1.129 + 0.108 * cos(a), 0.052 + rng.random() * 0.037)
    oval(
        c,
        R * 0.007,
        F * 0.008,
        Z * 0.021,
        rng.choice([pool, tide, age]),
        group("Splash"),
        6,
        4,
    )
# Tapered switch with split hanging strands.
tube(
    lambda t: path(tail, t),
    lambda t: 0.065 - 0.034 * t,
    lambda t: (
        mix("Tail.0", "Tail.1", ease(3 * t - 0.5))
        if t < 0.5
        else mix("Tail.1", "Tail.2", ease(3 * t - 1.5))
    ),
    front,
    25,
    9,
    tex(128, 188, 27, 53),
)
for i in range(58):
    a = rng.uniform(0, tau)
    p = tail[2] + P(0.052 * cos(a), 0.056 * sin(a), rng.uniform(0.014, 0.182))
    q = tail[3] + P(0.093 * sin(a), -0.076 * cos(a), rng.uniform(-0.082, 0.037))
    tuft(
        p,
        p.lerp(q, 0.614) + P(-0.049, 0.034, 0),
        q,
        group("Tail.2"),
        0.017,
        rng.choice([black, ink, umber]),
    )
# Raised mane, from the poll to the end of the hump.
for i in range(113):
    t = rng.uniform(0.086, 0.448)
    p, w, _ = pelt(t, 0.5 + rng.uniform(-0.043, 0.043))
    q = p + P(0.068 * sin(i * 5), -0.134, 0.045 * rng.random())
    tuft(
        p - Z * 0.027,
        (p + q) * 0.5 + Z * 0.119,
        q,
        w,
        0.027,
        rng.choice([ink, black, rust, umber]),
    )


# Heavy forelegs and angular hocks, with two individually cleft hooves per leg.
def muscle(a, b, profile_row, w, patch):
    axis = (b - a).normalized()
    u = axis.cross(F).normalized()
    v = axis.cross(u)

    def span(t, f):
        height, r, forward = profile(profile_row, t)
        rad = r * (1 + 0.037 * sin(t * 31 + f * 17))
        p = (
            a.lerp(b, height)
            + F * forward
            + u * cos(tau * f) * rad
            + v * sin(tau * f) * rad * 1.09
        )
        return (
            p,
            w,
            uv(patch[0] + 28 * cos(tau * f), patch[1] + 93 * t + 4 * sin(f * 21)),
        )

    grid(17, 15, span, front)
    for i in range(54):
        t, vv = rng.random(), rng.random()
        c, _, st = span(t, vv)
        coatlock(
            c,
            P(0.018 * sin(vv * 31), -0.031, -0.074),
            w,
            0.018,
            (st[0] * 740, (1 - st[1]) * 493),
            R * 0.011,
        )


for n, p, k, h, j, s in legs:
    u = group(n)
    calf = group(n + ".Lower")
    shoe = group(n + ".Foot")
    oval(
        p + Z * 0.018,
        R * 0.251,
        -F * 0.31,
        Z * 0.439,
        front,
        u,
        18,
        12,
        uv(278 if not j else 143, 237),
    )
    if not j:
        row = [
            (-0.341, 0.059, 0),
            (-0.064, 0.21, -0.057),
            (0.241, 0.244, -0.041),
            (0.491, 0.186, -0.046),
            (0.768, 0.147, 0.021),
            (0.95, 0.136, 0.015),
            (1.137, 0.058, 0),
        ]
    else:
        row = [
            (-0.483, 0.047, 0),
            (-0.026, 0.237, 0.063),
            (0.346, 0.225, 0.156),
            (0.584, 0.157, 0.167),
            (0.772, 0.105, 0.041),
            (0.973, 0.088, 0),
            (1.167, 0.052, -0.025),
        ]
    muscle(p, k, row, u, (277, 229) if not j else (143, 194))
    oval(
        k,
        R * 0.147,
        -F * 0.154,
        Z * 0.161,
        front,
        calf,
        15,
        10,
        uv(278 if not j else 134, 312),
    )
    muscle(
        k,
        h,
        [
            (-0.166, 0.069, 0),
            (0.046, 0.136, 0.021),
            (0.548, 0.098, -0.014),
            (0.836, 0.135, -0.021),
            (1.082, 0.084, 0),
        ],
        calf,
        (275, 313) if not j else (102, 273),
    )
    oval(
        h + Z * 0.036,
        R * 0.159,
        -F * 0.154,
        Z * 0.144,
        front,
        shoe,
        15,
        10,
        uv(266, 393),
    )
    for d in sides:

        def sole(t, v):
            z, wide, depth = profile(
                [
                    (0, 0.99, 0.054),
                    (0.014, 1, 0.047),
                    (0.079, 0.964, 0.038),
                    (0.152, 0.799, 0.001),
                    (0.203, 0.633, -0.028),
                    (0.222, 0.101, -0.038),
                ],
                t,
            )
            return (
                h
                + P(
                    d * 0.086 + wide * 0.078 * cos(v * tau),
                    depth - wide * 0.167 * sin(v * tau),
                    z - 0.186,
                ),
                shoe,
                uv(254 + 19 * (d + 1) + 15 * cos(v * tau), 451 - 36 * t),
            )

        start = len(abbey.faces)
        grid(7, 11, sole, front)
        abbey.flat.update(range(start, len(abbey.faces)))
        o = h + P(d * 0.086, 0.054, -0.186)
        grid(1, 11, lambda t, v: (o.lerp(sole(0, v)[0], t), shoe, (t, v)), black)
        tube(lambda t: sole(0.294, t)[0], 0.0045, shoe, black, 14, 4)
    for i in range(31):
        u0 = tau * rng.random()
        c = h + P(0.122 * sin(u0), 0.119 * cos(u0), 0.122 * rng.random())
        coatlock(
            c,
            P(0.043 * sin(u0), 0.041 * cos(u0), -0.131),
            shoe,
            0.024,
            (252 + 19 * sin(u0), 371),
            Z * 0.017,
        )
# Dense forelock between the horns, two blind eyes and a blunt, wet muzzle.
oval(
    skull - F * 0.112,
    R * 0.361,
    -F * 0.404,
    Z * 0.364,
    front,
    face,
    23,
    15,
    uv(449, 119),
)
oval(
    skull + P(0, 0.052, -0.163),
    R * 0.254,
    -F * 0.247,
    Z * 0.352,
    front,
    face,
    22,
    16,
    uv(460, 171),
)
oval(
    skull + P(0, 0.223, -0.283),
    R * 0.159,
    -F * 0.177,
    Z * 0.226,
    front,
    face,
    18,
    12,
    uv(464, 189),
)
muzzle = group("Muzzle")
oval(
    nose + Z * 0.038,
    R * 0.172,
    -F * 0.193,
    Z * 0.15,
    front,
    muzzle,
    17,
    11,
    uv(471, 218),
)
oval(nose + F * 0.082, R * 0.147, -F * 0.142, Z * 0.095, umber, muzzle, 22, 14)
oval(
    nose + P(0, 0.049, -0.081),
    R * 0.143,
    -F * 0.128,
    Z * 0.062,
    front,
    muzzle,
    16,
    11,
    uv(457, 234),
)
tube(
    lambda t: nose
    + P(0.244 * (t - 0.5), 0.159 + 0.033 * sin(pi * t), -0.045 - 0.021 * sin(pi * t)),
    0.011,
    muzzle,
    black,
    17,
    6,
)
for s in sides:
    p = nose + P(s * 0.074, 0.183, 0.021)
    oval(p, R * 0.043, -F * 0.029, Z * 0.034, ink, muzzle, 12, 8)
    ring(p + F * 0.017, R * 0.044, Z * 0.033, muzzle, 0.006, rat)
    for i in range(9):
        p = nose + P(s * (0.121 - 0.006 * i), 0.154, -0.056)
        t = rng.random()
        tube(
            lambda u: p
            + P(
                u * (0.083 + 0.066 * t) * s,
                0.024 * sin(pi * u),
                -0.039 * u - 0.057 * t * u,
            ),
            lambda u: 0.003 * (1 - 0.85 * u),
            muzzle,
            dun,
            6,
            3,
        )
    p = skull + P(s * 0.171, 0.217, -0.134)
    oval(p, R * 0.073, -F * 0.059, Z * 0.063, ink, face, 14, 8)
    c = p + P(s * 0.017, 0.04, 0.003)
    oval(c, R * 0.044, -F * 0.043, Z * 0.041, fog, face, 18, 11)
    bead(c + P(0.014, 0.039, 0.008), 0.009, face, spark)
    for sign in sides:
        tube(
            lambda t: c
            + P(
                s * (t - 0.5) * 0.108,
                0.009 + 0.009 * sin(pi * t),
                sign * 0.037 * sin(pi * t) + 0.014 * (t - 0.5),
            ),
            0.011 if sign < 0 else 0.016,
            face,
            black,
            12,
            6,
        )
    tube(
        lambda t: p
        + P(0.068 * s * (2 * t - 1), 0.02, 0.031 + 0.054 * t + 0.019 * sin(5 * t)),
        0.035,
        face,
        front,
        12,
        7,
        tex(412, 152, 32, 11),
    )
    ear = group(f"Ear.{s}")
    e = skull + P(s * 0.214, -0.061, -0.066)

    def pinna(t, v):
        width = 0.091 * sin(t * pi) ** 0.642
        return e + P(
            s * (0.314 * t),
            0.044 * sin(t * pi) + 0.046 * v * v,
            -0.191 * t + 0.057 * sin(t * pi) + width * v,
        )

    grid(
        13,
        8,
        lambda t, v: (pinna(t, 2 * v - 1), ear, uv(369 + 41 * t, 148 + 23 * v)),
        front,
        s < 0,
    )
    for sign in sides:
        tube(lambda t: pinna(t, sign), 0.023, ear, black, 13, 5)
    for i in range(23):
        t = rng.random()
        c = pinna(t, -0.943)
        tuft(c, c - Z * 0.044, c + P(s * 0.023, 0, -0.071), ear, 0.012, black)
    for i in range(77):
        x = rng.uniform(0.053, 0.259)
        a = skull + P(x * s, 0.106 + rng.uniform(-0.113, 0.038), 0.241)
        c = skull + P(
            s * (0.036 + 0.729 * x), 0.301 - 0.313 * x, -rng.uniform(0.001, 0.104)
        )
        tuft(
            a,
            a.lerp(c, 0.52) + P(s * 0.032, 0.098, 0.107),
            c,
            face,
            rng.uniform(0.017, 0.036),
            rng.choice([black, ink, umber, front]),
            (418, 97),
        )
    for i in range(34):
        p = skull + P(s * rng.uniform(0.108, 0.206), rng.uniform(-0.117, 0.185), -0.112)
        q = p + P(s * 0.068, -0.026, -rng.uniform(0.172, 0.41))
        tuft(
            p,
            p.lerp(q, 0.45) + P(0.044 * s, 0, -0.07),
            q,
            face,
            0.026,
            black if i % 3 else rust,
        )
# Each horn is hollow glass with a rolled rim and an opaque interior pool.
for s in sides:
    curve = [
        (0.199, -0.047, 0.084, 0.111),
        (0.468, -0.026, 0.083, 0.107),
        (0.781, 0.015, -0.023, 0.139),
        (1.075, 0.049, -0.078, 0.186),
        (1.287, 0.067, -0.041, 0.181),
        (1.429, 0.088, 0.115, 0.124),
        (1.42, 0.067, 0.348, 0.088),
        (1.275, 0.022, 0.515, 0.061),
        (1.107, 0.003, 0.556, 0.044),
        (0.998, 0.025, 0.532, 0.029),
        (0.976, 0.04, 0.478, 0.005),
    ]

    def axis(t):
        return skull + P(s * profile(curve, t)[0], *profile(curve, t)[1:3])

    def vessel(t, a):
        center = axis(t)
        d = (axis(min(t + 0.001, 1)) - axis(max(t - 0.001, 0))).normalized()
        up = F.cross(d).normalized() * s
        across = d.cross(up)
        r = profile(curve, t)[3]
        return center + (up * cos(a) + across * sin(a)) * (
            r * (1 + 0.027 * cos(22 * t + 3 * a))
        )

    grid(48, 22, lambda t, v: (vessel(t, tau * v), face, (t, v)), glass)
    for j in range(6):
        tube(
            lambda t: vessel(t, (0.36 + j * 0.809) * s + 0.096 * sin(t * 23 + j)),
            lambda t: (0.004 + 0.002 * sin(48 * t + j)) * (1 - 0.881 * t),
            face,
            green if j % 2 else tide,
            46,
            4,
        )
    for j in range(27):
        q = rng.uniform(0.093, 0.952)
        a = rng.uniform(-1.557, 1.557)
        tube(
            lambda t: vessel(q + 0.027 * t, s * a),
            lambda t: 0.0038 * sin(pi * t),
            face,
            spark if j % 4 == 0 else green,
            6,
            4,
        )
    for i in range(8):
        q = 0.014 * i + 0.035
        tube(
            lambda t: vessel(q, t * tau), 0.0072, face, umber if i % 3 else black, 16, 5
        )
    flood = group(f"Flood.{s}")

    # A rounded belly and a broad horizontal meniscus remain visible inside.
    def fill(t, v):
        x = 0.879 + 0.391 * t
        f = sin(pi * t) ** 0.536
        height = 0.239 * f * (0.976 + 0.024 * sin(21 * t))
        return skull + P(
            x * s,
            0.049 - 0.096 * f * cos(tau * v),
            -0.185
            + 0.117 * (t - 0.5) ** 2
            + height * min(0.816, 0.52 - 0.519 * sin(tau * v)),
        )

    grid(24, 18, lambda t, v: (fill(t, v), flood, (t, v)), pool, s > 0)
    for j in [0.605, 0.885]:
        tube(lambda t: fill(t, j), 0.005, flood, tide, 22, 4)
    for j in range(12):
        q = rng.uniform(0.117, 0.884)
        bead(
            fill(q, 0.606),
            rng.uniform(0.004, 0.011),
            flood,
            spark if j % 4 == 0 else tide,
        )
# Sile's torn cuff rides in the quieter of the two bowls.
sleeve = group("Sleeve")


def cloth(t, v):
    return skull + P(
        -0.898 - 0.438 * t,
        0.093 + 0.051 * v,
        -0.128
        + 0.195 * t**3
        + 0.019 * sin(23 * t + v * 5)
        + 0.027 * cos(13 * v + 6 * t),
    )


grid(22, 10, lambda t, v: (cloth(t, v), sleeve, (t, v)), sack)
for v in (0, 1):
    tube(lambda t: cloth(t, v), 0.006, sleeve, ivory, 24, 4)
ring(cloth(0.986, 0.5), F * 0.054, Z * 0.036, sleeve, 0.012, ivory, 17)
for j in range(13):
    p = cloth(0.016, j / 12)
    tube(
        lambda t: p
        + P(0.023 * t, 0.012 * sin(t * pi), -0.021 * t * t * (0.7 + 0.42 * sin(j))),
        0.003,
        sleeve,
        ivory,
        8,
        4,
    )
abbey.finish("Sump Ox")
counts = dict(Idle=108, Move=40, Attack=84, Hit=24, Victory=82, Yield=70)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    walk = name == "Move"
    rest = name == "Idle"
    full = beat("Attack", 0, 0.367, 0.599, 0.899)
    dip = beat("Attack", 0.166, 0.454, 0.474, 53 / 84)
    swing = beat("Attack", 0.474, 53 / 84, 53 / 84, 0.854)
    follow = beat("Attack", 53 / 84, 0.72, 0.758, 0.999)
    hit = beat("Hit", 0, 0.23, 0.29, 0.67)
    shake = beat("Hit", 0.222, 0.582, 0.582, 1)
    bellow = beat("Victory", 0.015, 0.289, 0.681, 0.933)
    breathe = rest * sin(phase)
    buckle = beat("Yield", 0, 0.671)
    drop = beat("Yield", 0.486, 0.939)
    raisehorn = beat("Victory", 0.176, 0.388, 0.483, 0.769)
    # Shift the mass over the planted foreleg before turning through the stroke.
    shift = P(
        0.039 * walk * sin(phase)
        - 0.084 * dip
        + 0.057 * follow
        + 0.117 * hit
        + 0.138 * buckle,
        -0.096 * dip
        + 0.219 * swing
        - 0.068 * follow
        + 0.026 * walk * cos(phase * 2)
        - 0.122 * hit
        - 0.093 * buckle,
        -0.031
        - 0.027 * walk * cos(phase * 2)
        - 0.087 * dip
        - 0.132 * swing
        - 0.051 * follow
        - 0.043 * hit
        - 0.348 * buckle,
    )
    bodyturn = Q(
        F, 0.033 * walk * sin(phase) + 0.11 * hit - 0.042 * shake + 0.161 * drop
    )
    key("Root", bodyturn, shift)
    key(
        "Withers",
        Q(R, -0.058 * hit),
        Z
        * (
            0.033 * breathe
            + 0.044 * walk * sin(phase * 2)
            + 0.065 * raisehorn
            - 0.027 * dip
        ),
    )
    yaw = (
        0.087 * breathe
        + 0.051 * walk * sin(phase)
        + 0.405 * hit
        - 0.225 * shake
        + 0.188 * bellow * sin(phase * 2)
        + 0.227 * drop
    )
    # Interpolate absolute angles at the turnaround so the sweep does not double back.
    if name == "Attack":
        yaw = 0.506 * dip - 1.134 * swing - 0.903 * follow * (1 - swing)
    roll = (
        0.039 * rest * sin(phase * 2)
        + 0.028 * walk * cos(phase)
        - 0.914 * dip
        - 0.972 * swing
        - 0.738 * follow * (1 - swing)
        - 0.284 * hit
        + 0.128 * shake
        + 0.137 * bellow * sin(phase * 3)
        - 0.177 * drop
    )
    pitch = (
        0.069 * breathe
        + 0.069 * walk * sin(phase * 2)
        + 0.114 * dip
        + 0.162 * swing
        + 0.093 * follow
        - 0.167 * hit
        + 0.171 * shake
        - 0.338 * bellow
        - 0.191 * raisehorn
        + 0.347 * buckle
        + 0.116 * drop
    )
    head = Q(Z, yaw) @ Q(R, pitch) @ Q(F, roll)
    key(
        "Head",
        head,
        P(
            0.048 * dip,
            -0.014 * breathe + 0.034 * swing,
            -0.103 * dip - 0.187 * swing - 0.039 * follow - 0.096 * drop,
        ),
    )
    key(
        "Muzzle",
        Q(
            R,
            0.091 * breathe
            + 0.106 * walk * sin(phase * 2)
            + 0.619 * bellow
            - 0.179 * hit
            + 0.174 * full,
        ),
        Z * (-0.053 * bellow - 0.013 * full),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.148 * sin(phase * 2 + s) * rest
                    + 0.249 * walk * sin(phase * 2)
                    - 0.442 * hit
                    + 0.517 * raisehorn
                    - 0.342 * buckle
                ),
            )
            @ Q(Z, -s * (0.327 * dip + 0.482 * swing)),
        )
        # A slightly delayed oscillation shifts the waterline across the bowl.
        level = 0.219 + 0.031 * sin(phase * 2 + s)
        if s > 0:
            level += 0.232 + 0.521 * full + 0.193 * bellow - 0.173 * hit - 0.291 * drop
        else:
            level += 0.074 * shake - 0.084 * buckle
        wobble = (
            0.027 * sin(phase * 2 + s)
            + 0.077 * dip
            - 0.087 * swing
            + 0.057 * follow
            - 0.067 * hit
            + 0.048 * shake
        )
        bone = rig.pose.bones[f"Flood.{s}"]
        bone.scale = (1, level, 1)
        bone.keyframe_insert("scale", frame=f)
        key(
            f"Flood.{s}",
            Q(F, wobble),
            F * (wobble * 0.111) + Z * 0.009 * sin(3 * phase + s),
        )
    key(
        "Sleeve",
        Q(
            F,
            0.068 * sin(phase * 2)
            + 0.141 * dip
            - 0.137 * swing
            + 0.084 * follow
            - 0.157 * hit,
        ),
        Z * (0.011 * sin(phase * 3) + 0.027 * full),
    )
    # Hold the flow over the floor as the brisket drops.
    start = origin + shift + bodyturn @ (drain - origin)
    stream = rig.pose.bones["Drain"]
    stream.scale = (1, max(0.011, start.z / 0.931), 1)
    stream.keyframe_insert("scale", frame=f)
    key("Drain", bodyturn.inverted() @ Q(R, 0.016 * sin(phase * 4) + 0.086 * swing))
    impact = P(0, 1.088, 0.018)
    offset = start - drain
    end = impact + P(offset.dot(R), offset.dot(F) + 0.036 * sin(phase * 4), 0)
    key(
        "Splash",
        bodyturn.inverted() @ Q(Z, 0.42 * sin(phase * 4)),
        origin + bodyturn.inverted() @ (end - origin - shift) - impact,
    )
    for n, p, k, h, j, s in legs:
        goal = h.copy()
        if walk:
            u = (t + 0.5 * (s > 0) + 0.264 * j) % 1
            fly = max(0, (u - 0.629) / 0.371)
            goal += P(
                0.038 * s * sin(pi * fly),
                0.187 - 0.374 * min(1, u / 0.629) + 0.374 * ease(fly),
                0.139 * sin(pi * fly) ** 2,
            )
        if j == 1:
            goal -= F * 0.315 * buckle
        else:
            goal += F * 0.39 * buckle
        foot = origin + bodyturn.inverted() @ (goal - origin - shift)
        a, b, extra = solve(p, k, h, p, foot, (1 - j * 2) * F + s * 0.268 * R)
        key(n, a, extra)
        key(n + ".Lower", b, p + extra + a @ (k - p) - k)
        key(n + ".Foot", bodyturn.inverted(), foot - h)

    offset = V()
    for i in range(3):
        q = Q(
            F,
            0.412 * sin(phase * 2 - i * 0.66) * rest
            + 0.256 * sin(phase * 2 - i * 0.53) * walk
            - 0.278 * dip
            + 0.431 * swing
            - 0.422 * hit
            + 0.204 * bellow * sin(phase * 4),
        ) @ Q(
            R,
            0.175 * bellow
            + 1.26 * buckle
            + 0.483 * dip
            + 0.682 * swing
            + 0.412 * follow
            + 0.341 * hit
            + 0.142,
        )
        key(f"Tail.{i}", q, offset)
        offset += q @ (tail[i + 1] - tail[i]) - (tail[i + 1] - tail[i])


bake(rig, tuple(counts.values()), pose)
