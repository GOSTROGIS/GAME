"""Minn Ash, public route witness. Blender -- model.glb, 24 fps."""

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
    "Slate and oiled canvas",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-minn_ash_public_route_witness.webp",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Hearthmere", bpy.data.armatures.new("Nullstreet route")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 17 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(267)


def uv(x, y):
    return x / 820, 1 - y / 908


def tex(x, y, w, h):
    return lambda t, v: uv(x + v * w, y + h * t)


def ring(c, x, y, r, w, m=bronze, n=19, k=5):
    tube(lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def seam(c, d, r, w, m):
    x = d.orthogonal().normalized() * r
    ring(c, x, d.normalized().cross(x), 0.0036, w, m)


sable = material("Velvet", (0.013, 0.009, 0.008))
skin = material("Warm undertone", (0.275, 0.128, 0.076))
ridge = material("Crease", (0.167, 0.091, 0.077))
lip = material("Vermilion", (0.213, 0.084, 0.057))
crease = material("Lip break", (0.041, 0.019, 0.016))
brow = material("Soot", (0.036, 0.019, 0.014))
bone = material("Aged linen", (0.322, 0.273, 0.232))
cinder = material("Cold ash", (0.032, 0.034, 0.044))
silver = material("Salt", (0.216, 0.202, 0.267))
white = material("Sclera", (0.349, 0.272, 0.214))
iris = material("Storm", (0.056, 0.041, 0.028))
pupil = material("Pupil", (0.006, 0.005, 0.007))
light = material("Rain", (0.583, 0.537, 0.493))
ashcloth = material("Brushed slate", (0.079, 0.072, 0.067))
brass = material("Compass brass", (0.311, 0.204, 0.079))
leather = material("Saddle hide", (0.081, 0.034, 0.018))
thread = material("Stitch", (0.286, 0.193, 0.109))
ochre = material("Burnished cord", (0.241, 0.112, 0.026))
copper = material("Knots", (0.392, 0.201, 0.045))
flare = material("Lantern heart", (0.878, 0.473, 0.126))
flare.use_nodes = True
bs = flare.node_tree.nodes["Principled BSDF"]
bs.inputs["Emission Color"].default_value = (1, 0.511, 0.137, 1)
bs.inputs["Emission Strength"].default_value = 1.337
for m in (brass, copper, iris, pupil):
    m.roughness = 0.274
    m.metallic = 0.31
hip = P(0, 0, 1.093)
chest = P(0, -0.018, 1.634)
neck = P(0, 0.008, 1.927)
skull = P(0, 0.017, 2.072)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
axle = P(-0.851, -0.191, 0.441)
caster = axle + P(0, 0.711, -0.294)
lamp = axle + P(-0.331, -0.123, 0.698)
rail = axle + P(0.333, 0.343, 0.547)
handrail = rail + P(0.056, 0.009, 0.055)
wheels = {"Caster": (caster, 0.147)}
bone_at("Frame", axle)
bone_at("Lantern", lamp, "Frame")
bone_at("Burn", lamp, "Lantern")
for s in sides:
    wheels[f"Wheel.{s}"] = (axle + R * s * 0.392, 0.441)
for name, (c, r) in wheels.items():
    joint(name, c, c + 0.086 * R, "Frame")
for i in range(8):
    a = tau * i / 8
    bone_at(f"Hem.{i}", P(0.291 * sin(a), 0.242 * cos(a), 0.856))
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.122, 0, 1.081)
    k = P(s * 0.146, 0.065, 0.586)
    h = P(s * 0.196, 0.017 - 0.092 * s, 0.136)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.21 * s, 0, 1.746)
    k = P(0.319 * s, -0.144 if s < 0 else -0.127, 1.428)
    h = handrail if s < 0 else P(0.424, 0.188, 1.189)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h)
    bone_at(f"Locks.{s}", skull + P(s * 0.081, -0.043, 0.077), "Head")
route = arms[1][2] + P(0.017, 0.054, -0.091)


# Six equal-depth links on each side, with symmetric guide knots.
# Fold the surplus into the hand at rest; opening the folds does not stretch it.
def links(amount):
    guides = [V((0, 0, 0))]
    for closed, opened in zip(
        (1.194, 2.971, -0.274, 1.561, 1.773, 1.509),
        (0.151, 0.126, 0.138, 0.223, 0.238, 0.264),
    ):
        a = closed + (opened - closed) * amount
        guides.append(guides[-1] + P(0, 0.1083 * cos(a), -0.1083 * sin(a)))
    widths = [0, 0.041, 0.032, 0.047, 0.062, 0.056, 0]
    return [
        guides[min(j, 12 - j)] + R * widths[min(j, 12 - j)] * (1 if j < 6 else -1)
        for j in range(13)
    ]


rest = links(0)


def cord(t):
    j = min(11, int(t * 12))
    return route + rest[j].lerp(rest[j + 1], t * 12 - j)


for j in range(13):
    bone_at(f"Cord.{j}", cord(j / 12))
tin = P(0.003, 0.292, 1.214)
dial = P(0.214, 0.169, 1.241)
bone_at("Tin", tin)
bone_at("Dial", dial)
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")
frame = group("Frame")


def hem(v, t):
    j = (v % 1) * 8
    i = int(j)
    return (
        (f"Hem.{i}", t * (1 - j + i)),
        (f"Hem.{(i+1)%8}", t * (j - i)),
        ("Pelvis", 1 - t),
    )


