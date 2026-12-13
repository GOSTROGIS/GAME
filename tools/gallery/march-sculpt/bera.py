"""Bera Claymother, Ember Ledger. Blender -- model.glb, 24 fps."""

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
    / "assets/characters/npcs/ember-ledger/bera-claymother-v1.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new("Claymother", bpy.data.armatures.new("Hand mould"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -17 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(299)


def uv(x, y):
    return x / 906, 1 - y / 1736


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
silver = material("Salt", (0.216, 0.202, 0.299))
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
neck = P(0, 0.004, 1.864)
skull = P(0, 0.023, 2.021)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
slab = P(0, 0.468, 1.447)
bone_at("Slab", slab)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.156, 0, 1.105)
    k = P(s * 0.211, 0.082 - 0.04 * s, 0.564)
    h = P(s * 0.261, -0.012 - 0.049 * s, 0.129)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.256 * s, -0.028, 1.722)
    k = P(0.363 * s, 0.072, 1.421)
    h = P(0.218 * s, 0.352, 1.384)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h, "Slab")
    bone_at(f"Lock.{s}", skull + P(0.091 * s, 0.011, 0.033), "Head")
    bone_at(f"Bow.{s}", P(0.034 * s, -0.241, 1.193), "Pelvis")
    for j in range(5):
        base = h + P(-0.058 * s, 0.088 + 0.021 * j, -0.004)
        bone_at(f"Finger.{s}.{j}", base, f"Hand.{s}")
for i in range(10):
    a = i * tau / 10
    bone_at(f"Hem.{i}", P(0.392 * sin(a), 0.342 * cos(a), 0.39))
for name, x, y, z in [
    ("Pocket", 0.241, 0.124, 1.177),
    ("Tools", -0.253, 0.119, 1.181),
    ("Press", -0.023, 0.232, 1.182),
    ("Loops", 0.143, 0.205, 1.213),
]:
    bone_at(name, P(x, y, z), "Pelvis")
for i in range(12):
    bone_at(f"Tile.{i}", slab)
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
    tube(lambda t: p.lerp(k, t), lambda t: 0.124 - 0.038 * t, thigh, sable, 7, 11)

    def shin(t, v):
        a = tau * v
        r = 0.097 + 0.014 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(568 + 19 * cos(4 * a), 1355 + 92 * t),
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
            uv(594 + 21 * cos(tau * v), 1625 - 115 * t),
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


# Thick dress under a hide apron and shoulder yoke.
def body(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.081, 0.273, 0.221, -0.013),
            (1.226, 0.246, 0.194, 0.014),
            (1.381, 0.224, 0.191, 0.019),
            (1.535, 0.246, 0.198, 0.021),
            (1.614, 0.258, 0.211, 0.014),
            (1.706, 0.285, 0.179, 0.003),
            (1.757, 0.21, 0.172, -0.009),
            (1.813, 0.116, 0.104, -0.011),
        ],
        t,
    )
    r = 0.005 * sin(23 * t + 4 * a) + 0.005 * sin(9 * a + t * 4)
    p = P((x + r) * sin(a), b + (d + r) * cos(a), z)
    return (
        p,
        mix("Pelvis", "Chest", ease((t - 0.06) / 0.642)),
        uv(569 + 12 * sin(9 * a), 422 + 129 * t),
    )


grid(23, 41, body, painted)


def bib(t, v):
    a = (v - 0.5) * (0.236 - 0.117 * t**3)
    u = 0.062 + 0.593 * t + 0.026 * t * cos(2 * pi * v)
    p, w, _ = body(u, a)
    p += P(0.011 * sin(tau * a), 0.017 * cos(tau * a), 0)
    return p, w, uv(343 + 142 * v, 565 - 144 * t)


grid(18, 23, bib, painted)
for v in (0.004, 0.056, 0.944, 0.996):
    tube(lambda t: bib(t, v)[0], 0.0041, lambda t: bib(t, v)[1], hide, 18, 5)
for t in (0.927, 0.997):
    tube(lambda v: bib(t, v)[0], 0.0038, lambda v: bib(t, v)[1], leather, 19, 4)
for s in sides:
    start = bib(1, 0.884 if s > 0 else 0.116)[0]
    row = [
        start,
        P(0.146 * s, 0.147, 1.712),
        P(0.183 * s, 0.041, 1.769),
        P(0.177 * s, -0.135, 1.758),
        P(0.112 * s, -0.196, 1.667),
        P(0.048 * s, -0.228, 1.578),
        P(-0.119 * s, -0.201, 1.392),
        P(-0.182 * s, -0.165, 1.211),
    ]

    def strap(t, v):
        return (
            path(row, t) + R * 0.043 * (v - 0.5),
            mix("Chest", "Pelvis", ease((t - 0.627) / 0.373)),
            uv(496 + 14 * v, 432 + 97 * t),
        )

    grid(16, 5, strap, painted, s < 0)
    for v in (0.017, 0.983):
        tube(lambda t: strap(t, v)[0], 0.0038, lambda t: strap(t, v)[1], hide, 19, 5)
    ring(start + F * 0.011, R * 0.022, Z * 0.024, 0.0049, torso, bronze)
    bead(start + Z * 0.028, 0.008, torso, brass)
    for j in range(8):
        p, w, _ = strap(j * 0.041, 0.52)
        bead(p, 0.0047, w, bronze)
