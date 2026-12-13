"""Dessa Mirel, Ember Ledger. Blender -- model.glb, 24 fps."""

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
    "Ember Ledger",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/ember-ledger/dessa-mirel-v1.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Ledger", bpy.data.armatures.new("Weights and seals")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -19 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(281)


def uv(x, y):
    return x / 906, 1 - y / 1735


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
silver = material("Salt", (0.216, 0.202, 0.281))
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
neck = P(0, 0.012, 1.874)
skull = P(0, 0.029, 2.027)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.128, 0, 1.109)
    k = P(s * 0.178, 0.081 - 0.079 * s, 0.574)
    h = P(s * 0.221, -0.014 - 0.083 * s, 0.129)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.214 * s, -0.021, 1.726)
    k = P(-0.327, 0.043, 1.397) if s < 0 else P(0.345, 0.021, 1.412)
    h = P(-0.433, 0.358, 1.441) if s < 0 else P(0.152, 0.287, 1.274)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h)
    bone_at(f"Cape.{s}", P(0.195 * s, -0.063, 1.695))
    bone_at(f"Roll.{s}", P(s * 0.103, -0.038, 2.032), "Head")
    for j in range(5):
        base = (
            h + P((j - 2) * 0.028 - 0.049, 0.131, 0.019)
            if s < 0
            else h + P(-0.083, 0.062, -0.021 * j)
        )
        bone_at(f"Finger.{s}.{j}", base, f"Hand.{s}")
for i in range(10):
    a = i * tau / 10
    bone_at(f"Hem.{i}", P(0.329 * sin(a), 0.308 * cos(a), 0.396))
weight = arms[-1][2] + P(-0.043, 0.106, 0.076)
bone_at("Measure", weight, "Hand.-1")
bone_at("Imprint", weight)
for name, x, y, z in [
    ("Book", 0.172, 0.186, 1.196),
    ("Adjuster", -0.237, 0.151, 1.207),
    ("Keys", 0.039, 0.217, 1.189),
    ("Case", 0.284, 0.107, 1.144),
]:
    bone_at(name, P(x, y, z), "Pelvis")
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")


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
    tube(lambda t: p.lerp(k, t), lambda t: 0.117 - 0.036 * t, thigh, sable, 7, 11)

    def shin(t, v):
        a = tau * v
        r = 0.085 + 0.013 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(363 + 15 * cos(a * 4), 1342 + 182 * t),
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
            uv(602 + 29 * cos(tau * v), 1657 - 95 * t),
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


def body(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.104, 0.205, 0.159, 0.007),
            (1.265, 0.186, 0.149, 0.013),
            (1.379, 0.174, 0.143, 0.013),
            (1.527, 0.205, 0.179, 0.021),
            (1.606, 0.224, 0.19, 0.026),
            (1.691, 0.246, 0.157, 0.004),
            (1.745, 0.197, 0.143, -0.016),
            (1.795, 0.107, 0.097, -0.002),
        ],
        t,
    )
    r = 0.004 * sin(33 * t + 2 * a) + 0.004 * cos(6 * a + 9 * t)
    p = P((x + r) * sin(a), b + (d + r) * cos(a), z)
    return (
        p,
        mix("Pelvis", "Chest", ease((t - 0.07) / 0.613)),
        uv(391 + 43 * sin(a) + 7 * sin(9 * a), 627 - 221 * t),
    )


grid(26, 43, body, painted)
for s in sides:
    tube(lambda t: body(t, s * 0.019)[0], 0.004, lambda t: body(t, 0)[1], hide, 21, 5)
for j in range(5):
    p, w, _ = body(0.195 + j * 0.146, 0)
    oval(p + F * 0.008, R * 0.012, F * 0.009, Z * 0.012, brass, w, 10, 6)
    bar(p + P(-0.025, 0.004, 0), p + P(0.024, 0.004, 0.002), 0.004, w, leather, 1)


def collar(t, v):
    a = 0.164 + (tau - 0.328) * v
    return (
        P(
            (0.131 - 0.02 * t) * sin(a),
            (0.129 - 0.016 * t) * cos(a) - 0.016,
            1.722 + t * (0.171 - 0.063 * cos(a)),
        ),
        torso,
        uv(421 + 9 * cos(7 * a), 543 - 56 * t),
    )


grid(7, 29, collar, painted)
for t in (0.924, 1):
    tube(lambda v: collar(t, v)[0], 0.004, torso, leather, 29, 5)
for j in range(2):

    def belt(t, v):
        a = tau * v
        return (
            P(
                (0.209 - 0.014 * j) * sin(a),
                (0.171 - 0.009 * j) * cos(a) + 0.009,
                1.162 + 0.093 * j + 0.053 * t + 0.022 * (1 - j) * sin(a + 0.64),
            ),
            pelvis,
            uv(401 + 16 * cos(6 * a), 689 - 51 * j - 26 * t),
        )

    grid(4, 31, belt, painted)
    for t in (0, 1):
        tube(lambda v: belt(t, v)[0], 0.003, pelvis, hide, 32, 4)
    clasp(belt(0.5, -0.019)[0] + F * 0.012, R * 0.038, F * 0.002, Z * 0.026, pelvis)
    for i in range(21):
        p, w, _ = belt(0.5, 0.041 + i * 0.044)
        bead(p, 0.005, pelvis, bronze)