def arc(points, r, w, m, n=10, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def bar(a, b, r, w, m, n=3, k=7):
    tube(lambda t: a.lerp(b, t), r, w, m, n, k)


# Rounded rectilinear cushions and hidework, with seam loops at each end.
def panel(c, x, y, z, w, patch, binding=leather):
    def power(a):
        return (1 if a > 0 else -1) * abs(a) ** 0.363

    def cover(t, v):
        a = tau * v
        b = pi * (t - 0.5)
        l = power(cos(b))
        h = power(sin(b))
        u = power(cos(a))
        p = c + x * u * l + y * power(sin(a)) * l + z * h
        return p, w, uv(patch[0] + patch[2] * u * l, patch[1] - patch[3] * h)

    grid(9, 16, cover, painted, x.cross(y).dot(z) < 0)
    for t in (0.223, 0.777):
        tube(lambda v: cover(t, v)[0], 0.0032, w, binding, 23, 4)


def buckle(c, x, z, w, m=bronze):
    for s in sides:
        bar(c + x * s - z, c + x * s + z, 0.004, w, m, 2, 5)
        bar(c - x + z * s, c + x + z * s, 0.004, w, m, 2, 5)
    bar(c - x, c + x * 0.23, 0.0023, w, m, 2, 4)


def bag(c, x, y, z, w):
    panel(c, x, y, z, w, (429, 389, 19, 28))
    panel(
        c + y * 0.794 + z * 0.391,
        x * 1.024,
        y * 0.413,
        z * 0.549,
        w,
        (423, 378, 23, 13),
    )
    for s in sides:
        p = c + x * 0.526 * s + z * 0.258 + y * 1.29
        tube(lambda t: p + z * (0.742 - 1.38 * t), 0.008, w, leather, 4, 6)
        buckle(p + y * 0.097, x * 0.117, z * 0.098, w)
        bead(p - z * 0.496, 0.004, w, brass)


# One revolution of the two driving wheels equals three caster revolutions.
for name, (c, r) in wheels.items():
    w = group(name)
    small = name == "Caster"
    gauge = 0.026 if small else 0.038
    count = 12 if small else 24
    radius = r - gauge
    tube(
        lambda t: c + (F * cos(t * tau) + Z * sin(t * tau)) * radius,
        gauge,
        w,
        painted,
        48 if small else 84,
        12,
        tex(141, 648, 13, 72),
    )
    for s in sides:
        offset = c + s * R * (gauge * 0.715)
        ring(offset, F * (radius - 0.013), Z * (radius - 0.013), 0.007, w, iron, 42, 6)
        ring(
            offset,
            F * (radius + 0.013),
            Z * (radius + 0.013),
            0.003,
            w,
            ashcloth,
            42,
            4,
        )
    oval(c, R * (0.043 if small else 0.061), F * 0.042, Z * 0.042, iron, w, 16, 10)
    for s in sides:
        ring(c + R * 0.037 * s, F * 0.029, Z * 0.029, 0.004, w, brass, 19)
    for j in range(count):
        a = tau * j / count
        s = (-1) ** j
        b = a + s * 0.838
        start = c + R * s * 0.024 + (F * cos(b) + Z * sin(b)) * 0.033
        end = c + (F * cos(a) + Z * sin(a)) * (radius - 0.027)
        bar(start, end, 0.0028, w, iron, 2, 5)
        bead(start, 0.004, w, brass)
        bead(end, 0.005, w, bronze)
        if not small:
            for i in range(2):
                k = a + i * pi / count
                arc(
                    [
                        c
                        + R * x * 0.032
                        + (F * cos(k + x * 0.034) + Z * sin(k + x * 0.034))
                        * (radius + 0.034 - 0.014 * abs(x))
                        for x in (-1, 0, 1)
                    ],
                    0.0026,
                    w,
                    cinder,
                    4,
                    4,
                )
    if not small:
        s = 1 if name.endswith(".1") else -1
        railc = c + R * s * 0.063
        ring(railc, F * 0.344, Z * 0.344, 0.012, w, iron, 66, 7)
        for j in range(8):
            v = F * cos(tau * j / 8) + Z * sin(tau * j / 8)
            bar(c + v * 0.384, railc + v * 0.344, 0.005, w, bronze)
            bead(railc + v * 0.344, 0.008, w, iron)
        bar(c - s * R * 0.083, c + s * R * 0.068, 0.021, w, iron)
        bead(c + s * R * 0.068, 0.017, w, bronze)
bar(axle - R * 0.389, axle + R * 0.389, 0.03, frame, iron)
seat = axle + P(0, 0.189, 0.341)
panel(seat, R * 0.311, F * 0.29, Z * 0.062, frame, (314, 565, 43, 14))
panel(seat - Z * 0.139, R * 0.303, F * 0.276, Z * 0.082, frame, (313, 631, 29, 23))
backrest = axle + P(0, -0.067, 0.565)
panel(backrest, R * 0.301, F * 0.078, Z * 0.216, frame, (248, 468, 43, 37))
bar(
    backrest - R * 0.294 + Z * 0.281,
    backrest + R * 0.294 + Z * 0.281,
    0.078,
    frame,
    leather,
    21,
    16,
)
# Roll, strap buckles and grip fittings.
for s in sides:
    p = backrest + R * s * 0.182
    tube(lambda t: p + P(0, 0.094, 0.219 - 0.398 * t), 0.014, frame, leather, 9, 7)
    ring(p + Z * 0.28, F * 0.082, Z * 0.082, 0.011, frame, leather, 23)
    buckle(p + F * 0.111, R * 0.027, Z * 0.022, frame)
    ring(p + Z * 0.28, F * 0.086, Z * 0.086, 0.004, frame, bronze, 23)
    p = axle + s * R * 0.333
    arc(
        [
            p + Z * 0.061,
            p + P(0, -0.048, 0.479),
            p + P(0, -0.139, 0.886),
            p + P(0, -0.185, 0.956),
            p + P(0, -0.354, 0.957),
        ],
        0.026,
        frame,
        iron,
        17,
        9,
    )
    bar(p + P(0, -0.203, 0.957), p + P(0, -0.37, 0.957), 0.029, frame, leather)
    bead(p + P(0, -0.374, 0.957), 0.03, frame, iron)
    arc(
        [
            p + P(0, -0.058, 0.535),
            p + P(0, 0.151, 0.549),
            p + P(0, 0.343, 0.547),
            p + P(0, 0.444, 0.518),
            p + P(0, 0.537, 0.29),
            p + P(0, 0.584, 0.042),
            p + P(0, 0.548, -0.018),
            p + P(0, 0.206, -0.033),
            p,
        ],
        0.019,
        frame,
        iron,
        31,
        8,
    )
    for j in range(11):
        ring(
            p + P(0, 0.044 + 0.017 * j, 0.545),
            R * 0.023,
            Z * 0.023,
            0.007,
            frame,
            leather,
            13,
        )
    for h in (0.098, 0.297, 0.846):
        ring(p + P(0, -h * 0.146, h), R * 0.027, F * 0.027, 0.006, frame, bronze, 12)
    bar(p + P(0, 0.287, 0.385), p + P(0, 0.591, 0.051), 0.012, frame, bronze)
    # One low, divided footplate spans the central caster fork.
    c = caster + P(0.131 * s, -0.072, 0.204)
    panel(c, R * 0.124, F * 0.139, Z * 0.022, frame, (321, 716, 31, 28), iron)
    bar(c - F * 0.106, c + P(0.174 * s, -0.126, 0.082), 0.016, frame, iron)
    arc(
        [
            caster + R * s * 0.048,
            caster + P(0.046 * s, -0.049, 0.149),
            caster + P(0.031 * s, -0.078, 0.211),
        ],
        0.017,
        frame,
        iron,
    )
    if s < 0:
        bar(caster + R * s * 0.048, caster - R * s * 0.048, 0.012, frame, iron)
    for j in range(6):
        bar(
            c + P(-0.09, 0.039 * j - 0.103, 0.023),
            c + P(0.09, 0.039 * j - 0.103, 0.023),
            0.003,
            frame,
            iron,
            2,
            4,
        )
bag(axle + P(-0.346, 0.339, 0.232), F * 0.124, -R * 0.06, Z * 0.121, frame)
bag(backrest + P(0, -0.107, -0.061), R * 0.192, -F * 0.067, Z * 0.154, frame)
cage = group("Lantern")
ring(lamp + Z * 0.163, F * 0.051, Z * 0.065, 0.006, cage, iron)
for h in (-1, 1):
    cap = lamp + Z * 0.092 * h
    oval(cap, R * 0.076, F * 0.076, Z * 0.022, iron, cage, 12, 7)
    ring(cap, R * 0.073, F * 0.073, 0.006, cage, bronze, 15)
for i in range(7):
    a = tau * i / 7
    tube(
        lambda t: lamp
        + (R * cos(a) + F * sin(a)) * (0.057 + 0.017 * sin(pi * t))
        + Z * (0.196 * t - 0.098),
        0.005,
        cage,
        iron,
        9,
        4,
    )
oval(lamp, R * 0.047, F * 0.047, Z * 0.078, flare, group("Burn"), 13, 9)
for s in sides:
    p = backrest + P(s * 0.296, 0, 0.281)
    oval(p, R * 0.009, F * 0.077, Z * 0.077, painted, frame, 13, 7, uv(231, 385))
    ring(p + R * s * 0.008, F * 0.053, Z * 0.053, 0.004, frame, umber, 21)
    ring(p + R * s * 0.011, F * 0.026, Z * 0.026, 0.003, frame, leather, 17)
# The calf panel bridges seat and divided footrests with a hinge on either side.
panel(
    axle + P(0, 0.508, 0.193),
    R * 0.249,
    F * 0.027,
    Z * 0.126,
    frame,
    (317, 631, 31, 27),
    iron,
)
for s in sides:
    bar(
        axle + P(0.236 * s, 0.514, 0.174),
        caster + P(0.243 * s, -0.068, 0.208),
        0.014,
        frame,
        iron,
    )
    bead(axle + P(0.236 * s, 0.542, 0.141), 0.009, frame, brass)
# Rain-blackened leggings bunch at the knee. Patch, boot and vamp move separately.
for s, (p, k, h) in legs.items():
    thigh = group(f"Leg.{s}")
    calf = group(f"Calf.{s}")
    shoe = group(f"Boot.{s}")

    def breeches(t, v):
        a = tau * v
        r = (
            0.109
            + 0.032 * cos(pi * t)
            - 0.019 * sin(t * pi)
            + 0.009 * sin(28 * t + 3 * sin(a))
        )
        return (
            p.lerp(k, t) + P(r * sin(a), r * cos(a), 0),
            mix(f"Leg.{s}", f"Calf.{s}", ease((t - 0.74) / 0.38)),
            uv(402 + 19 * sin(a), 524 + 92 * t),
        )

    grid(17, 17, breeches, painted, True)
    oval(k, R * 0.102, F * 0.103, Z * 0.092, painted, calf, 13, 8, uv(553, 601))

    def shin(t, v):
        a = tau * v
        r = (
            0.085
            + 0.006 * sin(t * tau + 0.496)
            - 0.005 * cos(31 * t + sin(5 * a) + 1.625 * sin(a))
            + 0.019 * sin(pi * t)
        )
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a) - 0.026 * sin(t * pi), 0),
            calf,
            uv(555 + 18 * cos(a), 602 + 139 * t),
        )

    grid(26, 17, shin, painted)
    panel(
        k + P(0, 0.096, 0.012),
        R * 0.071,
        F * 0.021,
        Z * 0.092,
        calf,
        (415, 589, 17, 21),
    )
    for j in range(6):
        bar(
            k + P(j * 0.019 - 0.059, 0.119, 0.085),
            k + P(0.008 + j * 0.019 - 0.059, 0.119, 0.085),
            0.002,
            calf,
            thread,
            1,
            4,
        )

    def boot(t, v):
        z, x, d, l = profile(
            [
                (0, 0.072, 0.162, 0.062),
                (0.012, 0.081, 0.17, 0.069),
                (0.027, 0.082, 0.169, 0.069),
                (0.052, 0.081, 0.166, 0.069),
                (0.079, 0.079, 0.144, 0.054),
                (0.106, 0.074, 0.119, 0.026),
                (0.137, 0.073, 0.089, 0),
                (0.203, 0.077, 0.088, -0.006),
                (0.259, 0.077, 0.091, -0.006),
                (0.337, 0.092, 0.097, -0.011),
                (0.364, 0.093, 0.098, -0.01),
            ],
            t,
        )
        return (
            h + P(x * cos(v * tau) + s * 0.342 * l, l - d * sin(v * tau), z - 0.136),
            shoe,
            uv(393 + 21 * cos(v * tau), 888 - 158 * t + 6 * cos(v * tau * 3)),
        )

    grid(26, 22, boot, painted)
    sole = h + P(0.021 * s, 0.062, -0.136)
    grid(1, 22, lambda t, v: (sole.lerp(boot(0, v)[0], t), shoe, (t, v)), sable)
    for t in (0.142, 0.211, 0.911, 0.989):
        tube(lambda v: boot(t, v)[0], 0.005, shoe, sable, 23, 4)
    for j in range(7):
        u = 0.461 + 0.057 * j
        for d in sides:
            a = boot(u, 0.756 + d * 0.053)[0]
            bead(a, 0.0075, shoe, iron)
            bar(
                a,
                boot(u + 0.054, 0.756 - d * 0.053)[0] + F * 0.011,
                0.0046,
                shoe,
                leather,
            )