# Twisted collar folds descending into the apron.
for i in range(4):

    def collar(t, v):
        a = tau * v
        r = 0.111 + 0.026 * i + 0.006 * cos(7 * a + 3 * t)
        return (
            P(
                r * sin(a),
                r * cos(a) - 0.006,
                1.839
                - 0.024 * i
                + 0.041 * t
                - (0.028 + 0.017 * i) * cos(a + 0.261 * i)
                + 0.011 * cos(5 * a),
            ),
            torso,
            uv(439 + 13 * cos(a * 4), 318 + 17 * i + 11 * t),
        )

    grid(6, 29, collar, painted)
    tube(lambda v: collar(0.021, v)[0], 0.009, torso, black, 32, 5)
for j in range(2):

    def belt(t, v):
        a = tau * v
        return (
            P(
                (0.275 - 0.013 * j) * sin(a),
                (0.242 - 0.012 * j) * cos(a),
                1.152 + 0.049 * t + 0.062 * j + 0.015 * sin(2 * a),
            ),
            pelvis,
            uv(416 + 24 * sin(6 * a), 739 - 26 * j - 21 * t),
        )

    grid(4, 32, belt, painted)
    for t in (0, 1):
        tube(lambda v: belt(t, v)[0], 0.004, pelvis, hide, 37, 4)
    clasp(
        belt(0.5, -0.056 - 0.013 * j)[0] + F * 0.009,
        R * 0.031,
        F * 0.002,
        Z * 0.024,
        pelvis,
    )
    for i in range(17):
        bead(belt(0.501, i / 17)[0], 0.005, pelvis, bronze)
# Separate petticoat, heavy dress and slightly canted leather overskirt.
for layer in range(3):

    def skirt(t, v):
        if layer == 2:
            a = (v - 0.5) * 3.172
        elif layer == 1:
            a = tau * v + 0.498
        else:
            a = tau * v
        r = (
            0.017 * layer
            + 0.012 * sin(a * 9 + 2 * t)
            + 0.012 * sin(18 * a + t * 3) * (1 - 0.315 * layer)
        )
        x = 0.236 + 0.153 * t
        d = 0.193 + 0.143 * t
        z = (
            1.207
            - (0.915 - 0.072 * layer - 0.013 * layer) * t
            + 0.011 * t**5 * sin(a * 27)
            + 0.021 * t * sin(a * 3)
        )
        p = P((x + r) * sin(a), (d + r) * cos(a) - 0.026 * t * t, z)
        j = (a / tau % 1) * 10
        i = int(j)
        u = ease((t - 0.049) / 0.819)
        w = (
            (f"Hem.{i}", u * (i + 1 - j)),
            (f"Hem.{(i+1)%10}", u * (j - i)),
            ("Pelvis", 1 - u),
        )
        q = uv(427 + 27 * sin(a) + 8 * cos(4 * a), 1311 + 48 * t)
        if layer == 1:
            q = uv(597 + 32 * sin(a * 3) + 9 * cos(a * 9), 896 + 341 * t)
        if layer == 2:
            q = uv(387 + 74 * sin(a) + 15 * cos(a * 4), 1073 + 171 * t)
        return p, w, q

    grid(21, 49, skirt, painted, True)
    for v in (
        (0.002, 0.04, 0.167, 0.826, 0.97, 0.998)
        if layer == 2
        else (0.247, 0.481, 0.529, 0.769)
    ):
        tube(
            lambda t: skirt(t, v)[0],
            0.0042,
            lambda t: skirt(t, v)[1],
            hide if layer else black,
            23,
            4,
        )
    for t in (0.952, 0.993):
        tube(
            lambda v: skirt(t, v)[0],
            0.0041,
            lambda v: skirt(t, v)[1],
            leather if layer == 2 else black,
            53,
            4,
        )
for j in range(45):
    p, w, _ = skirt(0.957, j / 45)
    bar(p, skirt(0.957, (j + 0.54) / 45)[0], 0.0019, w, silk, 1, 3)
# A knotted bow at the small of the back. Loose ends sway separately.
knot = P(0, -0.251, 1.203)
oval(knot, R * 0.041, F * 0.029, Z * 0.036, painted, pelvis, 13, 7, uv(377, 862))
for s in sides:
    w = group(f"Bow.{s}")
    loop = [
        knot,
        knot + P(0.089 * s, -0.042, 0.046),
        knot + P(0.137 * s, -0.03, 0.021),
        knot + P(0.099 * s, -0.028, -0.009),
        knot,
    ]
    row = [
        knot,
        knot + P(0.069 * s, -0.037, -0.061),
        knot + P(0.086 * s, -0.053, -0.182),
        knot + P(0.113 * s, -0.086, -0.259 - 0.081 * (s > 0)),
    ]
    for i, line in enumerate((loop, row)):

        def tie(t, v):
            wide = Z if i == 0 else R
            p = path(line, t) + 0.021 * (2 * v - 1) * (wide + F * 0.369 * cos(7 * t))
            return p, w, uv(399 + 19 * v, 889 + 119 * t)

        grid(17, 5, tie, painted, s > 0)
        for v in (0, 1):
            tube(lambda t: tie(t, v)[0], 0.0035, w, leather, 16, 4)


