"""Edda Quill, Bell Wardens. Blender -- model.glb, 24 fps."""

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
    / "assets/characters/npcs/bell-wardens/edda-quill-v1.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new("Watch", bpy.data.armatures.new("Quiet bronze"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -29 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(285)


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
silver = material("Salt", (0.216, 0.202, 0.285))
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
neck = P(0, 0.004, 1.871)
skull = P(0, 0.021, 2.026)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
shell = P(0, 0.487, 1.504)
bone_at("Shell", shell)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.131, 0, 1.109)
    k = P(s * 0.178, 0.081 - 0.028 * s, 0.574)
    h = P(s * 0.221, -0.014 - 0.017 * s, 0.129)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.236 * s, -0.021, 1.731)
    k = P(s * 0.362, 0.051, 1.382)
    h = P(s * 0.241, 0.379, 1.434)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h, "Shell")
    bone_at(f"Tasset.{s}", P(0.164 * s, -0.033, 1.196))
    for j in range(5):
        base = h + P(-0.071 * s, 0.089, 0.014 - 0.019 * j)
        bone_at(f"Finger.{s}.{j}", base, f"Hand.{s}")
for i in range(10):
    a = i * tau / 10
    bone_at(f"Hem.{i}", P(0.318 * sin(a), 0.334 * cos(a), 0.392))
for name, x, y, z in [
    ("Tongue", 0.157, 0.164, 1.226),
    ("Tongs", -0.113, 0.192, 1.207),
    ("Tallies", 0.222, 0.116, 1.196),
    ("Lanyard", 0.071, 0.208, 1.218),
    ("Rod", -0.231, 0.094, 1.172),
]:
    bone_at(name, P(x, y, z), "Pelvis")
for i in range(4):
    bone_at(f"Note.{i}", shell)
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")
black = material("Cowhide", (0.027, 0.018, 0.015))
ashhair = material("Smoke", (0.121, 0.109, 0.105))
silverhair = material("Pewter", (0.304, 0.275, 0.25))
slate = material("Slate", (0.052, 0.047, 0.045))
wool = material("Sleeve", (0.087, 0.021, 0.014))
for m in (slate, iron, smoke, pewter):
    m.metallic = 0.418
    m.roughness = 0.478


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
    tube(lambda t: p.lerp(k, t), lambda t: 0.117 - 0.036 * t, thigh, sable, 7, 11)

    def shin(t, v):
        a = tau * v
        r = 0.085 + 0.013 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(411 + 16 * cos(a * 5), 1231 + 93 * t),
        )

    grid(21, 13, shin, painted)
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
            uv(668 + 22 * cos(tau * v), 1441 - 74 * t),
        )

    grid(13, 16, foot, painted)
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
            (1.606, 0.229, 0.19, 0.026),
            (1.691, 0.257, 0.157, 0.004),
            (1.745, 0.216, 0.143, -0.016),
            (1.795, 0.107, 0.097, -0.002),
        ],
        t,
    )
    r = 0.004 * sin(33 * t + 2 * a) + 0.004 * cos(6 * a + 9 * t)
    p = P((x + r) * sin(a), b + (d + r) * cos(a), z)
    return (
        p,
        mix("Pelvis", "Chest", ease((t - 0.07) / 0.613)),
        uv(514 + 23 * sin(a) + 7 * sin(9 * a), 988 - 184 * t),
    )


grid(21, 37, body, painted)
for j in range(2):

    def belt(t, v):
        a = tau * v
        return (
            P(
                (0.222 - 0.02 * j) * sin(a),
                (0.176 - 0.008 * j) * cos(a) + 0.019,
                1.147 + 0.077 * j + 0.062 * t + 0.028 * (1 - j) * sin(a + 0.19),
            ),
            pelvis,
            uv(452 + 18 * cos(6 * a), 681 - 33 * j - 23 * t),
        )

    grid(4, 31, belt, painted)
    for t in (0, 1):
        tube(lambda v: belt(t, v)[0], 0.003, pelvis, hide, 32, 4)
    clasp(belt(0.5, -0.024)[0] + F * 0.012, R * 0.041, F * 0.003, Z * 0.028, pelvis)
    for i in range(21):
        p, w, _ = belt(0.5, 0.041 + i * 0.044)
        bead(p, 0.005, pelvis, bronze)