# Bias-cut rain panels. Lining continues all the way around the back.
def skirt(t, v):
    a = tau * v
    r = 0.236 + 0.063 * t + 0.014 * sin(17 * a + 2 * t) + 0.007 * sin(41 * a)
    h = (
        1.493
        - (0.619 + 0.112 * cos(3 * a) + 0.046 * sin(11 * a)) * t
        - 0.018 * sin(49 * a) * t**7
    )
    return (
        P(r * sin(a), (0.879 * r) * cos(a), h),
        hem(v, ease((t - 0.281) / 0.698)),
        uv(476 + 99 * sin(a), 315 + 221 * t),
    )


grid(12, 73, skirt, painted, True)
for i in range(7):
    start = i / 7 - 0.061

    def flap(t, v):
        a = start + v * 0.132 - 0.048 * t
        p, w, _ = skirt(t * 0.933, a)
        off = 0.013 + 0.019 * t + 0.011 * sin(7 * v + 4 * t)
        return (
            p
            + P(
                sin(a * tau) * off,
                cos(a * tau) * off,
                0.045 * t * (v - 0.472) + 0.013 * sin(v * 43) * t**8,
            ),
            w,
            uv((451 if i % 2 else 555) + 19 * v, 326 + t * 171),
        )

    grid(13, 12, flap, painted, True)
    tube(lambda t: flap(t, 0.963)[0], 0.003, lambda t: flap(t, 0.963)[1], umber, 15, 4)