# Close the raised rolls of cloth with a heavy bias-cut lining.
def lining(t, v):
    a = v * tau
    r = 0.081 + 0.092 * t
    return (
        P(r * sin(a), r * cos(a) - 0.016, 1.887 - 0.175 * t - 0.051 * cos(a)),
        torso,
        uv(454 + 11 * sin(a * 6), 322 + 19 * t),
    )


grid(9, 29, lining, painted)
# A two rail wooden mould, grooved on the inner face.
press = group("Press")
p = P(-0.023, 0.241, 1.166)
ring(p, R * 0.028, Z * 0.031, 0.006, press, bronze)
bar(p - Z * 0.026, p + P(0, 0.043, -0.122), 0.013, press, leather)
c = p + P(0, 0.066, -0.223)
up = (Z - 0.209 * F).normalized()
out = (F + 0.209 * Z).normalized()
for i in range(6):
    cube(
        c + R * (i - 2.5) * 0.022,
        R * 0.0108,
        out * 0.014,
        up * 0.115,
        press,
        painted,
        (373 + i * 9, 863),
    )
for s in sides:
    cube(
        c + up * 0.103 * s + out * 0.013,
        R * 0.075,
        out * 0.026,
        up * 0.012,
        press,
        painted,
        (384, 847),
    )
    cube(
        c + R * 0.061 * s + out * 0.018,
        R * 0.009,
        out * 0.021,
        up * 0.093,
        press,
        painted,
        (384, 861),
    )
    for j in sides:
        bead(c + up * 0.103 * s + R * 0.061 * j + out * 0.039, 0.006, press, bronze)
# Coils of tying wire.
w = group("Loops")
p = P(0.143, 0.208, 1.212)
for j in range(6):
    ring(
        p - Z * (0.026 + 0.044 * j),
        Z * 0.031,
        R * 0.017 if j % 2 == 0 else F * 0.019,
        0.0037,
        w,
        bronze,
        12,
        4,
    )
    if j == 2:
        for i in range(7):
            ring(
                p + P(0.008 * cos(i), 0.039 - 0.004 * i, -0.142 - 0.002 * i),
                R * (0.042 + 0.004 * sin(i)),
                Z * 0.057,
                0.0023,
                w,
                black if i % 3 else smoke,
            )
# Open tool roll on the left and three clay pockets on the right.
for s in sides:
    w = group("Tools" if s < 0 else "Pocket")
    u = P(0.533, -s * 0.846, 0)
    v = P(s * 0.846, 0.533, 0)
    pivot = P(s * 0.239, 0.133, 1.19)
    ring(pivot, u * 0.028, Z * 0.037, 0.005, w, bronze)
    for i in range(1 if s < 0 else 3):
        c = (
            pivot
            + v * (0.089 + 0.022 * i)
            - Z * (0.14 + 0.084 * i)
            + u * (0.112 * (i - 1) if s > 0 else 0)
        )
        x = 0.065 if s < 0 else 0.051 + 0.009 * i
        z = 0.158 if s < 0 else 0.103 + 0.027 * i
        bar(pivot, c - Z * z, 0.019, w, hide)

        def pocket(t, q):
            a = q * tau
            r = 0.563 + 0.552 * t + 0.061 * sin(7 * a + 5 * t)
            return (
                c
                + r * x * (u * sin(a) + v * cos(a))
                + v * 0.031 * (1 - t)
                + Z * (z * (t - 1) + 0.009 * cos(3 * a)),
                w,
                uv(544 + 24 * cos(a * 3), 957 + 52 * t),
            )

        grid(10, 19, pocket, painted)
        for t in (0.021, 0.839, 0.993):
            tube(lambda q: pocket(t, q)[0], 0.0044, w, leather, 21, 5)
        for j in range(9):
            bead(pocket(0.892, j / 9)[0], 0.0038, w, bronze)
        if s < 0:
            for j in range(7):
                d = u * cos(tau * j / 7) + v * sin(tau * j / 7)
                end = c + d * 0.057 + Z * rng.uniform(0.101, 0.191)
                bar(
                    c - Z * 0.128 + d * 0.029, end, 0.013, w, leather if j % 2 else bone
                )
                seam(end, end - c, 0.013, w, bronze)
                bar(end, end + Z * 0.029, 0.008, w, smoke)
                oval(end + Z * 0.031, u * 0.012, v * 0.006, Z * 0.019, iron, w, 9, 6)
        else:
            for j in sides:
                oval(
                    c + 0.291 * x * u * j + Z * (j * 0.018 + 0.012),
                    u * x * 0.571,
                    v * x * 0.621,
                    Z * x * 0.876,
                    painted,
                    w,
                    8,
                    5,
                    uv(582, 879),
                )
