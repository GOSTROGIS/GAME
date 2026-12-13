"""Olan Vey, Bell Wardens. Blender -- model.glb, 24 fps."""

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
    "Bell Wardens",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/bell-wardens/olan-vey-v1.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Weigh house", bpy.data.armatures.new("Staff and compass")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 0 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(293)


def uv(x, y):
    return x / 1024, 1 - y / 1536


def tex(x, y, w, h):
    return lambda t, v: uv(x + v * w, y + h * t)


def ring(c, x, y, r, w, m=bronze, n=19, k=5):
    tube(lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def seam(c, d, r, w, m):
    x = d.orthogonal().normalized() * r
    ring(c, x, d.normalized().cross(x), 0.0036, w, m, 11, 4)


sable = material("Velvet", (0.013, 0.009, 0.008))
skin = material("Warm undertone", (0.275, 0.128, 0.076))
ridge = material("Crease", (0.167, 0.091, 0.077))
lip = material("Vermilion", (0.213, 0.084, 0.057))
crease = material("Lip break", (0.041, 0.019, 0.016))
brow = material("Soot", (0.036, 0.019, 0.014))
bone = material("Aged linen", (0.322, 0.273, 0.232))
cinder = material("Cold ash", (0.032, 0.034, 0.044))
silver = material("Salt", (0.216, 0.202, 0.293))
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
for m in (brass, copper, iris, pupil):
    m.roughness = 0.274
    m.metallic = 0.31


def arc(points, r, w, m, n=10, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def bar(a, b, r, w, m, n=2, k=6):
    tube(lambda t: a.lerp(b, t), r, w, m, n, k)


cone = material("Chestnut", (0.04, 0.018, 0.009))
russet = material("Auburn", (0.093, 0.044, 0.022))
dun = material("Copper highlight", (0.187, 0.076, 0.021))
obsidian = material("Antechamber", (0.004, 0.003, 0.002))
pitch = material("Lacquer", (0.013, 0.011, 0.009))
pewter = material("Smoked iron", (0.026, 0.023, 0.021))
quill = material("Dry gold", (0.395, 0.248, 0.092))
linen = material("Pearl", (0.469, 0.403, 0.324))
silk = material("Ash satin", (0.297, 0.232, 0.167))
bone = material("Narrows", (0.148, 0.092, 0.055))
for m in (quill, brass, bronze, gold, pitch):
    m.metallic = 0.618
    m.roughness = 0.31
smoke = material("Forged iron", (0.049, 0.041, 0.031))
hide = material("Oiled leather", (0.043, 0.017, 0.013))
clay = material("Seal", (0.189, 0.033, 0.019))
inscription = material("Chalk", (0.442, 0.367, 0.273))
fire = material("Impression", (0.751, 0.251, 0.043))
fire.use_nodes = True
core = fire.node_tree.nodes["Principled BSDF"]
core.inputs["Emission Color"].default_value = (1, 0.269, 0.063, 1)
core.inputs["Emission Strength"].default_value = 1.21
hip = P(0, 0, 1.117)
chest = P(0, 0.004, 1.611)
neck = P(0, 0.004, 1.882)
skull = P(0, 0.026, 2.041)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.117, 0, 1.104)
    k = P(s * 0.143, 0.062 - 0.041 * s, 0.587)
    h = P(s * 0.158, -0.009 - 0.064 * s, 0.129)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.213 * s, -0.017, 1.747)
    k = P(0.317 * s, 0.058, 1.421)
    h = P(-0.497, 0.317, 1.454) if s < 0 else P(0.472, 0.318, 1.407)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h)
    bone_at(f"Lock.{s}", skull + P(0.086 * s, -0.005, 0.019), "Head")
    for j in range(5):
        base = h + P(0.067 * s, 0.066, 0.054 - 0.026 * j)
        bone_at(f"Finger.{s}.{j}", base, f"Hand.{s}")
bone_at("Tie", skull + P(0, -0.123, -0.093), "Head")
for i in range(10):
    a = i * tau / 10
    bone_at(f"Hem.{i}", P(0.347 * sin(a), 0.336 * cos(a), 0.286))
for name, x, y, z in [
    ("Compass", -0.144, 0.163, 1.193),
    ("Cord", 0.158, 0.172, 1.174),
    ("Map", 0.21, 0.082, 1.198),
    ("Case", -0.231, 0.061, 1.184),
    ("Knop", 0.096, 0.187, 1.183),
]:
    bone_at(name, P(x, y, z), "Pelvis")
grip = arms[1][2] + P(0.039, 0.069, -0.007)
pole = grip + P(0.029, 0, 0.33)
heel = P(0.349, 0.359, 0.004)
anchor = pole + P(0.086, 0, -0.117)
bone_at("Staff", grip, "Hand.1")
bone_at("Plumb", anchor, "Staff")
pivot = arms[-1][2] + P(-0.054, 0.074, 0.081)
bone_at("Frame", pivot, "Hand.-1")
hooks = [
    pivot + P(-0.105, 0, -0.02),
    pivot + P(-0.012, 0, -0.016),
    pivot + P(0.091, 0, 0.024),
]
for i, p in enumerate(hooks):
    bone_at(f"Weight.{i}", p, "Frame")
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")
black = material("Cowhide", (0.026, 0.022, 0.021))
ashhair = material("Stone", (0.086, 0.071, 0.067))
silverhair = material("White strands", (0.187, 0.167, 0.149))
slate = material("Slate", (0.049, 0.046, 0.044))
wool = material("Sleeve", (0.039, 0.026, 0.025))
for m in (slate, iron, smoke, pewter):
    m.metallic = 0.412
    m.roughness = 0.466


def gauss(a, c, r):
    return exp(-(((a - c) / r) ** 2))


def cube(c, x, y, z, w, m, patch=(351, 476)):
    for a, b, d in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda t, v: (
                    c + a * s + (2 * v - 1) * b + (2 * t - 1) * d,
                    w,
                    uv(patch[0] + v * 39, patch[1] + t * 88),
                ),
                m,
                b.cross(d).dot(a) * s < 0,
            )


def clasp(c, x, y, z, w):
    row = [c + x + z, c - x + z, c - x - z, c + x - z]
    for i, p in enumerate(row):
        bar(p, row[(i + 1) % 4], 0.004, w, brass, 1, 5)
    bar(c - y, c + x * 1.12, 0.003, w, brass)


