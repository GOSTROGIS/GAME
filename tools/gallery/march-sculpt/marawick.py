"""Mara Wick, keeper of bedside lights. Blender -- model.glb, 24 fps."""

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
    "Nineteen winters",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/mara_wick.webp",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Saint Procession", bpy.data.armatures.new("Bedside candle")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 19 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(289)


def uv(x, y):
    return x / 887, 1 - y / 887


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
silver = material("Salt", (0.216, 0.202, 0.289))
white = material("Sclera", (0.349, 0.272, 0.214))
iris = material("Storm", (0.056, 0.041, 0.028))
pupil = material("Pupil", (0.006, 0.005, 0.007))
light = material("Rain", (0.583, 0.537, 0.493))
ashcloth = material("Brushed slate", (0.079, 0.072, 0.067))
brass = material("Antique chain", (0.311, 0.204, 0.079))
leather = material("Tinder", (0.081, 0.034, 0.018))
thread = material("Stitch", (0.286, 0.193, 0.109))
ochre = material("Chased rim", (0.241, 0.112, 0.026))
copper = material("Honey gilt", (0.392, 0.201, 0.045))
flare = material("Everlasting wick", (0.87, 0.297, 0.031))
flare.use_nodes = True
bs = flare.node_tree.nodes["Principled BSDF"]
bs.inputs["Emission Color"].default_value = (1, 0.37, 0.061, 1)
bs.inputs["Emission Strength"].default_value = 1.337
for m in (brass, copper, iris, pupil):
    m.roughness = 0.274
    m.metallic = 0.31


def arc(points, r, w, m, n=10, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def bar(a, b, r, w, m, n=2, k=6):
    tube(lambda t: a.lerp(b, t), r, w, m, n, k)


def faceted(c, x, y, z, w, q, patch):
    oval(c, x, y, z, painted, w, 12, 7, uv(*patch))
    ring(c + y * 0.01, x, z, 0.004, w, q, 17, 5)
    bead(c + y + x * 0.21 + z * 0.23, 0.004, w, glisten)


def lightmat(name, c, e):
    m = material(name, c)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*c, 1)
    b.inputs["Emission Strength"].default_value = e
    return m


glisten = lightmat("Pearl glint", (0.927, 0.582, 0.199), 0.454)
wax = material("Chandler ivory", (0.691, 0.474, 0.223))
burn = lightmat("Blue hour", (0.039, 0.138, 0.726), 0.694)
claret = material("Claret", (0.119, 0.036, 0.027))
cone = material("Chestnut", (0.04, 0.018, 0.009))
russet = material("Auburn", (0.093, 0.044, 0.022))
dun = material("Copper highlight", (0.187, 0.076, 0.021))
hip = P(0, 0, 1.201)
chest = P(0, -0.032, 1.749)
neck = P(0, -0.014, 2.041)
skull = P(0, 0.008, 2.209)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
halo = skull - P(0, 0.188, 0.012)
bone_at("Halo", halo)
lamp = P(-0.322, 0.189, 0.964)
bone_at("Lantern", lamp)
bone_at("Burn", lamp, "Lantern")
candle = P(0.026, 0.397, 1.517)
flame = candle + Z * 0.471
bone_at("Candle", candle)
bone_at("Flame", flame, "Candle")
bone_at("Wick", flame - Z * 0.039, "Candle")
legs = {}
arms = {}
wings = {}
for s in sides:
    p = P(s * 0.121, 0, 1.209)
    k = P(s * 0.139, 0.081, 0.632)
    h = P(s * 0.127, 0.045 + 0.12 * s, 0.128)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.204 * s, -0.027, 1.834)
    k = P(-0.329, 0.113, 1.494) if s < 0 else P(0.312, 0.074, 1.504)
    h = candle + P(-0.113, -0.027, 0.004) if s < 0 else flame + P(0.116, -0.047, -0.091)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h, "Candle" if s < 0 else "Root")
    bone_at(f"Veil.{s}", k)
    bone_at(f"Locks.{s}", skull + P(0.087 * s, -0.068, 0.021), "Head")
    foot = P(s * 0.178, -0.178, 1.766)
    crest = P(s * 0.506, -0.156, 2.107 - 0.046 * s)
    bend = P(s * 0.634, -0.102, 1.717 - 0.039 * s)
    wings[s] = foot, crest, bend
    bone_at(f"Wing.{s}", foot)
    bone_at(f"Wrist.{s}", crest, f"Wing.{s}")
    bone_at(f"Flight.{s}", bend, f"Wrist.{s}")
    bone_at(f"Votive.{s}", flame)
bone_at("Braid", P(-0.061, -0.139, 2.132), "Head")
for i in range(9):
    bone_at(f"Beacon.{i}", lamp)
for i in range(10):
    a = i * tau / 10
    bone_at(f"Train.{i}", P(0.353 * sin(a), 0.381 * cos(a), 0.112))
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")
gold.metallic = 0.683
gold.roughness = 0.269
brass.metallic = 0.617


def hem(v, t):
    j = (v % 1) * 10
    i = int(j)
    return (
        (f"Train.{i}", t * (1 - j + i)),
        (f"Train.{(i+1)%10}", t * (j - i)),
        ("Pelvis", 1 - t),
    )


amber = lightmat("Amber route", (0.91, 0.224, 0.018), 0.814)
night = lightmat("Shade", (0.014, 0.024, 0.222), 0.531)


# Lamellae bend around an arched shoulder and a flexible carpal joint.
# Each flight has convex vanes, a central rachis and a split trailing edge.
def feather(c, d, tip, width, w, j, side, kind):
    def center(t):
        return c.lerp(d, t).lerp(d.lerp(tip, t), t)

    def blade(t, v):
        p = center(t)
        chord = (tip - c).normalized()
        axis = F.cross(chord).normalized()
        normal = chord.cross(axis)
        h = sin(pi * t) ** (0.49 + 0.361 * t) * width
        x = cos(tau * v)
        cut = 0.103 * max(0, sin(t * 62.4 + x * 3.345 + j)) ** 9 * abs(x) ** 4
        return (
            p
            + axis * (h * x * (1 - cut))
            + normal * h * (0.255 * sin(tau * v) + 0.082 * (1 - x * x)),
            w,
            uv(
                (277 if side < 0 else 609) + 11 * x + 4 * sin(j * 31),
                169 + 46 * kind + 107 * t + 11 * sin(j),
            ),
        )

    grid(12, 7, blade, painted)
    if kind == 2 or j % 3 == 0:
        tube(
            lambda t: blade(t, 0.25)[0],
            lambda t: 0.0025 * (1.045 - t),
            w,
            brass if j % 2 else wax,
            11,
            4,
        )


