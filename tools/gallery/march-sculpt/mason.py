"""Cinder Mason, Origins. Blender -- model.glb, 24 fps."""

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
    "Origins",
    Path(__file__).resolve().parents[3] / "assets/characters/cinder-mason-v2.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Stone yard", bpy.data.armatures.new("Cinder Mason")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -14 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(303)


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
silver = material("Salt", (0.216, 0.202, 0.303))
white = material("Sclera", (0.349, 0.272, 0.214))
iris = material("Storm", (0.039, 0.042, 0.041))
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
hip = P(0, 0, 1.16)
chest = P(0, 0.004, 1.641)
neck = P(0, 0.004, 1.879)
skull = P(0, 0.043, 2.044)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.144, 0, 1.161)
    k = P(s * 0.193, 0.088 + 0.061 * s, 0.588)
    h = P(s * 0.237, -0.039 + 0.115 * s, 0.129)
    legs[s] = p, k, h
    for n, c in zip(("Leg", "Calf", "Boot"), legs[s]):
        bone_at(f"{n}.{s}", c)
    a = P(0.263 * s, -0.009, 1.733)
    k = P(0.368 * s, -0.019, 1.395)
    h = P(0.397 * s, 0.123, 1.073)
    arms[s] = a, k, h
    for n, c in zip(("Arm", "Forearm", "Hand"), arms[s]):
        bone_at(f"{n}.{s}", c)
    bone_at(f"Flap.{s}", P(0.196 * s, 0.077, 1.18), "Pelvis")
    bone_at(f"Skirt.{s}", P(0.203 * s, -0.068, 1.151), "Pelvis")
    for j in range(5):
        bone_at(
            f"Finger.{s}.{j}", h + P(-0.011 * s, 0.068 - 0.027 * j, -0.071), f"Hand.{s}"
        )
grip = arms[-1][2] + P(0, 0.033, -0.081)
bone_at("Mallet", grip, "Hand.-1")
bone_at("Bib", P(-0.028, 0.211, 1.189), "Pelvis")
bone_at("Twine", P(0.175, 0.162, 1.201), "Pelvis")
bone_at("Bag", P(-0.201, 0.064, 1.201), "Pelvis")
bone_at("Cloth", P(0.029, 0.154, 1.829), "Chest")
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")
black = material("Cowhide", (0.026, 0.02, 0.016))
ashhair = material("Dust", (0.105, 0.098, 0.089))
silverhair = material("Braid highlights", (0.213, 0.187, 0.169))
slate = material("Slate", (0.049, 0.046, 0.044))
wool = material("Sleeve", (0.039, 0.026, 0.025))
earth = material("Sienna", (0.26, 0.117, 0.049))
stone = material("Sand", (0.225, 0.155, 0.086))
for m in (slate, iron, smoke, pewter):
    m.metallic = 0.392
    m.roughness = 0.472


def gauss(a, c, r):
    return exp(-(((a - c) / r) ** 2))


basalt = material("Hammered basalt", (0.09, 0.074, 0.066))
pitting = material("Cinder", (0.019, 0.014, 0.012))
granite = material("Vein", (0.207, 0.181, 0.161))
braid = material("Hemp", (0.146, 0.081, 0.029))
for mat in (basalt, granite):
    mat.roughness = 0.428
    mat.metallic = 0.483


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
    boot = group(f"Boot.{s}")
    tube(
        lambda t: p.lerp(k, t),
        lambda t: 0.127 - 0.028 * t + 0.007 * sin(t * 39),
        thigh,
        painted,
        21,
        17,
        tex(607, 886, 47, 128),
    )

    def shin(t, v):
        a = tau * v
        r = 0.097 + 0.014 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(673 + 22 * cos(4 * a), 1114 + 158 * t),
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
            uv(679 + 24 * cos(tau * v), 1466 - 181 * t),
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
    # A raised toe welt with short stitches. Reinforced shin and ankle wraps.
    for j in range(17):
        p = foot(0.17, 0.514 + j * 0.028)[0]
        q = foot(0.17, 0.526 + j * 0.028)[0]
        bar(p, q, 0.0023, boot, thread, 1, 3)
    for j in range(5):
        t = 0.318 + 0.075 * j
        row = [foot(t, v)[0] for v in (0.648, 0.69, 0.734, 0.779, 0.811)]
        arc(row, 0.0052, boot, hide, 9, 4)
        for p in row[::4]:
            bead(p, 0.005, boot, bronze)
    for j in range(4):

        def wrap(t, v):
            a = tau * v
            u = 0.186 + 0.141 * j + 0.049 * sin(a) + 0.118 * t
            r = 0.111 - 0.005 * j + 0.004 * sin(a * 3 + t)
            return (
                k.lerp(h, u) + P(r * sin(a), r * cos(a), 0.01 * cos(a * 2)),
                calf,
                uv(672 + 24 * cos(a * 3), 1152 + 118 * u),
            )

        grid(5, 23, wrap, painted, True)
        for t in (0.04, 0.956):
            tube(lambda v: wrap(t, v)[0], 0.004, calf, hide, 23, 4)
        if j % 2 == 0:
            clasp(wrap(0.491, s * 0.218)[0], F * 0.025, R * 0.015, Z * 0.021, calf)
    # Fluted kneepad with a turned lower lip and side rivets.
    w = mix(f"Leg.{s}", f"Calf.{s}", 0.453)
    oval(k, R * 0.106, F * 0.106, Z * 0.109, painted, w, 17, 10, uv(607, 1053))

    def pad(t, v):
        a = (v - 0.5) * 2.666
        z, x, d = profile(
            [
                (-0.119, 0.053, 0.123),
                (-0.078, 0.094, 0.152),
                (0.012, 0.124, 0.16),
                (0.092, 0.111, 0.124),
                (0.124, 0.108, 0.086),
            ],
            t,
        )
        return (
            k
            + P(
                x * sin(a),
                d * cos(a) + 0.011 * cos(4 * a),
                z + 0.017 * abs(a) * cos(t * pi),
            ),
            w,
            uv(581 + 71 * v, 1072 - 58 * t),
        )

    grid(14, 19, pad, painted)
    for t in (0.011, 0.119, 0.883, 0.984):
        tube(lambda v: pad(t, v)[0], 0.005, w, smoke, 19, 5)
    for v in (0.008, 0.992):
        tube(lambda t: pad(t, v)[0], 0.0048, w, bronze, 13, 4)
        for j in range(3):
            bead(pad(0.172 + 0.324 * j, v)[0], 0.007, w, brass)