for s, (p, k, h) in legs.items():
    thigh = group(f"Leg.{s}")
    calf = group(f"Calf.{s}")
    oval(k, R * 0.078, F * 0.082, Z * 0.092, painted, calf, 13, 8, uv(427, 1155))
    oval(p, R * 0.107, F * 0.119, Z * 0.116, painted, thigh, 12, 9, uv(425, 1011))
    boot = group(f"Boot.{s}")
    tube(
        lambda t: p.lerp(k, t),
        lambda t: 0.102 - 0.024 * t + 0.007 * sin(t * 31),
        thigh,
        painted,
        17,
        13,
        tex(418, 817, 32, 213),
    )

    def shin(t, v):
        a = tau * v
        r = 0.085 + 0.013 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(427 + 16 * cos(a * 4), 1183 + 118 * t),
        )

    grid(25, 15, shin, painted)
    for t in (0.086, 0.153, 0.776, 0.846):
        tube(lambda v: shin(t, v)[0], 0.004, calf, leather, 17, 5)

    def foot(t, v):
        z, r, d, y = profile(
            [
                (0, 0.083, 0.174, 0.07),
                (0.025, 0.091, 0.18, 0.073),
                (0.048, 0.088, 0.172, 0.083),
                (0.075, 0.084, 0.158, 0.071),
                (0.114, 0.079, 0.111, 0.036),
                (0.143, 0.071, 0.083, 0.009),
                (0.222, 0.085, 0.083, -0.006),
            ],
            t,
        )
        return (
            h + P(r * cos(tau * v) + s * 0.39 * y, y - d * sin(tau * v), z - 0.129),
            boot,
            uv(429 + 27 * cos(tau * v), 1445 - 107 * t),
        )

    grid(15, 19, foot, painted)
    grid(
        1,
        19,
        lambda t, v: ((h + P(0, 0.07, -0.129)).lerp(foot(0, v)[0], t), boot, (t, v)),
        sable,
        True,
    )
    for t in (0.117, 0.194, 0.741, 0.851):
        tube(lambda v: foot(t, v)[0], 0.0051, boot, leather, 19, 5)
    clasp(h + P(0.073 * s, 0.039, 0.026), F * 0.022, R * 0.002, Z * 0.018, boot)
oval(hip, R * 0.204, F * 0.144, Z * 0.107, painted, pelvis, 21, 11, uv(438, 918))


def body(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.072, 0.211, 0.159, 0.007),
            (1.265, 0.186, 0.149, 0.013),
            (1.379, 0.174, 0.143, 0.013),
            (1.495, 0.201, 0.148, 0.009),
            (1.59, 0.207, 0.147, 0.011),
            (1.697, 0.231, 0.157, 0.004),
            (1.751, 0.184, 0.143, -0.016),
            (1.814, 0.107, 0.097, -0.002),
        ],
        t,
    )
    r = 0.004 * sin(33 * t + 2 * a) + 0.004 * cos(6 * a + 9 * t)
    p = P((x + r) * sin(a), b + (d + r) * cos(a), z)
    return (
        p,
        mix("Pelvis", "Chest", ease((t - 0.07) / 0.613)),
        uv(478 + 20 * sin(a) + 9 * sin(a * 4), 578 - 182 * t),
    )


grid(26, 43, body, painted)
for j in range(6):
    p, w, _ = body(0.239 + j * 0.099, 0.973)
    bead(p + F * 0.004, 0.008, w, smoke)
    bar(p - R * 0.014, p + R * 0.022, 0.0029, w, black)


def lapel(t, v):
    a = 0.309 + v * (tau - 0.618)
    p = P(
        (0.129 + 0.039 * t) * sin(a),
        (0.121 + 0.039 * t) * cos(a) - 0.011,
        1.723 + t * (0.201 - 0.097 * cos(a)),
    )
    return p, torso, uv(449 + 9 * sin(a * 5), 348 - 47 * t)


grid(9, 32, lapel, painted)
for t in (0, 0.954, 0.997):
    tube(lambda v: lapel(t, v)[0], 0.004, torso, black, 33, 5)
for s in sides:
    row = [
        P(0.037 * s, 0.161, 1.608),
        P(0.114 * s, 0.159, 1.74),
        P(0.136 * s, 0.138, 1.797),
        P(0.147 * s, 0.018, 1.908),
        P(0.091 * s, -0.112, 1.922),
    ]

    def lining(t, v):
        return (
            path(row, t) + P(s * 0.064 * v * sin(pi * t), -0.021 * v, 0.033 * v),
            torso,
            uv(435 + 27 * v, 359 - 72 * t),
        )

    grid(16, 4, lining, painted, s < 0)
    for v in (0, 1):
        tube(lambda t: lining(t, v)[0], 0.004, torso, hide, 17, 4)
for i in range(3):
    ring(
        P(0, 0.005, 1.756 + 0.032 * i),
        R * (0.141 - 0.013 * i),
        F * (0.132 - 0.011 * i) + Z * (-0.064 + 0.009 * i),
        0.027,
        torso,
        black,
        24,
        7,
    )


# The split overcoat is a lined double surface carried around the hip.
def skirt(t, v):
    gap = 0.586 + 0.332 * t
    a = gap + (tau - 2 * gap) * v
    r = 0.009 * cos(a * 16 + 9 * t) + 0.01 * t * sin(a * 9)
    p = P(
        (0.204 + 0.254 * t + r) * sin(a),
        (0.179 + 0.162 * t + r) * cos(a) - 0.093 * t,
        1.19 - 0.949 * t + 0.029 * sin(17 * a) * t**5 + 0.037 * cos(3 * a) * t,
    )
    j = a / tau * 10
    i = int(j)
    u = ease((t - 0.079) / 0.856)
    w = (
        (f"Hem.{i}", u * (i + 1 - j)),
        (f"Hem.{(i+1)%10}", u * (j - i)),
        ("Pelvis", 1 - u),
    )
    return p, w, uv(312 + 8 * cos(a * 4), 1018 + 145 * t)


grid(27, 69, skirt, painted, True)


def lining(t, v):
    p, w, q = skirt(t, v)
    return (
        p + P(-0.008 * p.dot(R), 0.001 - 0.013 * p.dot(F), 0),
        w,
        uv(718 + 6 * cos(9 * v), 952 + 149 * t),
    )


grid(21, 51, lining, painted)
for v in (0, 0.021, 0.197, 0.481, 0.519, 0.803, 0.979, 1):
    tube(lambda t: skirt(t, v)[0], 0.004, lambda t: skirt(t, v)[1], black, 23, 4)
for i in range(54):
    v = i / 54
    p, w, _ = skirt(1, v)
    arc(
        [p, p - Z * 0.022, p - P(0.009 * sin(i), 0.006, 0.021 + 0.03 * cos(i * 2))],
        lambda t: 0.004 * (1 - 0.921 * t),
        w,
        black,
        4,
        4,
    )