for s, (p, k, h) in wings.items():
    root = group(f"Wing.{s}")
    wrist = group(f"Wrist.{s}")
    vane = group(f"Flight.{s}")
    tube(
        lambda t: path([p, p + P(s * 0.227, -0.107, 0.089), k], t),
        lambda t: 0.074 - 0.027 * t,
        root,
        painted,
        15,
        13,
        tex(292, 117, 21, 81),
    )
    tube(
        lambda t: path([k, k.lerp(h, 0.517) + P(0.041 * s, 0.037, 0), h], t),
        lambda t: 0.061 + 0.014 * sin(t * pi),
        wrist,
        painted,
        13,
        12,
        tex(264, 191, 25, 69),
    )
    oval(k, R * 0.058, F * 0.074, Z * 0.063, painted, wrist, 13, 9, uv(315, 128))
    for j in range(9):
        u = j / 8
        a = p.lerp(k, u) + P(0, -0.067 * sin(u * pi), 0.022)
        b = P(s * (0.323 + 0.256 * u), -0.279, 0.843 + 0.213 * u - 0.29 * sin(u * pi))
        feather(
            a, a.lerp(b, 0.438) + P(0.033 * s, -0.062, -0.086), b, 0.067, root, j, s, 0
        )
    for j in range(9):
        u = j / 8
        a = h + P(s * (0.033 - 0.102 * u), -0.046 + 0.123 * u, -0.022 * u)
        tip = P(
            s * (0.427 + 0.123 * sin(u * pi) + 0.183 * u),
            -0.139 + 0.266 * u,
            0.229 + 0.514 * u + 0.052 * s,
        )
        feather(
            a,
            P(s * (0.894 - 0.014 * u), -0.102 + 0.09 * u, 0.904 + 0.203 * u),
            tip,
            0.079,
            vane,
            j,
            s,
            2,
        )
    for i in range(2):
        for j in range(8):
            u = j / 7
            a = k.lerp(h, 0.231 + 0.739 * u) + P(
                s * 0.016, 0.013 + i * 0.046, -0.023 * j * 0.27
            )
            tip = P(
                s * (0.506 + 0.231 * u + 0.028 * i),
                -0.102 + 0.147 * i + 0.082 * u,
                1.024 + 0.137 * i + 0.168 * u + 0.043 * sin(j * 5),
            )
            feather(
                a,
                a.lerp(tip, 0.376) + P(0.089 * s, 0.027, -0.119),
                tip,
                0.091,
                wrist if i else vane,
                j,
                s,
                1,
            )
    for j in range(6):
        u = j / 5
        p0 = k.lerp(h, 0.91 * u) + P(0.023 * s, 0.044, -0.017)
        c = p0 + P(s * 0.039, 0.071, -0.056)
        tip = p0 + P(s * (0.152 + 0.031 * sin(j)), 0.069, -0.241)
        feather(p0, c, tip, 0.057, wrist, j, s, 0)
        if j % 2 == 0:
            x = Q(F, s * 0.441) @ R * 0.042
            z = Q(F, s * 0.441) @ Z * 0.088
            faceted(c - Z * 0.043, x, 0.025 * F, z, wrist, brass, (291, 148))
            arc([p0, c + F * 0.027, tip], 0.0035, wrist, copper, 12, 4)
            bead(tip, 0.008, wrist, brass)
    # Silver-gold outer edge and the cord looping over the coverts.
    tube(
        lambda t: path(
            [k, h + P(s * 0.094, 0.115, 0.037), P(s * 0.814, 0.041, 1.403)], t
        ),
        0.003,
        wrist,
        bronze,
        17,
        4,
    )
    tube(
        lambda t: path(
            [
                h + P(s * 0.087, 0.109, -0.039),
                P(s * 0.794, 0.061, 1.216),
                P(s * 0.693, 0.014, 0.618),
                P(s * 0.468, -0.139, 0.241),
            ],
            t,
        ),
        0.0029,
        vane,
        brass,
        23,
        4,
    )
# Reliquary halo. Translucent-looking ovals are backed with cast brass.
circle = group("Halo")
for r, g in ((0.191, 0.006), (0.262, 0.007), (0.279, 0.0028)):
    ring(halo, R * r, Z * r, g, circle, brass, 64, 6)
for j in range(16):
    a = tau * j / 16
    n = R * sin(a) + Z * cos(a)
    x = R * cos(a) - Z * sin(a)
    c = halo + 0.226 * n
    faceted(
        c,
        x * 0.039,
        0.018 * F,
        n * 0.034,
        circle,
        brass,
        (387 + 4 * cos(a), 57 + 4 * sin(a)),
    )
    ring(c - F * 0.011, x * 0.038, n * 0.034, 0.003, circle, bronze, 17, 4)
    for s in sides:
        arc(
            [c + x * s * 0.031, c + x * s * 0.046 + n * 0.021, c + n * 0.032],
            0.002,
            circle,
            gold,
            7,
            4,
        )
    e = 0.364 + 0.043 * cos(j * pi) if cos(a) > -0.33 else 0.311
    bar(halo + n * 0.162, halo + n * e, 0.0027, circle, brass)
    for r in (0.164, 0.265, e * 0.936):
        bead(halo + n * r, 0.0046, circle, glisten)
# Twin braided supports continue from the breast of the wings.
for s in sides:
    arc(
        [
            P(s * 0.132, -0.179, 1.834),
            P(s * 0.17, -0.217, 1.964),
            halo + P(s * 0.173, -0.012, -0.176),
        ],
        0.008,
        torso,
        brass,
    )
# Small upper coverts obscure the shoulders of the primary feathers from the rear.
for s, (a, k, h) in wings.items():
    for j in range(8):
        t = j / 7
        start = path([a, a + P(s * 0.227, -0.107, 0.089), k], t) - F * 0.041 + Z * 0.042
        feather(
            start,
            start + P(0.058 * s, -0.078, -0.062),
            start + P(0.116 * s, -0.071, -0.246),
            0.051,
            group(f"Wing.{s}"),
            j,
            s,
            0,
        )
        c = k.lerp(h, t) + P(s * 0.017, -0.054, 0.017)
        feather(
            c,
            c + P(0.01 * s, -0.033, -0.096),
            c + P(0.045 * s, -0.056, -0.256),
            0.048,
            group(f"Wrist.{s}"),
            j,
            s,
            0,
        )
for s, (p, k, h) in legs.items():
    calf = group(f"Calf.{s}")
    shoe = group(f"Boot.{s}")
    bar(p, k, 0.083, group(f"Leg.{s}"), bone)
    bar(k, h, 0.067, calf, umber)

    def boot(t, v):
        z, x, d, l = profile(
            [
                (0, 0.065, 0.16, 0.058),
                (0.024, 0.074, 0.18, 0.067),
                (0.068, 0.077, 0.164, 0.051),
                (0.13, 0.069, 0.089, 0.008),
                (0.227, 0.063, 0.076, 0),
            ],
            t,
        )
        return (
            h + P(x * cos(v * tau) + s * 0.139 * l, l - d * sin(v * tau), z - 0.128),
            shoe,
            uv(446 + 16 * cos(v * tau), 868 - 44 * t),
        )

    grid(11, 17, boot, painted)
    grid(
        1,
        17,
        lambda t, v: ((h + P(0, 0.041, -0.128)).lerp(boot(0, v)[0], t), shoe, (t, v)),
        sable,
    )
    tube(lambda t: boot(0.323, 0.531 + t * 0.429)[0], 0.006, shoe, brass, 16, 4)