# The slab is a rolled square with a rounded lip, rough bevel and thumb press.
lump = group("Slab")
A = Z * cos(0.493) + F * sin(0.493)
B = F * cos(0.493) - Z * sin(0.493)


def tile(t, v):
    a = tau * v
    r, z = profile(
        [
            (0.001, -0.027),
            (0.889, -0.029),
            (0.968, -0.024),
            (1, -0.018),
            (0.999, 0.021),
            (0.946, 0.031),
            (0.881, 0.032),
            (0.712, 0.031),
            (0.493, 0.032),
            (0.002, 0.032),
        ],
        t,
    )
    r *= 1 / (abs(sin(a)) ** 11 + abs(cos(a)) ** 11) ** (1 / 11)
    x = r * sin(a) * 0.144
    y = r * cos(a) * 0.143
    warp = (
        0.002 * sin(17 * a + 3 * t) + 0.001 * cos(33 * a + 6 * t) + 0.002 * sin(4 * a)
    )
    z += r * warp - 0.011 * gauss(x, 0.104, 0.019) * gauss(y, 0.033, 0.029) * ease(
        t * 4 - 1
    )
    return slab + R * x + B * y + A * z, lump, uv(355 + 269 * x, 594 + 198 * y)


grid(25, 69, tile, painted)
for j in range(41):
    t = rng.uniform(0.192, 0.567)
    v = rng.random()
    row = [tile(t + 0.009 * i, v + 0.004 * i)[0] for i in range(4)]
    arc(row, 0.00137, lump, stone if j % 3 else leather, 5, 4)
for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.099 - 0.009 * t + 0.007 * cos(t * 36),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.212)),
        painted,
        21,
        16,
        tex(616, 389, 38, 84),
    )
    oval(k, R * 0.094, F * 0.091, Z * 0.09, painted, low, 16, 11, uv(681, 541))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.091 - 0.038 * t + 0.006 * cos(48 * t),
        low,
        painted,
        19,
        15,
        tex(643, 498, 38, 61),
    )
    for j in range(5):

        def band(t, v):
            r = 0.089 - 0.0065 * j + 0.0019 * cos(tau * t)
            return (
                k.lerp(h, 0.152 + 0.154 * j + 0.134 * t)
                + r * (x * cos(tau * v) + u * sin(tau * v)),
                low,
                uv(566 + 26 * v, 569 + 38 * t),
            )

        grid(5, 16, band, painted, True)
        for t in (0, 1):
            tube(lambda v: band(t, v)[0], 0.0037, low, black, 15, 4)
        for i in range(7):
            bead(band(0.537, i / 7)[0], 0.0047, low, bronze)
    oval(h - n * 0.033, x * 0.055, u * 0.054, n * 0.045, black, low, 13, 7)

    def cap(t, v):
        b = tau * v
        p = a + P(
            s * 0.053 * t + 0.127 * sin(t * 1.54) * sin(b),
            0.141 * sin(t * 1.54) * cos(b),
            0.079 - 0.167 * t * t - 0.013 * cos(5 * b) * t**3,
        )
        return p, high, uv(577 + 21 * sin(b), 328 + 45 * t)

    grid(10, 23, cap, painted, True)
    for t in (0.911, 0.998):
        tube(lambda v: cap(t, v)[0], 0.004, high, black, 23, 4)
    for i in range(15):
        bead(cap(0.951, i / 15)[0], 0.0037, high, ashhair)

    # The thumb rolls above the clay while the other fingers curl beneath.
    def glove(x, y, z):
        return slab + R * (s * x) + B * y + A * z

    palm = glove(0.186, -0.031, -0.061)
    oval(h, R * 0.051, F * 0.063, Z * 0.049, painted, hand, 15, 9, uv(487, 576))
    oval(palm, R * 0.051, B * 0.093, A * 0.044, painted, hand, 18, 11, uv(469, 568))
    arc(
        [h + R * (s * 0.05), palm + R * (s * 0.051), glove(0.201, 0.042, -0.071)],
        0.0031,
        hand,
        black,
    )
    for j in range(5):
        w = group(f"Finger.{s}.{j}")
        if j == 0:
            row = [
                glove(0.21, -0.069, -0.043),
                glove(0.199, -0.049, 0.006),
                glove(0.162, -0.018, 0.039),
                glove(0.116, 0.016 + 0.012 * s, 0.046),
            ]
        else:
            y = 0.11 - 0.036 * j
            z = -0.048 - 0.005 * sin(j) - 0.002 * j
            row = [
                glove(0.19, y - 0.031, -0.067),
                glove(0.154, y + 0.004, -0.071),
                glove(0.109, y + 0.014, z - 0.012),
                glove(0.067 + 0.014 * abs(j - 2), y + 0.027, z + 0.008),
            ]
        rad = 0.022 if j == 0 else 0.0176
        tube(
            lambda t: path(row, t),
            lambda t: rad * (1 - 0.179 * t + 0.068 * cos(pi * 5 * t)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.312)),
            painted,
            13,
            8,
            tex(477, 572, 14, 19),
        )
        oval(
            row[-1],
            R * rad * 0.867,
            B * rad * 0.811,
            A * rad * 0.847,
            painted,
            w,
            11,
            6,
            uv(469, 558),
        )
        for b, c in zip(row[1:3], row[2:]):
            seam(b, c - b, rad * 0.912, w, hide)
