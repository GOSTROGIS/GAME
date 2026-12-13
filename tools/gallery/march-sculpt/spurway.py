"""Vessa Spurway, Wagon herald. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as court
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
    gold,
    iron,
    ease,
)

painted = court.front = paint(
    "Mourning coat",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/vessa_spurway.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = court.rig = bpy.data.objects.new(
    "Pelt Court", bpy.data.armatures.new("Wagon herald")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = court.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -11 * pi / 180)
R = court.R = turn @ X
F = court.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(491)


def uv(x, y):
    return x / 782, 1 - y / 1173


def tex(x, y, w, h):
    return lambda t, v: uv(x + v * w, y + h * t)


def ring(c, x, y, r, w, m=bronze, n=19, k=5):
    tube(lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def seam(c, d, r, w, m):
    x = d.orthogonal().normalized() * r
    ring(c, x, d.normalized().cross(x), 0.0036, w, m)


sable = material("Velvet", (0.013, 0.009, 0.008))
leather = material("Palm", (0.033, 0.021, 0.017))
brass = material("Turned brass", (0.483, 0.236, 0.069))
ochre = material("Glint", (0.894, 0.521, 0.163))
linen = material("Soft fur", (0.398, 0.238, 0.136))
mane = material("Roe", (0.202, 0.087, 0.035))
thread = material("Filigree", (0.328, 0.137, 0.041))
black = material("Lashes", (0.009, 0.005, 0.004))
pupil = material("Mourning", (0.017, 0.008, 0.003))
dew = material("Catch light", (0.957, 0.872, 0.651))
seal = material("Carmine", (0.088, 0.011, 0.006))
for m in (brass, ochre, thread):
    m.metallic = 0.717
    m.roughness = 0.317
pupil.roughness = 0.107
cue = material("Wagon call", (0.78, 0.412, 0.093))
cue.use_nodes = True
bs = cue.node_tree.nodes["Principled BSDF"]
bs.inputs["Emission Color"].default_value = (1, 0.422, 0.067, 1)
bs.inputs["Emission Strength"].default_value = 1.327
hip = P(0, 0, 1.135)
chest = P(0, -0.018, 1.769)
neck = P(0, 0.008, 2.117)
skull = P(0, 0.031, 2.353)
mouth = skull + P(0, 0.256, -0.097)
horn = P(0.085, 0.302, 1.855)
bell = P(0.219, 0.471, 0.952)
axis = (bell - horn).normalized()
bell = horn + axis * 0.943
grip = horn + axis * 0.331
nail = P(-0.432, 0.386, 2.052)
court.root_at(hip, neck)


def bone(n, p, parent="Root"):
    joint(n, p, p + Z * 0.071, parent)


bone("Pelvis", hip)
bone("Chest", chest)
bone("Horn", horn)
bone("Bell", bell, "Horn")
bone("Nail", nail)
bone("Lip", mouth, "Head")
for i in range(4):
    bone(f"Call.{i}", bell)
for j in range(10):
    a = j * tau / 10
    bone(f"Fold.{j}", P(0.583 * sin(a), 0.469 * cos(a), 0.21))
arms = {}
legs = {}
for s in sides:
    a = P(0.194 * s, 0, 1.928)
    k = P(0.401 * s, 0.061, 1.536)
    h = nail + P(-0.012, -0.046, -0.164) if s < 0 else grip + P(0.129, -0.053, 0.031)
    arms[s] = a, k, h
    bone(f"Arm.{s}", a)
    bone(f"Sleeve.{s}", k)
    bone(f"Billow.{s}", k)
    bone(f"Hand.{s}", h, "Horn" if s > 0 else "Nail")
    bone(f"Ear.{s}", skull + P(0.093 * s, -0.061, 0.061), "Head")
    p = P(0.103 * s, 0, 1.115)
    k = P(0.171 * s, 0.041, 0.677)
    h = P(0.211 * s, 0.041 - 0.065 * s, 0.119)
    legs[s] = p, k, h
    bone(f"Leg.{s}", p)
    bone(f"Calf.{s}", k)
    bone(f"Hoof.{s}", h)
knot = skull + P(-0.205, -0.11, 0.159)
for j in range(2):
    for i in range(5):
        bone(f"Ribbon.{j}.{i}", knot, "Ear.-1")
cord = P(0.158, 0.263, 1.343)
bone("Tassel", cord, "Chest")
court.sculpt()
torso = group("Chest")
face = group("Head")
pelvis = group("Pelvis")


def fold(v):
    f = (v % 1) * 10
    return mix(f"Fold.{int(f)}", f"Fold.{(int(f)+1)%10}", f % 1)


def hang(v, t):
    return tuple((n, k * t) for n, k in fold(v)) + (("Pelvis", 1 - t),)


# Cloven hooves below the skirt and a high hock under the back layers.
for s, (p, k, h) in legs.items():
    shoe = group(f"Hoof.{s}")

    def leg(t, v):
        a = tau * v
        u, r, d = profile(
            [
                (-0.046, 0.083, 0),
                (0.129, 0.069, 0.031),
                (0.384, 0.055, 0.047),
                (0.451, 0.059, 0.018),
                (0.629, 0.044, -0.074),
                (0.749, 0.035, -0.041),
                (0.951, 0.042, 0),
                (1.053, 0.052, 0.012),
            ],
            t,
        )
        c = p.lerp(k, u * 2) if u < 0.5 else k.lerp(h, u * 2 - 1)
        w = (
            mix(f"Leg.{s}", f"Calf.{s}", ease((u - 0.367) / 0.218))
            if u < 0.81
            else mix(f"Calf.{s}", f"Hoof.{s}", ease((u - 0.81) / 0.163))
        )
        return (
            c + P(r * cos(a), d + r * sin(a), 0),
            w,
            uv(221 + 9 * cos(a), 959 + 73 * t),
        )

    grid(24, 16, leg, painted)
    for j in sides:

        def toe(t, v):
            a = tau * v
            r = 0.568 + 0.432 * cos(t * pi * 0.56)
            return (
                h
                + P(
                    j * 0.029 + 0.028 * r * cos(a) + s * 0.021 * (1 - t),
                    0.043 * (1 - t) - r * 0.073 * sin(a),
                    0.122 * t - 0.119,
                ),
                shoe,
                uv(215 + 7 * j + 6 * cos(a), 1069 - 28 * t),
            )

        grid(8, 13, toe, painted)
        sole = h + P(j * 0.029 + s * 0.021, 0.043, -0.119)
        grid(1, 13, lambda t, v: (sole.lerp(toe(0, v)[0], t), shoe, (t, v)), black)
    for j in range(33):
        a = j * 2.39
        c = h + P(0.043 * cos(a), 0.048 * sin(a), 0.04 * rng.random())
        tube(
            lambda t: c + P(0.024 * cos(a), 0.021 * sin(a), -0.059) * t,
            lambda t: 0.008 * (1 - 0.94 * t),
            shoe,
            painted,
            4,
            4,
            tex(221, 983, 11, 48),
        )
# Each overlapping wool panel has its own pleat frequency and bias.
for layer in range(4):

    def skirt(t, v):
        a = tau * (v - 0.5)
        if layer == 0:
            z = 0.201 + 1.01 * t + 0.039 * cos(5 * a) * (1 - t)
            r = 0.492 - 0.329 * t
            x = 312 + 58 * sin(a) + 21 * cos(a * 7)
            y = 935 - 102 * t + 8 * sin(a * 19)
        else:
            a = 0.036 + 0.301 * (layer - 1) + a * (0.987 - 0.077 * layer)
            a += pi
            x = 265 + 31 * sin(8 * a) + 24 * cos(15 * a + t)
            y = 621 - 99 * t + 19 * sin(5 * a) + 21 * layer
            z0 = (
                0.147
                + 0.144 * (layer - 1)
                + 0.043 * sin(a * 4 + layer)
                + 0.048 * cos(a + layer)
                + 0.11 * cos(a) * (layer > 1)
            )
            if layer == 3:
                z0 += 0.291 * (1 - sin(a)) * 0.5
            z = z0 * (1 - t) + 1.288 * t
            r = 0.562 - 0.36 * t + 0.012 * layer
        r += (
            0.023 * sin(13 * a + t * 1.4 + layer * 0.653)
            + 0.012 * sin(21 * a + t * 3.1)
            + 0.006 * sin(43 * a - t)
            + 0.009 * cos(t * 7 + 3 * a)
        )
        z += 0.011 * sin(36 * a + t * 2)
        p = P(r * sin(a), 0.843 * r * cos(a) - 0.037 * (1 - t), z)
        return (
            p,
            hang(a / tau, ease((1.251 - z) / 0.98)),
            uv(x + 16 * cos(12 * a + t), y),
        )

    grid(23, 97, skirt, painted)
    tube(
        lambda v: skirt(0, v)[0],
        0.004,
        lambda v: skirt(0, v)[1],
        seal if layer == 0 else leather,
        103,
        4,
    )
    for v in (0, 1):
        tube(lambda t: skirt(t, v)[0], 0.005, lambda t: skirt(t, v)[1], leather, 26, 5)
    if layer == 3:
        # Paired hoofprints, stitched directly on the exposed flap.
        for j in sides:

            def mark(t):
                return (
                    skirt(0.118 + 0.097 * t, (0.0) + j * (0.005 + 0.002 * sin(t * pi)))[
                        0
                    ]
                    + F * 0.005
                )

            tube(
                mark,
                lambda t: 0.009 * sin(t * pi) + 0.001,
                lambda t: skirt(0.118 + 0.097 * t, 0.0)[1],
                thread,
                14,
                5,
            )


def coat(t, v):
    a = tau * v
    z, x, d = profile(
        [
            (1.014, 0.284, 0.239),
            (1.253, 0.226, 0.195),
            (1.47, 0.179, 0.154),
            (1.662, 0.184, 0.145),
            (1.818, 0.218, 0.149),
            (1.948, 0.218, 0.131),
            (2.018, 0.109, 0.098),
        ],
        t,
    )
    p = P(
        sin(a) * (x + 0.008 * sin(27 * a + 6 * t)),
        cos(a) * (d + 0.007 * cos(21 * a - 4 * t)),
        z,
    )
    return (
        p,
        mix("Pelvis", "Chest", ease((z - 1.194) / 0.557)),
        uv(349 + 32 * sin(a) + 21 * cos(a * 6), 448 - 163 * t + 14 * sin(11 * a)),
    )


grid(26, 56, coat, painted)
for v in (-0.032, 0.031):
    tube(lambda t: coat(t, v)[0], 0.006, lambda t: coat(t, v)[1], sable, 31, 5)
for i in range(11):
    c, w, _ = coat(0.167 + 0.072 * i, 0)
    bead(c + F * 0.01, 0.013, w, bronze)
    bead(c + F * 0.019, 0.0065, w, brass)


def collar(t, v):
    a = tau * v
    r = 0.117 + 0.032 * t + 0.006 * cos(13 * a)
    z = 1.912 + t * (0.226 - 0.087 * max(0, cos(a)) ** 11)
    return (
        P(r * sin(a), 0.951 * r * cos(a), z),
        torso,
        uv(344 + 41 * sin(a), 244 - 55 * t + 11 * cos(a)),
    )


grid(12, 47, collar, painted)
tube(lambda v: collar(1, v)[0], 0.007, torso, thread, 46, 5)
for i in range(3):
    p = collar(0.143 + 0.299 * i, 0)[0] + F * 0.012
    bead(p, 0.017, torso, brass)
    bead(p + F * 0.012, 0.008, torso, ochre)


# Short shoulder cape with a sloping centre opening and a long trailing back.
def cape(t, v):
    a = 0.231 + t * 0.151 + v * (tau - 0.462 - 0.302 * t)
    z0 = 1.516 + 0.316 * cos(a) + 0.036 * sin(5 * a)
    r = 0.379 + 0.016 * sin(16 * a) - 0.252 * t
    p = P(r * sin(a), 0.794 * r * cos(a) - 0.049 * (1 - t), z0 * (1 - t) + 1.985 * t)
    return p, torso, uv(288 + 12 * cos(a * 5), 318 - 73 * t)


grid(17, 54, cape, painted)
tube(lambda v: cape(0, v)[0], 0.006, torso, leather, 61, 5)
# Three coils over the shoulder pass under the horn and fall into a tassel.
rope = [
    P(-0.191, -0.031, 1.949),
    P(-0.164, 0.082, 1.965),
    P(-0.111, 0.174, 1.858),
    P(0.035, 0.202, 1.653),
    P(0.137, 0.241, 1.468),
    cord,
]
for j in range(3):
    a = j * tau / 3
    tube(
        lambda t: path(rope, t)
        + P(0.017 * cos(43 * t + a), 0.017 * sin(43 * t + a), 0.006 * sin(43 * t + a)),
        0.014,
        torso,
        painted,
        66,
        6,
        tex(286, 235, 13, 39),
    )
for i in range(31):
    a = i * 2.399
    tube(
        lambda t: cord
        + P(
            (0.012 + 0.033 * t) * cos(a),
            (0.012 + 0.033 * t) * sin(a),
            -0.194 * t - 0.023 * t * sin(i),
        ),
        lambda t: 0.006 * (1 - 0.41 * t),
        group("Tassel"),
        thread if i % 3 else ochre,
        7,
        4,
    )
oval(cord, R * 0.027, -F * 0.027, Z * 0.037, brass, group("Tassel"), 10, 8)
# Split-hoof seal between the shoulder blades, repeated in metal thread.
for v in (0.49, 0.51):
    tube(lambda t: cape(t, v)[0] - F * 0.011, 0.004, torso, bronze, 27, 5)
for j in range(2):
    tube(lambda t: cape(0.047 + 0.026 * j, t)[0], 0.004, torso, thread, 74, 4)
for s in sides:

    def backmark(t):
        return (
            cape(0.377 + 0.395 * t, 0.5 + s * (0.013 + 0.024 * sin(t * pi)))[0]
            - F * 0.008
        )

    tube(backmark, lambda t: 0.003 + 0.011 * sin(t * pi), torso, thread, 18, 5)
    bead(backmark(0.952) + Z * 0.026, 0.009, torso, brass)
# The forearm lining folds back from a hanging bell sleeve. A floating
# crease control carries the excess material below each bent elbow.
for s, (a, k, h) in arms.items():
    arm = group(f"Arm.{s}")
    cuff = group(f"Sleeve.{s}")
    hand = group(f"Hand.{s}")

    def sleeve(t, v):
        q = tau * v
        p = a.lerp(k, min(1, 2 * t)) if t < 0.5 else k.lerp(h, 2 * t - 1)
        w = mix(f"Arm.{s}", f"Sleeve.{s}", ease((t - 0.391) / 0.222))
        w = list(w)
        swell = sin(t * pi) ** 2 * max(0, -sin(q)) ** 2
        w = tuple((n, b * (1 - 0.374 * swell)) for n, b in w) + (
            (f"Billow.{s}", 0.374 * swell),
        )
        d = (k - a).lerp(h - k, ease((t - 0.277) / 0.421)).normalized()
        x = d.cross(F if s < 0 else R).normalized()
        y = d.cross(x)
        r = (
            0.094
            + 0.043 * sin(t * pi)
            + 0.013 * cos(13 * q + t * 3)
            + 0.009 * sin(59 * t + q * 4)
            + 0.012 * sin(27 * t + sin(q * 6))
        )
        return (
            p + r * (x * cos(q) + y * sin(q)) - Z * (0.114 * swell),
            w,
            uv(209 + 18 * cos(5 * q + t), 344 + 65 * t + 12 * sin(q)),
        )

    grid(37, 34, sleeve, painted)
    oval(a, R * 0.104, -F * 0.109, Z * 0.096, painted, arm, 16, 9, uv(291, 262))
    oval(k, R * 0.133, -F * 0.113, Z * 0.122, painted, cuff, 16, 10, uv(221, 388))

    def drape(t, v):
        q = tau * v
        origin = k.lerp(h, 0.665)
        r = 0.138 + 0.012 * cos(9 * q) + 0.016 * sin(7 * q + 8 * t)
        off = P(s * r * cos(q), r * sin(q), 0.013 * cos(11 * q))
        length = (
            (0.344 + 0.116 * cos(q) + 0.041 * sin(q * 4))
            if s < 0
            else (0.325 + 0.088 * cos(q) + 0.036 * sin(q * 5))
        )
        return (
            origin + off * (1 - 0.185 * t) - Z * length * t - F * 0.096 * t,
            mix(f"Sleeve.{s}", f"Billow.{s}", ease(t) * 0.731),
            uv(168 + 22 * sin(q), 368 + 91 * t + 7 * sin(q * 6)),
        )

    grid(18, 38, drape, painted, True)
    tube(lambda v: drape(1, v)[0], 0.004, drape(1, 0)[1], leather, 43, 4)
    d = (h - k).normalized()
    x = d.cross(R).normalized()
    y = d.cross(x)
    ring(h - d * 0.054, x * 0.086, y * 0.086, 0.013, cuff, seal, 26, 6)
    ring(h - d * 0.038, x * 0.081, y * 0.081, 0.008, cuff, leather, 26)
    # The palm sits under leather bands at the cuff.
    oval(
        h - d * 0.012,
        x * 0.055,
        y * 0.065,
        d * 0.104,
        painted,
        hand,
        15,
        11,
        uv(172, 293),
    )
    for j in range(4):
        ring(
            h + d * (0.012 * j - 0.037),
            x * 0.057,
            y * 0.061,
            0.004,
            hand,
            leather,
            16,
            4,
        )
# A single bore with inside wall, flared bell, braces and turned mouthpiece.
tube_axis = axis
across = axis.cross(F).normalized()
normal = axis.cross(across)
hornhand = group("Horn")


def lathe(t, v):
    d, r = profile(
        [
            (0, 0.013),
            (0.003, 0.025),
            (0.014, 0.029),
            (0.026, 0.016),
            (0.053, 0.011),
            (0.087, 0.014),
            (0.286, 0.018),
            (0.556, 0.022),
            (0.721, 0.027),
            (0.811, 0.034),
            (0.871, 0.049),
            (0.911, 0.074),
            (0.946, 0.108),
        ],
        t,
    )
    a = tau * v
    return (
        horn + axis * d + r * (across * cos(a) + normal * sin(a)),
        hornhand,
        uv(369 + 9 * cos(a) + 42 * t, 311 + 331 * t),
    )


grid(42, 23, lathe, brass)


def bore(t, v):
    d, r = profile(
        [
            (0.774, 0.003),
            (0.821, 0.027),
            (0.877, 0.044),
            (0.914, 0.069),
            (0.947, 0.105),
        ],
        t,
    )
    return (
        horn + axis * d + r * (across * cos(tau * v) + normal * sin(tau * v)),
        hornhand,
        (t, v),
    )


grid(21, 23, bore, bronze, True)
for length, r, size in [
    (0.005, 0.025, 0.004),
    (0.046, 0.016, 0.003),
    (0.062, 0.016, 0.003),
    (0.152, 0.017, 0.004),
    (0.192, 0.017, 0.003),
    (0.408, 0.021, 0.002),
    (0.672, 0.028, 0.004),
    (0.696, 0.028, 0.003),
    (0.712, 0.029, 0.004),
    (0.943, 0.107, 0.005),
]:
    ring(
        horn + axis * length,
        across * r,
        normal * r,
        size,
        hornhand,
        ochre if length < 0.02 or length > 0.94 else bronze,
        25,
        5,
    )
for i in range(12):
    a = i * tau / 12
    tube(
        lambda t: lathe(0.837 + 0.152 * t, (a + 0.108 * sin(t * tau)) / tau)[0],
        lambda t: 0.0024 * sin(pi * t),
        hornhand,
        ochre,
        12,
        4,
    )
# Curl four separate gloved fingers around the brass shaft.
w = group("Hand.1")
oval(
    grip + P(0.069, 0.005, 0.002),
    R * 0.087,
    F * 0.048,
    Z * 0.063,
    painted,
    w,
    15,
    11,
    uv(417, 429),
)


def digit(points, r, w):
    tube(
        lambda t: path(points, t),
        lambda t: r * (1 - 0.258 * t + 0.057 * sin(13 * t)),
        w,
        painted,
        13,
        8,
        tex(407, 419, 15, 26),
    )
    bead(points[-1], r * 0.778, w, leather)
    for j, p in enumerate(points[1:-1]):
        oval(p, R * r, F * r, Z * r, leather, w, 8, 5)


for j in range(4):
    p = grip + axis * ((j - 1.5) * 0.028)
    digit(
        [
            p + P(0.105, 0.019, 0.024),
            p + P(0.061, 0.048, 0.025),
            p + P(0.012, 0.047, 0.012),
            p + P(-0.031, 0.028, -0.014),
            p + P(-0.031, -0.002, -0.024),
        ],
        0.016,
        w,
    )
digit(
    [
        grip + P(0.071, -0.016, 0.029),
        grip + P(0.029, -0.041, 0.033),
        grip + P(-0.007, -0.034, 0.064),
        grip + P(-0.025, -0.002, 0.061),
    ],
    0.019,
    w,
)
# An iron wagon nail pinched between the right thumb and index.
w = group("Nail")
pin = P(0.19, 0.091, 0.976).normalized()
tube(lambda t: nail - pin * t * 0.117, lambda t: 0.008 * (1 - 0.77 * t), w, iron, 9, 8)
oval(nail, R * 0.021, F * 0.016, pin * 0.007, bronze, w, 14, 7)
bead(nail + Z * 0.006, 0.004, w, ochre)
w = group("Hand.-1")
handcentre = nail + P(-0.025, -0.026, -0.121)
oval(handcentre, R * 0.056, -F * 0.036, Z * 0.073, painted, w, 16, 10, uv(157, 262))
for j in range(4):
    p = nail - P(0.011, 0.004, 0.043 + j * 0.022)
    digit(
        [
            handcentre + P(-0.038, 0.004, 0.013 - j * 0.014),
            p + P(-0.054, 0.021, -0.039),
            p + P(-0.043, 0.027, 0.001),
            p + P(-0.008, 0.016, 0.005),
            p + P(0.007, 0.006, 0.004),
        ],
        0.012,
        w,
    )
digit(
    [
        handcentre + P(0.031, -0.013, -0.015),
        nail + P(0.027, -0.019, -0.079),
        nail + P(-0.003, -0.011, -0.043),
    ],
    0.016,
    w,
)
for i in range(4):
    w = group(f"Call.{i}")
    ring(bell, across * 0.023, normal * 0.023, 0.00091, w, cue, 39, 4)
    for j in range(12):
        a = j * tau / 12 + 0.12 * i
        d = across * cos(a) + normal * sin(a)
        tube(
            lambda t: bell + d * (0.023 + t * 0.0037),
            lambda t: 0.0013 * (1 - 0.826 * t),
            w,
            ochre,
            4,
            4,
        )


# A red deer's lengthened face with separate velvet nostrils, a buff chin
# and full upper lashes. Keep the brow lower than a stag's pedicles.
def throat(t, v):
    a = tau * v
    x, d, z, b = profile(
        [
            (0.124, 0.119, 1.957, 0.002),
            (0.101, 0.112, 2.075, -0.004),
            (0.083, 0.098, 2.186, -0.008),
            (0.086, 0.104, 2.238, 0.009),
            (0.101, 0.129, 2.299, 0.013),
            (0.104, 0.116, 2.352, 0.018),
        ],
        t,
    )
    p = P(x * sin(a), b + d * cos(a), z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.154) / 0.53)),
        uv(333 - 19 * cos(a) + 7 * sin(a * 5), 178 - 57 * t + 4 * sin(a * 9)),
    )


grid(24, 29, throat, painted)
for i in range(147):
    t = rng.uniform(0.32, 0.848)
    a = rng.random()
    p, w, st = throat(t, a)
    d = P(0.016 * sin(tau * a), 0.024 * cos(tau * a), -rng.uniform(0.021, 0.063))
    tube(
        lambda u: p + u * d + Z * 0.008 * sin(u * pi),
        lambda u: 0.0065 * (1 - 0.953 * u),
        w,
        painted,
        4,
        4,
        tex(st[0] * 782, (1 - st[1]) * 1173 - 5, 6, 13),
    )


def brow(t, v):
    a = tau * v
    d, z, x, h = profile(
        [
            (-0.134, -0.012, 0.001, 0.001),
            (-0.088, 0.006, 0.111, 0.109),
            (-0.023, 0.008, 0.123, 0.113),
            (0.055, 0.009, 0.117, 0.103),
            (0.133, -0.018, 0.084, 0.076),
            (0.193, -0.043, 0.068, 0.053),
            (0.241, -0.052, 0.055, 0.041),
            (0.261, -0.062, 0.024, 0.016),
        ],
        t,
    )
    return (
        skull + P(x * sin(a), d, z - h * cos(a)),
        face,
        uv(
            326 - 52 * t + 7 * sin(4 * a) - 13 * cos(a),
            103 + 11 * cos(a) + 13 * t + 3 * cos(a * 7),
        ),
    )


grid(26, 28, brow, painted)
oval(
    skull + P(0, 0.112, -0.085),
    R * 0.071,
    -F * 0.138,
    Z * 0.039,
    painted,
    face,
    15,
    9,
    uv(296, 130),
)
snout = skull + P(0, 0.238, -0.044)
oval(snout, R * 0.056, -F * 0.033, Z * 0.029, pupil, face, 18, 10)
for s in sides:
    d = P(0.724 * s, 0.68, 0.085).normalized()
    x = Z.cross(d).normalized()
    o = skull + P(s * 0.089, 0.069, 0.024)
    oval(o, x * 0.041, Z * 0.033, d * 0.018, painted, face, 14, 8, uv(325, 93))
    oval(o + d * 0.012, x * 0.031, Z * 0.022, d * 0.015, black, face, 18, 8)
    oval(o + d * 0.019, x * 0.023, Z * 0.018, d * 0.009, mane, face, 18, 8)
    oval(o + d * 0.025, x * 0.015, Z * 0.012, d * 0.006, pupil, face, 15, 8)
    bead(o + d * 0.032 + x * 0.005 + Z * 0.006, 0.0039, face, dew)
    for j in sides:

        def lid(t):
            return (
                o
                + x * s * (0.044 - 0.083 * t)
                + d * (0.007 + 0.014 * sin(pi * t))
                + Z * (j * 0.022 * sin(pi * t) + 0.019 * (0.5 - t))
            )

        tube(
            lid,
            lambda t: (0.007 + 0.003 * j) * (0.386 + sin(pi * t)),
            face,
            painted,
            14,
            7,
            tex(308, 80, 22, 9),
        )
        tube(
            lambda t: lid(t) + d * 0.006 - Z * j * 0.004,
            0.003,
            face,
            black if j == 1 else leather,
            13,
            5,
        )
        if j > 0:
            for i in range(13):
                p = lid(0.067 + 0.05 * i) + d * 0.005
                tube(
                    lambda t: p
                    + d * 0.013 * t
                    + Z * 0.014 * t * t
                    + x * s * (0.016 - 0.00072 * i) * t,
                    lambda t: 0.0016 * (1 - 0.923 * t),
                    face,
                    black,
                    5,
                    4,
                )
    oval(
        snout + P(s * 0.031, 0.024, 0.002),
        x * 0.02,
        d * 0.006,
        Z * 0.009,
        black,
        face,
        13,
        7,
    )
    tube(
        lambda t: snout
        + P(s * (0.01 + 0.036 * t), 0.032 - 0.016 * t, 0.002 + 0.009 * sin(pi * t)),
        0.0034,
        face,
        leather,
        8,
        4,
    )
    tube(
        lambda t: mouth
        + P(s * 0.068 * sin(pi * t * 0.5), -0.116 * t, -0.002 + 0.007 * t),
        0.003,
        face,
        black,
        13,
        5,
    )
    c = skull + P(s * 0.093, -0.061, 0.061)
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        tear = 0.043 * max(0, 1 - abs(t - 0.812) * 11) * max(0, cos(a)) if s > 0 else 0
        r = 0.065 * sin(t * pi) ** 0.718 - tear
        p = c + P(
            s * (0.137 * t - r * 0.744 * cos(a)),
            -0.043 * t + 0.037 * sin(a) * sin(pi * t),
            0.184 * t + r * 0.682 * cos(a),
        )
        return (
            p,
            w,
            uv(
                (355 + 43 * t if s > 0 else 289 - 41 * t) + 16 * cos(a),
                79 - 58 * t + 9 * cos(a),
            ),
        )

    grid(24, 16, ear, painted)
    for i in range(33):
        p = ear(rng.uniform(0.084, 0.662), 0.118 + rng.uniform(0.031, 0.309))[0]
        tube(
            lambda t: p + P(s * 0.033, 0.018 * sin(t * pi), 0.033) * t,
            lambda t: 0.004 * (1 - 0.941 * t),
            w,
            painted,
            5,
            4,
            tex(258, 29, 14, 31),
        )
for i in range(109):
    t = rng.uniform(0.118, 0.379)
    p = brow(t, rng.uniform(0.409, 0.581))[0]
    tube(
        lambda t: p + P(0.012 * sin(i), -0.027, 0.009 * sin(3.17 * i) + 0.004) * t,
        lambda t: 0.0045 * (1 - t * 0.951),
        face,
        painted,
        4,
        4,
        tex(303 + 8 * cos(i), 72, 7, 7),
    )
ring(knot, F * 0.037, Z * 0.039, 0.011, group("Ear.-1"), sable)
for j in range(2):

    def ribbon(t, v):
        i = min(3, int(t * 4))
        c = knot + P(
            -0.484 * t - 0.042 * sin(8 * t) * t,
            -0.132 * t + 0.078 * sin(t * 6 + j) * t,
            -(0.168 + 0.179 * j) * t + 0.032 * sin(t * 17 + j),
        )
        f = (0.5 - v) * (0.057 - 0.022 * t + 0.011 * sin(t * 31))
        p = c + P(-0.395 * f, f * sin(19 * t + j), f * cos(t * 19 + j))
        if t > 0.891:
            p -= Z * (t - 0.891) * 0.261 * sin(25 * v)
        return (
            p,
            mix(f"Ribbon.{j}.{i}", f"Ribbon.{j}.{i+1}", t * 4 - i),
            uv(273 + 24 * v, 615 + 66 * t),
        )

    grid(45, 8, ribbon, painted)
    for i in range(5):
        tube(
            lambda t: ribbon(0.842 + 0.158 * t, i * 0.21)[0] - Z * 0.019 * t,
            0.0018,
            lambda t: ribbon(0.842 + 0.158 * t, i * 0.21)[1],
            sable,
            9,
            4,
        )
court.finish("Vessa Spurway")
counts = dict(Idle=112, Move=44, Attack=84, Hit=24, Victory=90, Yield=78)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    watch = name == "Idle"
    walk = name == "Move"
    step = walk * sin(phase)
    air = watch * sin(phase)
    look = beat("Idle", 0.164, 0.366, 0.473, 0.778)
    wind = beat("Attack", 0.014, 0.259, 0.334, 0.511)
    blast = beat("Attack", 0.14, 0.445, 0.722, 0.998)
    call = beat("Attack", 0.381, 0.494, 0.656, 0.806)
    recoil = beat("Attack", 0.507, 0.63, 0.764, 0.996)
    startle = beat("Hit", 0, 0.199, 0.256, 0.61)
    shake = beat("Hit", 0.212, 0.515, 0.557, 1)
    fanfare = beat("Victory", 0.073, 0.342, 0.733, 0.965)
    chime = beat("Victory", 0.251, 0.381, 0.392, 0.527) + beat(
        "Victory", 0.521, 0.69, 0.722, 0.89
    )
    take_knee = beat("Yield", 0.031, 0.689)
    lower = beat("Yield", 0.402, 0.936)
    key("Root")
    shift = P(
        0.039 * step + 0.058 * startle + 0.071 * take_knee,
        -0.066 * wind + 0.136 * call - 0.111 * startle - 0.073 * take_knee,
        -0.017
        - 0.016 * walk * cos(phase * 2)
        + 0.014 * air
        - 0.077 * wind
        - 0.049 * call
        - 0.087 * startle
        - 0.431 * take_knee,
    )
    pelvisq = Q(Z, 0.096 * step - 0.14 * wind + 0.12 * startle + 0.203 * lower)
    key("Pelvis", pelvisq, shift)
    turn = (
        Q(
            Z,
            -0.078 * step
            - 0.124 * wind
            + 0.11 * blast
            + 0.328 * startle
            - 0.193 * shake
            - 0.241 * lower,
        )
        @ Q(
            R,
            0.033 * air
            - 0.073 * wind
            + 0.217 * call
            - 0.087 * recoil
            - 0.184 * startle
            + 0.123 * shake
            - 0.101 * fanfare
            + 0.374 * lower,
        )
        @ Q(F, 0.038 * step + 0.179 * startle - 0.142 * lower)
    )
    shoulder = hip + shift + pelvisq.slerp(turn, 0.691) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            -0.116
            - 0.195 * look
            + 0.111 * air
            + 0.059 * step
            + 0.117 * blast
            - 0.26 * wind
            - 0.24 * startle
            + 0.18 * shake
            + 0.17 * fanfare,
        )
        @ Q(
            R,
            0.047 * air
            + 0.063 * walk * cos(phase * 2)
            - 0.111 * look
            + 0.15 * wind
            + 0.039 * call
            - 0.166 * fanfare
            - 0.202 * startle
            + 0.397 * lower,
        )
    )
    key("Head", nod, pivot - neck)
    key("Lip")
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.113 * watch * sin(phase * 2 + s)
                    + 0.073 * step
                    - 0.263 * startle
                    + 0.221 * wind
                    - 0.188 * lower
                ),
            )
            @ Q(Z, s * (0.074 * air - 0.129 * call + 0.152 * fanfare)),
        )
    # Ribbon phase lag increases towards the ragged ends. The root stays pinned.
    for j in range(2):
        for i in range(5):
            u = i / 4
            wave = sin(phase * 2 - 4 * u + j)
            key(
                f"Ribbon.{j}.{i}",
                Q(),
                P(
                    -0.072 * call + 0.047 * wave,
                    0.118 * wave + 0.112 * startle - 0.113 * call,
                    0.121 * sin(phase * 3 - 4 * u + j)
                    + 0.147 * call
                    + 0.162 * wind
                    - 0.113 * lower,
                )
                * u,
            )
    key(
        "Tassel",
        Q(
            F,
            0.139 * air - 0.298 * step - 0.293 * call + 0.574 * startle - 0.221 * lower,
        )
        @ Q(R, 0.083 * step - 0.243 * wind + 0.207 * blast),
    )
    for j in range(10):
        a = j * tau / 10
        lag = (
            0.047 * walk * cos(phase - a)
            + 0.026 * watch * sin(phase * 2 - 0.281 * j)
            + 0.074 * wind
            + 0.119 * call
            + 0.051 * startle
        )
        key(
            f"Fold.{j}",
            Q(),
            P(
                -lag + 0.127 * take_knee * sin(a),
                -0.871 * lag + 0.177 * step * sin(a) + 0.14 * take_knee * cos(a),
                0.021 * watch * sin(phase + j)
                + 0.067 * walk * abs(sin(phase + j))
                + 0.068 * call
                + 0.042 * lower,
            ),
        )
    for s, (p, k, h) in legs.items():
        a = hip + shift + pelvisq @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        fly = max(0, (u - 0.611) / 0.389)
        dest = h + P(
            0.043 * s * walk * sin(pi * fly),
            walk * (0.238 - 0.476 * min(1, u / 0.611) + 0.476 * ease(fly))
            + 0.367 * s * take_knee,
            0.151 * walk * sin(pi * fly) ** 2,
        )
        high, low, extra = solve(p, k, h, a, dest, F + 0.184 * R * s)
        key(f"Leg.{s}", high, a + extra - p)
        key(f"Calf.{s}", low, a + extra + high @ (k - p) - k)
        key(f"Hoof.{s}", Q(), dest - h)
    # Place the trumpet by its mouthpiece. A rigid parent keeps the brass in
    # the same hand through the raise, fanfare and kneel.
    raised = blast + fanfare
    lips = pivot + nod @ (mouth - neck)
    direction = P(
        0.036 * chime,
        -0.022 * chime + 1,
        -0.247 - 0.138 * call + 0.656 * fanfare + 0.116 * chime,
    ).normalized()
    playing = axis.rotation_difference(direction)
    drift = turn @ Q(R, -0.076 * air - 0.163 * step + 0.177 * startle + 0.284 * lower)
    hornq = drift.slerp(playing, raised)
    rest = (
        shoulder
        + turn @ (horn - chest)
        + P(
            0.028 * step,
            0.035 * air + 0.094 * startle + 0.124 * lower,
            -0.053 * step - 0.074 * startle - 0.052 * lower,
        )
    )
    mouthpiece = rest.lerp(lips, raised)
    key("Horn", hornq, mouthpiece - horn)
    key("Bell")
    outlet = mouthpiece + hornq @ (bell - horn)
    for i in range(4):
        u = max(0, min(1, (f - 40 - i * 2) / 14)) if name == "Attack" else 0
        target = outlet.lerp(P(0, 2.292, 1.138), u)
        radius = 0.001
        if name == "Attack":
            radius += beat(
                "Attack",
                (39 + i * 2) / 84,
                (42 + i * 2) / 84,
                (54 + i) / 84,
                (58 + i) / 84,
            ) * (4.51 + 17.436 * u)
        if name == "Victory":
            u = (t * 3 + 0.25 * i) % 1
            target = outlet + direction * 0.559 * u
            radius += (
                beat("Victory", 0.342, 0.411, 0.687, 0.733)
                * (4.26 + 6.12 * u)
                * sin(pi * u) ** 2
            )
        if radius < 0.0011:
            target = outlet
        n = f"Call.{i}"
        bone = rig.pose.bones[n]
        bone.scale = (radius,) * 3
        bone.keyframe_insert("scale", frame=f)
        key(n, hornq, target - bell)
    # A half-beat of stillness on the raised wagon nail precedes the call.
    pinq = (
        turn
        @ Q(Z, 0.066 * air - 0.137 * wind + 0.196 * call - 0.264 * lower)
        @ Q(
            R,
            0.139 * air
            + 0.221 * step
            - 0.257 * wind
            + 0.41 * call
            + 0.116 * startle
            + 0.596 * lower,
        )
    )
    pinpos = (
        shoulder
        + turn @ (nail - chest)
        + P(
            -0.046 * air
            - 0.077 * wind
            - 0.202 * blast
            + 0.084 * startle
            + 0.114 * lower,
            0.044 * air
            - 0.089 * step
            - 0.186 * wind
            + 0.141 * call
            + 0.092 * startle
            - 0.092 * lower,
            0.061 * air
            + 0.031 * step
            + 0.174 * wind
            - 0.234 * blast
            - 0.154 * startle
            + 0.127 * fanfare
            - 0.379 * lower,
        )
    )
    key("Nail", pinq, pinpos - nail)
    for s, (a, k, h) in arms.items():
        origin = shoulder + turn @ (a - chest)
        target = (
            mouthpiece + hornq @ (h - horn) if s > 0 else pinpos + pinq @ (h - nail)
        )
        upper, lowerarm, extra = solve(
            a, k, h, origin, target, P(s * 0.724, -0.219, -0.772)
        )
        assert extra.length < 0.0001, (name, f, s, extra.length)
        elbow = origin + extra + upper @ (k - a)
        key(f"Arm.{s}", upper, origin + extra - a)
        key(f"Sleeve.{s}", lowerarm, elbow - k)
        key(f"Hand.{s}")
        # Let fabric drop below the arm instead of standing stiffly upright.
        flutter = (
            0.031 * sin(phase * 3 + s) + 0.11 * wind + 0.164 * call - 0.059 * shake
        )
        key(
            f"Billow.{s}",
            lowerarm.slerp(Q(), 0.511),
            elbow - k + P(-flutter, -0.47 * flutter, -0.091 * raised + 0.069 * step),
        )


bake(rig, tuple(counts.values()), pose)