# Basal puddle of silk spreads behind the saint. The outermost hem stays grounded.
def train(t, v):
    a = tau * v
    z, r = profile(
        [
            (1.624, 0.184),
            (1.459, 0.219),
            (1.291, 0.259),
            (1.008, 0.313),
            (0.671, 0.357),
            (0.361, 0.409),
            (0.169, 0.502),
            (0.046, 0.626),
            (0.008, 0.744),
        ],
        t,
    )
    basin = max(0, -cos(a)) ** 2
    gap = 0.061 * max(0, cos(a)) ** 4
    fold = 0.031 * cos(a * 17 + 1.6 * sin(t * 4)) + 0.016 * cos(31 * a + 7 * t)
    width = r + fold * (0.349 + 0.746 * t)
    d = width + 0.481 * t**4 * basin - 0.407 * gap * t**3 - 0.137 * max(0, cos(a)) * t
    h = (
        z
        + (0.006 - 0.004 * sin(a * 23)) * (t**3)
        + gap * t**4
        + 0.028 * (sin(29 * a + t * 11) ** 2) * t**5
    )
    p = P(width * sin(a), d * cos(a), h)
    return (
        p,
        hem(v, ease((t - 0.289) / 0.48)),
        uv(455 + 74 * sin(a) + 13 * cos(a * 7), 826 - z * 299 + 7 * sin(a * 13)),
    )


grid(30, 97, train, painted, True)
# Bias swags overlap in front, exposing their staggered triangular points.
for j in range(6):
    start = j / 6 - 0.136

    def swag(t, v):
        a = start + 0.219 * v + 0.211 * t
        u = 0.093 + t * (0.829 - 0.43 * v + 0.039 * sin(v * 13 + j))
        p, w, q = train(u, a)
        dist = 0.013 + 0.023 * sin(t * pi) + 0.012 * cos(31 * v + t)
        return (
            p
            + P(
                dist * sin(a * tau),
                dist * cos(a * tau),
                (0.018 + 0.013 * sin(39 * v)) * t**5,
            ),
            w,
            uv(435 + v * 53 + 17 * cos(j), 371 + 393 * u),
        )

    grid(18, 22, swag, painted, True)
    for edge in (0, 1):
        tube(
            lambda t: swag(t, edge)[0],
            0.0039,
            lambda t: swag(t, edge)[1],
            thread,
            24,
            4,
        )
    tube(lambda v: swag(1, v)[0], 0.0025, lambda v: swag(1, v)[1], brass, 29, 4)
    for i in range(7):
        p, w, _ = swag(1, i / 7)
        bead(p, 0.005, w, brass)
        tube(
            lambda t: p + P(0.004 * sin(t * pi), 0, -min(0.038, p.z - 0.019) * t),
            0.0016,
            w,
            bone,
            4,
            4,
        )


def bodice(t, v):
    a = tau * v
    z, x, d = profile(
        [
            (1.351, 0.214, 0.156),
            (1.469, 0.171, 0.122),
            (1.636, 0.156, 0.124),
            (1.722, 0.185, 0.148),
            (1.816, 0.209, 0.146),
            (1.882, 0.177, 0.126),
            (1.958, 0.086, 0.083),
        ],
        t,
    )
    p = P((x + 0.007 * sin(15 * a + t)) * sin(a), d * cos(a) - 0.023, z)
    return (
        p,
        mix("Pelvis", "Chest", ease((z - 1.432) / 0.234)),
        uv(461 + 48 * sin(a), 294 - 132 * t + 9 * sin(a * 3)),
    )


grid(18, 37, bodice, painted)
for s in sides:
    oval(
        P(0.093 * s, 0.083, 1.721),
        R * 0.114,
        F * 0.088,
        Z * 0.109,
        painted,
        torso,
        17,
        12,
        uv(458, 233),
    )
    for j in range(3):
        row = [
            P(0.185 * s, -0.07, 1.827 + j * 0.017),
            P(0.151 * s, 0.119, 1.86 - 0.017 * j),
            P(0.071 * s, 0.177, 1.827 - 0.023 * j),
            P(0.017 * s, 0.172, 1.737 - 0.036 * j),
        ]
        arc(row, 0.0041, torso, brass, 17, 5)
    for k in range(2):
        tube(
            lambda t: P(
                s * (0.041 + 0.136 * sin(pi * t)),
                0.17 * cos(pi * t),
                1.634 + 0.028 * cos(2 * pi * t + k),
            ),
            0.004,
            torso,
            brass,
            23,
            4,
        )
    for j in range(8):
        a = j * tau / 8
        p = P(0.158 * s, 0.086 * cos(a), 1.82 + 0.076 * sin(a))
        bead(p, 0.008, torso, brass)
# Girdle, hip jewels, sleeved tapers and the reserve lantern.
for j in range(4):
    tube(
        lambda t: P(
            0.202 * sin(tau * t),
            0.16 * cos(tau * t),
            1.389 + j * 0.029 + 0.026 * sin(tau * t * 2 + j),
        ),
        0.009,
        pelvis,
        brass,
        33,
        5,
    )
for j in range(3):
    curve = [
        P(-0.177, 0.092, 1.438),
        P(-0.256, 0.147, 1.229 - 0.024 * j),
        P(-0.159, 0.273, 1.182 - 0.024 * j),
        P(0.042, 0.232, 1.384),
    ]
    arc(curve, 0.004, pelvis, brass, 21, 4)
    for i in range(11):
        bead(path(curve, i / 10), 0.006, pelvis, gold)
faceted(
    P(-0.173, 0.246, 1.259), R * 0.051, F * 0.026, Z * 0.057, pelvis, brass, (429, 399)
)
for i in range(6):
    c = P(-0.239 + 0.021 * i, 0.215 + 0.009 * i, 1.127)
    bar(c, c + P(0.017, 0, 0.124), 0.009, pelvis, leather)
    ring(c + Z * 0.094 + R * 0.012, R * 0.009, F * 0.011, 0.0024, pelvis, brass, 11, 4)
oval(
    P(-0.19, 0.244, 1.116),
    R * 0.082,
    F * 0.033,
    Z * 0.093,
    painted,
    pelvis,
    15,
    9,
    uv(405, 484),
)
chain = P(-0.251, 0.132, 1.311)
tube(
    lambda t: chain.lerp(lamp + Z * 0.162, t),
    0.005,
    lambda t: mix("Pelvis", "Lantern", t),
    brass,
    10,
    5,
)
for j in range(8):
    p = chain.lerp(lamp + Z * 0.162, j / 8)
    ring(
        p,
        (R if j % 2 else F) * 0.007,
        Z * 0.016,
        0.0027,
        mix("Pelvis", "Lantern", j / 8),
        brass,
        11,
        4,
    )
