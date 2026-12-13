"""Writ Stag of the Orchard Witnesses. Blender -- model.glb, 24 fps."""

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
    "Orchard sable",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/orchard_witnesses/writ-stag-v1.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = abbey.rig = bpy.data.objects.new(
    "Boundary stock", bpy.data.armatures.new("Apple boughs")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = abbey.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 44 * pi / 180)
R = abbey.R = turn @ X
F = abbey.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(191)


def uv(x, y):
    return x / 842, 1 - y / 875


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
brass = material("Rim light", (0.584, 0.314, 0.112))
brass.metallic = 0.536
red = material("Cider", (0.372, 0.072, 0.034))
gold = material("Boundary", (0.936, 0.525, 0.115))
petal = material("Apple blossoms", (0.819, 0.627, 0.533))
pollen = material("Stamens", (0.987, 0.685, 0.207))
light = material("Dew", (0.98, 0.867, 0.74))
black.roughness = 0.241
origin = P(0, 0, 1.482)
neck = P(0, 0.595, 1.876)
skull = P(0, 0.899, 2.506)
abbey.root_at(origin, neck)
joint("Throat", neck, skull, "Root")
heart = P(0, 1.019, 1.512)
joint("Boundary", heart, heart + F * 0.191, "Root")
tail = [P(0, -1.115, 1.613), P(0, -1.299, 1.471), P(-0.023, -1.371, 1.269)]
for j in range(2):
    joint(f"Tail.{j}", tail[j], tail[j + 1], "Root")
for s in sides:
    ear = skull + P(s * 0.112, -0.056, 0.034)
    joint(f"Ear.{s}", ear, ear + R * s * 0.179, "Head")
apple = skull + P(0.808, 0.339, 0.173)
joint("Harvest", apple, apple - Z * 0.136, "Head")
marker = apple + P(0.137, 0.021, -0.011)
joint("Leaf", marker, marker - Z * 0.141, "Root")
legs = []
for s in sides:
    for j in range(2):
        if j == 0:
            p = P(0.201 * s, 0.488, 1.464)
            k = P(0.241 * s, 0.476, 0.728)
            h = P(0.293 * s, 0.521 + 0.163 * s, 0.111)
        else:
            p = P(0.197 * s, -0.897, 1.447)
            k = P(0.207 * s, -1.105, 0.771)
            h = P(0.283 * s, -1.156 + 0.156 * s, 0.111)
        n = f"Leg.{j}.{s}"
        joint(n, p, k, "Root")
        joint(n + ".Lower", k, h, "Root")
        joint(n + ".Foot", h, h + F * 0.139, "Root")
        legs.append((n, p, k, h, j, s))
abbey.sculpt()


# Withers run into the nape, rear haunches follow the arch of the pelvis.
def fur(sample, amount, direction, length, radius):
    for i in range(amount):
        t, v = rng.uniform(0.042, 0.965), rng.random()
        p, w, st = sample(t, v)
        d = direction(t, v) * length * rng.uniform(0.4, 1.3)
        coatlock(
            p - d * 0.074,
            d,
            w,
            radius * rng.uniform(0.65, 1.32),
            (842 * st[0], 875 * (1 - st[1]) - 5),
            R * 0.013 * sin(39 * t) + F * 0.019 * sin(44 * v),
        )


def pelt(t, v):
    a = tau * (v - 0.5)
    d, z, x, h = profile(
        [
            (0.811, 1.531, 0.043, 0.087),
            (0.704, 1.525, 0.271, 0.419),
            (0.444, 1.503, 0.364, 0.563),
            (0.147, 1.478, 0.332, 0.501),
            (-0.261, 1.445, 0.289, 0.405),
            (-0.567, 1.485, 0.281, 0.338),
            (-0.872, 1.462, 0.321, 0.378),
            (-1.136, 1.417, 0.249, 0.309),
            (-1.224, 1.423, 0.038, 0.063),
        ],
        t,
    )
    ripple = (
        1
        + 0.012 * sin(32 * t + 8 * a)
        + 0.009 * sin(66 * t + 15 * a)
        + 0.007 * sin(91 * t - 5 * a)
    )
    p = P(x * sin(a) * ripple, d, z + h * ripple * cos(a))
    return (
        p,
        body,
        uv(
            393 - 215 * t + 13 * sin(a * 2 + t * 7),
            407 - 27 * cos(a) + 19 * t + 5 * sin(a * 6 + t * 11),
        ),
    )