# Two split skirts. The wool lining extends below the worn red hide.
for layer in (0, 1):

    def fall(t, v):
        split = 0.016 + 0.244 * t**1.71 + 0.047 * layer
        a = split + (tau - 2 * split) * v
        r = 0.027 * layer + 0.014 * t * sin(19 * a + 3 * t) + 0.01 * cos(7 * a + t * 4)
        z = (
            1.193
            - (0.848 - 0.167 * layer) * t
            + 0.051 * t * t * sin(a * 2)
            + 0.009 * t**5 * sin(11 * a)
        )
        p = P(
            (0.194 + 0.161 * t + r) * sin(a),
            (0.164 + 0.138 * t + r) * cos(a) - 0.034 * t * t,
            z,
        )
        j = (a / tau % 1) * 10
        i = int(j)
        l = ease((t - 0.071) / 0.812)
        w = (
            (f"Hem.{i}", l * (i + 1 - j)),
            (f"Hem.{(i+1)%10}", l * (j - i)),
            ("Pelvis", 1 - l),
        )
        return (
            p,
            w,
            (
                uv(558 + 23 * sin(a) + 7 * cos(a * 4), 1004 + 208 * t)
                if layer
                else uv(439 + 12 * sin(a * 4), 932 + 268 * t)
            ),
        )

    grid(19, 55, fall, painted, True)
    for v in (0, 0.007, 0.274, 0.726, 0.993, 1):
        tube(
            lambda t: fall(t, v)[0],
            0.003,
            lambda t: fall(t, v)[1],
            hide if layer else pitch,
            18,
            5,
        )
    for t in (0.97, 1):
        tube(
            lambda v: fall(t, v)[0],
            0.003,
            lambda v: fall(t, v)[1],
            leather if layer else pitch,
            57,
            5,
        )
# Heavy black cape. Two breast brooches hold a double leather strap.
for s in sides:

    def cape(t, v):
        a = 0.52 + 2.622 * v + 1.144 * t * (1 - v) ** 1.16
        z, r, d, b = profile(
            [
                (1.814, 0.136, 0.129, 0),
                (1.787, 0.219, 0.173, -0.012),
                (1.731, 0.319, 0.217, -0.019),
                (1.626, 0.363, 0.228, -0.024),
                (1.523, 0.418, 0.264, -0.019),
                (1.357, 0.451, 0.284, -0.034),
                (1.147, 0.455, 0.256, -0.086),
                (0.897, 0.461, 0.238, -0.129),
                (0.749, 0.435, 0.21, -0.197),
            ],
            t,
        )
        f = 0.024 * sin(a * 16 + t * 7) * ease(t * 2.4)
        p = P(
            s * (r + f) * sin(a),
            b + (d + f) * cos(a),
            z
            + 0.117 * t * t * (1 - v)
            + t**3 * (0.036 * sin(12 * v) + 0.017 * cos(15 * a)),
        )
        return (
            p,
            mix("Chest", f"Cape.{s}", ease((t - 0.24) / 0.52)),
            uv(579 + 27 * sin(12 * a), 343 + 46 * t),
        )

    grid(22, 36, cape, painted, s > 0)
    for v in (0.006, 0.027, 0.681):
        tube(lambda t: cape(t, v)[0], 0.0036, lambda t: cape(t, v)[1], sable, 24, 4)
    for t in (0.956, 0.998):
        tube(lambda v: cape(t, v)[0], 0.003, lambda v: cape(t, v)[1], ashcloth, 38, 4)
    for j in range(29):
        p, w, _ = cape(0.962, 0.017 + j * 0.034)
        q = cape(0.962, 0.034 + j * 0.034)[0]
        bar(p, q, 0.0016, w, thread, 1, 4)
    c = P(0.137 * s, 0.187, 1.714)
    oval(c, R * 0.031, F * 0.013, Z * 0.032, smoke, torso, 17, 9)
    bar(c, c - F * 0.092, 0.014, torso, bronze)
    for r in (0.031, 0.024, 0.009):
        ring(c + 0.014 * F, R * r, Z * r, 0.0026, torso, brass)
    for i in range(8):
        a = i * tau / 8
        p = c + F * 0.014 + (0.019 * R * cos(a) + 0.019 * Z * sin(a))
        bar(c + F * 0.014, p, 0.0027, torso, brass)
        bead(p, 0.0036, torso, gold)
    bead(c + F * 0.017, 0.007, torso, leather)
for j in sides:
    arc(
        [
            P(-0.128, 0.185, 1.714 + 0.006 * j),
            P(0, 0.207, 1.702 + 0.006 * j),
            P(0.128, 0.185, 1.714 + 0.006 * j),
        ],
        0.0057,
        torso,
        leather,
        15,
        6,
    )