l = group("Lantern")
oval(lamp, F * 0.048, R * 0.048, Z * 0.076, flare, group("Burn"), 16, 10)
for j in range(7):
    a = tau * j / 7
    tube(
        lambda t: lamp
        + Z * (0.223 * t - 0.111)
        + (R * cos(a) + F * sin(a)) * (0.032 + 0.042 * sin(pi * t)),
        0.005,
        l,
        brass,
        11,
        4,
    )
for z in (-0.089, 0.091):
    p = lamp + Z * z
    ring(p, R * 0.059, F * 0.059, 0.009, l, bronze)
    oval(p, Z * 0.024, R * 0.057, F * 0.057, brass, l, 13, 7)
arc(
    [lamp - Z * 0.177, lamp, lamp + Z * 0.166],
    lambda t: 0.019 - 0.014 * cos(tau * t),
    l,
    brass,
    19,
    9,
)
# Cross-wrapped cowl and pearl clasps on the back.
for j in range(6):
    tube(
        lambda t: P(
            (0.14 - 0.005 * j) * sin(t * tau),
            0.119 * cos(t * tau) - 0.017,
            1.906 + 0.017 * j + 0.034 * sin(t * tau + 1.349 * j) - 0.041 * cos(t * tau),
        ),
        0.021,
        torso,
        painted,
        32,
        7,
        lambda t, v: uv(437 + 17 * sin(t * tau), 149 + 6 * cos(v * tau)),
    )
for i in range(5):
    p = P(0, -0.167, 1.64 + i * 0.043)
    bead(p, 0.009, torso, gold)
# Gilt swags follow the twisting bias seams, right to the scalloped edge.
for j in range(3):

    def edge(t):
        v = 0.031 + j * 0.321 - 0.223 * t
        p, w, q = train(0.221 + 0.576 * t, v)
        out = 0.041 + 0.019 * t
        return p + P(sin(tau * v) * out, cos(tau * v) * out, 0), w

    tube(lambda t: edge(t)[0], 0.003, lambda t: edge(t)[1], brass, 31, 4)
    for i in range(11):
        p, w = edge(i / 10)
        bead(p, 0.006, w, gold if i % 2 else glisten)
# The gauze sleeves hang from the elbow, retaining their own momentum.
for s, (a, k, h) in arms.items():
    upper = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    veil = group(f"Veil.{s}")
    x = (a - k).normalized().cross(F).normalized()
    y = (a - k).normalized().cross(x)

    def sleeve(t, v):
        b = tau * v
        r = (
            0.082
            + 0.018 * t
            + 0.012 * sin(9 * b + 3 * t)
            + 0.018 * sin(t * 17 + b * 2) * t
            + 0.034 * t * t
        )
        p = a.lerp(k, t) + r * (x * cos(b) + y * sin(b))
        return (
            p,
            mix("Chest", f"Arm.{s}", ease(t / 0.236)),
            uv(379 + 21 * cos(b), 197 + 95 * t),
        )

    grid(19, 19, sleeve, painted, True)
    oval(k, R * 0.074, F * 0.073, Z * 0.072, painted, low, 14, 8, uv(414, 315))
    oval(a, R * 0.113, F * 0.104, Z * 0.091, painted, upper, 16, 9, uv(386, 198))
    for j in range(5):
        d = 0.058 - 0.026 * j
        p = a + P(s * (0.083 + 0.021 * sin(j * pi / 4)), d, 0.018 - abs(d))
        faceted(p, F * 0.022, R * s * 0.022, Z * 0.039, upper, gold, (391, 194))

    def drop(t, v):
        b = pi * (v - 0.5)
        p = k + P(
            s * (0.071 + 0.137 * sin(pi * t * 0.818) + 0.024 * sin(23 * v + t * 3)),
            0.157 * sin(b) - 0.131 * t,
            -0.029 - t * (0.505 + 0.137 * cos(5 * v) + 0.107 * v),
        )
        return (
            p,
            mix(f"Arm.{s}", f"Veil.{s}", ease(t / 0.512)),
            uv(338 + 32 * v, 329 + t * 119),
        )

    grid(17, 18, drop, painted, s < 0)
    for b in (0, 1):
        tube(lambda t: drop(t, b)[0], 0.004, lambda t: drop(t, b)[1], bronze, 14, 4)
    for j in range(9):
        p, w, _ = drop(1, j / 8)
        bead(p, 0.005, w, gold)
    n = (h - k).normalized()
    u = n.cross(Z).normalized()
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.062 - 0.026 * t + 0.007 * sin(pi * t),
        low,
        painted,
        18,
        13,
        tex(436, 315, 25, 12),
    )
    for j in range(9):
        q = 0.523 + j * 0.055
        p = k.lerp(h, q)
        r = 0.064 - 0.026 * q
        tube(
            lambda t: p
            + r * (u * cos(t * tau) + n.cross(u) * sin(t * tau))
            + 0.009 * sin(t * tau + j) * n,
            0.011,
            low,
            painted,
            16,
            6,
            tex(454, 311, 17, 19),
        )
    for q in (0.061, 0.168, 0.514):
        p = k.lerp(h, q)
        r = 0.069 - 0.027 * q
        ring(p, u * r, n.cross(u) * r, 0.007, low, brass)
    oval(
        h, u * 0.037, n.cross(u) * 0.038, n * 0.039, painted, hand, 11, 7, uv(468, 320)
    )
    if s < 0:
        oval(
            candle + P(-0.061, 0.002, 0.001),
            R * 0.079,
            F * 0.038,
            Z * 0.051,
            painted,
            hand,
            15,
            10,
            uv(486, 321),
        )
        for j in range(4):
            z = 0.037 - 0.023 * j
            row = [
                candle + P(-0.069, 0.016, z),
                candle + P(-0.036, 0.042, z),
                candle + P(0.004, 0.047, z - 0.003),
                candle + P(0.033, 0.029, z - 0.006),
                candle + P(0.037, 0.008, z - 0.011),
            ]
            tube(
                lambda t: path(row, t),
                lambda t: 0.0128 * (1 - 0.336 * t),
                hand,
                painted,
                12,
                7,
                tex(482, 313, 16, 12),
            )
            oval(row[-1], R * 0.008, F * 0.009, Z * 0.008, skin, hand, 9, 5)
        arc(
            [
                candle + P(-0.078, 0.001, 0.03),
                candle + P(-0.04, -0.043, 0.051),
                candle + P(0.018, -0.039, 0.04),
            ],
            0.014,
            hand,
            skin,
        )
    else:
        oval(
            h + P(-0.024, 0.016, 0.033),
            R * 0.048,
            F * 0.029,
            Z * 0.053,
            painted,
            hand,
            14,
            9,
            uv(548, 194),
        )
        for j in range(4):
            shift = P(0.012 * j, 0.016 * j, -0.012 * j)
            row = [
                h + P(-0.039, 0.001, 0.051) + shift,
                h + P(-0.078, 0.018, 0.091) + shift,
                h + P(-0.102, 0.039, 0.083) + shift,
                h + P(-0.111, 0.043, 0.074) + shift,
            ]
            tube(
                lambda t: path(row, t),
                lambda t: 0.0103 * (1 - 0.385 * t),
                hand,
                painted,
                11,
                7,
                tex(533, 168, 16, 12),
            )
            oval(row[-1], R * 0.007, F * 0.006, Z * 0.006, skin, hand, 9, 5)
        arc(
            [
                h + P(-0.018, 0.017, 0.002),
                h + P(-0.058, 0.037, 0.012),
                h + P(-0.078, 0.049, 0.026),
            ],
            0.011,
            hand,
            skin,
        )