# Double belts, crossed shoulder straps and a rolled survey.
for j in range(2):

    def belt(t, v):
        a = tau * v
        p = P(
            (0.214 - 0.008 * j) * sin(a),
            (0.169 - 0.004 * j) * cos(a) + 0.012,
            1.159 + 0.079 * j + 0.047 * t - 0.049 * sin(a + 0.177) * (1 - j),
        )
        return p, pelvis, uv(474 + 11 * sin(5 * a), 664 - 34 * j - 22 * t)

    grid(4, 31, belt, painted)
    for t in (0, 1):
        tube(lambda v: belt(t, v)[0], 0.004, pelvis, hide, 32, 4)
    clasp(belt(0.5, -0.049 * j)[0] + F * 0.014, R * 0.041, F * 0.003, Z * 0.025, pelvis)
    for i in range(21):
        bead(belt(0.5, 0.041 + i * 0.044)[0], 0.005, pelvis, bronze)
for s in sides:
    row = [
        P(-0.116 * s, 0.174, 1.211),
        P(-0.051 * s, 0.177, 1.347),
        P(0.041 * s, 0.169 + 0.014 * s, 1.526),
        P(0.141 * s, 0.117, 1.721),
        P(0.174 * s, 0.054, 1.778),
        P(0.157 * s, -0.087, 1.769),
        P(0.091 * s, -0.159, 1.617),
        P(-0.03 * s, -0.161 + 0.014 * s, 1.411),
        P(-0.11 * s, -0.144, 1.227),
    ]

    def strap(t, v):
        return (
            path(row, t) + R * (0.046 * v - 0.023),
            mix("Pelvis", "Chest", ease(min(t, 1 - t) / 0.252)),
            uv(411 + 11 * v, 488 + 59 * t),
        )

    grid(28, 4, strap, painted)
    for v in (0, 1):
        tube(lambda t: strap(t, v)[0], 0.004, lambda t: strap(t, v)[1], black, 27, 5)
    for j in range(7):
        p, w, _ = strap(0.136 + j * 0.029, 0.51)
        bead(p + F * 0.004, 0.004, w, bronze)
    ring(row[3], R * 0.026, Z * 0.031, 0.005, torso, bronze)
# Twin dividers, pivot ring, and a horseshoe caliper.
w = group("Compass")
p = P(-0.144, 0.182, 1.17)
ring(p, R * 0.034, Z * 0.041, 0.008, w, bronze)
bar(p + Z * 0.072, p - Z * 0.034, 0.013, w, black)
for s in sides:
    a = p + P(0.029 * s, 0.024, -0.054)
    b = p + P(0.041 * s - 0.107, 0.059, -0.454)
    bar(a, b, lambda t: 0.014 * (1 - 0.917 * t**3), w, iron, 9, 7)
    bead(a, 0.014, w, brass)
    bar(a, p - Z * 0.033, 0.008, w, pewter)
c = p + P(-0.041, 0.039, -0.273)
tube(
    lambda t: c + P(0.11 * cos((t - 0.219) * 5.2), 0, 0.138 * sin((t - 0.219) * 5.2)),
    lambda t: 0.011 * (1 - 0.647 * sin(t * pi)),
    w,
    iron,
    34,
    6,
)
bar(c + R * 0.109, c + R * 0.17, 0.008, w, smoke)
bead(c + R * 0.167, 0.012, w, bronze)
w = group("Map")
a = P(0.208, 0.121, 1.268)
for i in range(3):
    p = a + P(0.014 * i, -0.049 * i, 0.046 * sin(i * 5))
    q = p + P(0.043, 0.061, -0.437)
    bar(p, q, 0.031, w, silk, 4, 12)
    for v in (0, 0.172, 0.244, 0.973):
        ring(
            p.lerp(q, v),
            R * 0.032,
            F * 0.032,
            0.004,
            w,
            hide if 0.1 < v < 0.9 else bone,
            12,
            4,
        )
    for j in (1, 2):
        ring(
            p, R * (0.029 - 0.009 * j), F * (0.029 - 0.009 * j), 0.004, w, linen, 12, 4
        )
w = group("Knop")
p = P(0.102, 0.191, 1.163)
bar(p, p + P(0, 0.027, -0.176), 0.008, w, bronze)
oval(p + P(0, 0.028, -0.192), R * 0.043, F * 0.039, Z * 0.047, smoke, w, 12, 8)
w = group("Cord")
for i in range(6):
    p = P(0.169 + 0.004 * i, 0.172 + 0.003 * i, 1.048 - 0.009 * i)
    ring(p, R * 0.019, Z * (0.134 + 0.009 * i) - F * 0.047, 0.004, w, leather, 24, 5)
w = group("Case")
p = P(-0.233, 0.077, 1.112)
cube(p, R * 0.046, F * 0.074, Z * 0.086, w, painted, (402, 708))
cube(p + Z * 0.065, R * 0.059, F * 0.081, Z * 0.019, w, black)
bar(p + P(-0.049, 0, 0.061), p + P(-0.049, 0, -0.027), 0.014, w, hide)
bead(p - R * 0.056, 0.009, w, brass)
# Tiny tack stitches climbing the center back and a bound rear vent.
for s in sides:
    v = 0.5 + s * 0.023
    tube(
        lambda t: skirt(t, v)[0] - F * 0.003,
        0.0037,
        lambda t: skirt(t, v)[1],
        hide,
        27,
        4,
    )
    for i in range(29):
        t = 0.031 + i * 0.031
        p, w, _ = skirt(t, v)
        q = skirt(t + 0.017, v)[0]
        bar(p - F * 0.005, q - F * 0.005, 0.0016, w, ashcloth, 1, 3)
    for i in range(5):

        def stitch(t):
            p, w, _ = body(0.241 + 0.058 * (i + t), 0.5 + s * 0.066 * (2 * t - 1))
            return p - F * 0.006, w

        tube(lambda t: stitch(t)[0], 0.003, lambda t: stitch(t)[1], leather, 8, 4)
for i in range(3):
    p = P(0.218 + 0.016 * i, 0.117 - 0.05 * i, 1.067)
    cube(p, R * 0.009, F * 0.031, Z * 0.046, group("Map"), leather)
staff = group("Staff")
d = (pole - heel).normalized()
tube(
    lambda t: heel.lerp(pole, t), 0.016, staff, painted, 21, 12, tex(750, 824, 12, 128)
)


def ferrule(c, v, r, w, m):
    n = v.normalized()
    t = n.orthogonal().normalized()
    ring(c, t * r, n.cross(t) * r, 0.0038, w, m, 14, 5)


for t in (0.011, 0.031, 0.077, 0.761, 0.819, 0.887, 0.914, 0.926, 0.976, 0.999):
    ferrule(heel.lerp(pole, t), d, 0.017, staff, brass if t > 0.86 else iron)
for t in (0.019, 0.772, 0.908, 0.978):
    bar(
        heel.lerp(pole, t - 0.016),
        heel.lerp(pole, t + 0.016),
        0.019,
        staff,
        bronze,
        3,
        9,
    )