grid(43, 36, pelt, front)
fur(
    pelt,
    257,
    lambda t, v: P(0.137 * sin(t * 44), -0.739, -0.484 - 0.473 * cos(v * tau)),
    0.113,
    0.012,
)


def mane(t, v):
    a = tau * v
    d, z, x, y = profile(
        [
            (0.531, 1.493, 0.318, 0.308),
            (0.537, 1.775, 0.347, 0.397),
            (0.611, 1.951, 0.312, 0.355),
            (0.719, 2.135, 0.263, 0.281),
            (0.821, 2.319, 0.211, 0.201),
            (0.88, 2.497, 0.159, 0.147),
        ],
        t,
    )
    p = P(x * cos(a), d - y * sin(a), z)
    w = (
        mix("Root", "Throat", ease(t * 2))
        if t < 0.5
        else mix("Throat", "Head", ease(2 * t - 1))
    )
    return (
        p,
        w,
        uv(
            515 - 51 * sin(a) + 17 * cos(a * 3) + 6 * sin(31 * t),
            344 - 113 * t + 6 * sin(11 * a),
        ),
    )


grid(32, 28, mane, front)
fur(
    mane,
    358,
    lambda t, v: P(
        0.27 * cos(tau * v) + 0.096 * sin(t * 51), -0.42 - 0.566 * sin(tau * v), -1
    ),
    0.181,
    0.021,
)
for j in range(2):
    w = group(f"Tail.{j}")
    tube(
        lambda t: tail[j].lerp(tail[j + 1], t),
        lambda t: 0.084 - 0.038 * (t + j),
        w,
        front,
        7,
        9,
        tex(145, 419, 23, 48),
    )
    for i in range(29):
        a = i * 2.38
        p = tail[j] + P(0.056 * sin(a), 0.053 * cos(a), 0)
        coatlock(
            p,
            P(0.034 * sin(a), -0.135 + j * 0.06, -0.246),
            w,
            0.022,
            (134 + i, 421),
            R * 0.027 * cos(a),
        )
# An open bronze barrel. The existing coat lies behind its throat.
w = group("Boundary")


def arc(a):
    return R * cos(a) + Z * sin(a)


def circ(t, v):
    r, d = profile(
        [
            (0.209, -0.193),
            (0.212, 0.011),
            (0.227, 0.033),
            (0.267, 0.035),
            (0.283, 0.019),
            (0.281, -0.07),
            (0.278, -0.191),
            (0.209, -0.193),
        ],
        t,
    )
    a = tau * v
    return heart + arc(a) * r + F * d, w, uv(515 - 55 * cos(a), 442 + 54 * sin(a))


grid(17, 61, circ, bronze, True)
# A deeply recessed lining keeps the amber root tips distinct against the moving neck.
lining = material("Heartwood", (0.021, 0.009, 0.003))
lining.roughness = 0.46
oval(heart - F * 0.165, R * 0.232, -F * 0.061, Z * 0.232, lining, w, 27, 14)
for r, d, size, m in [
    (0.213, 0.018, 0.008, brass),
    (0.277, 0.027, 0.007, brass),
    (0.281, -0.067, 0.012, bronze),
    (0.211, -0.066, 0.004, gold),
    (0.215, -0.153, 0.014, brass),
]:
    ring(heart + F * d, R * r, Z * r, w, size, m, 42)
for i in range(30):
    a = i * tau / 30
    c = heart + arc(a) * 0.246 + F * 0.036
    tube(
        lambda t: c
        + arc(a) * (0.035 * (t - 0.5))
        + arc(a + pi * 0.5) * 0.018 * sin(t * pi),
        0.004,
        w,
        brass,
        5,
        4,
    )
    if i % 3 == 0:
        bead(c, 0.011, w, age)