# Thick waist and trapezius.
def body(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.055, 0.236, 0.183, 0.001),
            (1.212, 0.225, 0.168, 0),
            (1.348, 0.217, 0.168, 0.007),
            (1.497, 0.254, 0.179, 0.014),
            (1.64, 0.289, 0.189, 0.028),
            (1.736, 0.308, 0.177, 0.019),
            (1.803, 0.212, 0.141, 0.017),
            (1.85, 0.123, 0.114, 0.009),
        ],
        t,
    )
    r = 0.007 * sin(7 * a + t * 14) + 0.003 * cos(8 * a - 22 * t)
    return (
        P((x + r) * sin(a), b + (d + r) * cos(a), z),
        mix("Pelvis", "Chest", ease((t - 0.053) / 0.634)),
        uv(519 + 49 * sin(a * 3), 571 - 216 * t),
    )


grid(25, 41, body, painted)
# Two front flaps and split coat tails. Weight the outer edges separately.
for s in sides:
    for j in range(2):
        w = group(f"{'Skirt' if j else 'Flap'}.{s}")

        def panel(t, v):
            a = s * ((1.336 + 1.87 * v) if j else (0.179 + 1.381 * v))
            r = 0.009 * sin(12 * a + t * 2) + 0.008 * cos(a * 6)
            p = P(
                (0.245 + 0.111 * t + r) * sin(a),
                (0.187 + 0.088 * t + r) * cos(a) - 0.017 * t,
                1.227 - (0.49 + 0.029 * j) * t + 0.021 * t * sin(a * 4),
            )
            return (
                p,
                mix("Pelvis", w[0][0], ease(t / 0.314)),
                uv(543 + 89 * v, 737 + 143 * t),
            )

        grid(14, 22, panel, painted, s > 0)
        for t in (0.949, 0.999):
            tube(lambda v: panel(t, v)[0], 0.004, w, black, 23, 5)
        for v in (0.011, 0.968):
            tube(
                lambda t: panel(t, v)[0],
                0.0045,
                lambda t: panel(t, v)[1],
                leather,
                16,
                4,
            )
            for i in range(5):
                bead(panel(0.331 + 0.139 * i, v)[0], 0.005, w, bronze)


def apron(t, v):
    a = (v - 0.5) * 1.308 - 0.144 + 0.103 * t
    x = 0.231 + 0.106 * t
    p = P(
        x * sin(a),
        (0.216 + 0.071 * t) * cos(a),
        1.251 - t * (0.453 + 0.063 * v) + 0.016 * sin(v * 4) * sin(t * pi),
    )
    return p, mix("Pelvis", "Bib", ease(t / 0.316)), uv(375 + 121 * v, 704 + 185 * t)


grid(19, 21, apron, painted, True)
for v in (0.002, 0.995):
    tube(lambda t: apron(t, v)[0], 0.005, lambda t: apron(t, v)[1], hide, 19, 5)
for i in range(29):
    p, w, _ = apron(0.959, i / 29)
    bar(p, apron(0.959, (i + 0.62) / 29)[0], 0.0021, w, thread, 1, 3)


def belt(t, v):
    a = tau * v
    return (
        P(0.267 * sin(a), 0.231 * cos(a), 1.166 + 0.079 * t + 0.018 * sin(2 * a)),
        pelvis,
        uv(399 + 36 * sin(a * 7), 667 - 52 * t),
    )


grid(5, 41, belt, painted)
for t in (0.013, 0.967):
    tube(lambda v: belt(t, v)[0], 0.006, pelvis, black, 39, 5)