bar(anchor - R * 0.107, anchor, 0.007, staff, bronze)
bead(anchor, 0.01, staff, brass)
plumb = group("Plumb")
weight = anchor - Z * 0.529
for j in range(23):
    u = R if j % 2 else P(0.616, 0.788, 0)
    p = anchor - Z * (0.01 + 0.017 * j)
    ring(p, u * 0.005, Z * 0.011, 0.0019, plumb, bronze, 8, 4)
bar(anchor, weight + Z * 0.127, 0.0023, plumb, smoke)
bar(
    weight + Z * 0.126,
    weight - Z * 0.076,
    lambda t: 0.033 * (1 - 0.971 * t),
    plumb,
    bronze,
    6,
    13,
)
for j, r in enumerate((0.033, 0.029, 0.025)):
    ferrule(weight + Z * (0.122 - 0.017 * j), Z, r, plumb, brass)
oval(weight + Z * 0.141, R * 0.014, F * 0.014, Z * 0.017, brass, plumb, 11, 7)
# Hand frame. Three different chain lengths react to the change of bearing.
frame = group("Frame")
c = pivot + P(-0.029, 0.002, 0.153)
bar(hooks[0], hooks[2], 0.007, frame, smoke)
for i, p in enumerate(hooks):
    bar(p, c, 0.0047, frame, bronze)
    bead(p, 0.009, frame, brass)
    w = group(f"Weight.{i}")
    length = [0.068, 0.168, 0.194][i]
    n = round(length / 0.021)
    y = 0.051 if i == 1 else 0.008
    q = p + P(0, y, -length)
    bar(p, q, 0.0023, w, smoke)
    for j in range(n):
        ring(
            p.lerp(q, (j + 0.5) / n),
            R * 0.005 if j % 2 else F * 0.005,
            Z * 0.014,
            0.0016,
            w,
            brass,
            8,
            4,
        )
    ring(q - Z * 0.022, R * 0.018, Z * 0.023, 0.0047, w, brass, 14, 5)
    oval(q - Z * 0.022, R * 0.014, F * 0.007, Z * 0.017, smoke, w, 10, 6)
oval(c, R * 0.012, F * 0.013, Z * 0.012, brass, frame, 13, 7)


# Sleeve ridges, the metal spaulder on his right, gauntlet bindings.
def flesh(c, x, y, z, w):
    def skin(t, v):
        r = sin(t * pi)
        return (
            c + (x * cos(tau * v) + y * sin(tau * v)) * r - z * cos(t * pi),
            w,
            uv(196 + 7 * sin(v * tau), 555 + 22 * t),
        )

    grid(8, 13, skin, painted, x.cross(y).dot(z) < 0)


for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    oval(a, R * 0.093, F * 0.094, Z * 0.089, painted, high, 13, 8, uv(655, 424))
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.089 - 0.021 * t + 0.008 * cos(t * 44),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.216)),
        painted,
        21,
        16,
        tex(642, 366, 23, 119),
    )
    oval(k, R * 0.072, F * 0.077, Z * 0.069, painted, low, 12, 8, uv(652, 483))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.071 - 0.023 * t + 0.006 * sin(t * 43),
        low,
        painted,
        18,
        13,
        tex(651, 439, 22, 79),
    )

    def cuff(t, v):
        r = 0.078 - 0.024 * t + 0.003 * sin(t * 31)
        return (
            k.lerp(h, 0.242 + t * 0.681) + r * (cos(tau * v) * x + sin(tau * v) * u),
            low,
            uv(712 + 17 * cos(5 * tau * v), 543 + 62 * t),
        )

    grid(14, 16, cuff, painted, True)
    for j in range(5):
        tube(
            lambda v: cuff(j * 0.241, v)[0],
            0.0042,
            low,
            hide if j % 2 else bronze,
            17,
            4,
        )
        for i in range(7):
            bead(cuff(j * 0.193 + 0.047, i / 7)[0], 0.0037, low, brass)
    if s < 0:
        for j in range(4):

            def plate(t, v):
                b = tau * v
                r = (0.136 - 0.009 * j) * sin(t * 1.612)
                return (
                    a
                    + P(
                        -0.022 * j + r * sin(b),
                        0.012 * j + r * cos(b),
                        0.095 - 0.054 * j - 0.141 * t * t + 0.026 * sin(2 * b) * t,
                    ),
                    high,
                    uv(356 + 23 * cos(b), 335 + j * 16 + 39 * t),
                )

            grid(9, 21, plate, painted, True)
            tube(lambda v: plate(1, v)[0], 0.005, high, smoke, 24, 5)
            for i in range(8):
                bead(plate(0.932, i / 8)[0], 0.0054, high, iron)
    flesh(h, R * 0.042, F * 0.041, Z * 0.039, hand)
    palm = h + P(s * 0.029, 0.043, 0.001)
    flesh(palm, R * 0.052, F * 0.041, Z * 0.047, hand)
    for j in range(5):
        digit = group(f"Finger.{s}.{j}")
        if s > 0:
            z = 0.064 - 0.025 * j
            row = [
                P(0.009, -0.021, z),
                P(0.033, 0.011, z),
                P(0.016, 0.033, z - 0.004),
                P(-0.022, 0.022, z - 0.006),
            ]
            if not j:
                row = [
                    P(-0.041, -0.024, 0.017),
                    P(-0.037, 0.012, 0.037),
                    P(-0.022, 0.028, 0.026),
                    P(-0.006, 0.038, 0.019),
                ]
            row = [grip + p for p in row]
        else:
            x0 = 0.061 - 0.026 * j
            rise = 0.003 + 0.224 * x0
            row = [
                P(x0, -0.023, -0.071),
                P(x0, 0.011, -0.031 + rise),
                P(x0, 0.01, 0.003 + rise),
                P(x0, -0.012, 0.012 + rise),
            ]
            if not j:
                row = [
                    P(0.036, -0.047, -0.091),
                    P(0.056, -0.021, -0.063),
                    P(0.051, -0.019, -0.031),
                    P(0.037, -0.023, -0.011),
                ]
            row = [pivot + p for p in row]
        tube(
            lambda t: path(row, t),
            lambda t: 0.0136 * (1 - 0.196 * t + 0.084 * sin(5 * t * pi)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.371)),
            painted,
            11,
            7,
            tex(183, 542, 16, 36),
        )
        flesh(row[-1], R * 0.01, F * 0.011, Z * 0.011, digit)
        if j == 3:
            ferrule(row[1], row[2] - row[1], 0.012, digit, brass)


# Measured facial landmarks from the 2x detail of the portrait.
def portrait(x, y):
    return uv(362 + x / 2, 37 + y / 2)