# The ledger hangs on a pair of hinge loops, separate from the steel case.
book = group("Book")
cen = P(0.193, 0.249, 1.008)
cube(cen, R * 0.089, F * 0.032, Z * 0.149, book, ashcloth)
for s in sides:
    cube(
        cen + F * 0.037 * s, R * 0.096, F * 0.007, Z * 0.153, book, painted, (493, 772)
    )
    for j in sides:
        p = cen + P(0.083 * s, 0.046, 0.14 * j)
        cube(p, R * 0.012, F * 0.002, Z * 0.011, book, smoke)
        bead(p + F * 0.004, 0.006, book, brass)
    p = cen + P(0.076 * s, 0, 0.148)
    ring(p, R * 0.011, Z * 0.023, 0.003, book, brass)
    bar(p, P(0.159 + 0.061 * s, 0.113, 1.209), 0.01, book, hide)
bar(cen + P(-0.093, 0.032, -0.149), cen + P(-0.093, 0.032, 0.149), 0.009, book, hide)
seal = cen + P(-0.043, 0.052, -0.186)
bar(seal, cen + P(-0.047, 0.049, -0.116), 0.01, book, hide)
oval(seal, R * 0.032, F * 0.009, Z * 0.03, clay, book, 17, 9)
ring(seal + F * 0.007, R * 0.027, Z * 0.026, 0.004, book, leather)
for s in sides:
    bar(
        seal + P(-0.014 * s, 0.009, -0.013),
        seal + P(0.014 * s, 0.009, 0.013),
        0.003,
        book,
        copper,
    )
    arc(
        [
            seal,
            seal + P(0.012 * s, -0.003, -0.04),
            seal + P(0.03 * s, 0.007, -0.09),
            seal + P(0.037 * s, -0.007, -0.165),
        ],
        0.009,
        book,
        hide,
    )
case = group("Case")
a = P(0.277, 0.117, 1.167)
b = P(0.337, 0.149, 0.894)
bar(a, b, 0.042, case, smoke, 7, 14)
for i in range(10):
    p = a.lerp(b, 0.163 + i * 0.089)
    ring(p, R * 0.043, F * 0.043, 0.005, case, bronze, 13, 4)
adj = group("Adjuster")
for i in range(4):
    p = P(-0.198 + i * 0.027, 0.183 + 0.017 * i, 1.139)
    q = p + P(-0.059, 0.021, -0.298)
    bar(p, q, 0.009, adj, bronze)
    for t in (0, 0.282, 0.75, 1):
        b = p.lerp(q, t)
        bead(b, 0.011, adj, brass)
        if i < 3:
            bar(b, b + P(0.027, 0.017, 0), 0.004, adj, brass)
    bar(p, p + P(0.031, -0.061, 0.068), 0.009, adj, leather)
keys = group("Keys")
for i in range(6):
    p = P(0.026, 0.249, 1.101 + i * 0.016)
    ring(p, (R if i % 2 else F) * 0.009, Z * 0.014, 0.0027, keys, brass, 11, 4)
for i in range(5):
    p = P(-0.011 + 0.019 * i, 0.254 + 0.009 * sin(i * 4), 1.071 + 0.007 * cos(i))
    q = p + P((i - 2) * 0.01, 0.021, -0.132 - 0.031 * sin(i * 4))
    ring(p, R * 0.02, Z * 0.021, 0.0039, keys, brass, 14, 5)
    bar(p - Z * 0.018, q, 0.0061, keys, brass)
    for j in range(2):
        b = q + Z * (0.013 * j)
        bar(b, b + P(0.009, 0.011, 0), 0.0058, keys, brass)


def patch_skin(c, x, y, z, w, n=14, m=9):
    def at(t, v):
        a = tau * v
        return (
            c + sin(t * pi) * (x * cos(a) + y * sin(a)) - z * cos(t * pi),
            w,
            uv(484 + 6 * sin(a), 656 + 12 * t),
        )

    grid(m, n, at, painted, x.cross(y).dot(z) < 0)