def jerkin(t, v):
    a = tau * v
    z, x, d = profile(
        [
            (1.249, 0.224, 0.161),
            (1.422, 0.193, 0.144),
            (1.52, 0.186, 0.151),
            (1.661, 0.229, 0.194),
            (1.739, 0.234, 0.171),
            (1.826, 0.182, 0.141),
            (1.86, 0.102, 0.086),
        ],
        t,
    )
    return (
        P((x + 0.006 * sin(17 * a)) * sin(a), d * cos(a), z),
        mix("Pelvis", "Chest", ease((z - 1.311) / 0.249)),
        uv(496 + 57 * sin(a), 897 - z * 389),
    )


grid(21, 32, jerkin, painted)
# Two crossing harnesses secured to the rear between the shoulder blades.
for s in sides:

    def strap(t, v):
        a = t * tau
        return (
            P(
                s * 0.167 * cos(a) + 0.034 * (2 * v - 1),
                0.207 * sin(a),
                1.651 + 0.177 * cos(a),
            ),
            torso,
            uv(464 + 15 * v, 188 + 66 * t),
        )

    grid(39, 4, strap, painted, s > 0)
    for edge in (0, 1):
        tube(lambda t: strap(t, edge)[0], 0.0045, torso, leather, 39, 5)
buckle(P(0.063, 0.215, 1.692), P(0.029, 0, -0.029), P(0.029, 0, 0.029), torso, brass)
for j in range(5):
    z = 1.426 + j * 0.027
    ring(
        P(0, 0, z), R * 0.222, F * 0.177, 0.018, pelvis, leather if j < 4 else umber, 31
    )
buckle(P(0.091, 0.186, 1.471), R * 0.033, Z * 0.039, pelvis, brass)


# Asymmetric short cape with overlapping split points.
def cape(t, v):
    a = tau * v
    w = 0.17 + 0.239 * t + 0.009 * sin(a * 17 + t * 3)
    z = (
        1.894
        - (0.404 - 0.087 * cos(a) - 0.033 * cos(3 * a)) * t
        + 0.012 * sin(36 * a) * t**6
    )
    return (
        P(w * sin(a), (0.142 + 0.132 * t) * cos(a) - 0.023, z),
        torso,
        uv(401 + 47 * sin(a * 2), 138 + 123 * t),
    )


grid(18, 59, cape, painted, True)
for i in range(61):
    v = (i + 0.4) / 61
    p = cape(1, v)[0]
    tube(
        lambda t: p + P(0.007 * sin(i * 3 + t), 0, -t * (0.014 + 0.017 * sin(i) ** 2)),
        0.0025,
        torso,
        ashcloth,
        3,
        4,
    )
for s in sides:
    bead(P(s * 0.093, 0.159, 1.785), 0.018, torso, bronze)
    ring(P(s * 0.093, 0.176, 1.785), R * 0.011, Z * 0.011, 0.003, torso, iron)
for i in range(6):

    def scarf(t):
        a = tau * t
        r = 0.122 + 0.015 * sin(i * 3 + a)
        return P(
            r * sin(a),
            r * cos(a),
            1.842
            + 0.013 * i
            + 0.033 * sin(a + i * 1.328)
            - 0.047 * cos(a)
            + 0.009 * cos(5 * a + i),
        )

    tube(
        scarf,
        lambda t: 0.027 + 0.004 * sin(12 * tau * t + i),
        torso,
        painted,
        43,
        7,
        lambda t, v: uv(479 + 17 * sin(tau * t), 154 + 7 * cos(v * tau) + 3 * i),
    )
tube(
    lambda t: P(
        0.196 * sin(tau * t), 0.183 * cos(tau * t) - 0.021, 1.873 - 0.062 * cos(tau * t)
    ),
    0.028,
    torso,
    painted,
    32,
    8,
    lambda t, v: uv(416 + 17 * sin(t * tau), 179 + 12 * cos(tau * v)),
)
bag(P(-0.161, 0.223, 1.283), R * 0.104, F * 0.054, Z * 0.107, pelvis)
bag(P(0.037, -0.216, 1.26), R * 0.131, -F * 0.064, Z * 0.096, pelvis)
# Brass compass, nested gauges and a weathered tin hanging at the waist.
for j in range(3):
    p = P(0.042 + 0.028 * j, 0.216, 1.422)
    tube(
        lambda t: p - Z * 0.146 * t,
        0.012,
        pelvis,
        painted,
        12,
        7,
        tex(489, 351, 12, 42),
    )
    for d in (0.012, 0.105, 0.139):
        ring(p - Z * d, R * 0.012, F * 0.012, 0.002, pelvis, bronze, 11)
can = group("Tin")
tube(lambda t: tin - Z * t * 0.161, 0.061, can, painted, 8, 18, tex(469, 417, 35, 47))
for d in (0, 0.028, 0.157):
    oval(tin - Z * d, R * 0.064, F * 0.064, Z * 0.009, iron, can, 16, 5)
ring(tin + Z * 0.024, R * 0.018, Z * 0.025, 0.004, can, bronze)
bar(tin + Z * 0.047, P(0.001, 0.171, 1.448), 0.006, pelvis, leather)
disc = group("Dial")
oval(dial, R * 0.079, F * 0.031, Z * 0.071, iron, disc, 19, 8)
ring(dial + F * 0.023, R * 0.063, Z * 0.063, 0.009, disc, brass, 22)
oval(
    dial + F * 0.029,
    R * 0.057,
    F * 0.006,
    Z * 0.057,
    painted,
    disc,
    16,
    7,
    uv(574, 403),
)
bar(dial + P(-0.041, 0.038, 0.031), dial + P(0.027, 0.038, -0.021), 0.003, disc, ink)
for j in range(8):
    a = tau * j / 8
    bead(dial + P(0.047 * cos(a), 0.039, 0.047 * sin(a)), 0.003, disc, bronze)
for j in range(9):
    p = P(0.154, 0.164, 1.45).lerp(dial + Z * 0.047, j / 9)
    ring(p, R * 0.009, (Z if j % 2 else F) * 0.014, 0.003, pelvis, iron, 9, 4)