clasp(P(-0.021, 0.239, 1.205), R * 0.052, F * 0.006, Z * 0.037, pelvis)
for i in range(1, 24):
    a = tau * i / 24
    p = belt(0.513, i / 24)[0]
    if i % 4 == 2:
        cube(
            p,
            (R * cos(a) - F * sin(a)) * 0.016,
            (R * sin(a) + F * cos(a)) * 0.016,
            Z * 0.049,
            pelvis,
            painted,
            (389, 591),
        )
    else:
        bead(p, 0.006, pelvis, smoke)
# Chalk purse, plumb and a loose bundle of mason's line.
w = group("Bag")
p = P(-0.238, 0.112, 1.135)
oval(p, R * 0.068, F * 0.089, Z * 0.091, painted, w, 17, 10, uv(603, 643))
for j in range(3):
    ring(p - Z * (0.041 * j - 0.053), R * 0.069, F * 0.089, 0.005, w, leather)
clasp(p + P(-0.068, 0, 0.025), F * 0.026, R * 0.004, Z * 0.016, w)
w = group("Twine")
p = P(0.177, 0.202, 1.185)
ring(p, R * 0.024, Z * 0.028, 0.006, w, bronze)
for i in range(6):

    def coil(t):
        a = tau * t
        return p + P(
            0.053 + 0.051 * sin(a) + 0.006 * cos(i * 4),
            0.027 + 0.011 * cos(a + 2 * i),
            -0.143 + 0.131 * cos(a) + 0.006 * sin(a * 5 + i),
        )

    tube(coil, 0.0058, w, braid if i % 3 else hide, 31, 5)
arc(
    [
        p,
        p + P(0.093, 0.037, -0.105),
        p + P(0.093, 0.028, -0.262),
        p + P(0.113, 0.029, -0.307),
    ],
    0.0061,
    w,
    braid,
)
bar(
    p + P(0.113, 0.029, -0.307),
    p + P(0.113, 0.029, -0.421),
    lambda t: 0.017 * (1.15 - t * t),
    w,
    granite,
    7,
    7,
)


# Sewn yoke follows the pectoral and shoulder blade surfaces all around.
def yoke(t, v):
    a = tau * v
    r = 0.026 + 0.003 * cos(9 * a)
    u = 0.314 + 0.602 * t + 0.046 * cos(a * 2)
    p, w, _ = body(u, v)
    return (
        p + P(r * sin(a), r * cos(a), 0.013 * t),
        w,
        uv(504 + 59 * sin(4 * a), 546 - 219 * t),
    )


grid(18, 41, yoke, painted)
for t in (0.002, 0.061, 0.866, 0.992):
    tube(lambda v: yoke(t, v)[0], 0.0048, lambda v: yoke(t, v)[1], black, 47, 5)
for v in (0.024, 0.063, 0.125, 0.36, 0.466, 0.534, 0.64, 0.875, 0.937, 0.976):
    tube(lambda t: yoke(t, v)[0], 0.0046, lambda t: yoke(t, v)[1], hide, 23, 4)
    for i in range(7):
        p, w, _ = yoke(0.061 + 0.14 * i, v)
        bead(p, 0.0047, w, bronze)
row = [
    P(-0.231, 0.156, 1.279),
    P(-0.106, 0.198, 1.437),
    P(0.066, 0.234, 1.637),
    P(0.175, 0.172, 1.747),
    P(0.197, 0.046, 1.827),
    P(0.147, -0.147, 1.749),
    P(0.038, -0.198, 1.588),
    P(-0.122, -0.175, 1.401),
    P(-0.221, -0.117, 1.221),
]


def strap(t, v):
    return (
        path(row, t) + (R - 0.454 * Z) * 0.079 * (v - 0.5),
        mix("Pelvis", "Chest", ease((min(t, 1 - t) + 0.008) / 0.249)),
        uv(481 + 22 * v, 522 - 178 * t),
    )


grid(27, 6, strap, painted)
for v in (0.002, 0.999):
    tube(lambda t: strap(t, v)[0], 0.0056, lambda t: strap(t, v)[1], hide, 29, 5)
for j in range(31):
    p, w, _ = strap(j / 31, 0.084)
    bead(p, 0.0042, w, brass)
clasp(P(0.019, 0.244, 1.589), P(0.034, 0, -0.027), F * 0.004, P(0.023, 0, 0.025), torso)
for i in range(4):
    w = group("Cloth") if i >= 2 else torso

    def collar(t, v):
        a = tau * v
        r = 0.114 + 0.02 * i + 0.008 * cos(7 * a + 2 * t)
        return (
            P(
                r * sin(a),
                r * cos(a) + 0.018,
                1.842
                - 0.024 * i
                + 0.052 * t
                - (0.038 + 0.018 * i) * cos(a + 0.217 * i)
                + 0.011 * sin(a * 5),
            ),
            w,
            uv(454 + 31 * cos(a * 3), 272 + 13 * i + 21 * t),
        )

    grid(7, 34, collar, painted)
    tube(lambda v: collar(0.011, v)[0], 0.009, w, black, 36, 5)


# Bias-cut inside of the collar carries the rolls at the back and sides.
def lining(t, v):
    a = tau * v
    r = 0.076 + 0.094 * t
    return (
        P(r * sin(a), r * cos(a) + 0.009, 1.872 - 0.115 * t - 0.041 * cos(a)),
        torso,
        uv(449 + 11 * sin(6 * a), 276 + 18 * t),
    )