# The gorget sits inside the edges of a broad leather mantle.
def mantle(t, v):
    a = tau * v
    z, x, y = profile(
        [
            (1.889, 0.124, 0.111),
            (1.847, 0.108, 0.107),
            (1.819, 0.134, 0.128),
            (1.796, 0.201, 0.143),
            (1.757, 0.286, 0.167),
            (1.692, 0.318, 0.201),
        ],
        t,
    )
    p = P(
        x * sin(a), y * cos(a) - 0.011, z - 0.038 * cos(a) - 0.064 * t * t * cos(a * 4)
    )
    return p, torso, uv(517 + 27 * sin(3 * a), 277 + 66 * t)


grid(14, 47, mantle, painted, True)
for t in (0.012, 0.214, 0.296, 0.935, 0.995):
    tube(lambda v: mantle(t, v)[0], 0.005, torso, black, 48, 5)
for i in range(31):
    bead(mantle(0.94, i / 31)[0], 0.0054, torso, bronze)
for s in sides:
    row = [
        P(0.106 * s, 0.18, 1.604),
        P(0.157 * s, 0.163, 1.709),
        P(0.207 * s, 0.071, 1.773),
        P(0.196 * s, -0.061, 1.778),
        P(0.156 * s, -0.171, 1.687),
        P(0.124 * s, -0.148, 1.51),
    ]
    for j in sides:
        tube(lambda t: path(row, t) + R * 0.021 * j, 0.004, torso, black, 21, 4)
    grid(
        21,
        4,
        lambda t, v: (
            path(row, t) + R * 0.021 * (v * 2 - 1),
            torso,
            uv(507 + 17 * v, 748 + 102 * t),
        ),
        painted,
    )
    clasp(row[1] + F * 0.009, R * 0.026, F * 0.002, Z * 0.026, torso)


# The broad bell skirt and paired split front panels of scalloped scales.
def skirt(t, v):
    gap = 0.036 + 0.108 * t * t
    a = gap + (tau - 2 * gap) * v
    r = 0.009 * t * sin(14 * a + 6 * t) + 0.009 * sin(a * 8 + 6 * t)
    z = 1.19 - t * (0.874 - 0.132 * sin(a) ** 2) + 0.017 * t**5 * cos(8 * a)
    p = P(
        (0.205 + 0.151 * t + r) * sin(a),
        (0.174 + 0.148 * t + r) * cos(a) - 0.013 * t * t,
        z,
    )
    j = a / tau * 10
    i = int(j)
    u = ease((t - 0.087) / 0.816)
    w = (
        (f"Hem.{i}", u * (i + 1 - j)),
        (f"Hem.{(i+1)%10}", u * (j - i)),
        ("Pelvis", 1 - u),
    )
    return p, w, uv(609 + 28 * sin(a) + 8 * cos(a * 3), 915 + 206 * t)


grid(22, 55, skirt, painted, True)
for v in (0, 0.009, 0.104, 0.302, 0.483, 0.517, 0.698, 0.896, 0.991, 1):
    tube(lambda t: skirt(t, v)[0], 0.0037, lambda t: skirt(t, v)[1], black, 27, 5)
for t in (0.976, 0.999):
    tube(lambda v: skirt(t, v)[0], 0.003, lambda v: skirt(t, v)[1], hide, 64, 5)
for s in sides:
    for j in range(4):
        for i in range(12 - j):

            def scale(t, v):
                u = 0.068 * i + 0.032 * (j % 2) + t * 0.074 + 0.011 * sin(v * pi) * t
                e = 0.027 * j + 0.024 * v + 0.005
                p, w, q = skirt(u, e if s > 0 else 1 - e)
                p += P(0.014 * s * sin(e * tau), 0.009 + 0.009 * t, 0)
                return p, w, uv(398 + 17 * v, 893 + 32 * i % 120 + 22 * t)

            grid(2, 4, scale, painted, s > 0)
            tube(
                lambda v: scale(1, v)[0], 0.0022, lambda v: scale(1, v)[1], smoke, 4, 3
            )
            if j == 0 or i % 3 == 0:
                p, w, _ = scale(0.681, 0.5)
                bead(p, 0.0039, w, bronze)
    # Riveted hip plates and flared lower border.
    p = P(0.239 * s, 0.008, 1.16)
    w = group(f"Tasset.{s}")
    for j in range(4):
        p0 = p + P(0.012 * j * s, 0, -0.056 * j)

        def hip_plate(t, v):
            b = 2.2 * (v - 0.477)
            return (
                p0
                + P(
                    s * (0.021 * cos(b) + 0.016 * t),
                    0.109 * sin(b),
                    0.021 - 0.087 * t + 0.016 * sin(b * 2),
                ),
                w,
                uv(583 + 28 * v, 884 + 51 * t),
            )

        grid(4, 11, hip_plate, painted, s < 0)
        tube(lambda v: hip_plate(1, v)[0], 0.004, w, black, 12, 4)
        for v in (0.11, 0.884):
            bead(hip_plate(0.632, v)[0], 0.006, w, bronze)