c = group("Candle")
# Slender holder with a flared foot, drip pan, pressed wax and a black wick.
tube(
    lambda t: candle + Z * (t * 0.476 - 0.263),
    lambda t: path(
        [
            0.008,
            0.029,
            0.007,
            0.026,
            0.054,
            0.041,
            0.021,
            0.019,
            0.029,
            0.032,
            0.058,
            0.031,
        ],
        t,
    ),
    c,
    brass,
    42,
    16,
)
for d, r in [
    (-0.212, 0.027),
    (-0.119, 0.049),
    (-0.061, 0.021),
    (0.083, 0.043),
    (0.146, 0.065),
]:
    ring(candle + Z * d, R * r, F * r, 0.006, c, gold)
base = candle + Z * 0.147
oval(base, R * 0.072, F * 0.072, Z * 0.012, brass, c, 19, 6)


def wax_body(t, v):
    a = tau * v
    r = 0.035 + 0.002 * cos(a * 9 + t)
    return (
        base + P(r * sin(a), r * cos(a), 0.29 * t + 0.003 * t * sin(7 * a)),
        c,
        uv(505 + 7 * sin(a), 264 - 87 * t),
    )


grid(13, 25, wax_body, painted, True)
oval(base + Z * 0.291, R * 0.036, F * 0.036, Z * 0.006, wax, c, 17, 5)
for j in range(19):
    a = tau * j / 19
    n = F * cos(a) + R * sin(a)
    h = 0.043 + 0.107 * (0.5 + 0.5 * sin(j * 81))
    p = base + n * 0.067
    arc(
        [
            p - n * 0.029 + Z * h,
            p - n * 0.013 + Z * 0.012,
            p,
            p - Z * (0.031 + 0.064 * sin(j) ** 2),
        ],
        lambda t: 0.0045 + 0.002 * sin(t * 5.2 + j),
        c,
        wax,
        13,
        6,
    )
    bead(p - Z * (0.031 + 0.064 * sin(j) ** 2), 0.0057, c, wax)
bar(flame - Z * 0.039, flame + Z * 0.007, 0.003, group("Wick"), ink)


def fire(p, w, r, m):
    tube(
        lambda t: p + P(0.011 * r * sin(t * 6), 0.006 * r * t, 0.077 * r * t),
        lambda t: r * 0.012 * (1.011 - t) ** 0.52 * (0.411 + 0.93 * sin(pi * t)),
        w,
        m,
        14,
        7,
    )


fire(flame, group("Flame"), 1, flare)
fire(flame + F * 0.008, group("Flame"), 0.82, glisten)
# A pair of blue votives brackets the amber aisle.
fx_start = len(ash.verts)
for s in sides:
    w = group(f"Votive.{s}")
    ring(flame, R * 0.118, Z * 0.186, 0.007, w, burn, 29)
    ring(flame, R * 0.112, F * 0.108, 0.005, w, burn)
    for j in range(5):
        p = flame + P(0.093 * cos(j * tau / 5), 0.093 * sin(j * tau / 5), -0.111)
        fire(p, w, 3.013, night)
        bead(p, 0.016, w, glisten)
    fire(flame - Z * 0.13, w, 5.371, burn)
for i in range(9):
    w = group(f"Beacon.{i}")
    oval(lamp, R * 0.044, F * 0.054, Z * 0.007, amber, w, 12, 6)
    ring(lamp, R * 0.061, F * 0.081, 0.004, w, amber, 17, 4)
# In the unposed gallery bind view each packet fits inside its own light.
for i in range(fx_start, len(ash.verts)):
    p = flame if ash.weights[i][0][0].startswith("Votive") else lamp
    ash.verts[i] = p + (ash.verts[i] - p) / 64


# Eye-line registration in the tilted portrait, compensated for chin elevation.
def portrait(x, y):
    return uv(373 + x / 4, 17 + y / 4)


def gauss(a, c, r):
    return exp(-(((a - c) / r) ** 2))