grid(9, 28, lining, painted)
for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.103 - 0.011 * t + 0.008 * cos(t * 26),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.237)),
        painted,
        23,
        16,
        tex(656, 377, 32, 152),
    )
    oval(k, R * 0.099, F * 0.098, Z * 0.097, painted, low, 16, 11, uv(687, 529))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.091 - 0.032 * t + 0.008 * cos(46 * t),
        low,
        painted,
        23,
        16,
        tex(688, 554, 31, 91),
    )
    for j in range(4):

        def guard(t, v):
            r = 0.096 - 0.008 * j + 0.002 * cos(tau * t)
            return (
                k.lerp(h, 0.172 + 0.171 * j + 0.185 * t)
                + r * (x * cos(tau * v) + u * sin(tau * v)),
                low,
                uv(692 + 28 * v, 622 + 52 * t),
            )

        grid(6, 19, guard, painted, True)
        for t in (0.007, 0.971):
            tube(lambda v: guard(t, v)[0], 0.0048, low, hide, 19, 4)
        for i in range(9):
            bead(guard(0.021, i / 9)[0], 0.0051, low, bronze)
    oval(h - n * 0.033, x * 0.067, u * 0.066, n * 0.053, black, low, 15, 7)
    # Folded shoulder yoke overlapping the upper sleeve.
    for layer in range(2):

        def sleeve(t, v):
            b = tau * v
            r = 0.139 - 0.007 * layer + 0.006 * sin(5 * b + t * 16)
            p = a + P(
                s * (0.024 * t + 0.019 * layer) + r * sin(t * 1.51) * sin(b),
                r * sin(t * 1.51) * cos(b),
                0.097
                - 0.04 * layer
                - (0.148 + 0.013 * layer) * t * t
                - 0.023 * cos(b * 3) * t * t,
            )
            return p, high, uv(621 + 36 * sin(b * 2), 326 + 71 * t)

        grid(11, 22, sleeve, painted, True)
        for t in (0.889, 0.997):
            tube(lambda v: sleeve(t, v)[0], 0.0047, high, hide, 21, 4)
        for i in range(13):
            bead(sleeve(0.936, i / 13)[0], 0.005, high, bronze)
    # Welted gloves. The empty fingers open wider than the ones at the haft.
    palm = h + P(0.006 * s, 0.022, -0.054)
    oval(h, R * 0.056, F * 0.067, Z * 0.055, painted, hand, 15, 9, uv(717, 741))
    oval(palm, R * 0.052, F * 0.077, Z * 0.062, painted, hand, 17, 11, uv(706, 778))
    pivot = h + P(0, 0.033, -0.081)
    for j in range(5):
        w = group(f"Finger.{s}.{j}")
        if j == 0:
            row = [
                palm,
                pivot + P(-0.027 * s, 0.052, 0.057),
                pivot + P(-0.049 * s, 0.064, 0.019),
                pivot + P(-0.038 * s, 0.039, -0.017),
            ]
        else:
            y = 0.083 - 0.033 * j
            row = [
                palm + P(0.026 * s, y + 0.021, 0),
                pivot + P(0.042 * s, y, -0.014),
                pivot + P(0.023 * s, y, -0.041),
                pivot + P(-0.014 * s, y, -0.033),
            ]
            if s > 0:
                row[-2] = pivot + P(0.027, y, -0.066)
                row[-1] = pivot + P(-0.004, y, -0.081 + 0.012 * abs(j - 2))
        rad = 0.021 if j == 0 else 0.0179
        tube(
            lambda t: path(row, t),
            lambda t: rad * (1 - 0.131 * t + 0.071 * cos(pi * 5 * t)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.356)),
            painted,
            13,
            8,
            tex(692, 759, 22, 32),
        )
        oval(row[-1], R * rad * 0.891, F * rad * 0.89, Z * rad * 0.89, leather, w, 9, 6)
        for p, q in zip(row[1:3], row[2:]):
            seam(p, q - p, rad * 0.887, w, hide)
        if j > 0:
            arc(
                [
                    h + P(0.047 * s, 0.07 - 0.025 * j, 0.01),
                    palm + P(0.05 * s, y + 0.016, 0.002),
                    row[1],
                ],
                0.0021,
                hand,
                leather,
                7,
                4,
            )
# Square stoneworker's mallet. Angled at rest, mottled, and chipped along
# both cheeks. The thump and grip share one pivot on the glove.
w = group("Mallet")
D = F * cos(0.548) - Z * sin(0.548)
U = F * sin(0.548) + Z * cos(0.548)
block = grip + D * 0.321
tube(
    lambda t: grip + D * (-0.129 + 0.48 * t),
    lambda t: 0.022 + 0.003 * sin(t * 17),
    w,
    painted,
    14,
    11,
    tex(187, 853, 23, 57),
)
for j in range(8):
    seam(grip + D * (0.101 + 0.019 * j), D, 0.023, w, leather if j % 3 else bronze)
for j in (-0.13, -0.097, 0.249, 0.273):
    seam(grip + D * j, D, 0.026, w, bronze)