# Hanging weight, pierced strap, tally tags, and folded tongs.
w = group("Tongue")
p = P(0.159, 0.183, 1.203)
ring(p, R * 0.024, Z * 0.03, 0.005, w, brass)
bar(p - Z * 0.026, p - Z * 0.096, 0.012, w, smoke)
oval(p - Z * 0.147, R * 0.046, F * 0.043, Z * 0.064, smoke, w, 15, 11)
ring(p - Z * 0.147, R * 0.046, F * 0.042, 0.004, w, bronze)
w = group("Lanyard")
p = P(0.068, 0.207, 1.243)
cube(p - Z * 0.194, R * 0.022, F * 0.009, Z * 0.201, w, painted, (458, 792))
for i in range(9):
    c = p + P(0, 0.009, -0.014 - 0.041 * i)
    oval(c, R * 0.007, F * 0.004, Z * 0.007, obsidian, w, 8, 5)
    ring(c + F * 0.003, R * 0.008, Z * 0.008, 0.0014, w, bronze, 9, 4)
clasp(p + P(0, 0.018, -0.357), R * 0.024, F * 0.002, Z * 0.019, w)
w = group("Tongs")
p = P(-0.111, 0.211, 1.226)
ring(p - Z * 0.112, R * 0.053, Z * 0.07, 0.007, w, bronze)
bar(p, p - Z * 0.233, 0.009, w, smoke)
for s in sides:
    arc(
        [
            p + P(0.033 * s, 0, -0.162),
            p + P(0.021 * s, 0.014, -0.241),
            p + P(0.004 * s, 0.002, -0.301),
        ],
        0.006,
        w,
        brass,
    )
    bead(p + P(0.029 * s, 0.004, -0.168), 0.008, w, brass)
w = group("Rod")
p = P(-0.237, 0.101, 1.161)
q = p + P(-0.116, 0.062, -0.292)
bar(p, q, 0.016, w, smoke, 5, 10)
for t in (0.14, 0.19, 0.61, 0.954):
    seam(p.lerp(q, t), q - p, 0.018, w, bronze)
w = group("Tallies")
p = P(0.224, 0.131, 1.148)
for i in range(4):
    q = p + P(0.004 * i, 0.033 * (i == 0), -0.031)
    d = P((i - 1) * 0.024, -0.014 * i, -0.079 - 0.009 * (i % 2))
    bar(p, q, 0.007, w, black)
    ring(q, R * 0.009, Z * 0.018, 0.003, w, bronze)
    cube(q + d, R * 0.026, F * 0.005, d, w, painted if i % 2 else bronze, (607, 774))
    for j in range(4):
        c = q + d * (1.32 + 0.123 * j) + F * 0.006
        bar(
            c - R * 0.013,
            c + R * (0.002 + 0.003 * ((j * i) % 4)),
            0.0018,
            w,
            smoke,
            1,
            4,
        )