for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.09 - 0.021 * t + 0.008 * sin(t * 38),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.193)),
        painted,
        22,
        16,
        tex(628, 504, 37, 66),
    )
    oval(k, R * 0.074, F * 0.074, Z * 0.077, painted, low, 14, 9, uv(637, 557))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.068 + 0.013 * sin(t * pi) - 0.024 * t + 0.007 * cos(t * 41),
        low,
        painted,
        19,
        15,
        tex(625, 507, 34, 61),
    )

    def cuff(t, v):
        r = 0.078 - 0.018 * t
        a = tau * v
        return (
            k.lerp(h, 0.289 + t * 0.624) + r * (cos(a) * x + sin(a) * u),
            low,
            uv(589 + 32 * cos(4 * a), 587 + 37 * t),
        )

    grid(7, 19, cuff, painted, True)
    for t in (0, 0.047, 0.864, 0.996):
        tube(lambda v: cuff(t, v)[0], 0.004, low, bronze if t == 0.047 else hide, 17, 5)
    for i in range(7):
        for t in (0.094, 0.819):
            bead(cuff(t, i / 7)[0], 0.005, low, brass)
    patch_skin(h, R * 0.041, F * 0.044, Z * 0.038, hand, 13, 8)
    if s < 0:
        palm = weight - Z * 0.061
        patch_skin(palm, R * 0.061, F * 0.055, Z * 0.023, hand, 15, 9)
        bar(palm, h, 0.037, hand, skin, 5, 9)
    else:
        palm = h + P(-0.054, 0.034, -0.018)
        patch_skin(
            palm,
            P(-0.069, 0.033, -0.018),
            P(0.021, 0.021, -0.048),
            P(0.009, 0.026, 0.017),
            hand,
            15,
            9,
        )
    for j in range(5):
        digit = group(f"Finger.{s}.{j}")
        if s < 0:
            x0 = (j - 2.48) * 0.026
            if j == 0:
                row = [
                    P(0.038, -0.026, -0.049),
                    P(0.056, -0.013, -0.016),
                    P(0.052, 0.011, 0.001),
                    P(0.041, 0.023, 0.017),
                ]
            else:
                y = 0.053 - 0.008 * abs(j - 2.4)
                z = 0.013 if j in (2, 3) else 0.003
                row = [
                    P(x0, 0.028, -0.054),
                    P(x0 * 1.15, y, -0.039),
                    P(x0 * 1.29, y + 0.003, -0.014),
                    P(x0 * 1.23, y - 0.006, z),
                ]
            row = [weight + p for p in row]
        else:
            z = 0.043 - 0.022 * j
            if j == 0:
                row = [
                    P(0.037, 0, 0.013),
                    P(0.008, 0.018, 0.043),
                    P(-0.019, 0.033, 0.049),
                    P(-0.031, 0.038, 0.034),
                ]
            else:
                row = [
                    P(-0.024, 0.011, z),
                    P(-0.053, 0.027, z - 0.009),
                    P(-0.061, 0.011, z - 0.022),
                    P(-0.047, -0.008, z - 0.027),
                ]
            row = [palm + p for p in row]
        tube(
            lambda t: path(row, t),
            lambda t: 0.013 * (1 - 0.289 * t + 0.062 * sin(5 * t * pi)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.389)),
            painted,
            11,
            8,
            tex(487, 644, 11, 18),
        )
        patch_skin(row[-1], R * 0.009, F * 0.011, Z * 0.011, digit, 9, 6)
        if s < 0:
            oval(
                row[-1] + F * 0.008, R * 0.005, F * 0.002, Z * 0.006, white, digit, 8, 5
            )
        if j == 3:
            q = (row[1] - row[0]).normalized()
            b = q.orthogonal().normalized() * 0.014
            ring(row[1], b, q.cross(b), 0.0027, digit, gold, 11, 4)


# The stoppered weight remains in the palm, its stamp falls to the floor.
def measure(t, v):
    a = tau * v
    z, r = profile(
        [
            (-0.041, 0.001),
            (-0.041, 0.037),
            (-0.036, 0.042),
            (0.021, 0.041),
            (0.026, 0.037),
            (0.026, 0.013),
            (0.038, 0.014),
            (0.043, 0.022),
            (0.052, 0.019),
            (0.058, 0.006),
        ],
        t,
    )
    return (
        weight + P(r * cos(a), -r * sin(a), z),
        group("Measure"),
        uv(148 + 11 * cos(a), 593 - 55 * t),
    )


grid(19, 24, measure, painted)
for t in (0.209, 0.41, 0.671, 0.808):
    tube(lambda v: measure(t, v)[0], 0.0025, group("Measure"), brass, 21, 5)
stamp = group("Imprint")
for r in (0.011, 0.014):
    ring(weight, R * r, F * r, 0.00054, stamp, fire, 38, 5)
for i in range(8):
    a = tau * i / 8
    d = R * cos(a) + F * sin(a)
    bar(weight + d * 0.003, weight + d * 0.013, 0.00043, stamp, fire)
    bead(weight + d * 0.008, 0.0011, stamp, fire)
ring(weight, R * 0.003, F * 0.003, 0.00043, stamp, fire)