oval(grip - D * 0.13, R * 0.026, U * 0.026, D * 0.016, hide, w)
for s in sides:

    def head_block(t, v):
        r, x = profile(
            [
                (0.064, 0),
                (0.061, 0.048),
                (0.068, 0.062),
                (0.063, 0.079),
                (0.061, 0.113),
                (0.052, 0.129),
                (0.001, 0.129),
            ],
            t,
        )
        a = tau * v
        r /= (abs(sin(a)) ** 6 + abs(cos(a)) ** 6) ** (1 / 6)
        r += 0.002 * sin(13 * a + 5 * t)
        return (
            block + R * s * x + r * (D * sin(a) + U * cos(a)),
            w,
            uv(127 + 28 * sin(a * 3), 913 + 45 * t),
        )

    grid(13, 24, head_block, painted, s > 0)
    for t in (0.31, 0.781):
        tube(lambda v: head_block(t, v)[0], 0.0031, w, smoke, 23, 4)
    for i in range(36):
        p = head_block(rng.uniform(0.116, 0.794), rng.random())[0]
        bead(p, rng.uniform(0.0018, 0.0043), w, pitting if i % 3 else granite)
oval(block + D * 0.063, R * 0.028, U * 0.032, D * 0.008, basalt, w, 12, 6)


# Two diagonal cheek folds under a wide, shallow socket. The jaw keeps its
# breadth below the lip before turning sharply under the chin.
def portrait(x, y):
    return uv(390 + x * 0.4, 41 + y * 0.4)


sections = [
    (-0.145, 0.003, 0.063, 0.013, 0),
    (-0.141, 0.035, 0.073, 0.031, 0),
    (-0.134, 0.055, 0.047, 0.066, 0),
    (-0.122, 0.071, 0.035, 0.087, 0),
    (-0.109, 0.084, 0.019, 0.102, 0),
    (-0.099, 0.087, 0.012, 0.102, 0),
    (-0.09, 0.091, 0.004, 0.111, 0),
    (-0.083, 0.093, 0.001, 0.118, 0.002),
    (-0.073, 0.094, 0, 0.116, 0.008),
    (-0.057, 0.092, -0.004, 0.113, 0.021),
    (-0.047, 0.097, -0.005, 0.114, 0.032),
    (-0.042, 0.099, -0.005, 0.114, 0.032),
    (-0.036, 0.102, -0.006, 0.114, 0.033),
    (-0.03, 0.106, -0.006, 0.114, 0.032),
    (-0.015, 0.109, -0.008, 0.111, 0.026),
    (-0.006, 0.111, -0.009, 0.111, 0.023),
    (0.003, 0.111, -0.009, 0.114, 0.02),
    (0.014, 0.108, -0.011, 0.117, 0.016),
    (0.026, 0.105, -0.014, 0.119, 0.007),
    (0.041, 0.104, -0.012, 0.117, 0.003),
    (0.068, 0.104, -0.014, 0.114, 0),
    (0.091, 0.094, -0.017, 0.111, 0),
    (0.112, 0.073, -0.018, 0.091, 0),
    (0.127, 0.053, -0.02, 0.067, 0),
    (0.136, 0.004, -0.017, 0.006, 0),
]


def relief(x, z, bridge):
    u = abs(x)
    nose = bridge * exp(-((u / (0.018 + 0.004 * gauss(z, -0.04, 0.012))) ** 2.23))
    wing = 0.018 * gauss(z, -0.044, 0.009) * gauss(u, 0.016, 0.008)
    browbone = 0.012 * gauss(z, 0.017, 0.014) * gauss(u, 0.038, 0.039)
    orbit = -0.01 * gauss(u, 0.041, 0.024) * gauss(z, 0, 0.011)
    cheek = 0.008 * gauss(u, 0.071, 0.029) * gauss(z, -0.018, 0.019) - 0.004 * gauss(
        u, 0.061, 0.027
    ) * gauss(z, -0.056, 0.021)
    fold = (
        -0.004 * gauss(u, 0.021 - 0.514 * (z + 0.039), 0.004) * gauss(z, -0.068, 0.022)
    )
    furrow = -0.002 * gauss(u, 0.007, 0.003) * gauss(z, 0.018, 0.014)
    return nose + wing + browbone + orbit + cheek + fold + furrow


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    depth = b + d * cos(a) + max(0, cos(a)) * relief(x, z, bridge)
    sx = 209 - 1327 * abs(x) + 1139 * depth
    sy = 281 - 1643 * z
    blend = ease((0.678 - cos(a)) / 0.531)
    sx = (1 - blend) * sx + blend * (202 + 24 * cos(4 * a) + 67 * z)
    sy = (1 - blend) * sy + blend * (312 - 1347 * z + 6 * cos(4 * a))
    return (
        skull + P(x, depth, z),
        head,
        portrait(max(163, min(377, sx)), min(499, max(124, sy))),
    )


grid(77, 65, face_point, painted)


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
            (1.803, 0.093, 0.099, -0.004),
            (1.866, 0.091, 0.097, -0.003),
            (1.922, 0.077, 0.084, 0.006),
            (1.964, 0.071, 0.068, 0.009),
        ],
        t,
    )
    p = P(x * sin(a), d * cos(a) + b, z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.194) / 0.548)),
        uv(467 + 9 * sin(a * 3), 275 - 47 * t + 5 * sin(a)),
    )