# Cross sections run underneath the mandible, around the temple and over
# the crown. The longitudinal samples track chin, lip, alar wing and brow.
sections = [
    (-0.139, 0.006, 0.066, 0.008, 0),
    (-0.136, 0.027, 0.074, 0.033, 0),
    (-0.129, 0.043, 0.053, 0.059, 0),
    (-0.121, 0.056, 0.039, 0.076, 0),
    (-0.111, 0.066, 0.028, 0.089, 0),
    (-0.101, 0.073, 0.02, 0.097, 0),
    (-0.093, 0.078, 0.014, 0.103, 0),
    (-0.084, 0.082, 0.01, 0.106, 0.001),
    (-0.073, 0.086, 0.007, 0.107, 0.005),
    (-0.061, 0.091, 0.004, 0.106, 0.018),
    (-0.048, 0.094, 0.001, 0.106, 0.033),
    (-0.039, 0.096, 0.001, 0.105, 0.033),
    (-0.032, 0.099, -0.002, 0.105, 0.028),
    (-0.027, 0.103, -0.005, 0.107, 0.03),
    (-0.015, 0.105, -0.007, 0.108, 0.024),
    (-0.006, 0.105, -0.008, 0.108, 0.019),
    (0.003, 0.104, -0.009, 0.109, 0.014),
    (0.014, 0.106, -0.009, 0.111, 0.009),
    (0.026, 0.107, -0.009, 0.115, 0.004),
    (0.041, 0.107, -0.014, 0.116, 0),
    (0.068, 0.103, -0.012, 0.114, 0),
    (0.091, 0.093, -0.013, 0.103, 0),
    (0.118, 0.067, -0.014, 0.08, 0),
    (0.136, 0.041, -0.014, 0.047, 0),
    (0.143, 0.002, -0.013, 0.003, 0),
]


def relief(x, z, bridge):
    u = abs(x)
    nose = bridge * exp(-((u / (0.016 + 0.004 * gauss(z, -0.041, 0.013))) ** 2.17))
    wing = 0.009 * gauss(z, -0.047, 0.011) * gauss(u, 0.019, 0.008)
    browbone = 0.004 * gauss(z, 0.023, 0.014) * gauss(u, 0.039, 0.029)
    orbit = -0.007 * gauss(u, 0.04, 0.021) * gauss(z, 0, 0.016)
    cheek = 0.006 * gauss(u, 0.062, 0.027) * gauss(z, -0.025, 0.016)
    gaunt = -0.008 * gauss(u, 0.063, 0.019) * gauss(z, -0.065, 0.031)
    lipline = 0.005 * gauss(z, -0.087, 0.012) * gauss(u, 0, 0.038)
    philtrum = 0.003 * gauss(u, 0.006, 0.004) * gauss(z, -0.071, 0.013)
    return nose + wing + orbit + browbone + cheek + gaunt + lipline + philtrum


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    part = max(0, cos(a))
    depth = b + d * cos(a) + part * relief(x, z, bridge)
    # Register the portrait against both orbital centers and the tip of the nose.
    sx = 278 + 1128 * abs(x) - 623 * depth
    blend = ease((0.709 - part) / 0.39)
    sx = (1 - blend) * sx + blend * ((318 + 11 * sin(abs(a) * 2.5) + 91 * z))
    sy = (296 - 1251 * z - 4 * sin(abs(a))) * (1 - blend) + blend * (
        349 - 417 * z + 6 * cos(a * 6)
    )
    return (
        skull + P(x, depth, z),
        head,
        portrait(min(338, max(183, sx)), max(127, min(449, sy))),
    )