# Cross sections run underneath the mandible, around the temple and over
# the crown. The longitudinal samples track chin, lip, alar wing and brow.
sections = [
    (-0.14, 0.006, 0.052, 0.008, 0),
    (-0.137, 0.022, 0.062, 0.033, 0),
    (-0.131, 0.042, 0.046, 0.059, 0),
    (-0.127, 0.059, 0.031, 0.079, 0),
    (-0.114, 0.072, 0.023, 0.093, 0),
    (-0.101, 0.076, 0.014, 0.102, 0),
    (-0.093, 0.078, 0.01, 0.102, 0),
    (-0.084, 0.082, 0.007, 0.107, 0.001),
    (-0.073, 0.087, 0.005, 0.105, 0.004),
    (-0.061, 0.093, 0.002, 0.103, 0.011),
    (-0.044, 0.096, 0.001, 0.102, 0.03),
    (-0.035, 0.099, 0, 0.102, 0.032),
    (-0.027, 0.101, -0.002, 0.104, 0.033),
    (-0.018, 0.104, -0.005, 0.107, 0.03),
    (-0.012, 0.106, -0.007, 0.108, 0.024),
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
    wing = 0.013 * gauss(z, -0.039, 0.008) * gauss(u, 0.016, 0.008)
    browbone = 0.009 * gauss(z, 0.023, 0.014) * gauss(u, 0.039, 0.029)
    orbit = -0.009 * gauss(u, 0.04, 0.021) * gauss(z, 0, 0.016)
    cheek = 0.008 * gauss(u, 0.062, 0.027) * gauss(z, -0.025, 0.016)
    gaunt = -0.006 * gauss(u, 0.063, 0.019) * gauss(z, -0.065, 0.031)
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
    sx = 386 + 1286 * x + 281 * (depth - 0.097)
    blend = ease((0.801 - part) / 0.437)
    sx = (1 - blend) * sx + blend * ((312 if x < 0 else 431) + 9 * sin(a * 4) + 59 * z)
    sy = (209 - 1014 * z + 388 * x + 259 * (depth - 0.109)) * (1 - blend) + blend * (
        276 - 429 * z + 3 * sin(a * 7)
    )
    return (
        skull + P(x, depth, z),
        head,
        portrait(min(463, max(267, sx)), max(98, min(371, sy))),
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
            (1.832, 0.114, 0.108, -0.012),
            (1.951, 0.097, 0.092, -0.012),
            (2.043, 0.076, 0.081, -0.014),
            (2.115, 0.068, 0.083, -0.019),
            (2.153, 0.077, 0.081, -0.005),
            (2.187, 0.076, 0.069, -0.003),
        ],
        t,
    )
    p = P(x * sin(a), d * cos(a) + b, z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.194) / 0.548)),
        uv(451 + 9 * sin(a * 3), 142 - 23 * t + 5 * sin(a)),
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
            portrait(218 - x * 1122, 267 - z * 1241),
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
        portrait(221, 292),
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
        portrait(213, 261),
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
            tex(429, 74, 4, 9),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.041
    c = local(x, 0, 0.001)
    axis = P(s * 0.182, 0.984, 0.007).normalized()
    tangent = Z.cross(axis)
    oval(c, tangent * 0.021, axis * 0.011, Z * 0.009, white, head, 18, 10)
    oval(
        c + R * s * -0.0007 + axis * 0.009,
        tangent * 0.0097,
        axis * 0.005,
        Z * 0.008,
        iris,
        head,
        16,
        10,
    )
    oval(
        c + R * s * -0.0007 + axis * 0.012,
        tangent * 0.0063,
        axis * 0.002,
        Z * 0.0054,
        pupil,
        head,
        12,
        8,
    )
    bead(
        c + R * s * -0.0007 + axis * 0.014 + Z * 0.003 + tangent * 0.003,
        0.00151,
        head,
        light,
    )
    for j in sides:

        def lid(t):
            q = pi * t
            return (
                c
                + tangent * s * 0.023 * cos(q)
                + Z * (0.0025 * cos(q) + (0.0059 if j == 1 else -0.0054) * sin(q))
                + axis * (0.0036 + 0.0096 * sin(q))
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
                portrait(331 - 28 * cos(t * pi), 197 - j * (12 * sin(t * pi) + 19 * v)),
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
                lambda t: 0.0009 * (0.124 + sin(pi * t)),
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
            s * (0.011 + 0.053 * t), 0.024 + 0.007 * sin(t * pi) - 0.002 * t, 0.001
        )

    tube(arch, lambda t: 0.0034 * (0.977 - 0.782 * t * t), head, brow, 22, 6)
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
    p = local(s * 0.014, -0.039, 0.001)
    oval(p, R * 0.006, F * 0.0026, Z * 0.0027, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.031 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.034 * (2 * t - 1)
    return local(x, -0.078 + 0.0024 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0022)


for j in sides:

    def vermilion(t, v):
        p = lip_edge(t)
        dx = (p - skull).dot(R)
        q = local(
            dx,
            (p - skull).z
            + j
            * (0.008 + 0.002 * sin(pi * t) - 0.002 * gauss(dx, 0, 0.004))
            * sin(t * pi),
        )
        return (
            p.lerp(q, v) + F * (0.0026 * sin(pi * v) * sin(pi * t)),
            head,
            portrait(391 - 43 * cos(pi * t), 289 - j * 10 * v),
        )

    grid(28, 6, vermilion, lip if j == 1 else painted, j > 0)
tube(lip_edge, lambda t: 0.0016 * (0.327 + sin(pi * t)), head, crease, 28, 5)


# Loose waves sweep from a part on the right over the left eyebrow.
def crown(t, v):
    a = tau * v
    u = t * (
        1.004
        + 0.972 * (1 - cos(a))
        + 0.109 * cos(5 * a)
        + 0.047 * sin(14 * a)
        - 0.61 * gauss(cos(a), -0.12, 0.372)
    )
    r = 1 + 0.014 * sin(27 * a + u * 5)
    p = skull + P(
        0.119 * sin(u) * sin(a) * r, 0.131 * sin(u) * cos(a) * r - 0.018, 0.151 * cos(u)
    )
    return p, head, uv(434 + 9 * cos(9 * a) + 3 * sin(3 * u), 53 + 13 * t)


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
        tex(426, 49, 13, 17),
    )


for s in sides:
    ring(
        skull + P(0.11 * s, -0.002, -0.073),
        R * 0.021,
        Z * 0.031,
        0.003,
        head,
        brass,
        19,
    )
    bead(skull + P(0.113 * s, -0.003, -0.106), 0.006, head, gold)
    # Part swept away from the eyes. Each curl has an independent radius and direction.
    for j in range(14):
        t = j / 13
        row = [
            P(0.012, 0.084 - 0.125 * t, 0.115 + 0.035 * sin(pi * t)),
            P(0.058 * s, 0.106 - 0.157 * t, 0.091 + 0.035 * t),
            P(0.096 * s, 0.081 - 0.165 * t, 0.041 + 0.052 * t),
            P(0.114 * s, 0.008 - 0.103 * t, 0.018),
            P(0.103 * s, -0.084 - 0.035 * t, -0.026),
            P(0.058 * s, -0.129, -0.092 - 0.037 * sin(5 * t)),
        ]
        pathrow = [
            skull
            + p
            + P(0.006 * sin(i * 4 + j), 0.005 * cos(i + j * 2), 0.005 * sin(i + j * 3))
            for i, p in enumerate(row)
        ]
        tress(pathrow, head, 0.014, painted)
        for k in range(3):

            def wave(u):
                a = 19 * u + 3 * t + k
                return path(pathrow, u) + P(
                    0.012 * s + 0.007 * cos(a),
                    0.011 * sin(a),
                    0.008 * cos(a * 0.79) + 0.007,
                )

            tube(
                wave,
                lambda t: (0.0017 if k else 0.0023) * (1.032 - t * t),
                head,
                [cone, russet, dun][k],
                19,
                4,
            )
    for j in range(9):

        def cork(t):
            a = t * tau * 1.294 + 0.73 * j
            return skull + P(
                s * (0.095 + 0.019 * sin(a) + 0.014 * sin(j)),
                0.066 - 0.141 * (j / 8) + 0.019 * cos(a),
                0.066 - 0.186 * t + 0.027 * cos(j),
            )

        tube(
            cork,
            lambda t: (0.002 if j % 3 else 0.0035) * (1.04 - t * t),
            lambda t: mix("Head", f"Locks.{s}", ease(t)),
            cone if j % 3 else russet,
            19,
            5,
        )
for j in range(13):
    a = (j - 6) * 0.156
    row = [
        skull
        + P(0.138 * sin(a) * sin(u), -0.143 * cos(a) * sin(u) - 0.022, 0.159 * cos(u))
        for u in (0.165, 0.48, 0.793, 1.165, 1.573, 1.926, 2.201)
    ]
    tress(row, head, 0.026, painted)
    tress(
        [p + P(0.008 * cos(i * 3 + j), -0.021, 0.006) for i, p in enumerate(row)],
        head,
        0.004,
        russet,
    )