# The gauge sleeve keeps each tube with the belt as the tin swings.
panel(
    P(0.069, 0.204, 1.338), R * 0.052, F * 0.016, Z * 0.047, pelvis, (433, 389, 21, 27)
)
ring(P(0.067, 0.21, 1.328), R * 0.053, F * 0.029, 0.007, pelvis, leather, 13)
# Quilted sleeve, rolled cuffs and the exposed forearm above fingerless gloves.
for s, (a, k, h) in arms.items():
    upper = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    palm = group(f"Hand.{s}")

    def upperline(t):
        return a.lerp(k, t)

    tube(
        upperline,
        lambda t: 0.093 + 0.006 * cos(t * 34) + 0.003 * t,
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.316)),
        painted,
        21,
        16,
        tex(355, 248, 19, 75),
    )
    oval(k, R * 0.093, F * 0.093, Z * 0.089, painted, low, 12, 8, uv(363, 321))
    fore = h - k
    along = fore.normalized()
    y = along.cross(R).normalized()
    x = y.cross(along)
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.073 - 0.032 * t,
        low,
        painted,
        12,
        12,
        tex(342, 337, 22, 29),
    )
    for j in range(3):
        tube(
            lambda v: k
            + fore * j * 0.048
            + (x * cos(tau * v) + y * sin(tau * v))
            * (0.091 + 0.005 * sin(7 * tau * v)),
            0.019,
            low,
            painted,
            22,
            6,
            tex(342, 304, 34, 18),
        )
    tube(
        lambda t: k.lerp(h, 0.421 + t * 0.579),
        lambda t: 0.068 - 0.018 * t,
        low,
        painted,
        11,
        12,
        tex(342, 373, 15, 58),
    )
    for j in range(6):
        p = k.lerp(h, 0.449 + 0.089 * j)
        r = 0.064 - 0.003 * j
        ring(p, x * r, y * r, 0.009, low, leather if j % 2 else umber)
        if j == 2:
            buckle(p + F * 0.059, R * 0.018, Z * 0.016, low)
    oval(h, x * 0.053, y * 0.053, along * 0.049, leather, palm, 14, 8)
    ring(h - along * 0.012, x * 0.053, y * 0.053, 0.005, low, umber, 17, 5)
    if s < 0:
        oval(
            h + P(-0.019, 0.006, -0.018),
            R * 0.067,
            F * 0.059,
            Z * 0.038,
            painted,
            palm,
            13,
            8,
            uv(328, 441),
        )
        for j in range(4):
            p = rail + F * (j * 0.026 - 0.039)
            row = [
                p + P(0.043, 0, 0.033),
                p + P(0.001, 0, 0.034),
                p + P(-0.029, 0, 0.013),
                p + P(-0.028, 0, -0.012),
                p + P(-0.009, 0, -0.032),
            ]
            arc(row[:3], 0.014, palm, leather)
            tube(
                lambda t: path(row[2:], t),
                lambda t: 0.013 * (1 - 0.26 * t),
                palm,
                painted,
                7,
                7,
                tex(328, 475, 16, 21),
            )
            bead(row[-1], 0.009, palm, skin)
        arc(
            [h, rail + P(0.036, 0.054, 0.013), rail + P(0.023, 0.047, -0.019)],
            0.014,
            palm,
            skin,
        )
    else:
        oval(
            h + P(0.004, 0.027, -0.037),
            R * 0.052,
            F * 0.056,
            Z * 0.067,
            painted,
            palm,
            13,
            8,
            uv(655, 434),
        )
        for j in range(4):
            p = route + R * (j * 0.024 - 0.036)
            row = [
                p + P(0, -0.038, 0.048),
                p + P(0, -0.024, -0.006),
                p + P(0, 0.002, -0.024),
                p + P(0, 0.027, -0.01),
                p + P(0, 0.027, 0.017),
            ]
            arc(row[:3], 0.014, palm, umber, 7)
            tube(
                lambda t: path(row[2:], t),
                lambda t: 0.013 * (1 - 0.283 * t),
                palm,
                painted,
                8,
                6,
                tex(634, 443, 14, 20),
            )
            bead(row[-1], 0.009, palm, skin)
        arc(
            [
                h,
                route + P(-0.049, 0.019, 0.036),
                route + P(-0.024, 0.029, 0.027),
                route + P(0.001, 0.029, 0.008),
            ],
            0.015,
            palm,
            skin,
        )
# Bind each span to the exact rotation between successive route knots.
# A shared interpolated weight would bow at the two tight return folds.
for j in range(12):
    w = group(f"Cord.{j}")
    a, b = cord(j / 12), cord((j + 1) / 12)
    bar(a, b, 0.009, w, ochre, 3, 8)
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    tube(
        lambda t: a.lerp(b, t) + 0.008 * (x * sin(6 * pi * t) + y * cos(6 * pi * t)),
        0.0018,
        w,
        thread,
        16,
        4,
    )
    if j > 0:
        oval(a, x * 0.016, y * 0.016, d * 0.019, copper, w, 9, 6)
        ring(a, x * 0.017, y * 0.017, 0.002, w, brass, 11, 4)


# Four times the painted head crop starting at x=401 in the 820px plate.
def portrait(x, y):
    return uv(401 + x / 4, y / 4)


def gauss(a, c, r):
    return exp(-(((a - c) / r) ** 2))