# Measured facial landmarks from the 2x detail of the portrait.
def portrait(x, y):
    return uv(300 + x / 2, 30 + y / 2)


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
    (-0.073, 0.085, 0.005, 0.107, 0.005),
    (-0.061, 0.093, 0.003, 0.104, 0.011),
    (-0.048, 0.096, 0.001, 0.102, 0.03),
    (-0.039, 0.099, 0, 0.102, 0.033),
    (-0.032, 0.101, -0.002, 0.104, 0.031),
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
    wing = 0.016 * gauss(z, -0.044, 0.008) * gauss(u, 0.016, 0.008)
    browbone = 0.004 * gauss(z, 0.023, 0.014) * gauss(u, 0.039, 0.029)
    orbit = -0.007 * gauss(u, 0.04, 0.021) * gauss(z, 0, 0.016)
    cheek = 0.006 * gauss(u, 0.062, 0.027) * gauss(z, -0.025, 0.016)
    gaunt = -0.004 * gauss(u, 0.063, 0.019) * gauss(z, -0.065, 0.031)
    lipline = 0.003 * gauss(z, -0.087, 0.012) * gauss(u, 0, 0.038)
    philtrum = 0.003 * gauss(u, 0.006, 0.004) * gauss(z, -0.071, 0.013)
    return nose + wing + orbit + browbone + cheek + gaunt + lipline + philtrum


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    part = max(0, cos(a))
    depth = b + d * cos(a) + part * relief(x, z, bridge)
    # Register the portrait against both orbital centers and the tip of the nose.
    sx = 309 - 1181 * abs(x) + 646 * depth
    blend = ease((0.709 - part) / 0.39)
    sx = (1 - blend) * sx + blend * ((277 - 11 * sin(abs(a) * 2.5) + 69 * z))
    sy = (311 - 1362 * z - 7 * sin(a)) * (1 - blend) + blend * (
        356 - 276 * z + 6 * cos(a * 6)
    )
    return (
        skull + P(x, depth, z),
        head,
        portrait(min(441, max(217, sx)), max(126, min(475, sy))),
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
        uv(441 + 9 * sin(a * 3), 319 - 49 * t + 5 * sin(a)),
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
        return pinna(x, h + 0.191 * x, z), head, portrait(268 - x * 665, 388 - z * 624)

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
        portrait(266, 393),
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
        portrait(259, 391),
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
            tex(434, 218, 4, 9),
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
                portrait(322 - 28 * cos(t * pi), 311 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.016 + 0.005 * sin(t * pi) - 0.002 * t, 0.001
        )

    tube(arch, lambda t: 0.0029 * (0.977 - 0.782 * t * t), head, brow, 22, 6)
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
    p = local(s * 0.012, -0.043, 0.001)
    oval(p, R * 0.006, F * 0.0026, Z * 0.0025, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.035 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.036 * (2 * t - 1)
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
            portrait(381 - 43 * cos(pi * t), 420 - j * 10 * v),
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


# Dark auburn hair pinned in deep side rolls and gathered at the nape.
def hair(t, v):
    a = tau * v
    u = t * (
        1.021
        + 0.91 * (1 - cos(a))
        - 0.54 * gauss(cos(a), -0.136, 0.398)
        + 0.061 * sin(8 * a)
        + 0.058 * sin(a * 3)
    )
    r = 1 + 0.014 * sin(22 * a + u * 3)
    p = skull + P(
        0.118 * sin(u) * sin(a) * r, 0.137 * sin(u) * cos(a) * r - 0.016, 0.151 * cos(u)
    )
    return p, head, uv(407 + 11 * cos(9 * a) + 3 * sin(3 * u), 116 + 33 * t)


grid(19, 46, hair, painted, True)


def tress(row, w, r, m):
    tube(
        lambda t: path(row, t),
        lambda t: r * (0.027 + 0.973 * sin(pi * t) ** 0.54),
        w,
        m,
        len(row) + 5,
        5 if r > 0.005 else 4,
        tex(408, 110, 17, 49),
    )


for s in sides:

    def bind(t):
        return mix("Head", f"Roll.{s}", ease((t - 0.353) / 0.44))

    for j in range(13):
        v = j / 12
        points = [
            P(0.031, 0.075 - 0.124 * v, 0.128 + 0.017 * sin(v * pi)),
            P(0.029 + s * 0.06, 0.088 - 0.178 * v, 0.103 + 0.017 * v),
            P(0.103 * s, 0.064 - 0.147 * v, 0.069 + 0.029 * v),
            P(0.119 * s, 0.013 - 0.117 * v, 0.042 + 0.03 * v),
            P(0.108 * s, -0.056 - 0.046 * v, 0.023 + 0.025 * v),
            P(0.119 * s, -0.092 - 0.031 * v, -0.012 + 0.03 * v),
            P(0.086 * s, -0.119 - 0.019 * v, -0.044 + 0.03 * v),
            P(0.042 * s, -0.127, -0.094),
        ]
        if s < 0:
            points[1:4] = [
                P(-0.016, 0.108 - 0.184 * v, 0.108 + 0.021 * v),
                P(-0.071, 0.093 - 0.159 * v, 0.064 + 0.041 * v),
                P(-0.104, 0.055 - 0.121 * v, 0.033 + 0.053 * v),
            ]
        points = [
            skull
            + p
            + P(
                0.004 * sin(j * 4 + i),
                0.005 * cos(i * 3 + j),
                0.004 * sin(i * 9 + j * 2),
            )
            for i, p in enumerate(points)
        ]
        tress(points, bind, 0.014 if j % 4 else 0.017, painted)
        for i in range(2):

            def fly(t):
                a = 24 * t + i + j * 0.39
                return path(points, t) + P(
                    0.006 * s + 0.005 * sin(a),
                    0.009 * cos(a * 1.278),
                    0.005 * sin(a) + 0.006,
                )

            tube(
                fly,
                lambda t: (0.0021 if i == 1 else 0.0012) * (0.06 + 0.94 * sin(pi * t)),
                bind,
                painted if i == 1 else brow,
                21,
                4,
                tex(382, 121, 14, 36),
            )
    # A few stray curls follow the cheek.
    for j in range(10):
        u = j / 9
        row = [
            P(0.103 * s, 0.036, 0.073),
            P(0.102 * s, 0.033, 0.026),
            P(0.115 * s, 0.052 - 0.019 * u, 0.002),
            P(0.114 * s, 0.03 - 0.021 * u, -0.028),
            P(0.108 * s, 0.024, -0.052),
            P(0.129 * s, 0.026, -0.071),
        ]
        tress(
            [
                skull
                + p
                + P(
                    0.012 * sin(i * 3 + j),
                    0.006 * cos(i * 7 + j),
                    0.006 * sin(i + j * 0.82),
                )
                for i, p in enumerate(row)
            ],
            bind,
            0.002 if j else 0.004,
            brow if j % 3 else painted,
        )
# Raised asymmetrical part. The right half is tucked beneath a scored comb.
for j in range(15):
    u = j / 14
    row = [
        P(0.051, 0.067, 0.093),
        P(0.035, 0.094, 0.108),
        P(0.016, 0.106, 0.109),
        P(-0.019, 0.104, 0.083),
        P(-0.06, 0.103, 0.043),
        P(-0.088, 0.084, 0.027),
        P(-0.105, 0.047, 0.031),
        P(-0.119, 0.026, 0.038),
    ]
    row = [
        skull
        + p
        + P(
            -0.018 * u + 0.006 * sin(i * 2 + j * 0.34),
            0.009 * cos(i * 3 + j * 0.87),
            0.027 * u + 0.009 * cos(i * 5 + j * 0.543),
        )
        for i, p in enumerate(row)
    ]
    tress(row, head, 0.005 if j % 4 == 0 else 0.002, painted if j % 4 == 0 else cone)
bun = skull + P(-0.015, -0.124, -0.031)
oval(bun, R * 0.091, F * 0.072, Z * 0.078, painted, head, 23, 17, uv(401, 144))
for i in range(17):
    a = i * tau / 17

    def plait(t):
        d = t * pi
        return bun + P(
            0.093 * cos(d),
            0.074 * sin(a + d) * sin(d),
            0.082 * cos(a + d) * sin(d) + 0.004 * sin(i + 3 * d),
        )

    tube(
        plait,
        lambda t: 0.014 * (0.082 + 0.918 * sin(t * pi)),
        head,
        painted,
        14,
        5,
        tex(393, 133, 15, 47),
    )
    tube(lambda t: bun + (plait(t) - bun) * 1.151, 0.0014, head, brow, 16, 4)
for i in range(6):
    p = bun + P(-0.03 + i * 0.014, -0.078, 0.007)
    bar(p, p + P(0, 0.052, 0.058 + 0.02 * sin(pi * i / 5)), 0.0032, head, brass)
    bead(p, 0.005, head, copper)
for j in range(9):
    row = [
        skull + p
        for p in [
            P(-0.071, 0.015, 0.097),
            P(-0.061, -0.097, 0.047),
            P(-0.063, -0.17, 0.019),
            P(-0.071, -0.191, -0.034),
            P(-0.013, -0.214, -0.073),
            P(0.072, -0.166, -0.064),
            P(0.059, -0.124, -0.014),
        ]
    ]
    tress(
        [
            p
            + P(
                0.016 * cos(i + j * 0.462),
                0.009 * sin(i * 4 + j * 0.3),
                0.025 * cos(i * 5 + j * 0.327),
            )
            for i, p in enumerate(row)
        ],
        head,
        0.009 if j % 4 == 0 else 0.003,
        painted,
    )
for j in range(19):
    a = (j - 9) * 0.139
    row = []
    for i in range(10):
        b = i * 0.212 - 0.322
        row.append(
            skull
            + P(
                0.114 * sin(a) * (0.672 + 0.328 * sin(b + 0.266)) + 0.027 * cos(b + 1),
                -0.014 - 0.138 * sin(b) * cos(a * 0.814),
                0.157 * cos(b) * cos(a * 0.612) + 0.007 * sin(3 * i + j * 0.404),
            )
        )
    tress(row, head, 0.018, painted)
    tress(
        [
            p + P(0.005 * cos(i + j), -0.017 * sin(i * 0.211), 0.017 * cos(i * 0.211))
            for i, p in enumerate(row)
        ],
        head,
        0.002,
        brow,
    )
for j in range(13):
    u = j / 12
    row = [
        P(-0.112, 0.026, 0.049),
        P(-0.097, -0.052, 0.068),
        P(-0.052, -0.109, 0.077),
        P(-0.002, -0.13, 0.061),
        P(0.059, -0.113, 0.037),
        P(0.105, -0.069, 0.013),
    ]
    tress(
        [
            skull
            + p
            + P(
                0.007 * sin(j + i),
                0.009 * cos(i * 4 + j * 0.43),
                0.047 * (u - 0.5) + 0.007 * sin(i * 3 + j * 0.357),
            )
            for i, p in enumerate(row)
        ],
        head,
        0.01 if j % 4 == 0 else 0.003,
        painted,
    )
for j in range(7):
    u = j / 6
    row = [
        P(0.028, 0.068, 0.126),
        P(-0.021, 0.093, 0.115),
        P(-0.061, 0.086, 0.093),
        P(-0.087, 0.071, 0.065),
        P(-0.112, 0.047, 0.052),
        P(-0.111, -0.011, 0.039),
    ]
    tress(
        [
            skull + p + P(-0.005 * u, 0.014 * u, 0.012 * u + 0.004 * sin(i * 3 + j))
            for i, p in enumerate(row)
        ],
        head,
        0.007 if j % 3 == 0 else 0.002,
        painted,
    )
ash.finish("Dessa Mirel")
counts = dict(Idle=112, Move=42, Attack=76, Hit=24, Victory=86, Yield=72)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    check = beat("Idle", 0.191, 0.373, 0.523, 0.828)
    weigh = cue(3, 22, 28, 39)
    raise_arm = cue(18, 32, 36, 44)
    extend = cue(29, 44, 52, 69)
    plunge = cue(38, 48, 51, 73)
    follow = cue(46, 55, 62, 76)
    hit = beat("Hit", 0, 0.208, 0.257, 0.684)
    recover = beat("Hit", 0.222, 0.521, 0.614, 0.986)
    salute = beat("Victory", 0.061, 0.408, 0.616, 0.922)
    lift = beat("Victory", 0.278, 0.564, 0.69, 0.989)
    bend = beat("Yield", 0.036, 0.576)
    finish = beat("Yield", 0.37, 0.987)
    key("Root")
    shift = P(
        0.037 * step + 0.044 * weigh - 0.084 * plunge + 0.057 * hit - 0.049 * bend,
        0.011 * air - 0.049 * weigh + 0.104 * plunge - 0.071 * hit - 0.151 * bend,
        -0.016
        + 0.014 * air
        - 0.016 * walk
        + 0.016 * walk * cos(phase * 2)
        - 0.043 * weigh
        - 0.107 * plunge
        - 0.084 * hit
        - 0.317 * bend,
    )
    waist = Q(
        Z, 0.111 * step + 0.122 * weigh - 0.146 * extend + 0.094 * hit - 0.219 * bend
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.147 * step
            + 0.267 * weigh
            - 0.431 * extend
            + 0.176 * follow
            + 0.324 * hit
            - 0.191 * recover
            - 0.147 * check
            - 0.21 * salute
            + 0.174 * finish,
        )
        @ Q(
            R,
            0.032 * air
            + 0.083 * check
            - 0.091 * raise_arm
            + 0.251 * plunge
            - 0.156 * hit
            + 0.121 * recover
            - 0.079 * lift
            + 0.451 * finish,
        )
        @ Q(
            F,
            0.035 * step + 0.04 * weigh - 0.129 * plunge + 0.13 * hit + 0.119 * finish,
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.73) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.632
            - 0.596 * (walk + weigh + extend + salute + hit + bend)
            - 0.913 * check
            + 0.084 * air
            - 0.241 * weigh
            + 0.249 * extend
            - 0.39 * lift
            - 0.154 * recover,
        )
        @ Q(
            R,
            -0.047
            + 0.028 * air
            + 0.419 * check
            + 0.34 * weigh
            - 0.276 * raise_arm
            + 0.161 * plunge
            - 0.047 * walk * cos(phase * 2)
            - 0.131 * hit
            - 0.211 * lift
            + 0.409 * finish,
        )
        @ Q(F, 0.09 * check - 0.169 * hit + 0.14 * recover - 0.12 * salute)
    )
    key("Head", nod, pivot - neck)
    for s in sides:
        key(
            f"Roll.{s}",
            Q(
                F,
                0.039 * air
                + 0.062 * step
                + 0.094 * weigh
                - 0.157 * plunge
                + 0.173 * hit
                - 0.093 * recover,
            )
            @ Q(R, 0.078 * step + 0.139 * hit - 0.094 * plunge + 0.066 * finish),
        )
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift_phase = max(0, (u - 0.572) / 0.428)
        dest = h + P(
            0.014 * s * walk * sin(pi * lift_phase),
            walk * (0.182 - 0.364 * min(1, u / 0.572) + 0.364 * ease(lift_phase))
            - 0.17 * bend
            - 0.101 * s * bend,
            0.114 * walk * sin(pi * lift_phase) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.29 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        mount = P(s * 0.195, -0.063, 1.695)
        key(
            f"Cape.{s}",
            Q(
                R,
                0.021 * air
                - 0.139 * walk
                - 0.054 * step * s
                - 0.237 * extend
                + 0.147 * hit
                - 0.112 * salute
                - 0.079 * finish,
            )
            @ Q(
                F,
                s
                * (
                    -0.093 * walk
                    - 0.096 * raise_arm
                    - 0.031 * plunge
                    + 0.046 * hit
                    - 0.141 * lift
                    - 0.114 * bend
                ),
            )
            @ Q(Z, 0.056 * air - 0.162 * step - 0.146 * extend + 0.126 * recover),
            shoulder + turn @ (mount - chest) - mount,
        )
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.014 * idle * sin(phase + a)
            + 0.049 * walk * sin(phase - a)
            + 0.101 * plunge
            + 0.07 * hit
            + 0.099 * bend
            + 0.034 * lift
        )
        key(
            f"Hem.{i}",
            Q(),
            P(
                sin(a) * drag + 0.033 * step,
                cos(a) * drag - 0.083 * step * sin(a) + 0.077 * extend + 0.064 * bend,
                -0.189 * bend
                + 0.032 * walk * sin(2 * phase + a)
                - 0.067 * plunge
                + 0.043 * lift,
            ),
        )
    for i, n in enumerate(("Adjuster", "Keys", "Book", "Case")):
        lag = i * 0.421
        key(
            n,
            Q(
                R,
                0.038 * air
                + 0.241 * walk * sin(phase + lag)
                + 0.056 * weigh
                + 0.204 * plunge
                - 0.112 * follow
                + 0.182 * hit
                + 0.147 * salute
                + 0.324 * bend,
            )
            @ Q(
                F,
                0.023 * air
                + 0.124 * step
                - 0.048 * weigh
                - 0.191 * plunge
                + 0.171 * hit
                - 0.084 * salute
                + 0.294 * bend * (1 - i * 0.56),
            ),
        )
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        if s < 0:
            end = h + P(
                -0.046 * step
                + 0.03 * air
                + 0.129 * check
                + 0.194 * weigh
                + 0.278 * extend
                + 0.149 * plunge
                - 0.182 * hit
                + 0.171 * salute
                + 0.173 * bend,
                0.018 * air
                + 0.079 * step
                - 0.034 * check
                - 0.093 * weigh
                + 0.28 * extend
                + 0.056 * hit
                + 0.071 * salute
                + 0.151 * bend,
                0.031 * air
                + 0.162 * check
                + 0.186 * weigh
                + 0.318 * raise_arm
                + 0.22 * extend
                - 0.411 * plunge
                - 0.111 * follow
                + 0.211 * hit
                - 0.127 * recover
                + 0.354 * salute
                + 0.218 * lift
                - 0.611 * bend,
            )
            hand = Q(
                R,
                0.058 * air
                + 0.318 * step
                + 0.296 * check
                + 0.244 * weigh
                - 0.267 * raise_arm
                - 0.61 * plunge
                + 0.298 * hit
                + 0.24 * salute
                - 0.192 * bend,
            ) @ Q(
                F,
                0.077 * check
                - 0.14 * weigh
                - 0.168 * extend
                + 0.24 * hit
                + 0.127 * salute
                - 0.162 * bend,
            )
        else:
            end = h + P(
                0.018 * air
                + 0.038 * step
                + 0.163 * weigh
                + 0.159 * extend
                - 0.078 * follow
                + 0.179 * hit
                - 0.14 * salute
                + 0.112 * bend,
                -0.085 * step
                + 0.025 * air
                - 0.081 * weigh
                - 0.121 * extend
                + 0.094 * follow
                + 0.143 * hit
                + 0.071 * salute
                + 0.218 * bend,
                0.029 * air
                + 0.031 * walk
                + 0.118 * weigh
                + 0.111 * extend
                + 0.126 * hit
                + 0.213 * recover
                + 0.395 * salute
                - 0.366 * bend,
            )
            hand = Q(
                R,
                0.079 * air
                - 0.219 * step
                + 0.126 * weigh
                + 0.291 * extend
                - 0.256 * hit
                - 0.212 * salute
                - 0.567 * bend,
            ) @ Q(
                F,
                0.047 * air
                - 0.121 * weigh
                - 0.341 * extend
                - 0.164 * hit
                + 0.357 * salute
                + 0.318 * bend,
            )
        # Draw the free forearm across the belt while the cape trails behind.
        tuck = max(extend, walk * 0.827) if s > 0 else 0
        end = end.lerp(
            shoulder
            + turn @ (h - chest + P(-0.031, 0.042 + 0.037 * step, 0.107 * extend)),
            tuck,
        )
        hand = Q().slerp(turn, tuck) @ hand
        length = (k - a).length + (h - k).length - 0.006
        if (end - start).length > length:
            end = start + (end - start).normalized() * length
        top, bottom, extra = solve(
            a,
            k,
            h,
            start,
            end,
            P(0.708 * s, -0.197, -0.755).lerp(turn @ P(0.033, 0.125, -0.348), tuck),
        )
        assert extra.length < 0.0003, (s, name, f, extra.length)
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        key(f"Hand.{s}", hand, end - h)
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    R,
                    (
                        0.013 * air
                        + 0.098 * weigh
                        - 0.141 * plunge
                        + 0.119 * recover
                        - 0.102 * lift
                        + 0.124 * finish
                    )
                    * (0.722 + 0.094 * j)
                    * (0.294 if s < 0 else 1),
                ),
            )
        if s < 0:
            source = end + hand @ (weight - h)
    key("Measure")
    # The stamp rotates upright for the public reading then lands flat.
    travel = cue(29, 48, 63, 74)
    size = cue(31, 48, 52, 61)
    p = source.lerp(P(0, 1.9376, 0.045), travel) + Z * 0.319 * sin(pi * travel)
    key(
        "Imprint",
        Q(R, -1.37 * sin(pi * travel)) @ Q(Z, 0.467 * sin(pi * travel)),
        p - weight,
    )
    b = rig.pose.bones["Imprint"]
    b.scale = (0.001 + 37 * size,) * 3
    b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