grid(79, 88, face_point, painted)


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
            (1.683, 0.129, 0.108, -0.012),
            (1.762, 0.098, 0.092, -0.012),
            (1.803, 0.077, 0.081, -0.014),
            (1.866, 0.084, 0.083, -0.019),
            (1.922, 0.081, 0.081, -0.005),
            (1.964, 0.074, 0.069, -0.003),
        ],
        t,
    )
    p = P(x * sin(a), d * cos(a) + b, z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.194) / 0.548)),
        uv(511 + 9 * sin(a * 3), 314 - 67 * t + 5 * sin(a)),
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
        x = rad * (0.022 * cos(angle) * (1 + 0.178 * f) + 0.006 * f)
        z = rad * (0.039 * f + 0.003 * cos(angle))
        return pinna(x, h + 0.191 * x, z), head, portrait(382 + x * 753, 325 - z * 1077)

    grid(16, 23, bowl, painted, s > 0)
    oval(
        pinna(-0.006, 0.011, -0.028),
        u * 0.009,
        d * 0.007,
        Z * 0.012,
        painted,
        head,
        12,
        7,
        portrait(371, 356),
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
        portrait(369, 316),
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
            tex(547, 178, 4, 9),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.039
    c = local(x, 0, 0.001)
    axis = P(s * 0.182, 0.984, 0.007).normalized()
    tangent = Z.cross(axis)
    oval(c, tangent * 0.0177, axis * 0.011, Z * 0.009, white, head, 18, 10)
    oval(
        c + R * s * -0.00026 + axis * 0.009,
        tangent * 0.0089,
        axis * 0.004,
        Z * 0.008,
        iris,
        head,
        16,
        10,
    )
    oval(
        c + R * s * -0.00026 + axis * 0.012,
        tangent * 0.0058,
        axis * 0.002,
        Z * 0.0054,
        pupil,
        head,
        12,
        8,
    )
    bead(
        c + R * s * -0.00026 + axis * 0.014 + Z * 0.003 + tangent * 0.003,
        0.0015,
        head,
        light,
    )
    for j in sides:

        def lid(t):
            q = pi * t
            return (
                c
                + tangent * s * 0.023 * cos(q)
                + Z * (-0.001 * cos(q) + (0.0068 if j == 1 else -0.0059) * sin(q))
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
                portrait(252 + 25 * cos(t * pi), 293 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.022 + 0.005 * sin(t * pi) - 0.002 * t, 0.001
        )

    tube(arch, lambda t: 0.0025 * (0.977 - 0.782 * t * t), head, brow, 22, 6)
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
    p = local(s * 0.014, -0.054, 0.0001)
    oval(
        p,
        P(0.004, -0.003 * s, 0),
        P(0.001 * s, 0.001, 0),
        P(0, 0.001, 0.002),
        crease,
        head,
        11,
        6,
    )
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.041 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.035 * (2 * t - 1)
    return local(x, -0.084 + 0.0029 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0022)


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
            portrait(211 + 33 * cos(pi * t), 398 - j * 10 * v),
        )

    grid(28, 6, vermilion, lip if j == 1 else painted, j > 0)
tube(lip_edge, lambda t: 0.0015 * (0.327 + sin(pi * t)), head, crease, 28, 5)
# Soft upturned borders of the alar lobules, a furrow above the nose,
# and fine creases under both lower lids.
for s in sides:

    def wrinkle(x, z, dx, dz, bend, m, r):
        tube(
            lambda t: local(s * (x + dx * t), z + dz * t + bend * sin(pi * t), 0.00053),
            lambda t: r * (0.103 + 0.897 * sin(pi * t)),
            head,
            m,
            17,
            4,
        )

    wrinkle(0.018, -0.019, 0.045, 0.006, -0.0046, ridge, 0.00016)
    wrinkle(0.017, -0.013, 0.047, 0.006, -0.0059, ridge, 0.00063)
    wrinkle(0.003, 0.014, 0.002, 0.023, 0.002, ridge, 0.00051)
    wrinkle(0.026, -0.049, 0.018, -0.041, 0.001, ridge, 0.00079)
    wrinkle(0.018, -0.051, 0.006, 0.013, -0.002, ridge, 0.00081)
    wrinkle(0.038, -0.081, 0.003, -0.014, 0.001, crease, 0.00078)
for j in range(3):
    tube(
        lambda t: local(
            (t - 0.5) * 0.119,
            0.044 + j * 0.011 + 0.004 * sin(pi * t) + 0.0014 * cos(12 * t),
            0.00016,
        ),
        lambda t: 0.00041 * (0.084 + 0.476 * sin(t * pi)),
        head,
        ridge,
        22,
        4,
    )
# Flecks of grey are thickest on the chin, leaving an uneven strip at the lip.
for i in range(261):
    x = rng.uniform(-0.061, 0.061)
    z = rng.uniform(-0.128, -0.069)
    if abs(x) > 0.04 and z < -0.119:
        continue
    if abs(x) < 0.041 and -0.097 < z < -0.071:
        continue
    p = local(x, z, -0.0006)
    d = P(0.052 * x, 0.003, rng.uniform(-0.008, -0.003))
    bar(p, p + d, 0.00051, head, rng.choice((brow, ashhair, ashhair, silverhair)), 1, 3)


# Parted fringe crossing a broad, thinning forehead. The nape gathers
# into a short tail kept behind the turned-up collar.
def hair(t, v):
    a = tau * v
    u = t * (
        1.002
        + 0.889 * (1 - cos(a))
        - 0.469 * gauss(cos(a), -0.153, 0.329)
        + 0.132 * sin(5 * a)
    )
    p = skull + P(
        0.111 * sin(u) * sin(a), 0.124 * sin(u) * cos(a) - 0.012, 0.147 * cos(u)
    )
    return p, head, uv(498 + 7 * cos(8 * a), 95 + 7 * t)


grid(21, 41, hair, painted, True)


def curl(row, w, r, m):
    tube(
        lambda t: path(row, t),
        lambda t: r * (0.023 + 0.977 * sin(pi * t) ** 0.71),
        w,
        m,
        len(row) * 2,
        5 if r > 0.004 else 3,
        tex(472, 101, 32, 27),
    )


for s in sides:
    for i in range(15):
        u = i / 14
        row = [
            P(-0.026, 0.081 - 0.126 * u, 0.119 + 0.023 * sin(pi * u)),
            P(s * 0.052, 0.096 - 0.149 * u, 0.118 + 0.017 * u),
            P(s * 0.096, 0.073 - 0.156 * u, 0.069 + 0.036 * u),
            P(s * 0.115, 0.043 - 0.141 * u, 0.037 + 0.031 * u),
            P(s * 0.113, -0.029 - 0.078 * u, 0.014 + 0.011 * u),
            P(s * 0.096, -0.083 - 0.031 * u, -0.042 + 0.026 * u),
            P(s * 0.029, -0.126, -0.086),
        ]
        row = [
            skull
            + p
            + P(
                0.005 * sin(i * j + 1),
                0.005 * cos(i * 0.86 + 4 * j),
                0.004 * cos(i * 0.41 + j),
            )
            for j, p in enumerate(row)
        ]
        curl(row, head, 0.011, painted)
        for j in range(4):
            lines = [
                p
                + P(
                    0.011 * s + 0.004 * cos(i + j * k),
                    0.009 * sin(i * 3 + k * 5 + j),
                    0.008 + 0.008 * cos(i + j + k * 3),
                )
                for k, p in enumerate(row)
            ]
            curl(
                lines,
                head,
                0.0011 if j else 0.0019,
                rng.choice([silverhair, ashhair, brow, cone]),
            )
    for i in range(18):
        u = i / 17
        row = [
            P(-0.026, 0.092, 0.111),
            P(-0.037 + 0.045 * s, 0.116, 0.077 + 0.014 * u),
            P(0.093 * s, 0.079 + 0.012 * u, 0.041),
            P(0.109 * s, 0.033, 0.016),
            P(0.119 * s, 0.045, -0.019 - 0.041 * u),
            P(0.093 * s, 0.033, -0.076 - 0.014 * u),
        ]
        curl(
            [
                skull
                + p
                + P(
                    0.008 * cos(i * 4 + j),
                    0.011 * cos(i * 0.417 + 7 * j),
                    0.015 * u + 0.005 * sin(i + j * 0.71),
                )
                for j, p in enumerate(row)
            ],
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.461) / 0.54)),
            0.0043 if i % 5 == 0 else 0.0016,
            rng.choice([ashhair, silverhair, painted]),
        )
    for i in range(8):
        row = [
            P(-0.028, 0.067, 0.137),
            P(-0.041, 0.101, 0.084),
            P(-0.061, 0.099, 0.046),
            P(-0.089, 0.091, 0.016),
            P(-0.099, 0.082, -0.022),
        ]
        curl(
            [
                skull + p + P(0.006 * s * i, 0.006 * sin(i + j * 3), 0.005 * cos(i + j))
                for j, p in enumerate(row)
            ],
            head,
            0.0017,
            ashhair if i % 2 else silverhair,
        )
for j in range(24):
    a = (j - 11.5) * 0.112
    row = []
    for i in range(10):
        b = i * 0.245
        row.append(
            skull
            + P(
                0.114 * sin(a) * (0.71 + 0.26 * sin(b * 2)) - 0.021 * cos(b * 2),
                -0.018 - 0.13 * cos(a * 0.813) * sin(b),
                0.156 * cos(b) * cos(a * 0.59) + 0.004 * cos(j * 3 + i),
            )
        )
    curl(row, head, 0.014, painted)
    curl(
        [
            p + P(0.004 * cos(j + i), -0.014 * sin(i * 0.271), 0.015 * cos(i * 0.271))
            for i, p in enumerate(row)
        ],
        head,
        0.0018,
        ashhair if j % 3 else silverhair,
    )
for j in range(25):
    p = skull + P(0.021 * cos(j), -0.129, -0.077)
    row = [
        p,
        p + P(0.014 * sin(j), -0.051, -0.011),
        p + P(0.032 * cos(j), -0.099, -0.026),
        p + P(0.029 * sin(j), -0.101, -0.091),
        p + P(0.018 * sin(j), -0.129, -0.144 + 0.031 * cos(j * 4)),
    ]
    curl(row, group("Tie"), 0.012, painted)
    curl(
        [
            q + P(0.012 * cos(i * j), -0.009, 0.012 * sin(i + j))
            for i, q in enumerate(row)
        ],
        group("Tie"),
        0.0021,
        ashhair,
    )
