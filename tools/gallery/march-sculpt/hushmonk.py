"""Hush Monk • The Hush Order. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Hush Monk", bpy.data.armatures.new("Mirrored Combo")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(1799)
rand = rng.uniform
root = V((0, 0.021, 1.079))
chest = V((0, 0.063, 1.344))
head = V((0, -0.029, 1.832))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + Z * 0.279, "Chest")
joint("Loop", V((0, 0.187, 0.289)), V((0, 0.254, 0.096)), "Root")
legs = {}
arms = {}
ribs = []
for s in sides:
    a = V((s * 0.341, 0.052, 1.087))
    k = V((s * 0.449, -0.102 + s * 0.117, 0.686))
    h = V((s * 0.292, s * 0.133, 0.232))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + F * 0.157 - Z * 0.117, f"Shin.{s}")
    a = V((s * 0.304, 0.032, 1.688))
    k = V((s * 0.483, 0.251, 1.464))
    h = V((s * 0.184, -0.253, 1.394 + 0.033 * s))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + Z * 0.117, f"Forearm.{s}")
    joint(f"Stole.{s}", legs[s][0], legs[s][0] + Z * (-0.511), f"Thigh.{s}")
    joint(f"End.{s}", a, a - Z * 0.154, f"Arm.{s}")
    joint(f"Bow.{s}", chest + s * 0.234 * X, legs[s][0], "Root")
    for j in range(4):
        p = h + V((-s * 0.068, -0.082 + 0.034 * j, 0.145))
        joint(f"Digit{j}.{s}", p, p + Z * 0.133, f"Hand.{s}")
    p = h + V((-s * 0.072, -0.013, 0.059))
    joint(f"Thumb.{s}", p, p - X * 0.063 * s + Z * 0.082, f"Hand.{s}")
for j in range(3):
    p = V((0, -0.384 - 0.029 * sin(j * 1.43), 1.602 - 0.088 * j))
    ribs.append(p)
    joint(f"Rib{j}", p, p + Y * 0.064 + Z * 0.019, "Chest")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
line = mesh.front = finish("Long flax", (0.173, 0.099, 0.042), 0.079, 0.736)
rush = finish("Broken gold", (0.321, 0.21, 0.11), 0.114, 0.71)
cord = finish("Oil wick", (0.075, 0.044, 0.022), 0.034, 0.724)
tar = finish("Aged linen", (0.036, 0.023, 0.013), 0.123, 0.783)
reed = finish("Dry rope", (0.24, 0.147, 0.066), 0.104, 0.668)
stitching = finish("Ash thread", (0.356, 0.294, 0.219), 0.17, 0.619)
void = finish("Abbot's shadow", (0.005, 0.004, 0.003), 0.023, 0.983)
fold = finish("Walnut", (0.042, 0.031, 0.019), 0.09, 0.927)
veil = finish("Lead stole", (0.084, 0.097, 0.089), 0.126, 0.754)
edge = finish("Frayed hem", (0.193, 0.157, 0.108), 0.121, 0.773)
trim = finish("Abbey silver", (0.381, 0.305, 0.206), 0.682, 0.327)
brass = finish("Old gilt", (0.275, 0.139, 0.051), 0.729, 0.316)
bone = finish("Mourning shell", (0.407, 0.336, 0.245), 0.416, 0.318)
skin = finish("Cold ivory", (0.218, 0.178, 0.152), 0.093, 0.606)
nail = finish("Shale", (0.334, 0.291, 0.245), 0.116, 0.576)
vein = finish("Faded oath", (0.137, 0.093, 0.069), 0.06, 0.711)
kohl = finish("Lead wash", (0.075, 0.068, 0.058), 0.219, 0.467)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def braid(fn, w, r, turns, segments=55):
    # Parallel transport along the centreline keeps a continuous lay through the elbow.
    u = []
    v = []
    for i in range(segments + 1):
        t = i / segments
        d = (fn(min(1, t + 0.0002)) - fn(max(0, t - 0.0002))).normalized()
        prev = u[-1] if i else d.orthogonal()
        b = d.cross(prev).normalized()
        u.append(b.cross(d).normalized())
        v.append(b)

    def normal(t, a):
        k = t * segments
        return mesh.smooth(u, k) * cos(a) + mesh.smooth(v, k) * sin(a)

    tube(fn, r * 0.694, w, tar, segments, 9)
    for j in range(4):
        a = j * tau / 4

        def center(t):
            return fn(t) + normal(t, a + turns * t * tau) * r * (
                0.622 + 0.047 * sin(79 * t)
            )

        tube(center, r * 0.447, w, [line, reed, rush, cord][j], segments, 7)
        for q in [-0.189, 0.142]:
            tube(
                lambda t: center(t) + normal(t, a + turns * t * tau + q) * r * 0.417,
                r * 0.067,
                w,
                cord if q < 0 else rush,
                segments,
                4,
            )
    for i in range(round(36 * r / 0.045)):
        t = rand(0.02, 0.938)
        a = rand(0, tau)
        p = fn(t) + normal(t, a) * r
        end = p + normal(t + 0.037, a + 0.261) * rand(0.004, 0.012) + 0.016 * Z
        arc(
            [p, p.lerp(end, 0.481) + X * 0.004, end],
            0.00063,
            w(t) if callable(w) else w,
            rush if i % 5 == 0 else cord,
            5,
            4,
        )


def cinch(p, d, r, w):
    a = d.orthogonal().normalized()
    b = d.cross(a).normalized()
    for j in range(3):
        l = d.normalized()

        def at(t):
            h = t * tau
            return (
                p
                + (a * cos(h) + b * sin(h)) * r
                + l * (j - 1 + sin(2 * h + j * 2.37)) * 0.012
            )

        braid(at, w, 0.012, 5, 41)
    ring(p, a * (r - 0.003), b * (r - 0.003), 0.015, w, cord, 27, 6)


def route(chain, t):
    at = t * (len(chain) - 1)
    k = min(len(chain) - 2, int(at))
    return (
        mix(chain[k], chain[k + 1], ease(at - k))
        if chain[k] != chain[k + 1]
        else group(chain[k])
    )


for s in sides:
    a, k, h = legs[s]
    upper, lower = f"Thigh.{s}", f"Shin.{s}"
    ankle = f"Foot.{s}"
    l = [a, a.lerp(k, 0.463) + X * s * 0.02, k, k.lerp(h, 0.507) + X * 0.023 * s, h]

    def leg(t):
        return path(l, t)

    braid(leg, lambda t: route([upper, upper, lower, lower, ankle], t), 0.037, 5.75, 89)
    cinch(h, (k - h).normalized(), 0.048, group(ankle))

    # Split monk's stole stitched onto the inside of the low braid.
    def banner(t, v):
        q = leg(0.061 + t * 0.593)
        return q + V(
            (
                -s * v * (0.108 + 0.043 * sin(pi * t)),
                0.004 + 0.024 * v + 0.007 * sin(v * 29 + t * 3),
                -0.057 * v - 0.069 * v * t + 0.008 * sin(14 * v) * t**5,
            )
        )

    def bw(t):
        return mix(f"Stole.{s}", lower, ease((t - 0.411) * 1.5))

    grid(37, 27, lambda t, v: (banner(t, v), bw(t), (t, v)), veil, s < 0)
    for j in range(6):
        tube(lambda t: banner(t, j / 5), 0.0028, bw, edge if j % 5 else brass, 33)
    for j in range(19):
        u = j / 18
        p = banner(1, u)
        arc(
            [
                p,
                p + 0.014 * F - 0.043 * Z,
                p + X * rand(-0.021, 0.021) + Y * 0.022 - Z * rand(0.066, 0.167),
            ],
            lambda t: 0.0037 * (1 - 0.713 * t),
            bw(1),
            edge if j % 3 else cord,
            9,
        )
    for j in range(9):
        p = banner(j / 10 + 0.043, 0.843)
        bead(p, 0.0046, bw(j / 10 + 0.043), trim)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    stem = [a, a.lerp(k, 0.51) + X * s * 0.023, k, k.lerp(h, 0.39) + X * s * 0.124, h]
    braid(
        lambda t: path(stem, t),
        lambda t: mix(upper, lower, ease((t - 0.396) * 5.187)),
        0.036,
        5.67,
        96,
    )
    cinch(h, (k - h).normalized(), 0.049, group(lower))
    # The second length crosses the hollow trunk from each wrist to its corresponding hip.
    hip = legs[s][0]
    bridge = [
        h,
        h.lerp(hip, 0.281) + X * s * 0.024,
        h.lerp(hip, 0.705) + X * s * 0.051,
        hip,
    ]
    braid(
        lambda t: path(bridge, t),
        lambda t: route([lower, lower, f"Bow.{s}", f"Thigh.{s}"], t),
        0.032,
        3.75,
        74,
    )

    def cuff(t, v):
        q = a + V((s * 0.091 * t, -0.041 * t, -0.123 * t))
        r = 0.062 + 0.031 * t
        return q + V(
            (
                s * r * sin(v * tau),
                -r * cos(v * tau),
                0.021 * sin(v * tau) - 0.023 * t * sin(12 * v * tau) ** 2,
            )
        )

    w = group(f"End.{s}")
    grid(13, 39, lambda t, v: (cuff(t, v), w, (t, v)), veil, s > 0)
    for t in [0.073, 0.289, 0.563, 0.877]:
        tube(lambda v: cuff(t, v), 0.005, w, brass if t < 0.4 else edge, 39)
    for j in range(29):
        p = cuff(1, j / 29)
        arc(
            [p, p - 0.027 * Z, p + X * rand(-0.009, 0.009) - Z * rand(0.029, 0.061)],
            0.002,
            w,
            edge,
            6,
        )
# Ankle cord trails behind each planted step.
loop = [
    legs[-1][2],
    V((-0.207, 0.132, 0.113)),
    V((0, 0.241, 0.081)),
    V((0.208, 0.204, 0.124)),
    legs[1][2],
]
braid(
    lambda t: path(loop, t),
    lambda t: route(["Foot.-1", "Loop", "Loop", "Loop", "Foot.1"], t),
    0.031,
    5.613,
    93,
)


# A deep, open cowl made of concentric pleats. There is no face beneath it.
def rim(t):
    return path(
        [
            V((-0.319, 0.025, 1.691)),
            V((-0.143, -0.127, 1.817)),
            V((-0.102, -0.191, 2.018)),
            V((0, -0.213, 2.139)),
            V((0.101, -0.189, 2.017)),
            V((0.146, -0.136, 1.817)),
            V((0.319, 0.025, 1.691)),
        ],
        t,
    )


def hood(t, v):
    q = rim(v)
    end = V(
        (0.231 * (2 * v - 1), 0.217 - 0.027 * cos(tau * v), 1.693 + 0.148 * sin(pi * v))
    )
    wave = 0.008 * sin(39 * v + 2 * t) * sin(pi * t)
    return q.lerp(end, t) + V(
        (
            -0.031 * sin(tau * v) * sin(pi * t),
            0.046 * sin(pi * t),
            0.084 * sin(pi * t) * sin(pi * v) + wave,
        )
    )


w = group("Head")
grid(33, 65, lambda t, v: (hood(t, v), w, (t, v)), veil)
for t in [0.027, 0.113, 0.886, 0.97]:
    tube(lambda v: hood(t, v), 0.006, w, edge if t < 0.2 else cord, 58)
for j in range(18):
    tube(lambda t: hood(t, j / 17), 0.002, w, edge if j % 2 else fold, 28)


def hollow(t, v):
    q = hood(1, v)
    b = V((q.x, 0.119 + 0.035 * cos(v * 17), 1.698 + 0.139 * sin(pi * v)))
    return q.lerp(b, t) + V((0, 0.059 * sin(pi * t), 0.014 * sin(tau * 8 * v)))


grid(17, 38, lambda t, v: (hollow(t, v), w, (t, v)), void)


def shadow(t, v):
    return hollow(1, v).lerp(hood(0.067, v), t) + V(
        (0.009 * sin(21 * v), 0.036 * sin(pi * t), -0.039 * sin(pi * t))
    )


grid(24, 62, lambda t, v: (shadow(t, v), w, (t, v)), void)
for j in range(19):
    tube(lambda t: shadow(t, j / 18), 0.0021, w, fold, 19)
braid(
    rim,
    lambda t: mix("Chest", "Head", ease((min(t, 1 - t) - 0.012) * 7.493)),
    0.017,
    10.274,
    152,
)
cinch(rim(0.842), V((0.764, 0.288, -0.625)), 0.032, w)
for s in sides:
    q = arms[s][0]
    braid(
        lambda t: q.lerp(hood(0.972, 0.5 * s + 0.5), t),
        lambda t: mix("Chest", "Head", ease(t)),
        0.022,
        2.63,
        39,
    )
# Three engraved crescents turn in sequence as the hands exchange.
for j, p in enumerate(ribs):
    w = group(f"Rib{j}")

    def crescent(t):
        a = 2.636 * (t - 0.5)
        return p + V((0.051 * sin(a), -0.019 * cos(a), 0.048 - 0.056 * cos(a)))

    tube(crescent, lambda t: 0.003 + 0.017 * sin(pi * t) ** 0.71, w, bone, 33, 13)
    for s in sides:
        tube(
            lambda t: crescent(t) + Y * (0.007 + 0.009 * sin(pi * t)) * s,
            0.0028,
            w,
            brass,
            27,
        )
    for i in range(9):
        q = crescent((i + 0.5) / 9)
        bead(q + F * 0.019, 0.003, w, trim)

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    knuckle = h + V((-0.062 * s, -0.033, 0.123))
    oval(
        h + V((-0.037 * s, -0.019, 0.054)),
        0.043 * X,
        0.061 * Y,
        0.086 * Z,
        skin,
        w,
        20,
        14,
    )
    oval(
        h + V((-0.066 * s, -0.034, 0.104)),
        0.031 * X,
        0.078 * Y,
        0.059 * Z,
        skin,
        w,
        21,
        13,
    )
    for j in range(4):
        p = h + V((-0.068 * s, -0.082 + j * 0.034, 0.145))
        arc([h, p - 0.048 * Z - 0.003 * s * X, p], 0.021, w, skin, 12)
        arc(
            [h + 0.019 * s * X, p - 0.05 * Z + 0.028 * X * s, p + 0.014 * X * s],
            0.0021,
            w,
            vein,
            14,
        )
        w1 = group(f"Digit{j}.{s}")
        reach = [0.126, 0.142, 0.129, 0.108][j]
        q = p + Z * 0.052 - X * s * 0.012
        r = p + Z * (reach * 0.802) - X * s * (0.019 if s < 0 else 0.041)
        end = p + Z * reach - X * s * (0.031 if s < 0 else 0.079)
        if s > 0:
            end -= Z * 0.024
        arc(
            [p - 0.012 * Z, p, q, r, end],
            lambda t: 0.0179 * (1 - 0.247 * t),
            w1,
            skin,
            19,
            11,
        )
        for c in [p, q, r]:
            bead(c, 0.0183, w1, skin)
            arc(
                [
                    c + V((0.016 * s, -0.009, 0.006)),
                    c + 0.018 * X * s,
                    c + V((0.016 * s, 0.012, 0.003)),
                ],
                0.0016,
                w1,
                vein,
                6,
                4,
            )
        bead(end, 0.0138, w1, skin)
        d = (end - r).normalized()
        oval(
            end - d * 0.014 + s * (d.cross(-Y)) * 0.014,
            Y * 0.011,
            d * 0.015,
            d.cross(Y) * 0.004,
            nail,
            w1,
            11,
            7,
        )
    w1 = group(f"Thumb.{s}")
    p = h + V((-s * 0.072, -0.013, 0.059))
    q = p + V((-0.057 * s, 0.021, 0.058))
    r = q + V((-0.002 * s, -0.019, 0.048))
    arc([p + 0.021 * s * X, p, q, r], lambda t: 0.031 - 0.016 * t, w1, skin, 18, 11)
    bead(q, 0.024, w1, skin)
    bead(r, 0.016, w1, skin)
    oval(r + 0.011 * X * s, 0.006 * X, 0.011 * Y, 0.014 * Z, nail, w1)
    # Bare stone feet, split toes and worn nails.
    h = legs[s][2]
    w = group(f"Foot.{s}")
    ball = h + V((s * 0.053, -0.143, -0.184))
    heel = h + V((-0.015 * s, 0.028, -0.164))
    arc(
        [h + 0.021 * Z, h - 0.067 * Z, heel],
        lambda t: 0.038 + 0.014 * t,
        w,
        skin,
        16,
        12,
    )
    oval(heel, 0.055 * X, 0.064 * Y, 0.061 * Z, skin, w, 18, 13)
    oval(
        heel + V((s * 0.004, 0, -0.055)),
        0.043 * X,
        0.04 * Y,
        0.0128 * Z,
        skin,
        w,
        17,
        9,
    )
    arc(
        [h - 0.047 * Z, h + V((0, -0.066, -0.128)), ball],
        lambda t: 0.048 + 0.008 * sin(t * pi) - 0.008 * t,
        w,
        skin,
        13,
        12,
    )
    oval(ball, 0.076 * X, 0.059 * Y, 0.043 * Z, skin, w, 23, 15)
    for j in range(5):
        p = ball + V((s * (j - 2) * 0.028, -0.058 + 0.008 * j, -0.021))
        oval(p, (0.021 - 0.0016 * j) * X, (0.043 - 0.002 * j) * Y, 0.0267 * Z, skin, w)
        oval(
            p - 0.023 * Y + 0.021 * Z,
            (0.013 - 0.001 * j) * X,
            0.015 * Y,
            0.004 * Z,
            nail,
            w,
            10,
            7,
        )
        mid = ball.lerp(h, 0.304) + V((s * (j - 1.5) * 0.023, -0.027, 0.048))
        arc(
            [
                h + V((s * 0.023, -0.023, -0.046)),
                h + V((s * 0.007, -0.081, -0.089)),
                mid - 0.037 * Z,
                p + 0.023 * Z,
            ],
            lambda t: 0.004 - 0.002 * t,
            w,
            vein,
            14,
            5,
        )

mesh.finish("The echo before the hand")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    # Two abbreviated counters trace the visitor's tempo before the full mirrored beat.
    first = cue(2, 11, 11, 19)
    second = cue(12, 22, 22, 31)
    echo = cue(19, 29, 31, 43)
    gather = cue(24, 37, 40, 49)
    cast = cue(39, 50, 50, 69)
    settle = cue(51, 68, 74, 93)
    hit = beat("Hit", 0.011, 0.23, 0.266, 0.801)
    catch = beat("Hit", 0.24, 0.486, 0.63, 0.985)
    salute = beat("Victory", 0.047, 0.428, 0.647, 0.935)
    hold = beat("Victory", 0.19, 0.487, 0.711, 0.999)
    kneel = beat("Yield", 0.017, 0.909)
    bow = beat("Yield", 0.284, 0.947)
    breath = sin(p)
    step = float(name == "Move")
    offset = V(
        (
            0.012 * breath
            + 0.061 * step * cos(p)
            + 0.047 * echo
            - 0.072 * gather
            + 0.048 * cast
            - 0.074 * hit,
            -0.017 * breath + 0.063 * gather - 0.154 * cast + 0.083 * hit,
            -0.026
            - 0.012 * breath
            - 0.049 * step
            - 0.017 * step * cos(2 * p)
            - 0.042 * gather
            - 0.093 * cast
            - 0.086 * hit
            - 0.246 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Loop",
        Q(Z, 0.061 * breath + 0.293 * step * cos(p) + 0.217 * cast - 0.174 * hit)
        @ Q(Y, -0.043 * cos(p) + 0.074 * step * sin(p)),
        V(
            (
                0,
                0.041 * step * sin(2 * p),
                -offset.z + 0.054 * step + 0.036 * cast + 0.014 * bow,
            )
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.192 * cos(phase) * F + 0.079 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.37 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Stole.{s}",
            Q(
                X,
                0.073 * breath
                - 0.168 * step
                - 0.176 * gather
                + 0.247 * cast
                + 0.136 * hit
                + 0.281 * bow,
            )
            @ Q(Y, s * (0.027 * cos(p) + 0.173 * step + 0.127 * cast + 0.13 * salute)),
        )
        key(
            f"Bow.{s}",
            Q(
                Y,
                s
                * (
                    0.073 * breath
                    + 0.273 * echo
                    + 0.142 * cast
                    - 0.132 * hit
                    + 0.223 * salute
                ),
            )
            @ Q(X, 0.063 * cos(p) + 0.229 * step + 0.326 * cast - 0.278 * bow),
        )
    turn = Q(
        Z,
        0.037 * breath
        + 0.17 * step * sin(p)
        + 0.131 * first
        - 0.127 * second
        - 0.218 * echo
        - 0.401 * gather
        + 0.518 * cast
        + 0.139 * settle
        - 0.441 * hit
        + 0.117 * hold,
    ) @ Q(
        X,
        0.014 * breath
        + 0.091 * step
        - 0.127 * gather
        + 0.263 * cast
        - 0.266 * hit
        + 0.144 * catch
        + 0.161 * hold
        + 0.557 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.061 * breath
            - 0.119 * first
            + 0.291 * echo
            + 0.327 * gather
            - 0.413 * cast
            + 0.322 * hit
            - 0.231 * salute,
        )
        @ Q(
            X,
            0.043
            + 0.038 * cos(p)
            + 0.188 * first
            + 0.184 * second
            - 0.083 * gather
            - 0.12 * cast
            + 0.134 * settle
            - 0.156 * hit
            + 0.143 * catch
            + 0.166 * hold
            + 0.273 * bow,
        ),
    )
    for j in range(3):
        flash = cue(5 + 10 * j, 11 + 10 * j, 12 + 10 * j, 22 + 10 * j) + cue(
            28 + 4 * j, 43 + 3 * j, 48 + 3 * j, 63 + 3 * j
        )
        key(
            f"Rib{j}",
            Q(
                X,
                0.071 * sin(p + j)
                + 0.411 * flash
                + 0.19 * step
                - 0.327 * hit
                - 0.193 * hold
                + 0.136 * bow,
            )
            @ Q(Z, 0.127 * cos(p + j) + 0.361 * cast - 0.158 * echo + 0.124 * hit),
            F * (0.02 * sin(p + j) + 0.086 * flash + 0.04 * step + 0.054 * salute),
        )
    for s, (a, k, h) in arms.items():
        phase = p + 0.614 * s
        key(
            f"End.{s}",
            Q(
                X,
                0.04 * cos(phase)
                + 0.127 * step
                - 0.173 * cast
                + 0.11 * hit
                + 0.197 * salute
                - 0.177 * bow,
            )
            @ Q(Y, s * (0.079 * sin(phase) + 0.18 * echo - 0.169 * cast)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = h + V(
                (
                    -0.019 * breath
                    + 0.046 * first
                    - 0.076 * echo
                    - 0.267 * gather
                    + 0.112 * cast
                    - 0.073 * settle
                    - 0.114 * hit
                    + 0.057 * salute
                    - 0.194 * bow,
                    0.129 * step * cos(p)
                    - 0.136 * first
                    + 0.153 * gather
                    - 0.936 * cast
                    - 0.246 * settle
                    - 0.137 * hit
                    - 0.201 * salute
                    - 0.076 * bow,
                    0.021 * cos(p)
                    + 0.074 * step
                    + 0.084 * first
                    + 0.124 * second
                    + 0.186 * gather
                    + 0.182 * cast
                    - 0.127 * settle
                    + 0.318 * hit
                    + 0.397 * salute
                    - 0.308 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.062 * breath
                    - 0.291 * first
                    + 0.193 * gather
                    - 0.843 * cast
                    - 0.219 * hit
                    + 0.271 * salute,
                )
                @ Q(
                    X,
                    0.031 * cos(p)
                    + 0.651 * first
                    + 0.417 * gather
                    + 1.273 * cast
                    + 0.116 * settle
                    - 0.324 * hit
                    + 0.18 * salute
                    + 1.986 * bow,
                )
                @ Q(
                    Y,
                    0.064 * breath
                    + 0.247 * echo
                    - 0.179 * gather
                    + 0.168 * cast
                    + 0.271 * hit
                    + 0.133 * hold,
                )
            )
        else:
            target = h + V(
                (
                    0.021 * breath
                    - 0.054 * second
                    - 0.092 * echo
                    + 0.183 * gather
                    + 0.198 * cast
                    + 0.097 * hit
                    - 0.051 * salute
                    + 0.219 * bow,
                    -0.129 * step * cos(p)
                    - 0.149 * second
                    - 0.467 * echo
                    + 0.041 * gather
                    + 0.302 * cast
                    - 0.097 * settle
                    - 0.269 * hit
                    - 0.171 * salute
                    - 0.119 * bow,
                    0.031 * breath
                    + 0.089 * step
                    + 0.137 * first
                    - 0.021 * second
                    + 0.051 * echo
                    + 0.176 * gather
                    + 0.101 * cast
                    + 0.246 * hit
                    + 0.391 * salute
                    - 0.379 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    -0.069 * breath
                    + 0.374 * second
                    + 0.624 * echo
                    + 0.166 * gather
                    - 0.192 * cast
                    + 0.241 * hit
                    - 0.156 * salute,
                )
                @ Q(
                    X,
                    0.071 * breath
                    + 0.589 * second
                    + 1.128 * echo
                    - 0.251 * gather
                    - 0.407 * cast
                    + 0.247 * hit
                    + 0.171 * hold
                    + 2.049 * bow,
                )
                @ Q(
                    Y,
                    0.067 * cos(p)
                    - 0.257 * echo
                    + 0.276 * gather
                    - 0.183 * cast
                    - 0.171 * hit
                    - 0.193 * hold,
                )
            )
        reach = target - start
        target += reach.normalized() * max(
            0, abs((a - k).length - (k - h).length) + 0.017 - reach.length
        )
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.793 + Y * 0.63 - Z * 0.236
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        for j in range(4):
            curl = (
                cue(3 + j, 9 + j, 11 + j, 17 + j)
                if s < 0
                else cue(13 + j, 19 + j, 21 + j, 27 + j)
            )
            key(
                f"Digit{j}.{s}",
                Q(
                    Y,
                    -s
                    * (
                        0.069 * sin(phase + j * 0.442)
                        + 0.684 * curl
                        + 0.513 * gather
                        - 0.107 * cast
                        + 0.431 * hit
                        - 0.159 * hold
                        + 0.224 * bow
                    ),
                )
                @ Q(X, 0.066 * cos(phase) + (1.5 - j) * (0.082 * cast + 0.144 * hit)),
            )
        key(
            f"Thumb.{s}",
            Q(
                Z,
                s
                * (
                    0.157 * sin(phase)
                    + 0.49 * first
                    + 0.51 * second
                    - 0.147 * cast
                    + 0.34 * hit
                    - 0.279 * hold
                ),
            ),
        )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