for i in range(6):
    a = tau * (0.043 + i / 6)

    def root(t):
        return (
            heart
            + arc(a + 0.154 * sin(t * pi * 1.51)) * (0.168 + 0.294 * t)
            + F * (-0.231 + 0.291 * sin(t * tau * 0.741))
        )

    tube(root, lambda t: 0.018 + 0.012 * t, w, front, 21, 8, tex(454, 317, 10, 64))
    tube(lambda t: root(t) + arc(a + 17 * t) * 0.021, 0.006, w, dun, 19, 4)
    for j in range(4):
        c = root(0.103 + j * 0.013)
        tuft(c, c + F * 0.053, c - arc(a + j * 0.558) * 0.104, w, 0.014, gold)
for i in range(104):
    a = rng.random() * tau
    p = heart + arc(a) * rng.uniform(0.269, 0.332) - F * rng.uniform(0.067, 0.229)
    coatlock(
        p,
        P(0.123 * cos(a), -0.15, -0.176),
        body,
        0.026,
        (453 + 21 * cos(a), 291 + 22 * sin(a)),
        F * 0.032,
    )
# Broken lichen stripes follow the curve of the rump and scapula.
for k in range(3):
    for i in range(23):
        t = i / 22
        v = 0.5 + 0.05 * k + 0.092 * sin(t * 5 + k) + rng.uniform(-0.023, 0.023)
        p, w, _ = pelt(0.182 + t * 0.641, v)
        bead(p, 0.017 + 0.009 * sin(17 * t), body, age if i % 3 else dun)
        bead(p + Z * 0.017, 0.009, body, rat if i % 3 else flax)


# Weight passes from the shoulder to a narrow cannon, pastern and split hoof.
def muscle(a, b, row, w, patch):
    axis = (b - a).normalized()
    u = axis.cross(F).normalized()
    v = axis.cross(u)

    def span(t, f):
        height, r, forward = profile(row, t)
        rad = r * (1 + 0.042 * sin(t * 31 + f * 17))
        p = (
            a.lerp(b, height)
            + F * forward
            + u * cos(tau * f) * rad
            + v * sin(tau * f) * rad * 1.188
        )
        return (
            p,
            w,
            uv(patch[0] + 11 * cos(tau * f), patch[1] + 76 * t + 4 * sin(f * 21)),
        )

    grid(18, 13, span, front)
    fur(span, 32, lambda t, v: P(0.135 * sin(v * 31), -0.39, -0.88), 0.044, 0.008)


for n, p, k, h, j, s in legs:
    u = group(n)
    calf = group(n + ".Lower")
    shoe = group(n + ".Foot")
    oval(
        p + Z * 0.032,
        R * 0.181,
        -F * 0.218,
        Z * 0.321,
        front,
        u,
        15,
        11,
        uv(353 if not j else 199, 431),
    )
    if not j:
        row = [
            (-0.266, 0.048, 0),
            (-0.061, 0.154, -0.027),
            (0.231, 0.136, -0.048),
            (0.419, 0.113, -0.081),
            (0.683, 0.085, -0.036),
            (0.794, 0.064, -0.015),
            (0.962, 0.081, 0),
            (1.095, 0.053, 0),
        ]
    else:
        row = [
            (-0.377, 0.059, 0),
            (-0.026, 0.164, 0.018),
            (0.346, 0.171, 0.145),
            (0.528, 0.114, 0.143),
            (0.736, 0.089, 0.036),
            (0.959, 0.061, -0.032),
            (1.067, 0.053, -0.025),
        ]
    muscle(p, k, row, u, (374, 436) if not j else (192, 417))
    oval(
        k,
        R * 0.08,
        -F * 0.082,
        Z * 0.093,
        front,
        calf,
        13,
        8,
        uv(389 if not j else 129, 629 if not j else 568),
    )
    muscle(
        k,
        h,
        [
            (-0.101, 0.052, 0),
            (0.045, 0.066, -0.012),
            (0.528, 0.042, -0.014),
            (0.826, 0.053, -0.026),
            (0.947, 0.074, -0.027),
            (1.062, 0.049, 0),
        ],
        calf,
        (384, 622) if not j else (125, 568),
    )
    oval(
        h + Z * 0.024,
        R * 0.081,
        -F * 0.076,
        Z * 0.087,
        front,
        shoe,
        13,
        8,
        uv(373, 757),
    )
    for d in sides:

        def sole(t, v):
            z, wide, depth = profile(
                [
                    (0, 0.983, 0.054),
                    (0.011, 1, 0.048),
                    (0.062, 0.868, 0.031),
                    (0.104, 0.751, 0),
                    (0.134, 0.493, -0.011),
                    (0.144, 0.091, -0.018),
                ],
                t,
            )
            return (
                h
                + P(
                    d * 0.044 + wide * 0.04 * cos(v * tau),
                    depth - wide * 0.101 * sin(v * tau),
                    z - 0.111,
                ),
                shoe,
                uv(365 + 15 * (d + 1) + 7 * cos(v * tau), 824 - 25 * t),
            )

        start = len(abbey.faces)
        grid(7, 11, sole, front)
        abbey.flat.update(range(start, len(abbey.faces)))
        o = h + P(d * 0.044, 0.054, -0.111)
        grid(1, 11, lambda t, v: (o.lerp(sole(0, v)[0], t), shoe, (t, v)), black)
        tube(lambda t: sole(0.293, t)[0], 0.003, shoe, black, 13, 4)
    for i in range(26):
        a = tau * rng.random()
        c = h + P(0.065 * sin(a), 0.063 * cos(a), 0.082 * rng.random())
        coatlock(
            c,
            P(0.032 * sin(a), 0.035 * cos(a), -0.092),
            shoe,
            0.011,
            (375 + 11 * sin(a), 721),
            Z * 0.016,
        )