# Ring of broken fired clay. Three plates lift the center first.
first_shard = len(ash.verts)
for i in range(12):
    w = group(f"Tile.{i}")
    a = tau * (i / 9 if i < 9 else i / 3 + 0.08)
    d = F * cos(a) + R * sin(a)
    u = R * cos(a) - F * sin(a)
    h = rng.uniform(0.245, 0.511) if i < 9 else rng.uniform(0.455, 0.681)

    def shard(t, v):
        q = v * tau
        r, z = profile(
            [
                (0.001, 0),
                (0.869, 0),
                (1, 0.041),
                (0.913, 0.629),
                (0.798, 0.951),
                (0.618, 1),
                (0.001, 0.939),
            ],
            t,
        )
        z = max(z, 0)
        p = slab + u * 0.179 * r * sin(q) + d * (0.159 * r * cos(q) + 0.107 * t)
        return (
            slab + 0.021 * (p - slab + Z * (h * z + 0.088 * z * r * cos(q * 3 + i))),
            w,
            uv(356 + 33 * cos(q), 564 + 41 * t),
        )

    grid(8, 9, shard, painted)
    for j in range(3):
        row = [
            shard(0.231 + 0.101 * k, j / 3 + 0.0715 * (k % 2))[0] + d * 0.000067
            for k in range(6)
        ]
        arc(row, 0.000105, w, fire, 11, 4)
    for j in range(4):
        bead(
            shard(0.816, 0.25 * j)[0] + Z * rng.uniform(0.00039, 0.00338),
            rng.uniform(0.00017, 0.00044),
            w,
            fire,
        )
# Trim the underside of each vein to the same plane as its plate.
for p in ash.verts[first_shard:]:
    p.z = max(p.z, slab.z)


# Measured facial landmarks from the 2x detail of the portrait.
def portrait(x, y):
    return uv(298 + x / 2, 28 + y / 2)