rope = [
    skull + P(0, -0.131, -0.027),
    P(-0.071, -0.157, 2.087),
    P(-0.151, -0.181, 1.997),
    P(-0.183, -0.177, 1.895),
    P(-0.247, -0.098, 1.83),
]
for j in range(4):

    def plait(t):
        a = tau * 3.367 * t + j * pi * 0.5
        return path(rope, t) + P(0.021 * sin(a), 0.021 * cos(a), -0.003 * sin(2 * a))

    tube(
        plait,
        lambda t: 0.026 * (1 - 0.82 * t * t),
        group("Braid"),
        [cone, russet, cone, brow][j],
        36,
        7,
    )
for s in sides:
    for j in range(10):
        u = j / 9

        def spiral(t):
            a = 1.117 * tau * t + u * 4 + 0.164 * sin(u * 6 + t * 3)
            return skull + P(
                s * (0.107 + 0.014 * cos(a) + 0.012 * sin(j)),
                0.052 - 0.186 * u + 0.023 * sin(a),
                0.043 - 0.148 * t + 0.034 * cos(u * pi) + 0.017 * sin(a),
            )

        tube(
            spiral,
            lambda t: (0.004 if j % 2 else 0.012) * (1.037 - t * t),
            head,
            russet if j % 2 else cone,
            21,
            5,
        )
        tube(lambda t: spiral(t) + P(0.008 * s, 0.006, 0), 0.00076, head, russet, 19, 4)
for i in range(17):
    row = [
        P(0.022, 0.086, 0.112),
        P(0.008, 0.11, 0.106),
        P(-0.029, 0.112, 0.073),
        P(-0.061, 0.092, 0.069),
        P(-0.088, 0.074, 0.025),
        P(-0.071, 0.098, 0.008),
        P(-0.091, 0.076, -0.019),
    ]
    tress(
        [
            skull
            + p
            + P(-0.012 * sin(i), 0.007 * sin(i + 3 * j), 0.008 * cos(i + 4 * j))
            for j, p in enumerate(row)
        ],
        head,
        0.002 if i % 4 else 0.004,
        russet if i % 5 else cone,
    )
for i in range(13):
    a = (i - 6) * 0.2
    row = [
        skull
        + P(
            0.137 * sin(a) * sin(u) + 0.005 * sin(i * u),
            -0.137 * cos(a) * sin(u) - 0.031,
            0.157 * cos(u) + 0.011 * sin(6 * u + i),
        )
        for u in (0.26, 0.57, 0.868, 1.224, 1.619, 2.056, 2.369)
    ]
    tress(row, head, 0.018, cone if i % 2 else painted)
    tress(
        [
            p + P(0.006 * sin(i * 3 + j), -0.02, 0.006 * cos(i + j))
            for j, p in enumerate(row)
        ],
        head,
        0.002,
        russet,
    )