# A wedge-shaped rostrum with a lighter jaw and a moist, bifid rhinarium.
def head(t, v):
    d, z, x, h = profile(
        [
            (-0.174, 0.014, 0.032, 0.042),
            (-0.126, 0.031, 0.152, 0.161),
            (-0.021, 0.018, 0.179, 0.182),
            (0.089, 0.016, 0.171, 0.153),
            (0.177, -0.019, 0.128, 0.125),
            (0.279, -0.037, 0.101, 0.091),
            (0.362, -0.026, 0.088, 0.066),
            (0.404, -0.015, 0.031, 0.033),
        ],
        t,
    )
    a = tau * v
    return (
        skull + P(x * sin(a), d, z - h * cos(a)),
        face,
        uv(507 + 86 * t + 8 * sin(a * 3), 211 + 21 * cos(a) + 11 * t),
    )


grid(31, 26, head, front)
fur(head, 82, lambda t, v: P(0.207 * sin(tau * v), -0.748, -0.581), 0.072, 0.008)
oval(
    skull + P(0, 0.219, -0.112),
    R * 0.096,
    -F * 0.171,
    Z * 0.057,
    front,
    face,
    18,
    12,
    uv(551, 237),
)
tip = skull + P(0, 0.369, -0.008)
oval(tip, R * 0.086, -F * 0.056, Z * 0.038, black, face, 17, 10)
for s in sides:
    d = P(s * 0.759, 0.646, 0.076).normalized()
    x = Z.cross(d).normalized()
    o = skull + P(s * 0.137, 0.111, 0.052)
    oval(o, x * 0.059, Z * 0.046, d * 0.025, black, face, 14, 9)
    oval(o + d * 0.018, x * 0.037, Z * 0.029, d * 0.019, brass, face, 14, 8)
    oval(o + d * 0.035, x * 0.024, Z * 0.012, d * 0.008, ink, face, 12, 6)
    bead(o + d * 0.042 + Z * 0.009 + x * 0.011, 0.0068, face, light)
    for j in sides:

        def lid(t):
            return (
                o
                + d * (0.006 + 0.02 * sin(t * pi))
                + x * s * (0.065 - 0.128 * t)
                + Z * (j * (0.038 * sin(pi * t)) + 0.024 * (0.5 - t) + 0.007)
            )

        tube(
            lid,
            lambda t: (0.012 + 0.008 * j) * (0.4 + sin(pi * t)),
            face,
            front,
            13,
            7,
            tex(515, 190, 17, 14),
        )
        tube(lambda t: lid(t) - Z * j * 0.012 + d * 0.009, 0.0043, face, dun, 12, 4)
    oval(
        tip + P(0.047 * s, 0.036, 0.007),
        x * 0.029,
        Z * 0.014,
        d * 0.008,
        ink,
        face,
        11,
        6,
    )
    tube(
        lambda t: tip
        + P(s * (0.017 + t * 0.059), 0.049 - 0.023 * t, 0.005 + 0.015 * sin(pi * t)),
        0.005,
        face,
        rat,
        9,
        4,
    )
    tube(
        lambda t: tip
        + P(
            s * 0.093 * sin(pi * 0.5 * t),
            0.024 - 0.193 * t,
            -0.064 - 0.029 * t + 0.009 * sin(t * pi),
        ),
        0.0041,
        face,
        black,
        11,
        4,
    )
    c = skull + P(s * 0.112, -0.056, 0.034)
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        r = 0.083 * sin(t * pi) ** 0.789
        return (
            c
            + P(
                s * (t * 0.274 - r * 0.456 * cos(a)),
                -0.106 * t + 0.042 * sin(a) * sin(pi * t),
                0.163 * t + r * 0.915 * cos(a),
            ),
            w,
            uv(476 - 44 * t, 202 + 10 * cos(a) - 24 * t),
        )

    grid(16, 12, ear, front)
    for i in range(17):
        p = ear(0.121 + rng.uniform(0, 0.63), 0.093 + 0.321 * rng.random())[0]
        coatlock(
            p, P(s * 0.071, 0.019, 0.041), w, 0.008, (442 + i * 0.68, 186), F * 0.014
        )
    for i in range(22):
        p = skull + P(
            s * rng.uniform(0.023, 0.073), 0.318 + rng.uniform(-0.062, 0.041), -0.126
        )
        coatlock(
            p,
            P(s * 0.014, -0.038, -0.061),
            face,
            0.004,
            (536 + 12 * sin(i), 233),
            F * 0.008,
        )