# Cross sections run underneath the mandible, around the temple and over
# the crown. The longitudinal samples track chin, lip, alar wing and brow.
sections = [
    (-0.139, 0.006, 0.066, 0.008, 0),
    (-0.136, 0.027, 0.074, 0.034, 0),
    (-0.129, 0.044, 0.053, 0.059, 0),
    (-0.121, 0.055, 0.039, 0.076, 0),
    (-0.111, 0.064, 0.027, 0.087, 0),
    (-0.101, 0.071, 0.019, 0.096, 0),
    (-0.093, 0.076, 0.014, 0.099, 0),
    (-0.084, 0.081, 0.009, 0.105, 0.001),
    (-0.073, 0.085, 0.006, 0.107, 0.006),
    (-0.061, 0.093, 0.003, 0.104, 0.014),
    (-0.048, 0.097, 0.001, 0.105, 0.029),
    (-0.039, 0.099, 0, 0.102, 0.033),
    (-0.032, 0.101, -0.002, 0.104, 0.031),
    (-0.027, 0.104, -0.005, 0.107, 0.03),
    (-0.015, 0.106, -0.007, 0.108, 0.024),
    (-0.006, 0.105, -0.008, 0.108, 0.019),
    (0.003, 0.103, -0.009, 0.109, 0.014),
    (0.014, 0.106, -0.009, 0.111, 0.009),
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
    wing = 0.014 * gauss(z, -0.043, 0.008) * gauss(u, 0.016, 0.008)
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
    sx = 310 - 1126 * abs(x) + 649 * depth
    blend = ease((0.709 - part) / 0.39)
    sx = (1 - blend) * sx + blend * ((278 - 13 * sin(abs(a) * 2.5) + 69 * z))
    sy = (318 - 1283 * z + 5 * sin(abs(a))) * (1 - blend) + blend * (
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
        uv(438 + 9 * sin(a * 3), 305 - 33 * t + 5 * sin(a)),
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
                portrait(331 - 24 * cos(t * pi), 322 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.017 + 0.007 * sin(t * pi) - 0.002 * t, 0.001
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
    p = local(s * 0.012, -0.051, 0.0004)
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
    x = 0.035 * (2 * t - 1)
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
            portrait(388 - 34 * cos(pi * t), 429 - j * 10 * v),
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


# The braid circles the crown, over a swept, greying center part.
def crown(t, v):
    a = tau * v
    u = t * (
        0.916
        + 0.961 * (1 - cos(a))
        - 0.494 * gauss(cos(a), -0.127, 0.383)
        + 0.17 * sin(2 * a) ** 2
        + 0.051 * cos(7 * a)
    )
    p = skull + P(
        0.116 * sin(a) * sin(u), 0.129 * cos(a) * sin(u) - 0.017, 0.154 * cos(u)
    )
    return p, head, uv(416 + 8 * sin(a * 6), 123 + 17 * t)


grid(23, 47, crown, painted, True)


def strand(row, w, r, m):
    tube(
        lambda t: path(row, t),
        lambda t: r * (0.046 + 0.954 * sin(t * pi) ** 0.81),
        w,
        m,
        len(row) * 2,
        5 if r > 0.004 else 3,
        tex(413, 112, 25, 18),
    )


for s in sides:
    for j in range(13):
        u = j / 12
        row = [
            P(0.033, 0.085 - 0.133 * u, 0.122 + 0.027 * sin(pi * u)),
            P(0.031 + 0.054 * s, 0.1 - 0.156 * u, 0.106 + 0.012 * u),
            P(0.102 * s, 0.055 - 0.12 * u, 0.071 + 0.024 * u),
            P(0.119 * s, 0.016 - 0.107 * u, 0.043 + 0.022 * u),
            P(0.115 * s, -0.057 - 0.068 * u, 0.011 + 0.024 * u),
            P(0.088 * s, -0.092 - 0.03 * u, -0.018 + 0.008 * u),
            P(0.047 * s, -0.128, -0.059),
        ]
        if s < 0:
            row[1:4] = [
                P(-0.018, 0.11 - 0.16 * u, 0.094 + 0.041 * u),
                P(-0.074, 0.087 - 0.144 * u, 0.056 + 0.043 * u),
                P(-0.112, 0.037 - 0.107 * u, 0.017 + 0.053 * u),
            ]
        row = [
            skull
            + p
            + P(
                0.004 * cos(i * 4 + j),
                0.007 * sin(i * 3 + j),
                0.006 * sin(j * 0.513 + i * 0.619),
            )
            for i, p in enumerate(row)
        ]
        strand(row, head, 0.015, painted)
        for k in range(3):
            strand(
                [
                    p
                    + P(
                        0.012 * s + 0.007 * cos(j + k * i),
                        0.011 * sin(j * 0.34 + k + i),
                        0.011 + 0.004 * sin(j + i * 0.731),
                    )
                    for i, p in enumerate(row)
                ],
                head,
                0.0017 if k else 0.0029,
                rng.choice([brow, cone, ashhair, silverhair]),
            )
    for j in range(15):
        u = j / 14
        row = [
            P(0.026, 0.089, 0.106),
            P(0.019 + s * 0.036, 0.108, 0.099),
            P(0.081 * s, 0.094, 0.054),
            P(0.109 * s, 0.047, 0.039),
            P(0.111 * s, 0.026, 0.009),
            P(0.097 * s, 0.032, -0.024),
        ]
        strand(
            [
                skull
                + p
                + P(
                    0.005 * cos(i + j),
                    0.008 * sin(i * 4 + j),
                    0.021 * u + 0.007 * cos(i * 6 + j * 0.462),
                )
                for i, p in enumerate(row)
            ],
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.419) / 0.512)),
            0.0038 if j % 3 == 0 else 0.0017,
            rng.choice([ashhair, brow, painted]),
        )
    for j in range(8):
        row = [
            P(0.103 * s, 0.031, 0.039),
            P(0.112 * s, 0.054, 0.012),
            P(0.118 * s, 0.032, -0.011),
            P(0.124 * s, 0.049, -0.049),
            P(0.11 * s, 0.061, -0.066),
            P(0.117 * s, 0.056, -0.091),
        ]
        strand(
            [
                skull
                + p
                + P(
                    0.008 * sin(k + j * 3),
                    0.006 * cos(k * 5 + j),
                    0.017 * cos(k + j * 0.413),
                )
                for k, p in enumerate(row)
            ],
            group(f"Lock.{s}"),
            0.0016,
            brow if j % 4 else ashhair,
        )
for j in range(12):
    row = [
        P(0.013, 0.068, 0.128),
        P(-0.021, 0.101, 0.116),
        P(-0.047, 0.111, 0.083),
        P(-0.051, 0.099, 0.057),
        P(-0.068, 0.092, 0.044),
        P(-0.065, 0.087, 0.019),
    ]
    strand(
        [
            skull
            + p
            + P(0.004 * cos(i + j), 0.005 * sin(i * 3 + j), 0.008 * sin(i + j))
            for i, p in enumerate(row)
        ],
        head,
        0.0024 if j % 5 else 0.004,
        ashhair if j % 4 == 0 else brow,
    )
bun = skull + P(-0.007, -0.126, -0.024)
oval(bun, R * 0.113, F * 0.073, Z * 0.093, painted, head, 21, 13, uv(422, 126))
for i in range(17):
    a = tau * i / 17
    row = [
        bun
        + P(0.109 * cos(b), 0.079 * sin(b) * cos(a + b), 0.101 * sin(b) * sin(a + b))
        for b in [pi * k / 9 for k in range(10)]
    ]
    strand(row, head, 0.015, painted)
    strand(
        [bun + (p - bun) * 1.111 for p in row], head, 0.0025, brow if i % 3 else ashhair
    )