grid(19, 29, throat, painted)
for s in sides:
    # Carved concha, tragus and rolled outer edge.
    c = skull + P(0.106 * s, -0.014, -0.022)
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
        return pinna(x, h + 0.191 * x, z), head, portrait(119 - x * 849, 344 - z * 1002)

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
        portrait(114, 381),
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
        portrait(127, 342),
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
            tex(436, 183, 4, 9),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.04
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
                + Z * (0.002 * cos(q) + (0.0071 if j == 1 else -0.0056) * sin(q))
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
                portrait(269 - 28 * cos(t * pi), 285 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.015 + 0.006 * sin(t * pi) - 0.004 * t, 0.001
        )

    tube(arch, lambda t: 0.0037 * (0.977 - 0.782 * t * t), head, brow, 22, 6)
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
    p = local(s * 0.013, -0.05, 0.0004)
    oval(p, R * 0.005, F * 0.0025, Z * 0.0016, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.035 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.038 * (2 * t - 1)
    return local(x, -0.084 + 0.0033 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0022)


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
            portrait(326 - 43 * cos(pi * t), 423 - j * 10 * v),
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

    wrinkle(0.018, -0.019, 0.045, 0.006, -0.0046, ridge, 0.00049)
    wrinkle(0.017, -0.013, 0.047, 0.006, -0.0059, ridge, 0.00063)
    wrinkle(0.003, 0.014, 0.002, 0.023, 0.002, ridge, 0.00051)
    wrinkle(0.026, -0.049, 0.018, -0.041, 0.001, ridge, 0.00079)
    wrinkle(0.013, -0.049, 0.008, 0.012, -0.002, ridge, 0.00081)
    wrinkle(0.038, -0.081, 0.003, -0.014, 0.001, crease, 0.00078)
    for j in range(3):
        wrinkle(0.004, 0.042 + 0.013 * j, 0.071, -0.004, 0.002, ridge, 0.00066)
    for j in range(3):
        wrinkle(0.059, -0.004, 0.029, -0.009 + j * 0.009, -0.0024, ridge, 0.00047)
# Salt-and-pepper stubble is sampled directly on the curved jaw.
for i in range(476):
    x = rng.uniform(-0.076, 0.076)
    z = rng.uniform(-0.133, -0.059)
    if abs(x) < 0.044 and -0.103 < z < -0.07 or abs(x) > 0.062 and z < -0.119:
        continue
    p = local(x, z, -0.001)
    bar(
        p,
        p + P(0.001, 0.0024, -0.0028),
        0.00059,
        head,
        ashhair if i % 5 else silverhair,
        1,
        3,
    )


# The close crop rolls into a tapered nape. The hairline varies with the
# dip just above the ear, independent of the portrait texture.
def cap(t, v):
    a = tau * (v - 0.5)
    stop = (
        0.782
        - 0.466 * cos(a)
        + 0.128 * gauss(abs(a), 1.232, 0.287)
        - 0.186 * gauss(abs(a), 1.657, 0.197)
        + 0.024 * cos(7 * a)
    )
    p = face_point(1 - min(0.746, 0.449 * stop) * t, v)[0]
    return (
        skull + (p - skull) * (1 + 0.025 * (1 - 0.792 * t**4)),
        head,
        portrait(181 + 32 * sin(a * 8), 108 + 16 * t + 7 * sin(a * 29)),
    )


grid(17, 43, cap, painted)
for i in range(1448):
    v = rng.uniform(0.001, 0.998)
    t = rng.uniform(0.144, 0.989)
    p = cap(t, v)[0]
    q = cap(t - 0.031, v + 0.001)[0] + (p - skull) * rng.uniform(0.005, 0.022)
    bar(
        p,
        q,
        rng.uniform(0.00048, 0.00112),
        head,
        rng.choice([ashhair, pitch, brow, slate, silverhair]),
        1,
        3,
    )
# Feather the cropped edge into the skin over the temple and nape.
for i in range(514):
    v = rng.uniform(0.001, 0.998)
    p = cap(0.942, v)[0]
    q = cap(1.009 + rng.uniform(0.001, 0.048), v + 0.001)[0]
    arc(
        [p, (p + q) * 0.5 + (q - skull) * 0.017, q],
        0.00063,
        head,
        rng.choice([ashhair, ridge, slate, ashhair]),
        3,
        3,
    )


# A continuous occipital roll descends into the neck under the crop.
def nape(t, v):
    a = (v - 0.5) * pi
    z, x, d, b = profile(
        [
            (1.848, 0.085, 0.089, 0.001),
            (1.909, 0.081, 0.087, 0.008),
            (1.944, 0.082, 0.087, 0.01),
            (1.968, 0.091, 0.092, 0.011),
            (1.993, 0.097, 0.091, 0.013),
            (2.02, 0.102, 0.084, 0.017),
        ],
        t,
    )
    p = P(
        x * sin(a) * (1 - 0.321 * sin(a) ** 8),
        b - d * cos(a) + 0.018 * sin(a) ** 6,
        z + 0.009 * t * cos(a),
    )
    return (
        p,
        mix("Chest", "Head", ease((t + 0.094) / 0.702)),
        portrait(197 + 15 * sin(5 * a), 453 - 94 * t),
    )


grid(16, 24, nape, painted, True)
ash.finish("Cinder Mason")
counts = dict(Idle=106, Move=42, Attack=72, Hit=24, Victory=90, Yield=74)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    check = beat("Idle", 0.131, 0.428, 0.612, 0.966)
    draw = cue(2, 15, 17, 33)
    hoist = cue(8, 29, 34, 43)
    fall = cue(31, 43, 45, 62)
    follow = cue(43, 49, 52, 69)
    stride = cue(24, 38, 54, 69)
    toe = cue(24, 31, 31, 38) + cue(54, 61, 61, 69)
    hit = beat("Hit", 0, 0.181, 0.237, 0.672)
    brace = beat("Hit", 0.148, 0.49, 0.574, 0.966)
    salute = beat("Victory", 0.027, 0.275, 0.741, 0.938)
    tap = beat("Victory", 0.272, 0.326, 0.359, 0.441) + beat(
        "Victory", 0.481, 0.542, 0.59, 0.717
    )
    bow = beat("Yield", 0.041, 0.596)
    lower = beat("Yield", 0.191, 0.934)
    key("Root")
    shift = P(
        0.036 * step
        - 0.076 * draw
        + 0.033 * hoist
        + 0.013 * fall
        + 0.038 * follow
        - 0.033 * hit
        + 0.07 * brace
        - 0.048 * bow,
        0.01 * air
        - 0.074 * draw
        + 0.037 * hoist
        + 0.152 * stride
        + 0.184 * fall
        + 0.049 * follow
        - 0.119 * hit
        - 0.091 * bow,
        -0.024
        + 0.016 * air
        - 0.017 * walk
        + 0.016 * walk * cos(phase * 2)
        - 0.091 * draw
        - 0.061 * stride
        - 0.144 * fall
        - 0.079 * follow
        - 0.078 * hit
        - 0.066 * brace
        - 0.392 * bow,
    )
    waist = Q(
        Z,
        0.116 * step
        - 0.199 * draw
        - 0.073 * hoist
        + 0.19 * fall
        + 0.131 * follow
        - 0.154 * hit
        - 0.084 * bow,
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.139 * step
            - 0.241 * draw
            - 0.361 * hoist
            + 0.361 * fall
            + 0.241 * follow
            - 0.257 * hit
            + 0.172 * brace
            - 0.184 * check
            - 0.148 * salute
            - 0.12 * lower,
        )
        @ Q(
            R,
            0.019 * air
            + 0.113 * check
            + 0.118 * draw
            - 0.153 * hoist
            + 0.59 * fall
            + 0.239 * follow
            - 0.184 * hit
            + 0.158 * brace
            - 0.067 * salute
            + 0.046 * tap
            + 0.291 * lower,
        )
        @ Q(
            F,
            0.028 * step
            + 0.107 * draw
            + 0.186 * hoist
            - 0.097 * fall
            - 0.049 * follow
            - 0.167 * hit
            - 0.139 * lower,
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.718) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.517
            - 0.461 * walk
            + 0.046 * air
            - 0.934 * check
            - 0.282 * draw
            - 0.119 * hoist
            - 0.841 * fall
            - 0.438 * follow
            - 0.387 * hit
            - 0.202 * brace
            - 0.302 * salute
            - 0.347 * lower,
        )
        @ Q(
            R,
            -0.071
            + 0.039 * air
            + 0.367 * check
            + 0.16 * draw
            + 0.184 * hoist
            - 0.262 * fall
            + 0.088 * follow
            - 0.043 * walk * cos(phase * 2)
            - 0.267 * hit
            + 0.204 * brace
            - 0.064 * salute
            + 0.137 * tap
            + 0.531 * lower,
        )
        @ Q(
            F,
            0.122 * check - 0.111 * hit + 0.12 * brace - 0.081 * salute - 0.105 * hoist,
        )
    )
    key("Head", nod, pivot - neck)
    key(
        "Cloth",
        Q(
            R,
            0.017 * air
            + 0.028 * step
            + 0.063 * hoist
            - 0.095 * fall
            + 0.061 * follow
            - 0.081 * hit
            + 0.077 * tap
            - 0.076 * lower,
        ),
    )
    key(
        "Twine",
        Q(
            F,
            0.041 * air
            + 0.129 * step
            - 0.131 * hoist
            - 0.243 * fall
            + 0.161 * follow
            - 0.184 * hit
            + 0.132 * salute
            - 0.296 * lower,
        )
        @ Q(
            R,
            -0.024
            - 0.161 * walk * cos(phase)
            - 0.145 * draw
            - 0.071 * hoist
            + 0.211 * fall
            - 0.271 * follow
            - 0.152 * brace
            - 0.198 * bow,
        ),
    )
    key(
        "Bag",
        Q(
            R,
            0.03 * air
            + 0.13 * step
            + 0.118 * draw
            - 0.081 * hoist
            - 0.152 * fall
            + 0.158 * hit
            + 0.102 * salute
            - 0.156 * lower,
        ),
    )
    key(
        "Bib",
        Q(
            R,
            -0.086
            - 0.191 * walk
            - 0.098 * draw
            - 0.151 * stride
            - 0.342 * fall
            + 0.074 * follow
            - 0.067 * hit
            - 0.479 * bow,
        )
        @ Q(
            F,
            0.027 * air
            - 0.129 * step
            + 0.134 * hoist
            - 0.144 * fall
            + 0.288 * hit
            + 0.146 * bow,
        ),
    )
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.578) / 0.422)
        lead = s > 0
        dest = h + P(
            0.012 * s * walk * sin(pi * lift) + 0.047 * lead * stride,
            walk * (0.193 - 0.386 * min(1, u / 0.578) + 0.386 * ease(lift))
            + 0.432 * stride * lead
            - 0.163 * bow
            + 0.146 * s * bow,
            0.109 * walk * sin(pi * lift) ** 2 + 0.093 * toe * lead,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.287 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        key(
            f"Skirt.{s}",
            Q(
                R,
                0.137 * walk * cos(phase) * s
                + 0.129 * draw
                - 0.091 * hoist
                + 0.286 * fall
                + 0.164 * follow
                + 0.144 * brace
                + 0.341 * bow,
            )
            @ Q(F, -s * (0.047 + 0.067 * stride + 0.157 * bow)),
        )
        key(
            f"Flap.{s}",
            Q(
                R,
                0.207 * walk * cos(phase) * s
                - 0.12 * draw
                - 0.211 * lead * stride
                - 0.348 * lead * fall
                - 0.139 * hit
                - 0.47 * bow,
            )
            @ Q(F, -s * (0.049 + 0.077 * step * s + 0.091 * stride + 0.112 * bow)),
        )
    # Bend the free arm into the chest, then throw it behind the advancing foot.
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        swing = Q(
            R,
            -0.056 * air
            - 0.211 * walk * s * cos(phase)
            + 0.068 * draw
            - 0.123 * hit
            - 0.233 * brace
            - 0.232 * lower,
        )
        if s < 0:
            swing = (
                Q(
                    F,
                    0.058
                    + 0.129 * check
                    + 0.184 * draw
                    + 0.233 * hoist
                    + 0.153 * hit
                    + 0.132 * lower,
                )
                @ Q(
                    R,
                    -0.642 * check
                    - 0.511 * draw
                    - 2.238 * hoist
                    - 1.328 * salute
                    + 0.11 * tap
                    - 0.301 * bow,
                )
                @ swing
            )
            shorten = (
                0.017
                + 0.139 * check
                + 0.086 * draw
                + 0.113 * hoist
                + 0.044 * hit
                + 0.241 * salute
                + 0.153 * bow
            )
        else:
            swing = (
                Q(
                    F,
                    -0.049
                    - 0.181 * draw
                    - 0.202 * hoist
                    - 0.352 * fall
                    - 0.119 * hit
                    - 0.159 * lower,
                )
                @ Q(
                    R,
                    -0.653 * draw
                    - 0.894 * hoist
                    + 0.748 * fall
                    + 0.275 * follow
                    - 0.287 * hit
                    - 1.183 * salute,
                )
                @ swing
            )
            shorten = (
                0.032
                + 0.123 * draw
                + 0.161 * hoist
                + 0.069 * hit
                + 0.308 * salute
                + 0.041 * bow
            )
        delta = swing @ (h - a)
        dest = start + turn @ (delta.normalized() * (delta.length - shorten))
        wrist = turn.slerp(Q(), 0.438) @ Q(
            R,
            0.094 * step * s
            + 0.079 * draw
            - 0.914 * hoist
            + 0.146 * follow
            + 0.24 * hit
            - 0.693 * salute
            - 0.126 * lower,
        )
        if s < 0:
            # The swing spans an arc reaching beyond the advancing boot.
            release = Q(R, -0.548)
            contact = P(0, 1.119, 0.912)
            dest = (
                dest.lerp(contact, fall)
                + Z * 0.201 * cue(33, 37, 37, 43)
                - Z * 0.173 * cue(43, 49, 50, 59)
            )
            wrist = wrist.slerp(release, fall)
        else:
            dest = dest.lerp(shoulder + turn @ P(0.083, 0.359, -0.014), salute)
            wrist = wrist @ Q(F, 0.746 * salute)
        top, bottom, extra = solve(a, k, h, start, dest, P(0.698 * s, -0.891, -0.411))
        # Clamp to the true two-link reach and seat the palm there.
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        key(f"Hand.{s}", wrist, start + top @ (k - a) + bottom @ (h - k) - h)
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    F,
                    s
                    * (
                        0.038 * air
                        + 0.047 * hoist
                        - 0.061 * fall
                        - 0.037 * hit
                        + 0.052 * salute
                        + 0.039 * lower
                        + (0.356 * salute - 0.267 * hoist if s > 0 else 0)
                    ),
                ),
            )
    key(
        "Mallet",
        Q(
            R,
            0.025 * air
            + 0.023 * step
            + 0.026 * draw
            - 0.024 * hoist
            + 0.017 * hit
            - 0.021 * salute,
        ),
    )


bake(rig, tuple(counts.values()), pose)