# The two antlers mature in opposite seasons. Keep the spring sprays upright
# and turn the fire-coloured leaves down under the weight of fruit.
def leaf(c, end, w, autumn, roll, mat=front):
    d = end - c
    u = F.cross(d).normalized()
    u = Q(d.normalized(), roll) @ u
    a = u.cross(d).normalized()

    def blade(t, v):
        f = v * 2 - 1
        p = (
            c
            + d * t
            + u
            * (
                d.length
                * 0.261
                * f
                * sin(pi * t) ** 0.633
                * (1 + 0.18 * cos(10 * pi * t))
            )
            + a
            * (
                d.length
                * (0.102 * sin(pi * t) + 0.098 * abs(f) + 0.061 * f * t)
                * sin(pi * t)
            )
            - Z * (0.038 * t * t)
        )
        return (
            p,
            w,
            uv(
                774 + f * 11 if autumn else 113 + f * 12,
                109 + 81 * t if autumn else 48 + 53 * t,
            ),
        )

    grid(9, 3, blade, mat)
    tube(
        lambda t: blade(t, 0.5)[0],
        lambda t: 0.003 * (1 - t * 0.84),
        w,
        dun if autumn else age,
        6,
        4,
    )


def bloom(p):
    axis = (
        F + R * rng.uniform(-0.77, 0.77) + Z * rng.uniform(-0.25, 0.93)
    ).normalized()
    x = axis.cross(Z).normalized()
    y = axis.cross(x)
    for i in range(5):
        a = tau * i / 5
        r = x * cos(a) + y * sin(a)
        oval(
            p + r * 0.034 + axis * 0.011,
            r * 0.033 + axis * 0.014,
            axis.cross(r) * 0.023,
            axis * 0.009,
            petal,
            face,
            8,
            4,
        )
    bead(p + axis * 0.012, 0.019, face, pollen)
    for i in range(6):
        bead(
            p + axis * 0.026 + x * 0.014 * sin(i) + y * 0.014 * cos(i),
            0.005,
            face,
            light,
        )