for i in range(3):

    def twist(t, q=0):
        a = t * tau
        b = a * 14 + i * tau / 3
        x = R * sin(a) + F * cos(a) * 0.566 + Z * cos(a) * 0.824
        y = Z * 0.566 - F * 0.824
        return (
            skull
            + P(0, -0.029, 0.039)
            + x * (0.132 + (0.011 + q) * cos(b))
            + y * ((0.011 + q) * sin(b))
        )

    tube(twist, 0.0125, head, painted, 141, 6, tex(394, 118, 21, 33))
    tube(lambda t: twist(t, 0.0121), 0.0019, head, ashhair if i else silverhair, 146, 4)
ash.finish("Bera Claymother")
counts = dict(Idle=114, Move=46, Attack=84, Hit=26, Victory=94, Yield=76)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    inspect = beat("Idle", 0.169, 0.398, 0.573, 0.966)
    gather = cue(3, 22, 23, 39)
    raise_up = cue(13, 34, 37, 47)
    stamp = cue(38, 49, 55, 74)
    recoil = cue(53, 61, 66, 83)
    hit = beat("Hit", 0, 0.193, 0.243, 0.581)
    catch = beat("Hit", 0.166, 0.519, 0.571, 0.987)
    rise = beat("Victory", 0.066, 0.375, 0.623, 0.907)
    offer = beat("Victory", 0.241, 0.528, 0.642, 0.949)
    bow = beat("Yield", 0.054, 0.498)
    hush = beat("Yield", 0.302, 0.942)
    key("Root")
    shift = P(
        0.044 * step
        + 0.069 * gather
        - 0.041 * raise_up
        - 0.039 * stamp
        + 0.072 * hit
        - 0.047 * catch
        - 0.058 * bow,
        0.009 * air
        - 0.059 * gather
        - 0.023 * raise_up
        + 0.096 * stamp
        - 0.086 * hit
        - 0.095 * bow,
        -0.012
        + 0.011 * air
        - 0.018 * walk
        + 0.013 * walk * cos(phase * 2)
        - 0.091 * gather
        - 0.125 * stamp
        - 0.047 * hit
        - 0.067 * catch
        - 0.264 * bow,
    )
    waist = Q(
        Z, 0.118 * step + 0.141 * gather - 0.091 * stamp - 0.135 * hit + 0.113 * bow
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.124 * step
            + 0.226 * gather
            - 0.199 * raise_up
            - 0.078 * stamp
            + 0.049 * recoil
            - 0.277 * hit
            + 0.082 * catch
            + 0.112 * inspect
            - 0.181 * rise
            + 0.143 * hush,
        )
        @ Q(
            R,
            0.017 * air
            + 0.073 * inspect
            + 0.137 * gather
            - 0.086 * raise_up
            + 0.365 * stamp
            - 0.15 * recoil
            - 0.152 * hit
            + 0.182 * catch
            - 0.071 * offer
            + 0.348 * hush,
        )
        @ Q(
            F,
            0.031 * step
            - 0.087 * gather
            + 0.136 * raise_up
            + 0.054 * stamp
            - 0.159 * hit
            - 0.102 * hush,
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.661) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.713
            - 0.602 * walk
            + 0.047 * air
            - 0.503 * gather
            - 0.541 * raise_up
            - 0.742 * stamp
            - 0.46 * recoil
            - 0.864 * inspect
            - 0.179 * hit
            - 0.489 * catch
            - 0.449 * rise
            - 0.636 * hush,
        )
        @ Q(
            R,
            -0.041
            + 0.028 * air
            + 0.481 * inspect
            + 0.213 * gather
            - 0.061 * raise_up
            - 0.184 * stamp
            + 0.151 * recoil
            - 0.049 * walk * cos(phase * 2)
            - 0.181 * hit
            - 0.203 * offer
            + 0.397 * hush,
        )
        @ Q(F, -0.134 * inspect + 0.212 * hit - 0.17 * catch + 0.093 * rise)
    )
    key("Head", nod, pivot - neck)
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.611) / 0.389)
        dest = h + P(
            0.014 * s * walk * sin(pi * lift),
            walk * (0.159 - 0.318 * min(1, u / 0.611) + 0.318 * ease(lift))
            - 0.083 * bow
            + 0.119 * s * bow,
            0.091 * walk * sin(pi * lift) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.236 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        key(
            f"Lock.{s}",
            Q(
                R,
                0.049 * air
                + 0.142 * step * s
                + 0.148 * gather
                - 0.291 * stamp
                + 0.229 * recoil
                + 0.329 * hit
                - 0.113 * offer
                + 0.295 * hush,
            ),
        )
        key(
            f"Bow.{s}",
            Q(
                R,
                -0.079
                + 0.058 * air
                + 0.142 * step * s
                - 0.161 * gather
                + 0.141 * raise_up
                - 0.419 * stamp
                + 0.11 * recoil
                - 0.264 * hit
                - 0.128 * offer
                - 0.39 * hush,
            )
            @ Q(
                F,
                0.044 * air
                - 0.112 * step
                + 0.115 * gather
                - 0.167 * stamp
                + 0.261 * hit
                + 0.11 * offer,
            ),
        )
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.009 * idle * sin(phase + a)
            + 0.035 * walk * sin(phase - a)
            + 0.061 * stamp
            + 0.051 * hit
            + 0.103 * bow
            + 0.03 * rise
        )
        key(
            f"Hem.{i}",
            Q(),
            P(
                sin(a) * drag + 0.031 * step,
                cos(a) * drag
                - 0.124 * walk * cos(phase - 0.382) * sin(a)
                + 0.056 * stamp
                + 0.063 * bow,
                -0.166 * bow
                + 0.025 * walk * sin(2 * phase + a)
                - 0.034 * gather
                - 0.077 * stamp
                + 0.022 * rise,
            ),
        )
    for i, n in enumerate(("Tools", "Press", "Loops", "Pocket")):
        lag = i * 0.426
        key(
            n,
            Q(
                R,
                -0.033
                + 0.039 * air
                + 0.112 * walk * sin(phase + lag)
                + 0.033 * gather
                - 0.227 * stamp
                + 0.079 * recoil
                + 0.074 * hit
                - 0.063 * rise
                - 0.173 * bow,
            )
            @ Q(
                F,
                0.023 * air
                + 0.092 * step
                + 0.077 * gather
                - 0.096 * stamp
                + 0.161 * hit
                - 0.053 * rise
                + 0.084 * bow,
            ),
        )
    # Drive both arms from a common grip on the clay, never from free wrists.
    press = (
        Q(
            Z,
            -0.063 * step
            + 0.144 * gather
            - 0.159 * raise_up
            - 0.071 * stamp
            - 0.133 * hit
            + 0.128 * catch
            - 0.166 * rise,
        )
        @ Q(
            R,
            0.043 * air
            + 0.042 * walk * cos(phase * 2)
            - 0.271 * inspect
            - 0.211 * gather
            + 0.388 * raise_up
            - 0.489 * stamp
            + 0.119 * recoil
            + 0.201 * hit
            - 0.177 * catch
            - 0.331 * offer
            - 0.359 * hush,
        )
        @ Q(
            F,
            0.059 * air
            + 0.071 * step
            - 0.13 * inspect
            - 0.231 * gather
            + 0.209 * raise_up
            + 0.027 * stamp
            - 0.253 * hit
            + 0.106 * catch
            + 0.118 * rise
            + 0.131 * hush,
        )
    )
    offset = P(
        0.021 * air
        - 0.028 * step
        + 0.044 * inspect
        + 0.124 * gather
        - 0.113 * raise_up
        - 0.061 * stamp
        - 0.081 * hit
        + 0.052 * catch
        - 0.118 * rise
        + 0.009 * bow,
        0.017 * air
        + 0.014 * walk * cos(phase * 2)
        - 0.045 * inspect
        - 0.054 * gather
        - 0.061 * raise_up
        + 0.175 * stamp
        - 0.056 * hit
        + 0.057 * offer
        + 0.052 * bow,
        0.021 * air
        - 0.023 * walk
        + 0.019 * walk * cos(phase * 2)
        + 0.124 * inspect
        - 0.086 * gather
        + 0.326 * raise_up
        - 0.27 * stamp
        + 0.081 * recoil
        + 0.068 * hit
        - 0.159 * catch
        + 0.179 * rise
        + 0.126 * offer
        - 0.271 * bow
        - 0.087 * hush,
    )
    key("Slab", press, offset)
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        end = slab + offset + press @ (h - slab)
        top, bottom, extra = solve(a, k, h, start, end, P(0.796 * s, -0.091, -0.649))
        assert extra.length < 0.0003, (s, name, f, extra.length)
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        key(f"Hand.{s}")
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    R,
                    (
                        0.026 * air
                        - 0.024 * gather
                        + 0.039 * stamp
                        - 0.041 * hit
                        + 0.019 * catch
                        - 0.036 * offer
                        + 0.031 * hush
                    )
                    * (0.734 + 0.059 * j),
                ),
            )
    # Broken clay pushes up from below. Keep the sole of each shard at grade
    # until the last embers die. Hide them inside the slab outside the attack.
    for i in range(12):
        a = tau * (i / 9 if i < 9 else i / 3 + 0.08)
        r = 0.452 if i < 9 else 0.129
        k = 0 if i >= 9 else 2 + i % 3
        fire_up = cue(43 + k, 54, 55 + k, 66 + k)
        target = P(sin(a) * r, 2.183 + cos(a) * r, 0.003)
        p = (slab + offset).lerp(target, cue(39 + k, 43 + k, 66 + k, 72 + k))
        n = f"Tile.{i}"
        key(n, Q(Z, sin(a) * (1 - fire_up)), p - slab)
        b = rig.pose.bones[n]
        b.scale = (0.001 + fire_up / 0.021,) * 3
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