ash.finish("Mara Wick")
counts = dict(Idle=112, Move=54, Attack=88, Hit=26, Victory=96, Yield=82)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    def resize(n, size):
        b = rig.pose.bones[n]
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=f)

    idle = name == "Idle"
    walk = name == "Move"
    air = sin(phase) if idle else 0
    step = walk * sin(phase)
    close = beat("Idle", 0.132, 0.33, 0.47, 0.824)
    cup = cue(2, 18, 24, 41)
    spread = cue(18, 42, 56, 83)
    send = cue(31, 51, 54, 76)
    release = cue(49, 63, 71, 88)
    hit = beat("Hit", 0, 0.246, 0.26, 0.687)
    catch = beat("Hit", 0.226, 0.531, 0.641, 0.989)
    bless = beat("Victory", 0.079, 0.416, 0.563, 0.971)
    promise = beat("Victory", 0.207, 0.509, 0.722, 0.922)
    bend = beat("Yield", 0.012, 0.629)
    sleep = beat("Yield", 0.451, 0.996)
    key("Root")
    shift = P(
        0.032 * step - 0.026 * cup + 0.055 * hit - 0.039 * bend,
        0.019 * air + 0.069 * send - 0.034 * hit - 0.093 * bend,
        -0.014
        + 0.013 * air
        - 0.026 * walk
        + 0.022 * walk * cos(phase * 2)
        - 0.046 * cup
        - 0.034 * send
        - 0.053 * hit
        - 0.249 * bend,
    )
    waist = Q(Z, 0.104 * step - 0.109 * hit + 0.078 * catch + 0.085 * bend)
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.078 * step
            - 0.071 * cup
            + 0.061 * spread
            - 0.238 * hit
            + 0.143 * catch
            + 0.223 * bless
            - 0.177 * bend,
        )
        @ Q(
            R,
            0.029 * air
            + 0.103 * cup
            + 0.137 * send
            - 0.137 * hit
            + 0.077 * catch
            - 0.059 * bless
            + 0.314 * sleep,
        )
        @ Q(F, 0.037 * step - 0.134 * hit - 0.052 * bend)
    )
    shoulder = hip + shift + waist.slerp(turn, 0.65) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.088
            + 0.157 * air
            - 0.31 * close
            - 0.064 * spread
            + 0.093 * step
            - 0.256 * hit
            - 0.139 * bless
            + 0.243 * sleep,
        )
        @ Q(
            R,
            -0.124
            + 0.303 * close
            + 0.294 * cup
            - 0.113 * spread
            + 0.167 * send
            + 0.048 * walk * sin(phase * 2)
            + 0.144 * hit
            - 0.181 * bless
            + 0.342 * sleep,
        )
        @ Q(F, 0.096 * close - 0.149 * hit + 0.092 * catch - 0.114 * promise)
    )
    key("Head", nod, pivot - neck)
    key("Halo", turn, shoulder + turn @ (halo - chest) - halo)
    key(
        "Braid",
        nod.inverted()
        @ turn
        @ Q(R, 0.076 * air + 0.123 * step - 0.163 * hit + 0.187 * send),
    )
    for s in sides:
        key(
            f"Locks.{s}",
            Q(
                R,
                0.063 * air
                + 0.118 * step
                + 0.249 * hit
                - 0.156 * send
                - 0.124 * promise,
            )
            @ Q(F, -0.089 * step + 0.115 * catch - 0.222 * sleep),
        )
    # Gait transfers weight alternately to the sandaled feet. The train skims the ground.
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.596) / 0.404)
        dest = h + P(
            0.014 * s * walk * sin(pi * lift),
            walk * (0.148 - 0.296 * min(1, u / 0.596) + 0.296 * ease(lift))
            + -0.164 * bend
            + 0.067 * s * bend,
            0.087 * walk * sin(pi * lift) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.149 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.023 * idle * sin(phase + a)
            + 0.042 * walk * sin(phase - a)
            + 0.131 * spread
            + 0.074 * hit
            + 0.167 * bend
            + 0.081 * bless
        )
        key(
            f"Train.{i}",
            Q(),
            P(
                sin(a) * drag + 0.031 * step,
                cos(a) * drag - 0.112 * step * sin(a) - 0.094 * send + 0.061 * bend,
                0.018 * walk * (1 + sin(2 * phase + a))
                + 0.032 * spread
                + 0.026 * bless,
            ),
        )
    # The arched leading edge lifts first. The feather tips follow six frames later.
    for s, (a, k, h) in wings.items():
        push = cue(24, 48, 62, 85)
        feather = cue(29, 54, 63, 88)
        lift = (
            0.028 * air
            + 0.103 * walk * cos(phase * 2)
            + 0.354 * spread
            + 0.122 * hit
            + 0.237 * bless
            + 0.384 * bend
        )
        wing = (
            turn
            @ Q(F, s * lift)
            @ Q(
                Z,
                s
                * (
                    -0.028 * air
                    + 0.171 * step
                    + 0.136 * spread
                    - 0.148 * hit
                    + 0.098 * bless
                ),
            )
        )
        key(f"Wing.{s}", wing, shoulder + turn @ (a - chest) - a)
        key(
            f"Wrist.{s}",
            Q(
                F,
                s
                * (
                    0.078 * walk * sin(phase * 2)
                    - 0.021 * air
                    + 0.526 * push
                    + 0.176 * catch
                    + 0.242 * bless
                    + 0.318 * bend
                ),
            )
            @ Q(Z, s * (-0.104 * push + 0.182 * release - 0.097 * hit)),
        )
        key(
            f"Flight.{s}",
            Q(
                F,
                s
                * (
                    0.037 * air
                    + 0.077 * walk * cos(phase * 2)
                    + 0.339 * feather
                    - 0.117 * release
                    + 0.191 * promise
                    + 0.116 * bend
                ),
            )
            @ Q(
                R,
                0.043 * air
                - 0.079 * walk * sin(phase * 2)
                + 0.224 * send
                - 0.173 * hit
                + 0.208 * sleep,
            ),
        )
    # Keep the chain hanging from the moving hip. The flame recedes into the wax.
    weight = Q(
        F,
        0.039 * air
        + 0.169 * step
        - 0.224 * hit
        + 0.147 * catch
        + 0.136 * spread
        + 0.095 * bless
        - 0.213 * sleep,
    ) @ Q(
        R,
        0.043 * air
        - 0.212 * step
        + 0.261 * send
        - 0.137 * release
        + 0.169 * hit
        + 0.197 * bend,
    )
    lamp_pos = hip + shift + waist @ (chain - hip) + weight @ (lamp - chain)
    key("Lantern", weight, lamp_pos - lamp)
    key("Burn")
    resize(
        "Burn",
        0.829
        + 0.039 * sin(phase * 4)
        + 0.557 * cup
        + 0.332 * spread
        + 0.176 * bless
        - 0.732 * sleep,
    )
    lift = P(
        -0.036 * step
        + 0.019 * air
        - 0.034 * cup
        + 0.058 * spread
        - 0.147 * hit
        + 0.139 * bless
        - 0.088 * bend,
        0.016 * air
        - 0.026 * step
        - 0.036 * cup
        + 0.144 * send
        - 0.031 * hit
        + 0.069 * bless
        + 0.087 * bend,
        0.039 * air
        + 0.022 * walk * cos(phase * 2)
        - 0.086 * cup
        + 0.172 * spread
        - 0.051 * send
        - 0.061 * hit
        + 0.298 * bless
        - 0.348 * bend,
    )
    hand = Q(
        R,
        0.037 * air
        + 0.043 * step
        - 0.117 * cup
        + 0.093 * send
        + 0.19 * hit
        - 0.116 * bless
        + 0.151 * sleep,
    ) @ Q(F, -0.103 * step + 0.169 * hit - 0.089 * catch - 0.116 * bless + 0.146 * bend)
    key("Candle", hand, lift)
    change = 0.031 * promise + 0.019 * cup + 0.034 * sleep
    key("Wick", Q(), -Z * change * 0.5)
    resize("Wick", 1 - change / 0.052)
    key(
        "Flame",
        hand.inverted()
        @ Q(R, 0.183 * sin(4 * phase) - 0.451 * send + 0.241 * hit)
        @ Q(F, 0.091 * sin(7 * phase) + 0.189 * step),
        -Z * change,
    )
    resize(
        "Flame",
        max(
            0.012,
            1
            + 0.17 * sin(phase * 5)
            + 0.441 * spread
            - 0.716 * cup
            + 0.281 * bless
            - 0.99 * sleep,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        end = candle + lift + hand @ (h - candle)
        if s > 0:
            end += P(
                0.342 * send + 0.098 * release + 0.062 * hit,
                0.026 * air - 0.146 * send + 0.084 * release - 0.053 * hit,
                -0.221 * send - 0.172 * release - 0.078 * hit - 0.119 * sleep,
            )
            right = (
                hand
                @ Q(
                    F,
                    0.164 * close
                    + 0.327 * cup
                    - 0.873 * send
                    + 0.281 * hit
                    - 0.381 * bless,
                )
                @ Q(R, 0.121 * air - 0.192 * step + 0.237 * catch + 0.527 * sleep)
            )
            key("Hand.1", right, end - h)
        else:
            key("Hand.-1")
        top, bottom, extra = solve(a, k, h, start, end, P(0.771 * s, -0.137, -0.854))
        assert extra.length < 0.0003, (s, name, f, extra.length)
        key(f"Arm.{s}", top, start + extra - a)
        key(f"Forearm.{s}", bottom, start + extra + top @ (k - a) - k)
        key(
            f"Veil.{s}",
            Q(F, 0.088 * air + 0.199 * step + 0.147 * hit - 0.138 * s * spread)
            @ Q(R, 0.084 * air + 0.222 * step - 0.19 * send + 0.26 * bend),
            start + extra + top @ (k - a) - k,
        )
    # The lower watch lamp marks the center before the two side lights touch down.
    source = candle + lift + hand @ (flame - candle - Z * change)
    for i in range(9):
        n = f"Beacon.{i}"
        u = cue(13 + 2 * i, 21 + 2 * i, 56 + i, 69 + i)
        p = lamp_pos.lerp(P(0, 0.434 + i * 0.18, 0.021), u)
        key(n, Q(), p - lamp)
        resize(n, 0.001 + 64 * u)
    for s in sides:
        n = f"Votive.{s}"
        u = cue(31, 54, 55, 69)
        size = cue(31, 47, 55, 65)
        p = source.lerp(P(0.797 * s, 1.859, 0.286), u) + P(
            0.293 * s * sin(pi * u), 0, 0.166 * sin(pi * u)
        )
        key(n, Q(Z, s * u * pi), p - flame)
        resize(n, 0.001 + 64 * size)


bake(rig, tuple(counts.values()), pose)