def fruit(c, w):
    def cider(t, v):
        a = tau * v
        r = 0.078 * sin(pi * t) ** 0.581 * (0.922 + 0.169 * t + 0.051 * cos(a * 5))
        return (
            c + P(r * cos(a), -r * sin(a), 0.142 * (t - 0.5) - 0.022 * t**13),
            w,
            uv(683 + 15 * cos(a), 237 - 30 * t + 4 * sin(a * 2)),
        )

    grid(17, 16, cider, front)
    tube(
        lambda t: c + P(0.012 * sin(pi * t), 0, 0.041 + 0.108 * t), 0.006, w, rust, 7, 5
    )
    bead(c - Z * 0.069, 0.009, w, rust)


def branch(points, r):
    def twig(t):
        return path(points, t)

    tube(
        twig,
        lambda t: r * (1 - 0.863 * t) * (0.944 + 0.114 * cos(23 * t)),
        face,
        front,
        len(points) * 3,
        8,
        tex(276, 110, 74, 32),
    )
    if r > 0.024:
        for j in range(4):

            def bark(t):
                a = t * 7 + j * pi * 0.5
                return twig(t) + P(0.264 * sin(a), cos(a), sin(a)) * r * (
                    0.821 - 0.72 * t
                )

            tube(
                bark,
                lambda t: r * 0.161 * (1 - 0.78 * t),
                face,
                front,
                18,
                4,
                tex(447, 279, 17, 39),
            )
        for k in range(12):
            t = 0.109 + k * 0.063
            a = 2.389 * k
            o = twig(t) + P(0, cos(a), sin(a)) * r * (0.936 - 0.82 * t)
            bead(o, r * 0.218, face, age if k % 4 == 0 else rust)


for s in sides:

    def b(x, y, z):
        return skull + P(x * s, y, z)

    main = [
        b(0.088, -0.058, 0.082),
        b(0.167, -0.071, 0.222),
        b(0.399, -0.001, 0.302),
        b(0.663, 0.047, 0.297),
        b(0.847, 0.113, 0.389),
        b(1.021, 0.163, 0.504),
        b(1.282, 0.098, 0.529),
        b(1.47, 0.077, 0.61),
    ]
    if s > 0:
        main[3:] = [
            b(0.537, 0.016, 0.383),
            b(0.666, 0.018, 0.542),
            b(0.801, 0.008, 0.598),
            b(1.103, -0.049, 0.646),
            b(1.27, -0.086, 0.707),
        ]
    branch(main, 0.094)
    for j in range(1, 6):
        p = main[j]
        branch(
            [p, p + P(0.021 * s, 0.081, 0.054), p + P(s * 0.046, 0.113, 0.133)], 0.028
        )
    sprays = [
        (main[2], b(0.414, -0.104, 0.349), b(0.512, -0.16, 0.321)),
        (main[3], b(0.702, -0.019, 0.58), b(0.863, -0.094, 0.766)),
        (main[4], b(0.64, -0.132, 0.631), b(0.496, -0.143, 0.73)),
        (main[5], b(0.891, 0.256, 0.442), b(1.085, 0.296, 0.351)),
        (main[6], b(1.301, 0.211, 0.494), b(1.411, 0.233, 0.388)),
        (main[7], b(1.495, 0.03, 0.623), b(1.614, -0.043, 0.631)),
    ]
    if s > 0:
        sprays = [
            (main[2], b(0.529, 0.197, 0.257), b(0.677, 0.239, 0.301)),
            (main[3], b(0.636, 0.214, 0.251), apple, marker),
            (main[4], b(0.583, 0.116, 0.716), b(0.474, 0.163, 0.804)),
            (main[5], b(0.971, 0.197, 0.562), b(1.131, 0.246, 0.479)),
            (main[6], b(1.214, -0.193, 0.736), b(1.295, -0.275, 0.827)),
            (main[7], b(1.398, 0.062, 0.666), b(1.555, 0.116, 0.643)),
        ]
    for i, row in enumerate(sprays):
        branch(row, 0.031)
        for j in range(6):
            p = path(row, 0.61 + 0.075 * j)
            a = j * 2.39 + i * 0.82
            leaf(
                p,
                p
                + P(
                    s * (0.101 + 0.141 * sin(a)),
                    0.085 * cos(a),
                    0.145 * cos(a) - (0.112 if s == 1 else 0.036),
                ),
                face,
                s > 0,
                rng.uniform(-0.897, 0.754),
                (
                    (red if j % 2 else dun)
                    if s > 0 and j % 3
                    else (green if s < 0 and j % 3 else front)
                ),
            )
        if s < 0 and i in [1, 2, 4, 5]:
            bloom(row[-1] + F * 0.028)
            if i > 2:
                bloom(row[-1] + F * 0.062 - R * 0.109 + Z * 0.043)
