"""Starved Seer, Witness to an empty heaven. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as ash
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

painted = ash.front = paint(
    "Threadbare oracle wraps",
    Path(__file__).resolve().parents[3] / "assets/characters/starved-seer-v2.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new("Origins", bpy.data.armatures.new("Seer rod"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 10 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(191)


def uv(x, y):
    return x / 805, 1 - y / 1207.5


def tex(x, y, w, h):
    return lambda t, v: uv(x + v * w, y + h * t)


def ring(c, x, y, r, w, m=bronze, n=19, k=5):
    tube(lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def seam(c, d, r, w, m):
    x = d.orthogonal().normalized() * r
    ring(c, x, d.normalized().cross(x), 0.0036, w, m)


sable = material("Velvet", (0.013, 0.009, 0.008))
skin = material("Warm undertone", (0.317, 0.167, 0.108))
ridge = material("Crease", (0.118, 0.058, 0.039))
lip = material("Vermilion", (0.213, 0.084, 0.057))
crease = material("Lip break", (0.041, 0.019, 0.016))
brow = material("Soot", (0.023, 0.014, 0.011))
bone = material("Aged linen", (0.322, 0.273, 0.232))
cinder = material("Cold ash", (0.032, 0.034, 0.044))
silver = material("Salt", (0.216, 0.202, 0.191))
white = material("Sclera", (0.433, 0.358, 0.293))
iris = material("Storm", (0.056, 0.041, 0.028))
pupil = material("Pupil", (0.006, 0.005, 0.007))
light = material("Rain", (0.655, 0.604, 0.586))
glass = material("Black glass", (0.012, 0.009, 0.024))
edge = material("Violet", (0.118, 0.093, 0.189))
rim = material("Flash", (0.366, 0.311, 0.447))
dust = material("Brass glint", (0.311, 0.193, 0.096))
for m in [glass, edge, rim, iris, pupil]:
    m.roughness = 0.134
    m.metallic = 0.341
rim.use_nodes = True
bs = rim.node_tree.nodes["Principled BSDF"]
bs.inputs["Emission Color"].default_value = (0.487, 0.329, 0.73, 1)
bs.inputs["Emission Strength"].default_value = 0.782
hip = P(0, 0, 1.093)
chest = P(0, -0.018, 1.649)
neck = P(0, 0.008, 1.981)
skull = P(0, 0.018, 2.112)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
staff = P(-0.341, 0.292, 0.013)
shaft = P(-0.377, 0.361, 1.313)
orb = P(-0.394, 0.394, 1.826)
lens = P(0.013, 0.238, 1.488)
bone_at("Rod", staff)
bone_at("Fork", orb, "Rod")
bone_at("Lens", lens)
for i in range(3):
    bone_at(f"Shadow.{i}", orb)
for i in range(10):
    a = tau * i / 10
    bone_at(f"Hem.{i}", P(0.316 * sin(a), 0.302 * cos(a), 0.486))
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.116, 0, 1.081)
    k = P(s * 0.138, 0.061, 0.596)
    h = P(s * 0.196, 0.037 + 0.086 * s, 0.136)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.208 * s, 0, 1.759)
    k = P(0.344 * s, 0.002 if s < 0 else 0.027, 1.351)
    h = shaft + P(0.064, -0.042, 0.003) if s < 0 else P(0.322, 0.169, 1.079)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h, "Rod" if s < 0 else "Root")
    bone_at(f"Locks.{s}", skull + P(s * 0.104, -0.037, 0.037), "Head")
    for i in range(6):
        bone_at(
            f"Chain.{s}.{i}",
            P(s * 0.159, 0.137, 1.827).lerp(lens + Z * 0.067, i / 5)
            + P(-s * 0.027, 0.032, -0.011) * sin(pi * i / 5),
        )
for i in range(5):
    bone_at(f"Finger.{i}", arms[1][2] + P(-0.049 + 0.023 * i, 0.012, -0.079), "Hand.1")
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")


def hem(v, t):
    j = (v % 1) * 10
    i = int(j)
    return (
        (f"Hem.{i}", t * (1 - j + i)),
        (f"Hem.{(i+1)%10}", t * (j - i)),
        ("Pelvis", 1 - t),
    )


# Laced boots over folded leggings and angular knees.
for s, (p, k, h) in legs.items():
    thigh = group(f"Leg.{s}")
    calf = group(f"Calf.{s}")
    shoe = group(f"Boot.{s}")
    tube(
        lambda t: p.lerp(k, t),
        lambda t: 0.091 + 0.021 * sin(t * pi),
        thigh,
        painted,
        15,
        15,
        tex(388, 621, 31, 95),
    )
    oval(k, R * 0.084, F * 0.093, Z * 0.104, painted, calf, 13, 9, uv(492, 964))

    def shin(t, v):
        a = tau * v
        r = (
            0.067
            + 0.022 * sin(t * tau + 0.496)
            - 0.006 * cos(47 * t + sin(5 * a))
            + 0.021 * t * t
        )
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a) - 0.026 * sin(t * pi), 0),
            calf,
            uv(489 + 16 * cos(a), 962 + 86 * t),
        )

    grid(23, 15, shin, painted)
    for d in sides:
        tube(lambda t: shin(0.143 + 0.843 * t, d * 4 * t)[0], 0.004, calf, sable, 38, 4)
    ring(h + Z * 0.081, R * 0.074, F * 0.083, 0.009, calf, umber)

    def boot(t, v):
        z, x, d, l = profile(
            [
                (0, 0.07, 0.162, 0.062),
                (0.012, 0.081, 0.17, 0.069),
                (0.027, 0.082, 0.169, 0.069),
                (0.052, 0.081, 0.166, 0.069),
                (0.079, 0.079, 0.144, 0.054),
                (0.106, 0.074, 0.119, 0.026),
                (0.137, 0.069, 0.081, 0),
                (0.186, 0.07, 0.078, -0.006),
                (0.214, 0.059, 0.063, -0.006),
            ],
            t,
        )
        return (
            h + P(x * cos(v * tau) + s * 0.116 * l, l - d * sin(v * tau), z - 0.136),
            shoe,
            uv(511 + 21 * cos(v * tau), 1156 - 87 * t + 7 * cos(v * tau * 3)),
        )

    grid(16, 21, boot, painted)
    sole = h + P(0.007 * s, 0.062, -0.136)
    grid(1, 21, lambda t, v: (sole.lerp(boot(0, v)[0], t), shoe, (t, v)), sable)
    tube(lambda v: boot(0.183, v)[0], 0.004, shoe, sable, 25, 4)
    for j in range(3):
        t = 0.381 + 0.089 * j
        tube(lambda u: boot(t, 0.516 + 0.461 * u)[0], 0.004, shoe, umber, 13, 4)


# Overlapping backed wool panels. Bias and wear vary with the layer.
def fabric(t, v, layer):
    a = v * tau
    cape = layer == 1
    if cape:
        a = 0.824 + 0.828 * t + v * (tau - 1.648 - 1.656 * t)
    edge = (
        0.073 * cos(3 * a + layer)
        + 0.033 * sin(5 * a + layer)
        + 0.014 * sin(19 * a)
        + 0.016 * sin(41 * a)
    )
    bottom = (0.363 if cape else 0.484) + edge
    z = bottom * (1 - t) + (1.819 if cape else 1.362) * t
    r = (0.443 - 0.183 * t - 0.079 * t**7 if cape else 0.328 - 0.161 * t) + (
        0.022 * sin(13 * a + t * 3.8)
        + 0.012 * sin(21 * a + 6 * t)
        + 0.007 * sin(41 * a - t * 3)
    ) * (1 - 0.478 * t)
    p = P(r * sin(a), r * 0.872 * cos(a) - (0.105 * (1 - t) if cape else 0.009), z)
    w = (
        hem(a / tau, ease((1.356 - z) / 0.711))
        if z <= 1.356
        else mix("Pelvis", "Chest", ease((z - 1.356) / 0.407))
    )
    return (
        p,
        w,
        uv(
            (275 if cape else 392) + 21 * sin(a * 5) + 17 * sin(17 * a + t),
            804 - 178 * t + 31 * sin(6 * a),
        ),
    )


for layer in range(2):

    def panel(t, v):
        return fabric(t, v, layer)

    grid(21, 73, panel, painted)
    for v in (0, 1):
        tube(lambda t: panel(t, v)[0], 0.006, lambda t: panel(t, v)[1], sable, 24, 4)
    tube(lambda v: panel(0, v)[0], 0.004, lambda v: panel(0, v)[1], sable, 87, 4)
    for j in range(57):
        p, w, _ = panel(0.004, rng.random())
        d = P(0.013 * sin(j), 0.012 * cos(j), -rng.uniform(0.016, 0.074))
        tube(
            lambda t: p + d * t + R * 0.004 * sin(8 * t),
            lambda t: 0.004 * (1 - 0.941 * t),
            w,
            painted,
            5,
            4,
            tex(366, 731, 17, 61),
        )


def chestpiece(t, v):
    a = tau * v
    z, x, d = profile(
        [
            (1.096, 0.209, 0.181),
            (1.233, 0.179, 0.127),
            (1.354, 0.172, 0.142),
            (1.537, 0.196, 0.151),
            (1.683, 0.213, 0.144),
            (1.769, 0.229, 0.126),
            (1.833, 0.116, 0.124),
        ],
        t,
    )
    p = P(
        (x + 0.007 * sin(19 * a + 8 * t)) * sin(a),
        (d + 0.011 * sin(13 * a + t * 3)) * cos(a),
        z,
    )
    return (
        p,
        mix("Pelvis", "Chest", ease((z - 1.118) / 0.494)),
        uv(393 + 19 * sin(5 * a), 428 - 65 * t + 21 * cos(3 * a)),
    )


grid(22, 46, chestpiece, painted)
for j in range(7):

    def belt(t):
        a = tau * t
        return P(
            0.202 * cos(a), -0.166 * sin(a), 1.203 + 0.019 * j + 0.024 * cos(a * 2 + j)
        )

    tube(belt, 0.016, pelvis, painted, 38, 6, tex(362, 465, 15, 65))
ring(P(-0.017, 0.197, 1.234), R * 0.029, Z * 0.029, 0.005, pelvis, bronze)
bead(P(-0.017, 0.202, 1.234), 0.018, pelvis, iron)
for s in sides:

    def linen(t, v):
        q = v - 0.5
        z = 0.357 + 0.045 * s + 1.373 * t + 0.022 * sin(v * 15) + 0.016 * cos(v * 31)
        x = s * (0.253 - 0.161 * t + 0.013 * sin(t * 8 + s)) + 0.103 * q
        d = profile(
            [(0.226,), (0.194,), (0.154,), (0.173,), (0.151,), (0.141,), (0.138,)], t
        )[0] + 0.017 * cos(23 * v + t * 4)
        p = P(x, d, z)
        w = (
            hem(0.081 * s, ease((1.286 - z) / 0.784))
            if z < 1.286
            else mix("Pelvis", "Chest", ease((z - 1.286) / 0.432))
        )
        return p, w, uv(443 + 24 * q + 9 * cos(11 * t), 843 - 466 * t + 6 * sin(v * 22))

    grid(36, 12, linen, painted)
    for v in (0, 1):
        tube(lambda t: linen(t, v)[0], 0.003, lambda t: linen(t, v)[1], bone, 27, 4)
    for i in range(25):
        p, w, _ = linen(0, i / 24)
        d = P(0.009 * sin(i), 0.012 * cos(i), -rng.uniform(0.017, 0.104))
        tube(
            lambda t: p + t * d,
            lambda t: 0.004 * (1 - 0.947 * t),
            w,
            painted,
            5,
            4,
            tex(432, 650, 11, 47),
        )
# Bias scarf with a loose fold at the throat and a split mantle hood.
for j in range(4):

    def scarf(t):
        a = t * tau + 0.47 * j
        return P(
            (0.182 - 0.017 * j) * sin(a),
            (0.166 - 0.013 * j) * cos(a),
            1.825 + 0.042 * j - 0.057 * cos(a) + 0.021 * sin(a * 3 + j),
        )

    tube(
        scarf,
        lambda t: 0.041 + 0.003 * cos(98 * t),
        torso,
        painted,
        49,
        8,
        tex(349, 217 + 9 * j, 42, 28),
    )
for s in sides:

    def mantle(t, v):
        a = s * (0.031 + v * 3.312)
        r = 0.338 - 0.164 * t
        z = 1.739 + 0.069 * cos(a) - 0.148 * max(0, -cos(a)) + 0.012 * sin(23 * a)
        return (
            P(r * sin(a), 0.729 * r * cos(a) - 0.011, z * (1 - t) + 1.858 * t),
            torso,
            uv(281 + 21 * sin(9 * a), 312 - 53 * t + 5 * cos(13 * a)),
        )

    grid(11, 37, mantle, painted, s < 0)
    tube(lambda v: mantle(0, v)[0], 0.004, torso, sable, 44, 4)
    tube(lambda v: mantle(0.104, v)[0], 0.002, torso, umber, 44, 4)


# A second frayed, overlapping yoke passes over the cloak spine.
def yoke(t, v):
    a = 1.213 + 3.857 * v
    z0 = 1.537 + 0.113 * sin(3 * a) + 0.033 * cos(9 * a) + 0.014 * sin(38 * a)
    d = 0.339 - 0.201 * t + 0.009 * sin(19 * a)
    p = P(d * sin(a), 0.914 * d * cos(a) - 0.024, z0 * (1 - t) + 1.882 * t)
    return p, torso, uv(273 + 21 * sin(8 * a), 279 + 33 * t + 16 * sin(9 * a))


grid(13, 41, yoke, painted)
for t in (0, 0.136):
    tube(lambda v: yoke(t, v)[0], 0.004, torso, sable, 49, 4)
for i in range(35):
    c, _, _ = yoke(0.025, i / 35)
    tube(
        lambda t: c - P(0.014 * sin(4 * i), 0, 0.067 * (0.61 + 0.3 * sin(i))) * t,
        lambda t: 0.0039 * (1 - 0.937 * t),
        torso,
        painted,
        4,
        4,
        tex(281, 736, 11, 49),
    )
# Exterior shoulder and cuff surfaces carry rigid Arm and Forearm weights.
for s, (a, k, h) in arms.items():
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")

    def cloth(t, v):
        q = tau * v
        c = a.lerp(k, t * 2) if t < 0.5 else k.lerp(h, t * 2 - 1)
        d = (k - a).lerp(h - k, ease((t - 0.344) / 0.327)).normalized()
        x = d.cross(R).normalized()
        y = d.cross(x)
        r = (
            0.086
            - 0.032 * t
            + 0.012 * cos(43 * t + 3 * q)
            + 0.008 * sin(17 * t + 7 * q)
            + 0.003 * cos(17 * q)
        )
        return (
            c + (x * cos(q) + y * sin(q)) * r,
            mix(f"Arm.{s}", f"Forearm.{s}", ease((t - 0.423) / 0.176)),
            uv(545 + 16 * cos(q), 354 + 224 * t + 11 * sin(3 * q)),
        )

    grid(27, 18, cloth, painted)
    oval(a, R * 0.092, F * 0.103, Z * 0.083, painted, upper, 12, 8, uv(274, 294))
    oval(k, R * 0.079, F * 0.081, Z * 0.086, painted, lower, 12, 9, uv(542, 441))
    for j in range(7):

        def band(t):
            return cloth(0.562 + j * 0.059 + 0.018 * cos(t * tau + j), t)[0]

        tube(band, 0.006, lower, painted, 19, 5, tex(524, 466 + 13 * j, 12, 16))
    d = (h - k).normalized()
    x = d.cross(R).normalized()
    y = d.cross(x)
    oval(
        h - d * 0.013,
        x * 0.052,
        y * 0.053,
        d * 0.069,
        painted,
        hand,
        13,
        9,
        uv(545, 614),
    )
    seam(h - d * 0.036, d, 0.059, lower, bronze)


def digit(row, r, w):
    tube(
        lambda t: path(row, t),
        lambda t: r * (1 - 0.226 * t + 0.049 * sin(t * 13)),
        w,
        painted,
        12,
        7,
        tex(212, 488, 8, 25),
    )
    oval(
        row[-1],
        R * r * 0.799,
        F * r * 0.819,
        Z * r * 0.738,
        painted,
        w,
        9,
        5,
        uv(218, 505),
    )
    for p in row[1:-1]:
        tube(
            lambda t: p + R * 0.008 * cos(pi * t) + F * 0.009 * sin(pi * t),
            0.0013,
            w,
            ridge,
            6,
            4,
        )


w = group("Hand.-1")
oval(
    shaft + P(0.019, -0.014, 0.004),
    R * 0.053,
    F * 0.038,
    Z * 0.068,
    painted,
    w,
    11,
    8,
    uv(532, 617),
)
for j in range(4):
    p = shaft + Z * (0.041 - 0.026 * j)
    digit(
        [
            p + P(0.039, -0.012, 0.006),
            p + P(-0.024, -0.022, 0.011),
            p + P(-0.041, 0.009, 0.017),
            p + P(-0.014, 0.034, 0.007),
            p + P(0.021, 0.026, 0),
        ],
        0.013,
        w,
    )
    ring(p + P(-0.036, 0.013, 0.011), R * 0.011, Z * 0.014, 0.0021, w, iron, 10, 4)
digit(
    [
        shaft + P(0.041, -0.021, 0.023),
        shaft + P(0.036, 0.003, 0.057),
        shaft + P(0.025, 0.024, 0.047),
    ],
    0.017,
    w,
)
w = group("Hand.1")
wrist = arms[1][2]
oval(
    wrist + P(0, 0, -0.046),
    R * 0.052,
    F * 0.032,
    Z * 0.069,
    painted,
    w,
    13,
    9,
    uv(542, 622),
)
pinch = P(-0.048, 0.035, -0.141)
for i in range(5):
    x = -0.049 + 0.023 * i
    p = wrist + P(x, 0.012, -0.079)
    w = group(f"Finger.{i}")
    if i == 0:
        row = [
            p + P(0.018, 0.016, 0.043),
            p + P(-0.008, 0.014, 0.012),
            p + P(-0.014, 0.018, -0.019),
            wrist + pinch + P(-0.011, 0.003, 0),
        ]
    else:
        row = [
            p,
            p + P(0, 0.019, -0.034),
            p + P(-0.007, 0.016, -0.057),
            p + P(-0.012, 0.009, -0.073 + 0.009 * i),
        ]
        if i == 1:
            row[-1] = wrist + pinch + P(0.011, -0.004, 0)
    digit(row, 0.013 if i < 2 else 0.0118, w)
    ring(row[1], R * 0.012, F * 0.012, 0.0024, w, iron, 10, 4)
# Distinct weathered wood shaft and metal ferrules. The ferrule lands on
# the ground at the same point as the rod pivot.
pole = group("Rod")
axis = (orb - staff).normalized()


def cane(t):
    return (
        staff.lerp(shaft, t * 1.397)
        if t < 1 / 1.397
        else shaft.lerp(orb, (t * 1.397 - 1) / 0.397)
    )


tube(
    lambda t: cane(t * 0.939),
    lambda t: 0.013 + 0.007 * t,
    pole,
    painted,
    32,
    13,
    tex(211, 454, 13, 256),
)
bead(staff, 0.013, pole, iron)
for t in [0.026, 0.487, 0.592, 0.672, 0.763, 0.789, 0.804, 0.821, 0.868, 0.911, 0.925]:
    seam(cane(t), axis, 0.018 if t < 0.6 else 0.022, pole, bronze if t < 0.6 else dust)
for t in [0.808, 0.917]:
    p = cane(t)
    oval(p, R * 0.028, F * 0.028, Z * 0.036, painted, pole, 14, 8, uv(213, 372))


def jewel(c, r, w):
    ring(c, R * r, Z * r, 0.008, w, bronze, 32, 7)
    ring(c + F * 0.006, R * r * 0.914, Z * r * 0.914, 0.0023, w, dust, 31, 4)
    oval(c, R * r * 0.872, -F * r * 0.412, Z * r * 0.872, glass, w, 24, 13)
    oval(
        c + P(-0.015, r * 0.328, 0.014), R * 0.007, F * 0.003, Z * 0.005, edge, w, 9, 6
    )
    bead(c + P(-0.017, r * 0.359, 0.016), 0.0028, w, light)
    for j in range(4):
        bead(c + P(r * cos(j * pi / 2), 0.003, r * sin(j * pi / 2)), 0.005, w, dust)


jewel(orb, 0.053, pole)
tube(lambda t: orb - Z * (0.052 + t * 0.066), 0.018, pole, bronze, 7, 9)
tube(lambda t: orb + Z * (0.052 + t * 0.036), 0.014, pole, bronze, 7, 9)
for s in sides:
    row = [
        orb + Z * 0.082,
        orb + P(0.028 * s, 0.004, 0.103),
        orb + P(0.032 * s, 0.009, 0.157),
        orb + P(0.032 * s, 0.013, 0.244),
    ]
    tube(lambda t: path(row, t), 0.008, pole, iron, 15, 8)
    bead(row[-1], 0.008, pole, bone)
jewel(lens, 0.048, group("Lens"))
ring(lens + Z * 0.055, R * 0.012, Z * 0.014, 0.003, group("Lens"), dust)
bead(lens - Z * 0.064, 0.009, group("Lens"), bronze)


def chain_root(s):
    return P(s * 0.159, 0.137, 1.827)


def chain(s, t):
    return chain_root(s).lerp(lens + Z * 0.067, t) + P(-s * 0.027, 0.032, -0.011) * sin(
        t * pi
    )


for s in sides:

    def bind(t):
        k = min(4, int(t * 5))
        return mix(f"Chain.{s}.{k}", f"Chain.{s}.{k+1}", t * 5 - k)

    tube(lambda t: chain(s, t), 0.003, bind, dust, 25, 5)
    for j in range(19):
        c = chain(s, j / 19)
        ring(
            c,
            F * 0.005 if j % 2 else R * 0.005,
            Z * 0.009,
            0.0016,
            bind(j / 19),
            bronze,
            8,
            4,
        )
for j in range(3):
    w = group(f"Shadow.{j}")
    ring(orb, R * 0.029, Z * 0.029, 0.0011, w, rim, 43, 4)
    ring(orb + F * 0.001, R * 0.026, Z * 0.026, 0.002, w, glass, 37, 5)
    oval(orb, R * 0.011, F * 0.003, Z * 0.011, glass, w, 18, 8)
    for i in range(14):
        a = tau * i / 14
        bead(
            orb + P(0.031 * cos(a), 0.001, 0.031 * sin(a)),
            0.0012,
            w,
            edge if i % 2 else rim,
        )


# The portrait crop is 510 by 528 at three times the 805px study.
def portrait(x, y):
    return uv(321 + x / 3, 44 + y / 3)


def gauss(a, c, r):
    return exp(-(((a - c) / r) ** 2))


# Cross sections run underneath the mandible, around the temple and over
# the crown. The longitudinal samples track chin, lip, alar wing and brow.
sections = [
    (-0.152, 0.006, 0.066, 0.008, 0),
    (-0.148, 0.028, 0.074, 0.031, 0),
    (-0.139, 0.049, 0.062, 0.052, 0),
    (-0.129, 0.067, 0.036, 0.081, 0),
    (-0.114, 0.078, 0.019, 0.092, 0),
    (-0.101, 0.083, 0.012, 0.102, 0),
    (-0.093, 0.084, 0.009, 0.106, 0),
    (-0.084, 0.086, 0.007, 0.107, 0.001),
    (-0.073, 0.088, 0.005, 0.105, 0.004),
    (-0.061, 0.093, 0.002, 0.103, 0.011),
    (-0.054, 0.096, 0.001, 0.102, 0.033),
    (-0.046, 0.099, 0, 0.102, 0.042),
    (-0.037, 0.101, -0.002, 0.104, 0.039),
    (-0.027, 0.104, -0.005, 0.107, 0.03),
    (-0.015, 0.106, -0.007, 0.108, 0.024),
    (-0.006, 0.105, -0.008, 0.108, 0.019),
    (0.003, 0.103, -0.009, 0.109, 0.014),
    (0.014, 0.102, -0.009, 0.111, 0.009),
    (0.026, 0.104, -0.009, 0.115, 0.004),
    (0.041, 0.107, -0.011, 0.116, 0),
    (0.068, 0.103, -0.012, 0.114, 0),
    (0.091, 0.093, -0.013, 0.103, 0),
    (0.118, 0.067, -0.014, 0.08, 0),
    (0.136, 0.041, -0.014, 0.047, 0),
    (0.143, 0.002, -0.013, 0.003, 0),
]


def relief(x, z, bridge):
    u = abs(x)
    nose = bridge * exp(-((u / (0.012 + 0.005 * gauss(z, -0.049, 0.011))) ** 2.17))
    wing = 0.019 * gauss(z, -0.052, 0.008) * gauss(u, 0.016, 0.008)
    browbone = 0.012 * gauss(z, 0.023, 0.014) * gauss(u, 0.039, 0.029)
    orbit = -0.014 * gauss(u, 0.04, 0.021) * gauss(z, 0, 0.016)
    cheek = 0.011 * gauss(u, 0.062, 0.027) * gauss(z, -0.025, 0.016)
    gaunt = -0.012 * gauss(u, 0.063, 0.019) * gauss(z, -0.065, 0.031)
    lipline = 0.006 * gauss(z, -0.091, 0.012) * gauss(u, 0, 0.038)
    philtrum = 0.003 * gauss(u, 0.006, 0.004) * gauss(z, -0.071, 0.013)
    return nose + wing + orbit + browbone + cheek + gaunt + lipline + philtrum


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    part = max(0, cos(a))
    depth = b + d * cos(a) + part * relief(x, z, bridge)
    # Mirror the better-lit cheek around the bridge. Tuck both UV seams
    # behind the ears so the far iris cannot appear on a temple.
    sx = 345 - 1435 * abs(x) + 452 * (depth - 0.105)
    sy = 244 - 1442 * z + 8 * sin(a)
    return skull + P(x, depth, z), head, portrait(max(165, sx), max(98, min(451, sy)))


grid(84, 75, face_point, painted)


def skin_depth(x, z):
    n = next((i for i, a in enumerate(sections[1:]) if a[0] >= z), len(sections) - 2)
    t = (z - sections[n][0]) / (sections[n + 1][0] - sections[n][0])
    _, r, b, d, bridge = profile(sections, (n + t) / (len(sections) - 1))
    return b + max(0, 1 - (x / r) ** 2) ** 0.5 * (d + relief(x, z, bridge))


def local(x, z, delta=0):
    return skull + P(x, skin_depth(x, z) + delta, z)


# Fill the angle beneath the jaw and carry it into a mobile throat.
def throat(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.794, 0.129, 0.108, -0.012),
            (1.892, 0.098, 0.092, -0.012),
            (1.974, 0.077, 0.081, -0.014),
            (2.018, 0.084, 0.083, -0.019),
            (2.062, 0.081, 0.081, -0.005),
            (2.097, 0.074, 0.069, -0.003),
        ],
        t,
    )
    p = P(x * sin(a), d * cos(a) + b, z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.194) / 0.548)),
        uv(401 + 15 * sin(a * 3), 227 - 38 * t + 6 * sin(a)),
    )


grid(19, 29, throat, painted)
for s in sides:
    # Carved concha, tragus and rolled outer edge.
    c = skull + P(0.098 * s, -0.011, -0.021)
    u = P(0.349 * s, -0.937, 0.021).normalized()
    d = P(0.937 * s, 0.349, 0).normalized()

    def pinna(x, y, z):
        return c + u * x + d * y + Z * z

    def bowl(t, v):
        angle = tau * v
        rad, h = profile(
            [
                (0.009, -0.005),
                (0.44, -0.006),
                (0.84, -0.002),
                (0.985, 0.007),
                (0.975, 0.013),
                (0.897, 0.016),
                (0.778, 0.011),
                (0.58, 0.009),
                (0.34, 0.004),
                (0.012, 0.002),
            ],
            t,
        )
        f = sin(angle)
        x = rad * (0.019 * cos(angle) * (1 + 0.178 * f) + 0.006 * f)
        z = rad * (0.035 * f + 0.003 * cos(angle))
        return (
            pinna(x, h + 0.191 * x, z),
            head,
            portrait(110 - x * 1122, 287 - z * 1241),
        )

    grid(19, 27, bowl, painted, s > 0)
    oval(
        pinna(-0.006, 0.011, -0.028),
        u * 0.009,
        d * 0.007,
        Z * 0.012,
        painted,
        head,
        12,
        7,
        portrait(136, 321),
    )
    oval(
        pinna(-0.008, 0.006, -0.004),
        u * 0.006,
        d * 0.002,
        Z * 0.008,
        crease,
        head,
        11,
        6,
    )
    oval(
        pinna(-0.013, 0.011, -0.006),
        u * 0.006,
        d * 0.0039,
        Z * 0.007,
        painted,
        head,
        9,
        6,
        portrait(128, 291),
    )
    for row in [
        [
            (-0.003, 0.011, -0.025),
            (0.005, 0.012, -0.016),
            (0.009, 0.014, -0.002),
            (0.008, 0.014, 0.008),
            (0.002, 0.012, 0.012),
            (-0.008, 0.012, 0.008),
        ],
        [(0.008, 0.014, 0.005), (0.013, 0.014, 0.012), (0.012, 0.015, 0.023)],
    ]:
        curve = [pinna(*p) for p in row]
        tube(
            lambda t: path(curve, t),
            lambda t: 0.0028 * (0.61 + 0.47 * sin(pi * t)),
            head,
            painted,
            11,
            6,
            tex(354, 132, 4, 6),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.039
    c = local(x, 0, 0.001)
    axis = P(s * 0.182, 0.984, 0.007).normalized()
    tangent = Z.cross(axis)
    oval(c, tangent * 0.022, axis * 0.013, Z * 0.012, white, head, 18, 10)
    oval(
        c + R * s * 0.00072 + axis * 0.009,
        tangent * 0.0107,
        axis * 0.005,
        Z * 0.0101,
        iris,
        head,
        16,
        10,
    )
    oval(
        c + R * s * 0.00072 + axis * 0.013,
        tangent * 0.0063,
        axis * 0.002,
        Z * 0.0054,
        pupil,
        head,
        12,
        8,
    )
    bead(
        c + R * s * 0.00072 + axis * 0.015 + Z * 0.003 + tangent * 0.003,
        0.0019,
        head,
        light,
    )
    for j in sides:

        def lid(t):
            q = pi * t
            return (
                c
                + tangent * s * 0.023 * cos(q)
                + Z * (0.002 * cos(q) + (0.0071 if j == 1 else -0.0057) * sin(q))
                + axis * (0.0036 + 0.0096 * sin(q))
            )

        def socket(t, v):
            p = lid(t)
            r = p - skull
            q = local(
                r.dot(R) + s * 0.005 * cos(pi * t),
                r.z + j * (0.015 + 0.003 * j),
                -0.0018,
            )
            return (
                p.lerp(q, v) + axis * 0.003 * sin(pi * v),
                head,
                portrait(292 - 33 * cos(t * pi), 244 - j * (9 * sin(t * pi) + 19 * v)),
            )

        grid(19, 7, socket, painted, j * s < 0)
        tube(
            lid,
            0.00147 if j == 1 else 0.00076,
            head,
            crease if j == 1 else ridge,
            19,
            5,
        )
        if j < 0:
            tube(
                lambda t: lid(t) - Z * 0.0026 + axis * 0.0008,
                lambda t: 0.0021 * (0.124 + sin(pi * t)),
                head,
                painted,
                23,
                6,
                tex(408, 130, 7, 4),
            )
        if j == 1:
            for i in range(13):
                p = lid(i * 0.063 + 0.075)
                tube(
                    lambda t: p + P(s * 0.004, 0.003, 0.004 * t) * t,
                    lambda t: 0.00074 * (1 - 0.963 * t),
                    head,
                    brow,
                    4,
                    4,
                )

    def arch(t):
        return local(
            s * (0.012 + 0.056 * t), 0.02 + 0.007 * sin(t * pi) - 0.003 * t, 0.001
        )

    tube(arch, lambda t: 0.0044 * (0.977 - 0.782 * t * t), head, brow, 22, 6)
    for i in range(21):
        p = arch(i / 22)
        tube(
            lambda t: p + P(s * 0.005, 0.001, 0.006 * (1 - 0.64 * i / 22)) * t,
            lambda t: 0.001 * (1 - 0.961 * t),
            head,
            brow,
            4,
            4,
        )
    # Nostril and alar crease.
    p = local(s * 0.014, -0.055, 0.001)
    oval(p, R * 0.006, F * 0.0026, Z * 0.0027, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.044 - 0.018 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.032 * (2 * t - 1)
    return local(x, -0.091 + 0.0026 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0025)


for j in sides:

    def vermilion(t, v):
        p = lip_edge(t)
        dx = (p - skull).dot(R)
        q = local(
            dx,
            (p - skull).z
            + j
            * (0.005 + 0.002 * sin(pi * t) - 0.002 * gauss(dx, 0, 0.004))
            * sin(t * pi),
        )
        return (
            p.lerp(q, v) + F * (0.0026 * sin(pi * v) * sin(pi * t)),
            head,
            portrait(347 - 42 * cos(pi * t), 381 - j * 10 * v),
        )

    grid(28, 6, vermilion, lip if j == 1 else painted, j > 0)
tube(lip_edge, lambda t: 0.0017 * (0.327 + sin(pi * t)), head, crease, 28, 5)


# Broken centre part and silver guards wrapped around the temples.
def crown(t, v):
    a = tau * v
    u = t * (
        1.004
        + 0.972 * (1 - cos(a))
        + 0.109 * cos(5 * a)
        + 0.047 * sin(14 * a)
        - 0.791 * gauss(cos(a), -0.12, 0.372)
    )
    r = 1 + 0.014 * sin(27 * a + u * 5)
    p = skull + P(
        0.112 * sin(u) * sin(a) * r, 0.128 * sin(u) * cos(a) * r - 0.018, 0.155 * cos(u)
    )
    return p, head, uv(373 + 12 * cos(9 * a) + 9 * sin(3 * u), 67 + 24 * t)


grid(21, 51, crown, cinder, True)


def tress(points, w, r, m):
    def curl(t):
        return path(points, t)

    tube(
        curl,
        lambda t: r * (0.047 + 0.953 * sin(pi * t) ** 0.691),
        w,
        m,
        (len(points) * 2 if r > 0.005 else len(points) + 2),
        (6 if r > 0.005 else 4),
        tex(336, 104, 8, 68),
    )


for s in sides:
    for j in range(11):
        a = j / 10
        row = [
            skull
            + P(0.008 * s, 0.101 - 0.137 * a, 0.096 + 0.061 * sin(a * pi * 0.619)),
            skull + P(0.046 * s, 0.112 - 0.129 * a, 0.112 + 0.048 * a),
            skull + P(0.087 * s, 0.086 - 0.11 * a, 0.081 + 0.061 * a),
            skull + P(0.113 * s, 0.055 - 0.112 * a, 0.043 + 0.057 * a),
            skull + P(0.118 * s, 0.008 - 0.103 * a, 0.038),
            skull + P(0.092 * s, -0.082 - 0.043 * a, -0.069),
        ]
        row = [
            p
            + P(
                s * 0.005 * sin(34 * a + i * 2),
                0.009 * sin(i * 4 + 23 * a),
                0.007 * cos(a * 13 + 5 * i),
            )
            for i, p in enumerate(row)
        ]
        tress(row, head, 0.013, painted)
        for i in range(3):
            tress(
                [
                    p
                    + P(
                        s * 0.009 + 0.003 * sin(i * j),
                        0.008 + 0.005 * cos(j + i),
                        0.009 + 0.003 * i,
                    )
                    for p in row
                ],
                head,
                0.0012 if i else 0.003,
                cinder if not i or (j * i) % 4 else silver,
            )
    for j in range(6):
        u = j / 5
        row = [
            P(s * 0.011, 0.107, 0.098),
            P(s * 0.029, 0.113, 0.123),
            P(s * 0.068, 0.102, 0.087),
            P(s * 0.088, 0.083, 0.022),
            P(s * 0.082, 0.084, -0.024),
            P(s * 0.092, 0.072, -0.04),
            P(s * 0.075, 0.086, -0.104 - u * 0.023),
        ]
        tress(
            [
                skull
                + p
                + P(
                    s * (u * 0.023 - 0.007),
                    0.004 * sin(i * 4 + j),
                    0.004 * cos(i * 7 + j),
                )
                for i, p in enumerate(row)
            ],
            head,
            0.0017 if j else 0.006,
            silver if j == 2 else cinder,
        )
    for j in range(17):
        u = j / 16
        a = u * 1.226
        x = s * sin(a) * 0.117
        d = -cos(a) * 0.149
        row = [
            skull + P(x * 0.67, d * 0.69, 0.09),
            skull + P(x, d, 0.047),
            skull + P(x * 0.972, d * 1.218, -0.034),
            skull + P(x * 0.997, d * 1.131, -0.118),
            skull + P(x * 1.272, d * 1.256, -0.193),
            skull + P(x * 1.357, d * 1.476, -0.277 - 0.044 * sin(19 * u)),
            skull + P(x * 1.57, d * 1.371, -0.392 + 0.043 * cos(13 * u)),
        ]

        def bind(t):
            return mix("Head", f"Locks.{s}", ease((t - 0.31) / 0.517))

        tress(row, bind, 0.025, painted)
        for i in range(3):
            tress(
                [
                    p
                    + P(
                        s * 0.019 * sin(a) + 0.007 * sin(k * 7 + j),
                        -0.021 * cos(a) + 0.008 * sin(j * 5 + k),
                        i * 0.004,
                    )
                    for k, p in enumerate(row)
                ],
                bind,
                0.0016 if i else 0.004,
                silver if i and j % 4 == 0 else cinder,
            )
    # Loose wisps over the temple. Keep the concha exposed.
    for i in range(12):
        row = [
            skull + P(s * (0.018 + 0.026 * sin(i)), 0.075 + 0.023 * sin(i), 0.132),
            skull + P(0.076 * s, 0.091, 0.096),
            skull + P(0.099 * s, 0.054, 0.037),
            skull + P(0.091 * s, 0.06, -0.026),
            skull + P(0.085 * s, 0.048, -0.062 - 0.043 * sin(i)),
        ]
        tress(
            [
                p
                + P(
                    0.008 * sin(i * 5 + k),
                    0.013 * sin(i + k * 7),
                    0.007 * cos(i + k * 4),
                )
                for k, p in enumerate(row)
            ],
            head,
            0.0016,
            silver if i % 5 == 0 else cinder,
        )
ash.finish("Starved Seer")
counts = dict(Idle=108, Move=40, Attack=78, Hit=24, Victory=82, Yield=70)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    listen = beat("Idle", 0.13, 0.33, 0.473, 0.759)
    reach = beat("Attack", 0.016, 0.244, 0.816, 0.997)
    lift = beat("Attack", 0.244, 0.449, 0.686, 0.816)
    sight = beat("Attack", 0.332, 0.485, 0.657, 0.796)
    cast = beat("Attack", 0.434, 49 / 78, 0.678, 0.909)
    hit = beat("Hit", 0, 0.229, 0.28, 0.64)
    recoil = beat("Hit", 0.239, 0.59, 0.649, 1)
    witness = beat("Victory", 0.013, 0.357, 0.702, 0.949)
    salute = beat("Victory", 0.089, 0.424, 0.577, 0.813)
    knee = beat("Yield", 0.025, 0.676)
    sink = beat("Yield", 0.423, 0.921)
    key("Root")
    shift = P(
        0.039 * step + 0.078 * hit - 0.075 * knee,
        -0.083 * reach + 0.156 * cast - 0.084 * hit - 0.133 * knee,
        -0.017
        + 0.012 * air
        - 0.024 * walk * cos(phase * 2)
        - 0.034 * sight
        - 0.062 * cast
        - 0.064 * hit
        - 0.392 * knee,
    )
    waist = Q(
        Z,
        0.103 * step
        + 0.047 * reach
        - 0.152 * cast
        + 0.246 * hit
        - 0.123 * recoil
        - 0.158 * knee,
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.093 * step
            + 0.159 * reach
            - 0.327 * cast
            + 0.336 * hit
            - 0.174 * recoil
            + 0.284 * witness
            + 0.28 * sink,
        )
        @ Q(
            R,
            0.041 * air
            + 0.108 * reach
            + 0.214 * cast
            - 0.224 * hit
            + 0.14 * recoil
            - 0.113 * witness
            + 0.369 * sink,
        )
        @ Q(F, 0.046 * step - 0.187 * hit + 0.103 * sink)
    )
    shoulder = hip + shift + waist.slerp(turn, 0.728) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.137
            + 0.226 * listen
            - 0.129 * reach
            + 0.168 * cast
            - 0.083 * step
            - 0.337 * hit
            - 0.214 * witness
            - 0.336 * sink,
        )
        @ Q(
            R,
            0.069 * air
            - 0.12 * listen
            + 0.067 * walk * sin(2 * phase)
            + 0.221 * reach
            - 0.284 * sight
            - 0.153 * cast
            + 0.238 * hit
            - 0.247 * witness
            + 0.428 * sink,
        )
    )
    key("Head", nod, pivot - neck)
    for s in sides:
        key(
            f"Locks.{s}",
            nod.inverted()
            @ turn
            @ Q(
                F,
                0.043 * air
                + 0.159 * step
                + 0.218 * cast
                - 0.364 * hit
                + 0.154 * recoil
                + 0.106 * witness,
            )
            @ Q(
                R,
                0.134 * cast - 0.11 * reach - 0.095 * step + 0.224 * hit - 0.146 * sink,
            ),
        )
    for j in range(10):
        a = j * tau / 10
        breeze = (
            0.024 * idle * sin(phase + j * 0.52)
            + 0.066 * step * sin(a)
            + 0.117 * cast
            - 0.074 * hit
            + 0.073 * witness
        )
        key(
            f"Hem.{j}",
            Q(),
            P(
                0.036 * step + 0.133 * knee * sin(a) - breeze,
                walk * 0.174 * sin(phase + 0.5) * sin(a)
                - breeze
                + 0.183 * knee * cos(a),
                0.077 * walk * abs(sin(phase + j)) - 0.103 * knee + 0.027 * cast,
            ),
        )
    for s, (p, k, h) in legs.items():
        a = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        fly = max(0, (u - 0.593) / 0.407)
        dest = h + P(
            0.035 * s * walk * sin(pi * fly),
            walk * (0.199 - 0.398 * min(1, u / 0.593) + 0.398 * ease(fly))
            + 0.295 * s * knee,
            0.13 * walk * sin(pi * fly) ** 2,
        )
        high, low, extra = solve(p, k, h, a, dest, F + 0.153 * R * s)
        key(f"Leg.{s}", high, a + extra - p)
        key(f"Calf.{s}", low, a + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
    # Plant on the ferrule, then incline the rod toward the target.
    sweep = Q(
        F,
        -0.054 * air
        + 0.049 * step
        - 0.037 * reach
        + 0.187 * cast
        - 0.119 * hit
        - 0.213 * salute
        + 0.169 * sink,
    ) @ Q(
        R,
        0.016 * air
        + 0.052 * step
        - 0.064 * reach
        + 0.354 * cast
        - 0.074 * hit
        - 0.111 * salute
        - 0.146 * sink,
    )
    move = P(
        -0.037 * walk * sin(phase),
        0.117 * walk * sin(phase) + 0.079 * cast,
        0.149 * walk * max(0, cos(phase)) ** 2 + 0.213 * salute + 0.062 * hit,
    )
    key("Rod", sweep, move)
    key("Fork")
    source = staff + move + sweep @ (orb - staff)
    # The lens follows its cord off the breast, passing over the right
    # cheek. Index and thumb are solved against the edge of the setting.
    eye = pivot + nod @ (skull + P(0.04, 0.189, 0) - neck)
    rest = (
        shoulder
        + turn @ (lens - chest)
        + P(0.019 * air, 0.022 * walk * cos(phase), 0.016 * step)
    )
    jewel = rest.lerp(eye, lift) + P(0, 0.083 * sin(pi * lift), 0)
    lensq = turn.slerp(nod, lift)
    key("Lens", lensq, jewel - lens)
    for s in sides:
        top = shoulder + turn @ (chain_root(s) - chest)
        base = jewel + lensq @ (Z * 0.067)
        for j in range(6):
            u = j / 5
            c = top.lerp(base, u) + P(
                -s * 0.027 + 0.094 * s * lift,
                0.032 - 0.038 * lift,
                -0.011 - 0.018 * lift,
            ) * sin(pi * u)
            key(f"Chain.{s}.{j}", Q(), c - chain(s, u))
    for s, (a, k, h) in arms.items():
        p = shoulder + turn @ (a - chest)
        if s < 0:
            wrist = staff + move + sweep @ (h - staff)
        else:
            free = turn @ Q(
                R,
                0.126 * air
                + 0.286 * step
                + 0.421 * hit
                - 0.153 * recoil
                - 0.641 * witness
                - 0.341 * sink,
            )
            wristq = free.slerp(lensq @ Q(R, -2.782), reach)
            pin = jewel + lensq @ P(0.046, 0.007, 0.004) - wristq @ pinch
            relaxed = (
                p
                + free @ (h - a)
                + P(
                    0.063 * air + 0.351 * witness - 0.088 * knee,
                    0.293 * witness + 0.273 * knee,
                    0.338 * witness + 0.114 * knee,
                )
            )
            relaxed = p + (relaxed - p).normalized() * min((relaxed - p).length, 0.71)
            wrist = relaxed.lerp(pin, reach) + P(
                0.065 * sin(pi * reach), 0.277 * sin(pi * reach), 0
            )
            key("Hand.1", wristq, wrist - h)
            for i in range(5):
                key(
                    f"Finger.{i}",
                    Q(
                        R,
                        (0.126 * air + 0.146 * step + 0.293 * hit + 0.36 * sink)
                        * (1 - reach)
                        + 0.276 * reach * (i > 1),
                    ),
                )
        high, low, extra = solve(a, k, h, p, wrist, P(s * 0.497, -0.191, -0.894))
        assert extra.length < 0.0001, (name, f, s, extra.length)
        key(f"Arm.{s}", high, p + extra - a)
        key(f"Forearm.{s}", low, p + extra + high @ (k - a) - k)
        if s < 0:
            key("Hand.-1")
    # Three black-glass apertures converge on the line of sight.
    for i in range(3):
        n = f"Shadow.{i}"
        u = beat("Attack", (35 + 3 * i) / 78, (49 + 2 * i) / 78, 0.763, 0.893)
        target = source.lerp(P(0, 2.074, 1.116), u)
        size = 0.001 + beat(
            "Attack",
            (34 + i * 3) / 78,
            (39 + i * 3) / 78,
            (49 + i * 2) / 78,
            (54 + i * 2) / 78,
        ) * (2 + u * 10.87)
        if size < 0.002:
            target = source
        b = rig.pose.bones[n]
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=f)
        key(n, Q(R, 0.174 * u) @ Q(F, phase * 2), target - orb)


bake(rig, tuple(counts.values()), pose)