# Backing strips under the rear laces and a split stitched kick pleat.
for s in sides:
    tube(
        lambda t: body(0.21 + 0.523 * t, 0.5 + s * 0.043)[0] - F * 0.005,
        0.012,
        lambda t: body(0.21 + 0.523 * t, 0.5)[1],
        black,
        15,
        6,
    )
    for i in range(7):
        t = 0.23 + i * 0.071
        p, w, _ = body(t, 0.5 + s * 0.043)
        bead(p - F * 0.016, 0.006, w, bronze)
        row = [
            p - F * 0.014,
            body(t + 0.027, 0.5)[0] - F * 0.016,
            body(t + 0.062, 0.5 - s * 0.043)[0] - F * 0.014,
        ]
        arc(row, 0.003, w, hide, 8, 4)
    for j in range(2):
        v = 0.5 + s * (0.029 + 0.012 * j)
        tube(
            lambda t: skirt(t, v)[0] - F * 0.004,
            0.004,
            lambda t: skirt(t, v)[1],
            black,
            22,
            5,
        )
    for i in range(18):
        t = 0.076 + i * 0.049
        p, w, _ = skirt(t, 0.5 + s * 0.036)
        q = skirt(t + 0.019, 0.5 + s * 0.036)[0]
        bar(p - F * 0.004, q - F * 0.004, 0.0017, w, thread, 1, 4)
# Broken bell mantle. The collar is a continuous return and the lower
# edge has a chipped flange, bent out differently under each rivet line.
husk = group("Shell")
B = F * cos(0.304) - Z * sin(0.304)
A = Z * cos(0.304) + F * sin(0.304)


def lip_point(t, v):
    a = tau * v
    r, z = profile(
        [
            (0.247, -0.041),
            (0.224, 0.001),
            (0.182, 0.051),
            (0.134, 0.087),
            (0.122, 0.098),
            (0.12, 0.126),
            (0.106, 0.126),
            (0.105, 0.101),
            (0.113, 0.079),
            (0.197, 0.003),
            (0.233, -0.043),
            (0.247, -0.041),
        ],
        t,
    )
    irregular = (
        (1 + cos(a * 7 + 0.49)) * 0.023 + 0.006 * cos(9 * a) + 0.003 * sin(a * 34)
    )
    buckle = (0.004 * sin(5 * a + 4 * t) + 0.002 * cos(9 * a) + 0.001 * sin(25 * a)) * (
        0.67 + abs(2 * t - 1)
    )
    broken = ease((abs(t - 0.5) - 0.211) / 0.289)
    notch = gauss(v, 0.058, 0.031) + gauss(v, 0.808, 0.023)
    r += buckle - 0.024 * notch * broken
    z += broken * (irregular + 0.031 * notch - 0.031) + 0.002 * sin(6 * a)
    p = shell + (R * sin(a) + B * cos(a)) * r + A * z
    return p, husk, uv(345 + 39 * sin(a * 2) + 14 * cos(9 * a), 514 - 103 * t)


grid(18, 73, lambda t, v: lip_point(t * 0.553, v), painted)
grid(11, 73, lambda t, v: lip_point(0.553 + 0.447 * t, v), pewter)
for t in (0.006, 0.039, 0.358, 0.442, 0.504, 0.617, 0.981):
    tube(
        lambda v: lip_point(t, v)[0],
        0.0033,
        husk,
        bronze if t in (0.039, 0.442) else smoke,
        76,
        4,
    )
for j in range(7):
    v = (j + 0.426) / 7
    tube(lambda t: lip_point(t * 0.364, v + 0.021 * t)[0], 0.0036, husk, smoke, 15, 4)
    for i in range(3):
        p = lip_point(0.084 + i * 0.097, v + 0.007 * i)[0]
        bead(p, 0.006, husk, bronze)
    for i in range(4):
        p = lip_point(0.059, v + 0.036 * i)[0]
        bead(p, 0.005, husk, smoke)
        bead(p + A * 0.004, 0.003, husk, brass)
    for i in range(2):
        bead(lip_point(0.417, v + 0.072 * i)[0], 0.004, husk, brass)
# Plate seam, uneven scratches and two irregular cracks left unfilled.
for v in (0.054, 0.808):
    row = [
        lip_point(t * 0.034, v + 0.006 * sin(t * 2.41))[0] + A * 0.001
        for t in range(10)
    ]
    arc(row, lambda t: 0.0031 * (1.01 - t), husk, obsidian, 17, 4)
for i in range(23):
    v = rng.random()
    t = rng.uniform(0.039, 0.235)
    arc(
        [lip_point(t + j * 0.018, v + 0.007 * j)[0] + A * 0.001 for j in range(3)],
        0.00083,
        husk,
        ashhair,
        4,
        3,
    )