# Cross sections run underneath the mandible, around the temple and over
# the crown. The longitudinal samples track chin, lip, alar wing and brow.
sections = [
    (-0.139, 0.006, 0.066, 0.008, 0),
    (-0.136, 0.027, 0.074, 0.033, 0),
    (-0.129, 0.043, 0.053, 0.059, 0),
    (-0.121, 0.055, 0.038, 0.079, 0),
    (-0.111, 0.068, 0.024, 0.093, 0),
    (-0.101, 0.076, 0.014, 0.102, 0),
    (-0.093, 0.077, 0.012, 0.104, 0),
    (-0.084, 0.081, 0.007, 0.107, 0.001),
    (-0.073, 0.085, 0.005, 0.105, 0.004),
    (-0.061, 0.093, 0.002, 0.103, 0.011),
    (-0.048, 0.096, 0.001, 0.102, 0.03),
    (-0.039, 0.099, 0, 0.102, 0.036),
    (-0.032, 0.101, -0.002, 0.104, 0.033),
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
    nose = bridge * exp(-((u / (0.014 + 0.005 * gauss(z, -0.049, 0.011))) ** 2.17))
    wing = 0.013 * gauss(z, -0.046, 0.008) * gauss(u, 0.016, 0.008)
    browbone = 0.004 * gauss(z, 0.023, 0.014) * gauss(u, 0.039, 0.029)
    orbit = -0.007 * gauss(u, 0.04, 0.021) * gauss(z, 0, 0.016)
    cheek = 0.005 * gauss(u, 0.062, 0.027) * gauss(z, -0.025, 0.016)
    gaunt = -0.003 * gauss(u, 0.063, 0.019) * gauss(z, -0.065, 0.031)
    lipline = 0.006 * gauss(z, -0.091, 0.012) * gauss(u, 0, 0.038)
    philtrum = 0.003 * gauss(u, 0.006, 0.004) * gauss(z, -0.071, 0.013)
    return nose + wing + orbit + browbone + cheek + gaunt + lipline + philtrum


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    part = max(0, cos(a))
    depth = b + d * cos(a) + part * relief(x, z, bridge)
    # Register the portrait against both orbital centers and the tip of the nose.
    sx = 288 + 1563 * x - 233 * (depth - 0.095)
    blend = ease((0.732 - part) / 0.501)
    sx = (1 - blend) * sx + blend * (369 + 16 * sin(a * 5.5) + 143 * z)
    sy = (261 - 1516 * z - 6 * sin(a)) * (1 - blend) + blend * (
        349 - 719 * z + 8 * cos(a * 6)
    )
    return (
        skull + P(x, depth, z),
        head,
        portrait(min(427, max(155, sx)), max(89, min(457, sy))),
    )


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
        uv(492 + 9 * sin(a * 3), 136 - 18 * t + 5 * sin(a)),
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
            portrait(451 - x * 1122, 312 - z * 1241),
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
        portrait(446, 345),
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
        portrait(455, 314),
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
            tex(514, 81, 4, 9),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.042
    c = local(x, 0, 0.001)
    axis = P(s * 0.182, 0.984, 0.007).normalized()
    tangent = Z.cross(axis)
    oval(c, tangent * 0.0185, axis * 0.011, Z * 0.009, white, head, 18, 10)
    oval(
        c + R * s * -0.00041 + axis * 0.009,
        tangent * 0.0097,
        axis * 0.005,
        Z * 0.008,
        iris,
        head,
        16,
        10,
    )
    oval(
        c + R * s * -0.00041 + axis * 0.012,
        tangent * 0.0063,
        axis * 0.002,
        Z * 0.0054,
        pupil,
        head,
        12,
        8,
    )
    bead(
        c + R * s * -0.00041 + axis * 0.014 + Z * 0.003 + tangent * 0.003,
        0.00123,
        head,
        light,
    )
    for j in sides:

        def lid(t):
            q = pi * t
            return (
                c
                + tangent * s * 0.023 * cos(q)
                + Z * (0.002 * cos(q) + (0.0059 if j == 1 else -0.0058) * sin(q))
                + axis * (0.0036 + 0.0089 * sin(q))
            )

        def socket(t, v):
            p = lid(t)
            r = p - skull
            q = local(
                r.dot(R) + s * 0.003 * cos(pi * t),
                r.z + j * (0.012 + 0.001 * j),
                -0.0018,
            )
            return (
                p.lerp(q, v) + axis * 0.0011 * sin(pi * v),
                head,
                portrait(353 - 31 * cos(t * pi), 253 - j * (12 * sin(t * pi) + 19 * v)),
            )

        grid(19, 7, socket, painted, j * s < 0)
        tube(
            lid,
            0.00123 if j == 1 else 0.00076,
            head,
            crease if j == 1 else ridge,
            19,
            5,
        )
        if j < 0:
            tube(
                lambda t: lid(t) - Z * 0.0015 + axis * 0.0001,
                lambda t: 0.00135 * (0.124 + sin(pi * t)),
                head,
                ridge,
                22,
                5,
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
            s * (0.012 + 0.056 * t), 0.021 + 0.007 * sin(t * pi) - 0.002 * t, 0.001
        )

    tube(arch, lambda t: 0.0028 * (0.977 - 0.782 * t * t), head, brow, 22, 6)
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
    p = local(s * 0.012, -0.044, 0.001)
    oval(p, R * 0.006, F * 0.0026, Z * 0.0027, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.035 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.034 * (2 * t - 1)
    return local(x, -0.082 + 0.0033 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0022)


for j in sides:

    def vermilion(t, v):
        p = lip_edge(t)
        dx = (p - skull).dot(R)
        q = local(
            dx,
            (p - skull).z
            + j
            * (0.007 + 0.003 * sin(pi * t) - 0.002 * gauss(dx, 0, 0.004))
            * sin(t * pi),
        )
        return (
            p.lerp(q, v) + F * (0.0026 * sin(pi * v) * sin(pi * t)),
            head,
            portrait(289 - 49 * cos(pi * t), 387 - j * 10 * v),
        )

    grid(28, 6, vermilion, lip if j == 1 else painted, j > 0)
tube(lip_edge, lambda t: 0.0017 * (0.327 + sin(pi * t)), head, crease, 28, 5)


# Loose waves sweep from a part on the right over the left eyebrow.
def crown(t, v):
    a = tau * v
    u = t * (
        1.004
        + 0.972 * (1 - cos(a))
        + 0.109 * cos(5 * a)
        + 0.047 * sin(14 * a)
        - 0.782 * gauss(cos(a), -0.12, 0.372)
    )
    r = 1 + 0.014 * sin(27 * a + u * 5)
    p = skull + P(
        0.113 * sin(u) * sin(a) * r, 0.128 * sin(u) * cos(a) * r - 0.018, 0.142 * cos(u)
    )
    return p, head, uv(446 + 7 * cos(9 * a) + 3 * sin(3 * u), 31 + 14 * t)


grid(21, 51, crown, painted, True)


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
        tex(436, 36, 13, 18),
    )


for s in sides:
    ring(
        skull + P(0.109 * s, -0.006, -0.058),
        R * 0.009,
        Z * 0.014,
        0.002,
        head,
        brass,
        14,
        4,
    )
    for j in range(13):
        v = j / 12
        row = [
            P(0.023, 0.081 - 0.126 * v, 0.111 + 0.019 * sin(v * pi)),
            P(0.03 + s * 0.063, 0.106 - 0.184 * v, 0.107 + 0.028 * v),
            P(0.099 * s, 0.052 - 0.166 * v, 0.074 + 0.018 * v),
            P(0.112 * s, 0.016 - 0.147 * v, 0.047),
            P(0.102 * s, -0.059 - 0.068 * v, -0.018),
            P(0.089 * s, -0.074 - 0.052 * v, -0.079),
        ]
        if s < 0:
            row = [
                P(0.027, 0.061 - 0.118 * v, 0.111 + 0.026 * sin(pi * v)),
                P(-0.013, 0.101 - 0.149 * v, 0.126 + 0.021 * v),
                P(-0.071, 0.107 - 0.19 * v, 0.074 + 0.036 * v),
                P(-0.094, 0.082 - 0.211 * v, 0.056 + 0.028 * v),
                P(-0.124, 0.074 - 0.198 * v, 0.01),
                P(-0.127, 0.049 - 0.136 * v, -0.041),
                P(-0.105, 0.026 - 0.132 * v, -0.103 - 0.035 * sin(v * 22)),
            ]

        def bind(t):
            return mix("Head", f"Locks.{s}", ease((t - 0.44) / 0.55))

        row = [
            skull
            + p
            + P(
                0.009 * sin(j * 3 + i),
                0.011 * cos(i * 5 + j),
                0.008 * sin(i * 7 + j * 11),
            )
            for i, p in enumerate(row)
        ]
        tress(row, bind, 0.014, painted)
        for i in range(4):

            def wave(t):
                a = t * 22 + i + j * 0.41
                return path(row, t) + P(
                    s * 0.011 + 0.006 * sin(a),
                    0.008 * cos(a * 1.355),
                    0.009 * sin(a * 0.94) + 0.009,
                )

            tube(
                wave,
                lambda t: (0.00096 if i else 0.0019) * (1.016 - t * t),
                bind,
                brow if i else painted,
                19,
                4,
                tex(433, 39, 12, 18),
            )
for j in range(18):
    v = j / 17
    row = [
        P(0.022, 0.081, 0.119),
        P(0.004, 0.106, 0.13),
        P(-0.013, 0.109, 0.077),
        P(-0.047, 0.12, 0.052),
        P(-0.071, 0.095, 0.007),
        P(-0.103, 0.091, -0.041),
        P(-0.113, 0.069, -0.064),
    ]
    tress(
        [
            skull
            + p
            + P(
                -0.023 * v + 0.008 * sin(5 * v + i * 3),
                0.009 * cos(j * 0.45 + i * 2),
                0.007 * sin(i + j),
            )
            for i, p in enumerate(row)
        ],
        head,
        0.0017 if j % 5 else 0.005,
        brow if j % 4 else painted,
    )
# Flyaway curls spill over the left ear. Temple hairs do not occlude its rim.
for s in sides:
    for j in range(19):
        u = j / 18
        points = [
            skull + p
            for p in [
                P(0.031, 0.036 - 0.081 * u, 0.144),
                P(0.061 * s, 0.084 - 0.097 * u, 0.11),
                P(0.097 * s, 0.049 - 0.044 * u, 0.067),
                P(0.103 * s, 0.024 - 0.018 * u, 0.018),
                P(0.097 * s, 0.019, 0.003),
            ]
        ]
        tress(
            [
                p
                + P(
                    s * 0.003 * sin(i * 5 + j),
                    0.008 * cos(i * 3 + j * 0.9),
                    0.005 * sin(i + j * 0.6),
                )
                for i, p in enumerate(points)
            ],
            head,
            0.0036 if j % 4 == 0 else 0.0017,
            brow,
        )
for j in range(8):
    row = [
        P(0.027, 0.089, 0.117),
        P(-0.016, 0.11, 0.112),
        P(-0.047, 0.106, 0.079),
        P(-0.015, 0.117, 0.067),
        P(-0.019, 0.129, 0.048),
        P(-0.044, 0.116, 0.047),
        P(-0.052, 0.121, 0.028),
    ]
    tress(
        [
            skull
            + p
            + P(-j * 0.003, 0.002 * sin(3 * j + i * 6), 0.004 * sin(j * 2 + i * 5))
            for i, p in enumerate(row)
        ],
        head,
        0.0017 if j else 0.0051,
        brow,
    )
# Tucked waves above the exposed ear.
for j in range(15):
    u = j / 14
    row = [
        P(0.04, 0.063, 0.128),
        P(0.073, 0.071, 0.093),
        P(0.096, 0.056, 0.067),
        P(0.101, 0.048, 0.036),
        P(0.101, 0.031, 0.016),
        P(0.099, 0.024, 0.002),
    ]
    tress(
        [
            skull
            + p
            + P(
                0.01 * sin(u * pi),
                -0.044 * u + 0.006 * cos(i * j * 0.452),
                0.007 * sin(i * j + 0.6),
            )
            for i, p in enumerate(row)
        ],
        head,
        0.0053,
        painted if j % 3 else brow,
    )
# Fill the back of the parted crown with short overlapping curls at the nape.
for j in range(26):
    theta = 1.236 * (j / 12.5 - 1)
    anchor = R * sin(theta) - F * cos(theta)
    row = []
    for i in range(7):
        a = 0.31 + i * 0.326
        p = (
            skull
            + anchor * (0.137 * sin(a))
            + P(
                0.019 * cos(a * 2) + 0.004 * sin(j * 3 + i),
                -0.01 + 0.005 * sin(j * 0.554 + i * 2),
                0.159 * cos(a),
            )
        )
        row.append(p)
    tress(row, head, 0.017 if j % 2 else 0.0189, painted)
    tress(
        [
            p
            + 0.017 * anchor
            + P(0.007 * cos(i * 4 + j), 0.003 * cos(j + i), 0.019 * cos(i * 0.35))
            for i, p in enumerate(row)
        ],
        head,
        0.0027,
        brow,
    )
ash.finish("Minn Ash")
counts = dict(Idle=104, Move=40, Attack=76, Hit=22, Victory=78, Yield=68)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(2 * phase)

    def cue(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    listen = beat("Idle", 0.12, 0.359, 0.5, 0.792)
    gather = cue(3, 26, 32, 43)
    coil = cue(17, 35, 37, 46)
    cast = cue(33, 46, 46, 64)
    openloop = cue(37, 46, 47, 59)
    lag = cue(46, 52, 58, 74)
    flash = cue(16, 24, 41, 55)
    hit = beat("Hit", 0, 0.245, 0.253, 0.588)
    recover = beat("Hit", 0.245, 0.594, 0.617, 1)
    mark = beat("Victory", 0.021, 0.327, 0.665, 0.934)
    crown = beat("Victory", 0.192, 0.453, 0.59, 0.777)
    kneel = beat("Yield", 0.047, 0.668)
    sink = beat("Yield", 0.473, 0.918)
    key("Root")
    key("Frame")
    # Wheel circumferences dictate the tread distance in every step.
    for n, (c, r) in wheels.items():
        key(n, Q(R, -phase * walk * 0.441 / r))
    swing = Q(
        R,
        0.147 * step
        + 0.041 * air
        + 0.321 * hit
        - 0.18 * recover
        + 0.156 * flash
        - 0.22 * cast
        + 0.099 * kneel,
    )
    key("Lantern", swing, (Z - swing @ Z) * 0.217)
    key("Burn")
    core = rig.pose.bones["Burn"]
    core.scale = (
        1 + 0.082 * sin(4 * phase) + 0.596 * flash + 0.176 * mark - 0.432 * sink,
    ) * 3
    core.keyframe_insert("scale", frame=f)
    shift = P(
        0.032 * step + 0.047 * hit - 0.061 * kneel + 0.019 * cast,
        -0.051 * gather + 0.162 * cast - 0.056 * hit - 0.024 * kneel,
        -0.029
        + 0.012 * air
        - 0.033 * walk
        - 0.021 * walk * cos(4 * phase)
        - 0.036 * gather
        - 0.055 * cast
        - 0.047 * hit
        - 0.276 * kneel,
    )
    waist = Q(
        Z,
        0.092 * step
        + 0.116 * gather
        - 0.163 * cast
        + 0.188 * hit
        - 0.193 * recover
        - 0.154 * kneel,
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.095 * step
            + 0.193 * gather
            - 0.432 * cast
            + 0.149 * hit
            - 0.167 * recover
            - 0.169 * mark
            + 0.191 * sink,
        )
        @ Q(
            R,
            0.036 * air
            - 0.112 * gather
            + 0.317 * cast
            - 0.147 * hit
            + 0.108 * recover
            - 0.097 * mark
            + 0.242 * sink,
        )
        @ Q(F, 0.048 * step - 0.142 * hit + 0.072 * sink)
    )
    shoulder = hip + shift + waist.slerp(turn, 0.729) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            -0.177
            - 0.557 * listen
            - 0.314 * gather
            + 0.573 * cast
            - 0.083 * step
            - 0.269 * hit
            + 0.376 * mark
            - 0.326 * sink,
        )
        @ Q(
            R,
            -0.049
            + 0.044 * air
            + 0.246 * listen
            + 0.049 * walk * sin(4 * phase)
            + 0.16 * gather
            - 0.197 * cast
            + 0.169 * hit
            - 0.157 * mark
            + 0.472 * sink,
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
                0.036 * air
                + 0.125 * step
                + 0.194 * cast
                - 0.247 * hit
                + 0.16 * recover
                + 0.089 * mark,
            )
            @ Q(
                R,
                0.131 * cast
                - 0.104 * gather
                - 0.109 * step
                + 0.129 * hit
                - 0.139 * sink,
            ),
        )
    for j in range(8):
        a = j * tau / 8
        fold = (
            0.012 * idle * sin(phase + j * 0.727)
            + 0.077 * step * sin(a)
            + 0.041 * cast
            - 0.029 * hit
        )
        key(
            f"Hem.{j}",
            Q(),
            shift
            + P(
                0.041 * kneel * sin(a),
                -0.17 * step * sin(a) + fold + 0.156 * kneel * cos(a),
                0.035 * abs(step) + 0.126 * kneel,
            ),
        )
    for s, (p, k, h) in legs.items():
        a = hip + shift + waist @ (p - hip)
        u = (2 * t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.516) / 0.484)
        span = 0.441 * pi * 0.516
        dest = h + P(
            0.013 * s * walk * sin(pi * lift),
            walk * (span * 0.5 - span * min(1, u / 0.516) + span * ease(lift))
            + 0.192 * s * kneel,
            0.135 * walk * sin(pi * lift) ** 2,
        )
        top, bottom, extra = solve(p, k, h, a, dest, F + 0.159 * R * s)
        key(f"Leg.{s}", top, a + extra - p)
        key(f"Calf.{s}", bottom, a + extra + top @ (k - p) - k)
        key(
            f"Boot.{s}",
            Q(R, 0.262 * walk * sin(pi * lift) ** 2 * cos(pi * lift)),
            dest - h,
        )
    for n, p in (("Tin", tin), ("Dial", dial)):
        wobble = Q(
            R,
            0.184 * air
            + 0.311 * step
            - 0.376 * cast
            + 0.291 * lag
            + 0.381 * hit
            - 0.219 * sink,
        )
        key(n, waist @ wobble, hip + shift + waist @ (p - hip) - p)
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        if s < 0:
            end = h
            wrist = Q()
        else:
            end = h + P(
                0.033 * air
                + 0.064 * step
                + 0.131 * gather
                + 0.061 * lag
                - 0.194 * mark
                - 0.131 * kneel,
                0.035 * air
                - 0.221 * step
                + 0.156 * gather
                - 0.271 * coil
                + 0.279 * mark
                + 0.152 * kneel,
                0.047 * air
                + 0.061 * walk * sin(4 * phase)
                + 0.528 * gather
                + 0.176 * coil
                + 0.173 * hit
                + 0.401 * mark
                + 0.308 * crown
                - 0.174 * kneel,
            )
            end = end.lerp(P(0.024, 1.095, 1.398), cast)
            wrist = Q(
                R,
                -0.093 * air
                + 0.228 * step
                - 0.432 * gather
                - 1.047 * cast
                + 0.343 * lag
                - 0.489 * mark,
            ) @ Q(F, 0.138 * air + 0.244 * coil - 0.197 * cast + 0.237 * hit)
            end = start + (end - start).normalized() * min(0.721, (end - start).length)
            origin = end + wrist @ (route - h)
        high, low, extra = solve(a, k, h, start, end, P(0.587 * s, -0.836, -0.591))
        if extra.length > 0.001:
            raise ValueError((name, f, s, extra.length))
        key(f"Arm.{s}", high, start + extra - a)
        key(f"Forearm.{s}", low, start + extra + high @ (k - a) - k)
        key(f"Hand.{s}", wrist, end - h)
    # The hand holds both ends of a tactile loop. Its weighted knots follow
    # the forearm, trailing the windup before the cast unrolls down the route.
    lengths = links(openloop)
    swing = Q(F, 0.124 * air + 0.184 * step + 0.258 * hit - 0.132 * mark) @ Q(
        R,
        0.273 * step
        - 0.107 * air
        - 0.668 * gather
        + 0.311 * coil
        + 0.328 * lag
        - 0.251 * crown,
    )
    tip = swing.slerp(Q(Z, -0.057), openloop)
    for j in range(13):
        point = origin + tip @ lengths[j]
        k = j + 1 if j < 12 else j - 1
        follow = (rest[k] - rest[j]).rotation_difference(lengths[k] - lengths[j])
        key(f"Cord.{j}", tip @ follow, point - cord(j / 12))


bake(rig, tuple(counts.values()), pose)