ring(skull + P(0, -0.169, -0.085), R * 0.036, Z * 0.025, 0.006, group("Tie"), hide)
# Loose hair slips out from the cord, crossing a narrower central bunch.
for j in range(28):
    a = j * tau / 28
    row = [
        P(0.022 * cos(a), -0.128, -0.062),
        P(0.023 * cos(a), -0.172, -0.083 + 0.017 * sin(a)),
        P(0.031 * cos(a), -0.211, -0.102 + 0.024 * sin(a)),
        P(0.039 * cos(a), -0.228, -0.147 + 0.017 * sin(a)),
        P(0.043 * cos(a), -0.253, -0.197 + 0.021 * sin(a)),
        P(0.056 * cos(a), -0.236, -0.219 + 0.041 * sin(a)),
    ]
    curl(
        [
            skull
            + p
            + P(0.006 * cos(i * 3 + j), 0.006 * sin(i * 3 + j), 0.004 * cos(i * j))
            for i, p in enumerate(row)
        ],
        group("Tie"),
        0.0022 if j % 3 else 0.0043,
        rng.choice([brow, ashhair, painted]),
    )
for s in sides:
    for j in range(17):
        p = skull + P(0.091 * s, 0.055, 0.021 - 0.003 * j)
        curl(
            [
                p,
                p + P(0.008 * s, 0.003, -0.012),
                p + P(-0.004 * s, 0.011, -0.029),
                p + P(-0.012 * s, 0.006, -0.047),
            ],
            head,
            0.0016,
            rng.choice([ashhair, silverhair]),
        )
for s in sides:
    for j in range(11):
        u = j / 10
        row = [
            P(0.091 * s, 0.051, 0.074),
            P(0.109 * s, 0.026, 0.056),
            P(0.109 * s, -0.01, 0.043),
            P(0.1 * s, -0.056, 0.021),
            P(0.097 * s, -0.063, -0.023),
        ]
        curl(
            [
                skull + p + P(0.008 * s * sin(j + i), 0.024 * (u - 0.5), 0.017 * u)
                for i, p in enumerate(row)
            ],
            head,
            0.007 if j % 3 == 0 else 0.002,
            ashhair if j % 3 else painted,
        )
    for j in range(9):
        u = j / 8
        row = [
            P(0.094 * s, -0.059, 0.026),
            P(0.086 * s, -0.088, -0.013),
            P(0.058 * s, -0.136, -0.076),
            P(0.047 * s, -0.136, -0.094),
        ]
        curl(
            [
                skull + p + P(0.019 * s * u, 0.014 * sin(i + j), 0.006 * cos(2 * j + i))
                for i, p in enumerate(row)
            ],
            head,
            0.008 if j % 3 == 0 else 0.002,
            ashhair if j % 4 else brow,
        )