for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.093 - 0.012 * t + 0.008 * cos(t * 39),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.196)),
        painted,
        21,
        16,
        tex(631, 408, 34, 64),
    )
    oval(k, R * 0.089, F * 0.083, Z * 0.078, painted, low, 15, 9, uv(681, 531))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.077 - 0.024 * t + 0.008 * cos(41 * t),
        low,
        painted,
        17,
        14,
        tex(645, 466, 37, 72),
    )
    # Four heavy cuff bands lock the glove over the outer sleeve.
    for j in range(4):

        def band(t, v):
            r = 0.079 - 0.0058 * j + 0.002 * cos(tau * t)
            return (
                k.lerp(h, 0.198 + 0.176 * j + 0.161 * t)
                + r * (x * cos(tau * v) + u * sin(tau * v)),
                low,
                uv(566 + 26 * v, 527 + 36 * t),
            )

        grid(5, 16, band, painted, True)
        for t in (0, 1):
            tube(lambda v: band(t, v)[0], 0.0037, low, black, 14, 4)
        for i in range(7):
            bead(band(0.537, i / 7)[0], 0.0047, low, bronze)
    oval(h - n * 0.033, x * 0.055, u * 0.054, n * 0.045, black, low, 13, 7)
    # Stepped leather and iron shoulder plates.
    for j in range(2):

        def scale(t, v):
            b = tau * v
            p = a + P(
                s * 0.041 * j + 0.129 * sin(t * 1.54) * sin(b),
                0.139 * sin(t * 1.54) * cos(b),
                0.078 - 0.089 * j - 0.121 * t * t - 0.021 * cos(4 * b) * t**3,
            )
            return p, high, uv(648 + 22 * sin(b), 314 + 54 * t)

        grid(7, 18, scale, painted, True)
        for t in (0.926, 0.998):
            tube(lambda v: scale(t, v)[0], 0.004, high, black, 21, 4)
        for i in range(12):
            bead(scale(0.938, i / 12)[0], 0.005, high, bronze)
    # All fingers wrap below the flange, thumb hooks above.
    palm = shell + P(s * 0.202, -0.049, -0.079)
    oval(h, R * 0.049, F * 0.061, Z * 0.052, black, hand)
    oval(
        palm,
        P(0.064 * s, -0.034, 0),
        P(0.038 * s, 0.073, -0.014),
        Z * 0.036,
        painted,
        hand,
        15,
        9,
        uv(508, 542),
    )
    for j in range(5):
        w = group(f"Finger.{s}.{j}")
        if j == 0:
            row = [
                P(0.228, -0.079, -0.059),
                P(0.239, -0.046, -0.013),
                P(0.228, -0.022, 0.021),
                P(0.209, -0.007, 0.038),
            ]
        else:
            y = 0.079 - 0.033 * j
            z = -0.081 - 0.011 * cos(j * 1.7) - 0.008 * (3 - j)
            row = [
                P(0.222, y - 0.014, z),
                P(0.181, y, z - 0.024),
                P(0.141, y + 0.009, z - 0.017),
                P(0.113, y + 0.011, z + 0.01),
            ]
        row = [shell + P(s * p.dot(R), p.dot(F), p.z) for p in row]
        tube(
            lambda t: path(row, t),
            lambda t: 0.017 * (1 - 0.23 * t + 0.069 * cos(pi * 5 * t)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.369)),
            painted,
            10,
            6,
            tex(481, 554, 17, 25),
        )
        oval(row[-1], R * 0.013, F * 0.014, Z * 0.013, black, w, 9, 5)
        for b, c in zip(row[1:3], row[2:]):
            seam(b, c - b, 0.014, w, black)
# Four concave fronts of sound emerge from the bell in quick succession.
for i in range(4):
    w = group(f"Note.{i}")

    def wave(t):
        a = pi * (2 * t - 1)
        return shell + P(0.023 * cos(a), 0.002 * cos(2 * a), 0.016 * sin(a))

    tube(wave, 0.00057, w, fire, 31, 4)
    for j in range(6):
        p = wave(j / 6)
        bead(p, 0.00095, w, fire)