fruit(apple - Z * 0.133, group("Harvest"))
fruit(main[5] - Z * 0.139, face)
leaf(marker, marker + P(0.175, 0.016, -0.221), group("Leaf"), True, 0.377, brass)
abbey.finish("Writ Stag")
landing = Q(Z, 0.661) @ Q(F, 0.984)
leaf_floor = 0.002 - min(
    (landing @ (v - marker)).z
    for v, w in zip(abbey.verts, abbey.weights)
    if w == group("Leaf")
)
counts = dict(Idle=110, Move=44, Attack=88, Hit=24, Victory=86, Yield=76)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    walk = name == "Move"
    rest = name == "Idle"
    puff = sin(phase) * rest
    alert = beat("Idle", 0.189, 0.323, 0.468, 0.716)
    gather = beat("Attack", 0.003, 0.176, 0.269, 0.441)
    lower = beat("Attack", 0.299, 0.51, 0.664, 0.921)
    cut = beat("Attack", 0.496, 0.692, 0.738, 0.99)
    spring = beat("Attack", 0.351, 0.554, 0.689, 0.931)
    mark = beat("Attack", 0.146, 0.419, 0.794, 0.989)
    hit = beat("Hit", 0, 0.19, 0.243, 0.727)
    recoil = beat("Hit", 0.208, 0.572, 0.617, 1)
    bow = beat("Victory", 0.045, 0.266, 0.317, 0.481)
    proclaim = beat("Victory", 0.31, 0.525, 0.744, 0.964)
    kneel = beat("Yield", 0.097, 0.58)
    fold = beat("Yield", 0.446, 0.972)
    shift = P(
        0.038 * walk * sin(phase)
        - 0.11 * hit
        + 0.064 * recoil
        - 0.089 * lower
        + 0.151 * cut
        - 0.15 * fold,
        0.028 * walk * cos(phase * 2)
        - 0.085 * gather
        + 0.128 * spring
        - 0.115 * hit
        - 0.094 * bow
        - 0.087 * kneel,
        -0.022
        - 0.027 * walk * cos(phase * 2)
        - 0.045 * gather
        - 0.141 * spring
        - 0.059 * hit
        - 0.118 * bow
        - 0.476 * kneel
        - 0.161 * fold,
    )
    # The neck extends over the top lip, while the shoulder settles back.
    reach = F * (
        0.162 * beat("Attack", 0.337, 0.496, 0.721, 0.859)
        + 0.154 * beat("Attack", 0.473, 0.586, 0.684, 0.787)
    )
    shift -= reach
    bodyturn = Q(
        F, 0.039 * walk * sin(phase) - 0.115 * hit + 0.033 * recoil - 0.181 * fold
    )
    key("Root", bodyturn, shift)
    key(
        "Boundary",
        Q(
            F,
            0.077 * puff
            + 0.131 * hit
            - 0.193 * lower
            + 0.398 * cut
            - 0.217 * proclaim
            + 0.207 * fold,
        ),
        F * (0.009 * puff + 0.016 * mark + 0.013 * walk * cos(phase * 2)),
    )
    yaw = (
        0.272 * alert
        - 0.096 * puff
        + 0.044 * walk * sin(phase)
        + 0.411 * hit
        - 0.281 * recoil
        + 0.264 * proclaim * sin(phase * 2)
        - 0.512 * fold
    )
    pitch = (
        0.051 * puff
        - 0.064 * alert
        + 0.087 * walk * sin(phase * 2)
        - 0.152 * gather
        + 1.368 * lower
        + 0.172 * cut
        + 0.243 * hit
        - 0.207 * recoil
        + 0.719 * bow
        - 0.256 * proclaim
        + 0.25 * kneel
        + 0.785 * fold
    )
    roll = (
        0.041 * rest * sin(phase * 2)
        + 0.036 * walk * cos(phase)
        - 0.077 * gather
        + 0.061 * lower
        - 0.245 * hit
        + 0.136 * recoil
        + 0.107 * bow
        + 0.143 * proclaim * sin(phase * 3)
        - 0.151 * fold
    )
    if name == "Attack":
        yaw = 0.237 * gather + 0.164 * lower - 1.312 * cut
    head = Q(Z, yaw) @ Q(R, pitch) @ Q(F, roll)
    key("Head", head, reach)
    key("Throat", Q().slerp(head, 0.654), reach * 0.691)
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.136 * sin(phase * 3 + s) * rest
                    + 0.24 * walk * sin(phase * 2)
                    - 0.377 * hit
                    + 0.496 * alert
                    - 0.254 * kneel
                ),
            )
            @ Q(Z, -s * (0.325 * gather + 0.539 * lower)),
        )
    key(
        "Harvest",
        head.inverted()
        @ Q(F, 0.131 * sin(phase * 2) + 0.369 * lower - 0.314 * cut + 0.175 * recoil)
        @ Q(R, 0.187 * walk * cos(phase * 2) + 0.158 * bow - 0.271 * proclaim),
    )
    # Separate the single leaf in world space and let it settle before the cut.
    attached = neck + reach + head @ (marker - neck)
    target = origin + shift + bodyturn @ (attached - origin)
    fallen = P(0.584, 1.57, leaf_floor)
    target = target.lerp(fallen, mark) + P(
        0.205 * sin(9 * mark), 0.227 * sin(3 * mark), 0.153 * sin(5 * mark)
    ) * sin(pi * mark)
    q = (bodyturn @ head).slerp(landing, mark)
    q = Q(Z, 2.38 * sin(mark * pi)) @ q
    size = 1 - 0.995 * beat("Attack", 0.76, 0.791, 0.984, 1)
    leafbone = rig.pose.bones["Leaf"]
    leafbone.scale = (size,) * 3
    leafbone.keyframe_insert("scale", frame=f)
    key(
        "Leaf",
        bodyturn.inverted() @ q,
        origin + bodyturn.inverted() @ (target - origin - shift) - marker,
    )
    for n, p, k, h, j, s in legs:
        goal = h.copy()
        if walk:
            u = (t + 0.5 * (s > 0) + 0.304 * j) % 1
            fly = max(0, (u - 0.586) / 0.414)
            goal += P(
                0.024 * s * sin(pi * fly),
                0.211 - 0.422 * min(1, u / 0.586) + 0.422 * ease(fly),
                0.206 * sin(pi * fly) ** 2,
            )
        if j == 1:
            goal -= F * 0.291 * kneel
        else:
            goal += F * 0.482 * kneel
            if s == -1:
                paw = beat("Victory", 0.042, 0.211, 0.282, 0.366) + beat(
                    "Victory", 0.497, 0.593, 0.637, 0.74
                )
                goal += P(-0.048, 0.295, 0.291) * paw
            if s == 1:
                stamp = beat("Attack", 0.052, 0.177, 0.213, 0.318)
                goal += P(0.057, 0.141, 0.239) * stamp
        foot = origin + bodyturn.inverted() @ (goal - origin - shift)
        a, b, extra = solve(p, k, h, p, foot, (1 - j * 2) * F + s * 0.151 * R)
        key(n, a, extra)
        key(n + ".Lower", b, p + extra + a @ (k - p) - k)
        key(n + ".Foot", bodyturn.inverted(), foot - h)
    offset = V()
    for i in range(2):
        q = Q(
            F,
            0.555 * sin(phase * 2 - i * 0.66) * rest
            + 0.476 * sin(phase * 2 - i * 0.53) * walk
            - 0.278 * lower
            + 0.611 * cut
            - 0.43 * hit
            + 0.214 * proclaim * sin(phase * 4),
        ) @ Q(
            R,
            0.573 * proclaim
            + 0.121 * kneel
            + 0.456 * gather
            + 0.682 * lower
            + 0.314 * hit
            + 0.171,
        )
        key(f"Tail.{i}", q, offset)
        offset += q @ (tail[i + 1] - tail[i]) - (tail[i + 1] - tail[i])


bake(rig, tuple(counts.values()), pose)