ash.finish("Olan Vey")
counts = dict(Idle=106, Move=50, Attack=82, Hit=26, Victory=92, Yield=74)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    read = beat("Idle", 0.204, 0.42, 0.617, 0.876)
    sound = cue(1, 18, 21, 33)
    wait = cue(12, 29, 32, 44)
    strike = cue(30, 50, 51, 74)
    carry = cue(29, 36, 69, 78)
    recoil = cue(49, 61, 65, 82)
    hit = beat("Hit", 0, 0.266, 0.281, 0.67)
    recover = beat("Hit", 0.216, 0.447, 0.58, 0.985)
    salute = beat("Victory", 0.063, 0.356, 0.573, 0.942)
    lift = beat("Victory", 0.211, 0.583, 0.689, 0.989)
    bend = beat("Yield", 0.019, 0.699)
    rest = beat("Yield", 0.307, 0.986)
    key("Root")
    shift = P(
        0.033 * step
        + 0.044 * wait
        - 0.057 * strike
        - 0.068 * hit
        + 0.039 * salute
        + 0.051 * bend,
        0.009 * air - 0.024 * wait + 0.123 * strike - 0.069 * hit - 0.111 * bend,
        -0.018
        + 0.014 * air
        - 0.022 * walk
        + 0.023 * walk * cos(phase * 2)
        - 0.061 * wait
        - 0.107 * strike
        - 0.082 * hit
        - 0.299 * bend,
    )
    waist = Q(
        Z, 0.112 * step + 0.169 * wait - 0.148 * strike - 0.161 * hit + 0.147 * bend
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.132 * step
            - 0.133 * read
            - 0.152 * sound
            + 0.267 * wait
            - 0.398 * strike
            + 0.151 * recoil
            - 0.26 * hit
            + 0.155 * recover
            - 0.17 * salute
            + 0.227 * rest,
        )
        @ Q(
            R,
            0.031 * air
            + 0.041 * read
            + 0.119 * sound
            - 0.041 * wait
            + 0.24 * strike
            - 0.129 * hit
            + 0.13 * recover
            - 0.097 * lift
            + 0.336 * rest,
        )
        @ Q(
            F, 0.031 * step + 0.097 * wait - 0.131 * strike - 0.124 * hit + 0.094 * bend
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.688) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    neck_at = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            -0.368
            + 0.319 * walk
            + 0.121 * air
            - 0.261 * read
            + 0.522 * sound
            + 0.118 * wait
            + 0.664 * strike
            + 0.212 * hit
            - 0.137 * recover
            - 0.212 * salute
            + 0.391 * lift
            + 0.103 * rest,
        )
        @ Q(
            R,
            -0.023
            + 0.038 * air
            + 0.368 * read
            + 0.201 * sound
            - 0.083 * wait
            - 0.113 * strike
            + 0.153 * recoil
            - 0.042 * walk * cos(phase * 2)
            - 0.164 * hit
            - 0.186 * lift
            + 0.463 * rest,
        )
        @ Q(
            F,
            0.114 * read - 0.109 * hit + 0.068 * recover - 0.094 * lift + 0.098 * rest,
        )
    )
    key("Head", nod, neck_at - neck)
    key(
        "Tie",
        Q(
            F,
            0.064 * air
            + 0.213 * step
            + 0.221 * wait
            - 0.198 * strike
            + 0.24 * hit
            - 0.18 * recover
            + 0.19 * salute
            - 0.241 * rest,
        )
        @ Q(
            R,
            -0.18 * walk
            + 0.066 * step
            - 0.281 * strike
            + 0.176 * recoil
            - 0.244 * hit
            + 0.129 * lift
            - 0.263 * rest,
        ),
    )
    for s, (p, k, h) in legs.items():
        key(
            f"Lock.{s}",
            Q(
                R,
                0.039 * air
                - 0.118 * step
                + 0.145 * wait
                - 0.179 * strike
                + 0.168 * hit
                - 0.119 * lift
                + 0.145 * rest,
            )
            @ Q(
                F,
                0.045 * air
                + 0.07 * step
                + 0.115 * hit
                - 0.143 * strike
                + 0.093 * salute,
            ),
        )
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        swing = max(0, (u - 0.584) / 0.416)
        dest = h + P(
            0.012 * s * walk * sin(pi * swing),
            walk * (0.174 - 0.348 * min(1, u / 0.584) + 0.348 * ease(swing))
            - 0.158 * bend
            + 0.084 * s * bend,
            0.104 * walk * sin(pi * swing) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.184 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.019 * idle * sin(phase + a)
            + 0.081 * walk * sin(phase - a)
            + 0.127 * strike
            + 0.066 * hit
            + 0.167 * bend
            + 0.063 * lift
        )
        key(
            f"Hem.{i}",
            Q(),
            P(
                sin(a) * drag + 0.036 * step,
                cos(a) * drag - 0.119 * step * sin(a) - 0.083 * strike + 0.038 * bend,
                -0.12 * bend
                + 0.031 * walk * sin(2 * phase + a)
                - 0.048 * wait
                + 0.036 * lift,
            ),
        )
    for i, n in enumerate(("Compass", "Case", "Cord", "Map", "Knop")):
        lag = i * 0.437
        key(
            n,
            Q(
                R,
                -0.084
                + 0.042 * air
                + 0.254 * walk * sin(phase + lag)
                - 0.116 * sound
                + 0.084 * wait
                + 0.124 * strike
                - 0.147 * recoil
                + 0.164 * hit
                + 0.094 * salute
                - 0.427 * bend,
            )
            @ Q(
                F,
                0.031 * air
                + 0.141 * step
                + 0.068 * wait
                - 0.172 * strike
                + 0.147 * hit
                - 0.083 * lift
                + 0.15 * bend * (1 - i * 0.51),
            ),
        )
    # Pivot about the ferrule until the line has settled. Lift clear of the
    # paving before the forward sweep, and replant after taking the reading.
    advance = walk * cos(phase - 0.31)
    planted = heel + P(
        0.033 * step + 0.126 * wait + 0.088 * hit + 0.057 * salute + 0.214 * bend,
        0.176 * advance - 0.138 * wait + 0.099 * hit + 0.06 * salute + 0.467 * bend,
        0.139 * walk * max(0, sin(phase - 0.31)) ** 2
        + 0.121 * carry
        + 0.066 * sin(pi * wait)
        + 0.068 * sin(pi * bend)
        + 0.069 * sin(pi * salute)
        + 0.129 * hit
        + 0.136 * lift,
    )
    contact = P(0, 1.758, 0.553)
    tip = planted.lerp(contact, strike) + P(
        0.239 * sin(pi * strike), 0, 0.086 * sin(pi * strike)
    )
    target = grip + P(
        0.018 * air
        - 0.063 * step
        + 0.074 * wait
        - 0.05 * hit
        + 0.089 * lift
        + 0.089 * bend,
        0.021 * air
        - 0.038 * step
        - 0.101 * wait
        + 0.018 * hit
        + 0.154 * lift
        + 0.146 * bend,
        0,
    )
    target = target.lerp(P(0.322, 0.644, 1.357), strike)
    pole_q = (grip - heel).rotation_difference(target - tip)
    pos = tip + pole_q @ (grip - heel)
    # The frame rolls in the opposite hand. Its three unequal drops settle
    # separately, and all four plummets preserve their own attachment points.
    level = Q(
        R,
        0.039 * air
        + 0.231 * step
        + 0.124 * read
        + 0.176 * sound
        - 0.251 * wait
        - 0.413 * strike
        + 0.257 * hit
        + 0.143 * salute
        - 0.281 * rest,
    ) @ Q(
        F,
        0.049 * air
        - 0.134 * read
        + 0.171 * wait
        - 0.236 * strike
        + 0.218 * hit
        - 0.134 * lift
        - 0.242 * rest,
    )
    away = P(
        0.023 * air
        + 0.062 * step
        + 0.13 * read
        + 0.144 * sound
        - 0.067 * wait
        + 0.191 * strike
        - 0.058 * hit
        + 0.101 * salute
        + 0.06 * bend,
        0.016 * air
        + 0.104 * step
        + 0.079 * read
        + 0.118 * sound
        + 0.116 * wait
        - 0.236 * strike
        + 0.057 * hit
        + 0.177 * salute
        + 0.071 * bend,
        0.024 * air
        + 0.052 * step
        + 0.107 * read
        + 0.211 * sound
        - 0.102 * wait
        - 0.203 * strike
        - 0.078 * hit
        + 0.324 * salute
        + 0.174 * lift
        - 0.448 * bend,
    )
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        end = pos + pole_q @ (h - grip) if s > 0 else pivot + away + level @ (h - pivot)
        length = (a - k).length + (k - h).length - 0.004
        if s < 0 and (end - start).length > length:
            end = start + (end - start).normalized() * length
        top, bottom, extra = solve(a, k, h, start, end, P(0.481 * s, -0.271, -0.937))
        assert extra.length < 0.0002, (name, f, s, extra.length)
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        key(f"Hand.{s}", pole_q if s > 0 else level, end - h)
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    R,
                    (
                        0.021 * air
                        - 0.019 * wait
                        + 0.042 * strike
                        - 0.054 * hit
                        + 0.036 * recover
                        - 0.021 * lift
                        + 0.04 * rest
                    )
                    * (0.727 + 0.063 * j),
                ),
            )
    key("Staff")
    key("Frame")
    pendulum = Q(
        R,
        0.047 * air
        + 0.326 * walk * cos(phase)
        + 0.061 * sound
        - 0.243 * wait
        + 0.539 * strike
        - 0.664 * recoil
        + 0.156 * hit
        - 0.337 * recover
        + 0.212 * lift
        - 0.146 * rest,
    ) @ Q(
        F,
        0.042 * air
        - 0.136 * step
        - 0.178 * wait
        + 0.294 * strike
        - 0.237 * recoil
        + 0.201 * hit
        - 0.156 * lift
        + 0.339 * bend,
    )
    key("Plumb", pole_q.inverted() @ pendulum)
    for i in range(3):
        lag = i * 0.63
        gravity = Q(
            R,
            0.063 * idle * sin(phase + lag)
            + 0.277 * walk * cos(phase - lag)
            - 0.164 * read
            + 0.254 * sound
            + 0.106 * wait
            - 0.394 * strike
            + 0.144 * recoil
            - 0.228 * hit
            + 0.153 * recover
            + 0.176 * salute
            - 0.118 * rest,
        ) @ Q(
            F,
            0.036 * air
            - 0.109 * step
            - 0.101 * wait
            + 0.124 * strike
            - 0.112 * recoil
            + 0.098 * hit
            - 0.141 * lift
            + 0.128 * bend,
        )
        key(f"Weight.{i}", level.inverted() @ gravity)


bake(rig, tuple(counts.values()), pose)