# Measured facial landmarks from the 2x detail of the portrait.
def portrait(x, y):
    return uv(368 + x / 2, 34 + y / 2)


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
    (-0.061, 0.091, 0.004, 0.105, 0.011),
    (-0.048, 0.096, 0.001, 0.102, 0.03),
    (-0.039, 0.099, 0, 0.102, 0.033),
    (-0.032, 0.101, -0.002, 0.104, 0.031),
    (-0.027, 0.103, -0.005, 0.107, 0.03),
    (-0.015, 0.105, -0.007, 0.108, 0.024),
    (-0.006, 0.105, -0.008, 0.108, 0.019),
    (0.003, 0.105, -0.009, 0.109, 0.014),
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
    sx = 298 + 1079 * abs(x) - 607 * depth
    blend = ease((0.709 - part) / 0.39)
    sx = (1 - blend) * sx + blend * ((335 + 13 * sin(abs(a) * 2.5) + 91 * z))
    sy = (267 - 1258 * z - 10 * sin(abs(a))) * (1 - blend) + blend * (
        318 - 362 * z + 6 * cos(a * 6)
    )
    return (
        skull + P(x, depth, z),
        head,
        portrait(min(367, max(191, sx)), max(108, min(423, sy))),
    )


grid(73, 61, face_point, painted)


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
        uv(548 + 9 * sin(a * 3), 274 - 51 * t + 5 * sin(a)),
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
        return pinna(x, h + 0.191 * x, z), head, portrait(398 + x * 821, 291 - z * 1077)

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
        portrait(391, 325),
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
        portrait(395, 294),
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
            tex(565, 149, 4, 9),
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
                + Z * (0.0028 * cos(q) + (0.0079 if j == 1 else -0.0059) * sin(q))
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
                portrait(281 + 24 * cos(t * pi), 255 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.021 + 0.008 * sin(t * pi) - 0.002 * t, 0.001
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
    x = 0.033 * (2 * t - 1)
    return local(x, -0.081 + 0.0035 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0022)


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
            portrait(239 + 38 * cos(pi * t), 365 - j * 10 * v),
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
    wrinkle(0.013, -0.049, 0.008, 0.012, -0.002, ridge, 0.00081)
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


# Short salt and pepper crop. The crest sweeps up and back, breaking into
# narrow silver tufts above the ears, shadowed against the nape.
def crop(t, v):
    a = tau * v
    u = t * (
        0.937
        + 0.939 * (1 - cos(a))
        + 0.142 * sin(a * 2) ** 2
        - 0.383 * gauss(cos(a), -0.071, 0.362)
        + 0.061 * cos(5 * a)
    )
    r = 1 + 0.008 * cos(a * 27 + u * 7)
    p = skull + P(
        0.117 * sin(u) * sin(a) * r, 0.13 * sin(u) * cos(a) * r - 0.015, 0.157 * cos(u)
    )
    return p, head, uv(502 + 14 * cos(a * 8 + u), 86 + 4 * t)


grid(24, 53, crop, painted, True)
for j in range(506):
    t = rng.uniform(0.01, 0.998)
    v = rng.random()
    p = crop(t, v)[0]
    a = v * tau
    flow = (P(0.11, -1, -0.54) + Z * (cos(a) * 1.12 + 0.43)).normalized()
    radial = (p - skull).normalized()
    d = (flow - flow.dot(radial) * radial).normalized()
    mat = rng.choices([ashhair, silverhair, cinder, slate], [0.27, 0.12, 0.34, 0.27])[0]
    length = rng.uniform(0.017, 0.037)
    loft = rng.uniform(0.008, 0.015)
    tube(
        lambda u: p + radial * (loft * sin(u * 2.19) - 0.004) + u * length * d,
        lambda u: 0.0051 * (1.019 - u),
        head,
        mat,
        3,
        3,
    )
for s in sides:
    for i in range(20):
        p = skull + P(0.103 * s, 0.023, 0.037 + i * 0.0021)
        row = [p, p + P(0.006 * s, -0.018, -0.021), p + P(0.003 * s, -0.031, -0.033)]
        arc(
            row,
            lambda t: 0.0016 * (1.018 - t),
            head,
            silverhair if i % 4 == 0 else slate,
            6,
            4,
        )
for j in range(71):
    v = j / 71
    row = [
        crop(0.419 + i * 0.073, v + 0.007 * sin(i * 0.931 + j * 0.469))[0]
        for i in range(9)
    ]
    tube(
        lambda t: skull + (path(row, t) - skull) * 1.022,
        lambda t: 0.0031 * (0.167 + 0.861 * sin(pi * t)),
        head,
        rng.choice([ashhair, slate, cinder]),
        9,
        4,
    )
for j in range(47):
    a = (j - 23) * 0.049
    row = [
        skull
        + P(
            0.117 * sin(a),
            -0.016 - 0.129 * cos(a) * sin(u),
            0.153 * cos(u) * cos(a * 0.79),
        )
        for u in (0.183, 0.367, 0.774, 0.934, 1.239, 1.419, 1.771, 1.93)
    ]
    tube(
        lambda t: path(row, t),
        lambda t: 0.0052 * (0.167 + 0.861 * sin(pi * t)),
        head,
        rng.choice([ashhair, slate, cinder]),
        8,
        5,
    )
ash.finish("Edda Quill")
counts = dict(Idle=116, Move=46, Attack=80, Hit=26, Victory=86, Yield=74)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    listen = beat("Idle", 0.141, 0.378, 0.521, 0.866)
    gather = cue(3, 21, 25, 39)
    tilt = cue(15, 36, 55, 73)
    toll = cue(31, 45, 52, 64)
    recoil = cue(49, 57, 63, 80)
    hit = beat("Hit", 0, 0.231, 0.271, 0.683)
    catch = beat("Hit", 0.161, 0.511, 0.587, 0.988)
    rise = beat("Victory", 0.038, 0.345, 0.617, 0.938)
    praise = beat("Victory", 0.202, 0.533, 0.668, 0.991)
    bow = beat("Yield", 0.013, 0.583)
    hush = beat("Yield", 0.287, 0.983)
    key("Root")
    shift = P(
        0.041 * step - 0.029 * gather + 0.022 * toll - 0.055 * hit + 0.043 * bow,
        0.013 * air - 0.046 * gather + 0.106 * toll - 0.096 * hit - 0.11 * bow,
        -0.018
        + 0.013 * air
        - 0.021 * walk
        + 0.019 * walk * cos(phase * 2)
        - 0.071 * gather
        - 0.058 * toll
        - 0.061 * hit
        - 0.313 * bow,
    )
    waist = Q(
        Z, 0.103 * step - 0.119 * gather + 0.121 * toll - 0.153 * hit + 0.119 * bow
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.126 * step
            - 0.221 * gather
            + 0.162 * toll
            + 0.079 * recoil
            - 0.246 * hit
            + 0.16 * catch
            - 0.087 * listen
            + 0.185 * rise
            - 0.137 * hush,
        )
        @ Q(
            R,
            0.027 * air
            + 0.064 * listen
            + 0.123 * gather
            + 0.196 * toll
            - 0.143 * recoil
            - 0.178 * hit
            + 0.121 * catch
            - 0.087 * praise
            + 0.422 * hush,
        )
        @ Q(
            F, 0.031 * step - 0.074 * gather + 0.093 * toll - 0.153 * hit - 0.094 * hush
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.679) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.142
            - 0.098 * walk
            + 0.092 * air
            + 0.184 * gather
            - 0.241 * toll
            - 0.332 * listen
            - 0.193 * hit
            - 0.185 * rise
            + 0.149 * hush,
        )
        @ Q(
            R,
            -0.106
            + 0.032 * air
            + 0.381 * listen
            + 0.228 * gather
            - 0.156 * tilt
            + 0.157 * recoil
            - 0.051 * walk * cos(phase * 2)
            - 0.14 * hit
            - 0.242 * praise
            + 0.492 * hush,
        )
        @ Q(F, -0.148 * listen + 0.173 * hit - 0.111 * catch + 0.103 * rise)
    )
    key("Head", nod, pivot - neck)
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.58) / 0.42)
        dest = h + P(
            0.011 * s * walk * sin(pi * lift),
            walk * (0.174 - 0.348 * min(1, u / 0.58) + 0.348 * ease(lift))
            - 0.137 * bow
            + 0.11 * s * bow,
            0.103 * walk * sin(pi * lift) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.266 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        key(
            f"Tasset.{s}",
            Q(R, 0.199 * step * s + 0.141 * toll + 0.101 * hit + 0.345 * bow)
            @ Q(F, s * (-0.18 * bow - 0.084 * gather - 0.072 * walk)),
        )
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.012 * idle * sin(phase + a)
            + 0.052 * walk * sin(phase - a)
            + 0.103 * toll
            + 0.059 * hit
            + 0.124 * bow
            + 0.031 * rise
        )
        key(
            f"Hem.{i}",
            Q(),
            P(
                sin(a) * drag + 0.027 * step,
                cos(a) * drag - 0.098 * step * sin(a) + 0.043 * toll + 0.077 * bow,
                -0.176 * bow
                + 0.024 * walk * sin(2 * phase + a)
                - 0.059 * gather
                + 0.022 * rise,
            ),
        )
    for i, n in enumerate(("Tongue", "Tallies", "Tongs", "Lanyard", "Rod")):
        lag = i * 0.408
        key(
            n,
            Q(
                R,
                0.041 * air
                + 0.29 * walk * sin(phase + lag)
                + 0.081 * gather
                - 0.137 * toll
                + 0.148 * recoil
                + 0.221 * hit
                - 0.096 * rise
                + 0.337 * bow,
            )
            @ Q(
                F,
                0.022 * air
                + 0.134 * step
                + 0.072 * gather
                - 0.152 * toll
                + 0.174 * hit
                - 0.082 * rise
                + 0.078 * bow,
            ),
        )
    # The gloved hands drive a single rigid shell. Solve back to both shoulders.
    bell = (
        Q(
            Z,
            -0.062 * step - 0.193 * gather + 0.121 * hit - 0.135 * catch + 0.211 * rise,
        )
        @ Q(
            R,
            0.047 * air
            + 0.064 * walk * cos(phase * 2)
            - 0.177 * listen
            - 0.257 * gather
            + 1.208 * tilt
            + 0.176 * toll
            - 0.298 * recoil
            + 0.216 * hit
            - 0.208 * catch
            - 0.216 * praise
            + 0.357 * hush,
        )
        @ Q(
            F,
            0.081 * air
            + 0.079 * step
            - 0.178 * listen
            + 0.229 * gather
            + 0.059 * toll
            - 0.298 * hit
            + 0.086 * catch
            - 0.129 * rise
            + 0.312 * hush,
        )
    )
    offset = P(
        0.029 * air
        - 0.032 * step
        + 0.071 * listen
        - 0.103 * gather
        + 0.049 * hit
        - 0.061 * catch
        + 0.062 * rise
        - 0.129 * bow,
        0.019 * air
        + 0.021 * walk * cos(phase * 2)
        - 0.038 * listen
        - 0.036 * gather
        + 0.067 * tilt
        + 0.188 * toll
        - 0.049 * hit
        + 0.018 * praise
        + 0.093 * bow,
        0.024 * air
        - 0.022 * walk
        + 0.026 * walk * cos(phase * 2)
        + 0.143 * listen
        - 0.156 * gather
        + 0.066 * tilt
        - 0.118 * toll
        + 0.052 * recoil
        + 0.022 * hit
        - 0.127 * catch
        + 0.254 * rise
        + 0.227 * praise
        - 0.344 * bow
        - 0.217 * hush,
    )
    key("Shell", bell, offset)
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        end = shell + offset + bell @ (h - shell)
        top, bottom, extra = solve(a, k, h, start, end, P(0.71 * s, -0.033, -0.774))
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
                        0.037 * air
                        - 0.065 * gather
                        + 0.057 * toll
                        - 0.061 * hit
                        + 0.064 * catch
                        - 0.042 * praise
                        + 0.069 * hush
                    )
                    * (0.728 + 0.079 * j),
                ),
            )
    # Four sound fronts splay into a cone. Each one fades at its strike radius.
    origin = shell + offset + bell @ (A * 0.125)
    for i in range(4):
        n = f"Note.{i}"
        u = cue(33 + i * 3, 52, 59 + i, 67 + i * 2)
        r = cue(33 + i * 3, 52, 53 + i, 59 + i)
        p = origin.lerp(P(0, 2.174 - 0.374 * i, 1.341 + 0.061 * i), u)
        key(n, Q(R, -0.081 + 0.031 * i), p - shell)
        b = rig.pose.bones[n]
        b.scale = (0.001 + r * (40.4 - i * 8.83),) * 3
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
