"""Dilla Crimp, Court of Hide and Horn. Blender -- model.glb, 24 fps."""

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
    "Court of Hide and Horn",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/dilla_crimp.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Pelt Court", bpy.data.armatures.new("Stove tender")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 18 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(289)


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
core.inputs["Emission Color"].default_value = (1, 0.224, 0.023, 1)
core.inputs["Emission Strength"].default_value = 2.398
hip = P(0, 0, 1.117)
chest = P(0, 0.004, 1.611)
neck = P(0, 0.004, 1.812)
skull = P(0, 0.024, 1.939)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
tin = P(0.085, 0.446, 1.383)
lid = tin + P(0, -0.132, 0.083)
bone_at("Tin", tin)
bone_at("Hinge", lid, "Tin")
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.106, 0, 1.11)
    k = P(s * 0.124, 0.081 - 0.056 * s, 0.537)
    h = P(s * 0.142, -0.014 - 0.066 * s, 0.129)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.205 * s, -0.021, 1.679)
    k = P(s * 0.306, 0.127, 1.393) if s < 0 else P(0.354, 0.086, 1.319)
    h = P(-0.237, 0.302, 1.677) if s < 0 else P(0.296, 0.353, 1.297)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h, "Tin" if s > 0 else "Root")
    bone_at(f"Ear.{s}", skull + P(0.081 * s, -0.048, 0.078), "Head")
    for j in range(5):
        base = (
            h + P(0.027, 0.049, 0.062 + 0.009 * j)
            if s < 0
            else h + P(-0.041, 0.089, 0.023 - 0.022 * j)
        )
        bone_at(f"Finger.{s}.{j}", base, f"Hand.{s}")
seal = P(-0.188, 0.327, 1.829)
bone_at("Wax", seal, "Hand.-1")
bone_at("Jaw", skull + P(0, 0.044, -0.056), "Head")
bone_at("Apron", P(0, 0.176, 1.163), "Pelvis")
for i in range(10):
    a = i * tau / 10
    bone_at(f"Hem.{i}", P(0.329 * sin(a), 0.338 * cos(a), 0.393))
for name, x, y, z in [
    ("Brush", 0.16, 0.219, 1.183),
    ("Sieve", 0.089, 0.221, 1.125),
    ("Pouch", -0.117, 0.204, 1.21),
    ("Towel", 0.218, 0.11, 1.102),
]:
    bone_at(name, P(x, y, z), "Pelvis")
# Root to tip. A long S bend, pushed sideways by the wooden apron ties.
tail = [
    P(0, -0.142, 1.039),
    P(0.071, -0.416, 1.008),
    P(0.326, -0.648, 1.217),
    P(0.541, -0.744, 1.524),
    P(0.691, -0.788, 1.881),
    P(0.744, -0.71, 2.125),
    P(0.631, -0.562, 2.298),
    P(0.417, -0.423, 2.371),
    P(0.17, -0.337, 2.331),
]
for i, p in enumerate(tail):
    bone_at(f"Brush.{i}", p, "Pelvis" if i == 0 else f"Brush.{i-1}")
for i in range(9):
    bone_at(f"Coals.{i}", tin)
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")
black = material("Coal", (0.007, 0.006, 0.006))
ashhair = material("Silver ash", (0.261, 0.217, 0.172))
chestnut = material("Russet", (0.134, 0.039, 0.013))
mouse = material("Amber", (0.061, 0.028, 0.016))
claret = material("Garnet", (0.088, 0.009, 0.007))
fleece = material("Chin", (0.371, 0.234, 0.136))
hazel = material("Pad", (0.058, 0.033, 0.018))
dew = material("Reflection", (0.914, 0.879, 0.794))
for m in (iron, smoke, pewter):
    m.metallic = 0.539
    m.roughness = 0.395


def gauss(a, c, r):
    return exp(-(((a - c) / r) ** 2))


amber = material("Amber iris", (0.206, 0.089, 0.031))


# Sweep with parallel transport to keep the white flame following the curl.
def tangent(t):
    return (
        path(tail, min(1, t + 0.0006)) - path(tail, max(0, t - 0.0006))
    ).normalized()


axes = [R]
for i in range(73):
    a = tangent(i / 72)
    axes.append((axes[-1] - a * axes[-1].dot(a)).normalized())
axes = axes[1:]


def plume(t, v):
    axis = tangent(t)
    x = path(axes, t).normalized()
    y = axis.cross(x).normalized()
    angle = tau * v + 0.249 * sin(t * 13)
    d = x * cos(angle) + y * sin(angle)
    r = profile(
        [
            (0.041,),
            (0.141,),
            (0.174,),
            (0.211,),
            (0.233,),
            (0.201,),
            (0.134,),
            (0.087,),
            (0.004,),
        ],
        t,
    )[0]
    r *= 1 + 0.047 * cos(17 * angle + 27 * t) + 0.012 * sin(9 * angle - 4 * t)
    p = path(tail, t) + r * d
    j = min(7, int(t * 8))
    w = mix(f"Brush.{j}", f"Brush.{j+1}", t * 8 - j)
    return p, w, d


def fur_patch(t, v):
    return uv(
        765 + 22 * cos(v * tau * 4) + 15 * sin(t * 11),
        274 + 79 * t + 6 * cos(tau * v * 2),
    )


grid(60, 37, lambda t, v: (*plume(t, v)[:2], fur_patch(t, v)), painted)
for j in range(634):
    t = rng.uniform(0.032, 0.995)
    v = rng.random()
    p, w, d = plume(t, v)
    u = tangent(t)
    b = u.cross(d)
    length = rng.uniform(0.067, 0.21) * (0.89 - 0.661 * ease((t - 0.782) / 0.229))
    twist = rng.uniform(-0.033, 0.033)
    lift = rng.uniform(0.021, 0.089) * (0.98 - 0.694 * ease((t - 0.761) / 0.238))
    r = rng.uniform(0.005, 0.02)

    def lock(f):
        return (
            p
            + u * (length * f)
            + d * (lift * f - 0.017 + 0.012 * sin(f * pi))
            + b * (twist * f + 0.005 * sin(f * 6))
        )

    cord = rng.random()
    m = painted if cord < 0.722 else chestnut if cord < 0.926 else russet
    if j % 5 == 0:
        m = cone
    tube(
        lock,
        lambda f: r * (1.02 - f**1.34),
        w,
        m,
        4,
        3,
        lambda f, k: fur_patch(t - f * 0.181, v + 0.022 * k),
    )
# A pale stripe and broken, silvery guard hairs from the crook to the tip.
for i in range(107):
    t = rng.uniform(0.524, 0.837)
    v = 0.57 + 0.107 * sin(t * 17) + rng.gauss(0, 0.026)
    p, w, d = plume(t, v)
    u = tangent(t)
    row = [p, p + 0.017 * d + 0.037 * u, p + 0.048 * d + 0.094 * u]
    arc(row, lambda t: 0.004 * (1.011 - t), w, fleece if i % 3 else linen, 5, 3)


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
            uv(384 + 13 * cos(a * 4), 1232 + 97 * t),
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
            uv(378 + 22 * cos(tau * v), 1434 - 105 * t),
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
            (1.064, 0.221, 0.174, 0.007),
            (1.233, 0.209, 0.169, 0.013),
            (1.369, 0.186, 0.152, 0.013),
            (1.527, 0.205, 0.179, 0.021),
            (1.606, 0.211, 0.153, 0.026),
            (1.661, 0.227, 0.157, 0.004),
            (1.721, 0.184, 0.143, -0.016),
            (1.768, 0.117, 0.097, -0.002),
        ],
        t,
    )
    r = 0.004 * sin(33 * t + 2 * a) + 0.004 * cos(6 * a + 9 * t)
    p = P((x + r) * sin(a), b + (d + r) * cos(a), z)
    return (
        p,
        mix("Pelvis", "Chest", ease((t - 0.07) / 0.613)),
        uv(447 + 27 * sin(a) + 9 * sin(a * 4), 571 - 147 * t),
    )


grid(26, 43, body, painted)


def collar(t, v):
    a = 0.164 + (tau - 0.328) * v
    return (
        P(
            (0.131 - 0.02 * t) * sin(a),
            (0.129 - 0.016 * t) * cos(a) - 0.016,
            1.696 + t * (0.112 - 0.043 * cos(a)),
        ),
        torso,
        uv(453 + 12 * cos(4 * a), 421 - 42 * t),
    )


grid(7, 29, collar, painted)
for t in (0.924, 1):
    tube(lambda v: collar(t, v)[0], 0.004, torso, leather, 29, 5)
for j in range(2):

    def belt(t, v):
        a = tau * v
        return (
            P(
                (0.225 - 0.015 * j) * sin(a),
                (0.193 - 0.007 * j) * cos(a) + 0.009,
                1.162 + 0.093 * j + 0.053 * t + 0.022 * (1 - j) * sin(a + 0.64),
            ),
            pelvis,
            uv(443 + 19 * cos(6 * a), 667 - 45 * j - 26 * t),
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
            - (0.876 - 0.101 * layer) * t
            + 0.021 * t * t * sin(a * 2)
            + 0.018 * t**5 * sin(11 * a)
        )
        p = P(
            (0.206 + 0.154 * t + r) * sin(a),
            (0.173 + 0.151 * t + r) * cos(a) - 0.034 * t * t,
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
                uv(661 + 11 * sin(a) + 7 * cos(a * 5), 1096 + 89 * t)
                if layer
                else uv(491 + 14 * sin(a * 4), 1127 + 78 * t)
            ),
        )

    grid(19, 55, fall, painted, True)
    for v in (0, 0.007, 0.274, 0.726, 0.993, 1):
        tube(
            lambda t: fall(t, v)[0],
            0.0038,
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
# Faded wine quilting. Carry a matching diamond pattern onto the mitts.
for s in sides:
    for j in range(15):
        tube(
            lambda t: body(t, j / 15 + s * 0.256 * t)[0],
            0.0028,
            lambda t: body(t, 0)[1],
            claret,
            21,
            4,
        )
    for j in range(12):
        v = (j + 0.02) / 12

        def seam_at(t):
            return fall(t, v + s * 0.22 * t * (1 - v) * v * 3)

        tube(lambda t: seam_at(t)[0], 0.0034, lambda t: seam_at(t)[1], claret, 17, 3)
for i in range(3):
    p, w, _ = body(0.338 + 0.195 * i, 0)
    p += F * 0.011
    bar(p - R * 0.054, p + R * 0.054, 0.007, w, brass)
    ring(p, R * 0.038, Z * 0.012, 0.0035, w, brass, 11, 4)
    for s in sides:
        c = p + R * 0.046 * s
        oval(c, R * 0.016, F * 0.006, Z * 0.019, bronze, w, 9, 5)
        bead(c + F * 0.007, 0.006, w, brass)


# Worn apron. The projecting pocket is a separate gusset with a turned lip.
def apron(t, v):
    a = 1.662 * (v - 0.5) - 0.051
    l = 0.021 * t * sin(a * 7)
    p = P(
        (0.259 + 0.114 * t + l) * sin(a),
        (0.216 + 0.112 * t + l) * cos(a),
        1.175 - t * (0.557 - 0.021 * sin(a * 2)),
    )
    return p, mix("Pelvis", "Apron", ease(t / 0.716)), uv(472 + 65 * v, 879 + 162 * t)


grid(15, 27, apron, painted, True)
for v in (0.012, 0.986):
    tube(lambda t: apron(t, v)[0], 0.0047, lambda t: apron(t, v)[1], hide, 15, 4)
for t in (0.182, 0.267, 0.976):
    tube(lambda v: apron(t, v)[0], 0.004, lambda v: apron(t, v)[1], leather, 22, 4)
for i in range(22):
    p, w, _ = apron(0.971, i / 22)
    q = apron(0.971, (i + 0.529) / 22)[0]
    bar(p + F * 0.003, q + F * 0.003, 0.0019, w, thread, 1, 4)


def pocket(t, v):
    p, w, _ = apron(0.222 + t * 0.371, 0.013 + 0.302 * v)
    return (
        p + P(-0.013, 0.045 * sin(v * pi) * (1 - 0.861 * t), 0),
        w,
        uv(339 + 41 * v, 813 + 119 * t),
    )


grid(8, 13, pocket, painted, True)
tube(
    lambda v: pocket(0.051, v)[0], 0.005, lambda v: pocket(0.051, v)[1], leather, 14, 5
)
bar(P(-0.18, 0.203, 1.006), P(-0.172, 0.202, 1.136), 0.027, pelvis, bronze, 4, 10)
w = group("Sieve")
p = P(0.089, 0.241, 1.127)
b = p + P(0.012, 0.107, -0.291)
ring(p, R * 0.021, Z * 0.03, 0.004, w, brass)
bar(p - Z * 0.026, b, 0.008, w, brass)
oval(b, R * 0.044, F * 0.009, Z * 0.053, bronze, w, 14, 7)
ring(b, R * 0.043, Z * 0.053, 0.0032, w, brass)
for i in range(-2, 3):
    for j in range(-2, 3):
        if i * i + j * j <= 5:
            bead(b + P(0.012 * i, 0.008, 0.015 * j), 0.0037, w, black)
w = group("Pouch")
p = P(-0.117, 0.234, 1.184)
bar(p, p + P(0, 0.093, -0.193), 0.009, w, hide)
ring(p + P(0, 0.093, -0.177), R * 0.017, Z * 0.026, 0.004, w, brass)


def purse(t, v):
    a = tau * v
    r = 0.023 + 0.032 * sin(t * pi) ** 3 + 0.007 * cos(t * pi * 2) + 0.004 * sin(a * 8)
    return (
        p + P(r * sin(a), 0.093 + r * cos(a), -0.177 - 0.147 * t),
        w,
        uv(399 + 24 * sin(a), 867 + 75 * t),
    )


grid(11, 19, purse, painted, True)
for j in (1, 2):
    tube(lambda v: purse(0.079 * j, v)[0], 0.004, w, hide, 17, 4)
w = group("Brush")
p = P(0.165, 0.222, 1.175)
b = p + P(0.051, 0.079, -0.227)
ring(p, R * 0.02, Z * 0.028, 0.003, w, bronze)
bar(p, b, 0.011, w, leather)
cube(b, R * 0.033, F * 0.014, Z * 0.017, w, bronze)
for i in range(13):
    q = b + P(0.005 * i - 0.03, 0.005 * sin(i * 4), 0)
    bar(
        q,
        q - P(0.003 * sin(i), 0.003 * cos(i), 0.066 + 0.008 * sin(i * 3)),
        0.0037,
        w,
        brow,
    )
w = group("Towel")


def cloth(t, v):
    p = P(
        0.223 + 0.092 * t + 0.026 * cos(v * 15),
        0.177 - 0.106 * v + 0.011 * sin(t * 9),
        1.098 - 0.317 * t + 0.031 * t * t * sin(v * 12),
    )
    return p, w, uv(647 + 31 * v, 838 + 132 * t)


grid(14, 19, cloth, painted)
for i in range(14):
    p = cloth(1, i / 14)[0]
    bar(p, p + P(0.004, 0, -0.014 - 0.007 * cos(i)), 0.0024, w, linen, 1, 3)
# Fit the apron ties around the plume where it emerges from the belt.
for s in sides:
    row = [
        P(s * 0.196, -0.089, 1.191),
        P(0.137 * s, -0.156, 1.187),
        P(0.071 * s, -0.217, 1.19),
        P(0, -0.218, 1.207),
    ]
    arc(row, 0.011, pelvis, hide)
    arc(
        [
            row[-1],
            P(0.079 * s, -0.212, 1.238),
            P(0.11 * s, -0.172, 1.217),
            P(0.068 * s, -0.187, 1.193),
            row[-1],
        ],
        0.009,
        pelvis,
        leather,
    )
# Tilting box of apple charcoal, with peened corners and a working hinge.
w = group("Tin")


def pan(c, x, y, z, w):
    cube(c, x, y, z, w, painted, (534, 601))
    for s in sides:
        for j in sides:
            bar(c + x * s + y * j - z, c + x * s + y * j + z, 0.0036, w, smoke)


cube(tin - Z * 0.076, R * 0.153, F * 0.134, Z * 0.011, w, pewter)
for s in sides:
    pan(tin + F * 0.131 * s, R * 0.153, F * 0.006, Z * 0.084, w)
    pan(tin + R * 0.149 * s, R * 0.006, F * 0.13, Z * 0.084, w)
    for h in (-0.077, 0.082):
        bar(
            tin + P(-0.154, 0.132 * s, h), tin + P(0.154, 0.132 * s, h), 0.005, w, brass
        )
        bar(
            tin + P(0.152 * s, -0.134, h), tin + P(0.152 * s, 0.134, h), 0.005, w, brass
        )
    for i in range(4):
        bead(tin + P(0.128 * s, 0.138, 0.054 - i * 0.036), 0.0043, w, bronze)
lid_w = group("Hinge")
bar(lid - R * 0.155, lid + R * 0.155, 0.009, w, bronze)
axis = Z * 0.126 - F * 0.026
back = F * 0.008 + Z * 0.002
cube(lid + axis, R * 0.153, back, axis, lid_w, painted, (628, 443))
bar(lid - R * 0.153 + 2 * axis, lid + R * 0.153 + 2 * axis, 0.004, lid_w, brass)
for s in sides:
    bar(lid + R * 0.151 * s, lid + R * 0.151 * s + 2 * axis, 0.004, lid_w, brass)
    cube(lid + R * 0.152 * s + axis, F * 0.016, R * 0.004, axis, lid_w, pewter)


def charcoal(c, x, y, z, w, m, k):
    corners = [
        (-0.91, -1),
        (0.62, -1),
        (1, -0.664),
        (1, 0.8),
        (0.671, 1),
        (-0.911, 1),
        (-1, 0.418),
        (-1, -0.731),
    ]

    def lump(t, v):
        i = round(8 * v) % 8
        a, b = corners[i]
        r, h = [
            (0.001, -1),
            (0.772, -0.992),
            (1, -0.681),
            (0.938, 0.759),
            (0.726, 0.956),
            (0.001, 1),
        ][round(5 * t)]
        return (
            c
            + (a * x + b * y) * r * (1 + 0.091 * cos(6 * t + i * 3 + k))
            + z * (h + 0.112 * r * sin(i * 4 + k)),
            w,
            (t, v),
        )

    grid(5, 8, lump, m, x.cross(y).dot(z) < 0)


for i in range(45):
    p = tin + P(
        rng.uniform(-0.101, 0.101),
        rng.uniform(-0.074, 0.088),
        rng.uniform(-0.016, 0.084),
    )
    u = Q(P(rng.random(), rng.random(), rng.random()).normalized(), rng.random() * 3)
    charcoal(
        p,
        u @ (R * 0.024),
        u @ (F * 0.038),
        u @ (Z * 0.018),
        w,
        rng.choice([black, pewter, sable]),
        i,
    )
    bar(p + u @ (Z * 0.017), p + u @ P(0.004, 0.031, 0.017), 0.0015, w, smoke, 1, 4)
for i in range(9):
    cw = group(f"Coals.{i}")
    charcoal(tin, R * 0.018, F * 0.032, Z * 0.015, cw, black, i)
    for s in sides:
        bar(
            tin + P(0.014 * s, 0.027, 0.013),
            tin + P(0.004 * s, -0.021, 0.014),
            0.0039,
            cw,
            fire,
        )
        bead(tin + P(0.013 * s, 0.021 * s, 0.012), 0.005, cw, fire)
    # Detached motes follow the tumbling hot corners.
    for j in range(4):
        bead(
            tin
            + P(
                rng.uniform(-0.048, 0.048),
                rng.uniform(-0.059, 0.046),
                rng.uniform(0.021, 0.074),
            ),
            0.0047,
            cw,
            fire,
        )
for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    oval(a, R * 0.102, F * 0.105, Z * 0.087, painted, high, 16, 9, uv(432, 497))
    ring(
        a + P(0.049 * s, 0.012, 0.006), F * 0.092, Z * 0.073, 0.005, high, claret, 18, 4
    )
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.107 - 0.019 * t + 0.011 * sin(t * 31),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.19)),
        painted,
        21,
        17,
        tex(275, 494, 36, 109),
    )
    oval(k, R * 0.092, F * 0.091, Z * 0.092, painted, low, 13, 8, uv(298, 543))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.081 - 0.03 * t + 0.007 * cos(t * 23),
        low,
        painted,
        13,
        15,
        tex(254, 528, 37, 73),
    )

    def mitt(t, v):
        r = 0.082 - 0.025 * t + 0.004 * cos(14 * t)
        return (
            k.lerp(h, 0.361 + t * 0.701) + r * (x * cos(tau * v) + u * sin(tau * v)),
            low,
            uv(695 + 17 * sin(5 * v * tau), 618 + 34 * t),
        )

    grid(9, 17, mitt, painted, True)
    for j in (0, 0.134, 0.953):
        tube(lambda v: mitt(j, v)[0], 0.005, low, leather, 18, 4)
    for z in sides:
        for i in range(6):
            tube(lambda t: mitt(t, i / 6 + t * 0.361 * z)[0], 0.0021, low, sable, 12, 4)
    palm = seal - P(0.033, 0.011, 0.082) if s < 0 else tin + P(0.159, -0.013, -0.093)
    oval(h, R * 0.053, F * 0.053, Z * 0.053, painted, hand, 13, 8, uv(696, 646))
    oval(palm, R * 0.055, F * 0.059, Z * 0.059, painted, hand, 13, 8, uv(701, 647))
    bar(h, palm, 0.048, hand, sable, 4, 8)
    for j in range(5):
        digit = group(f"Finger.{s}.{j}")
        if s < 0:
            z = -0.024 * j
            row = [
                P(-0.072, 0.009, z - 0.031),
                P(-0.058, 0.049, z - 0.017),
                P(-0.027, 0.047, z - 0.009),
                P(-0.012, 0.021, z - 0.011),
            ]
            if not j:
                row = [
                    P(0.009, -0.023, -0.072),
                    P(0.018, -0.017, -0.041),
                    P(0.016, -0.009, -0.023),
                    P(0.016, -0.009, -0.006),
                ]
            row = [seal + p for p in row]
        else:
            y = 0.079 - 0.028 * j
            row = [
                P(0.163, y - 0.047, -0.089),
                P(0.141, y, -0.113),
                P(0.096, y, -0.111),
                P(0.073, y, -0.094),
            ]
            if not j:
                row = [
                    P(0.179, 0.007, -0.087),
                    P(0.189, 0.054, -0.061),
                    P(0.177, 0.096, -0.044),
                    P(0.153, 0.127, -0.039),
                ]
            row = [tin + p for p in row]
        tube(
            lambda t: path(row, t),
            lambda t: 0.016 * (1 - 0.187 * t + 0.073 * sin(4 * t * pi)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.374)),
            painted,
            11,
            7,
            tex(699, 628, 18, 23),
        )
        oval(row[-1], R * 0.013, F * 0.014, Z * 0.014, sable, digit, 8, 5)
        seam(row[1], row[2] - row[1], 0.016, digit, hide)
# The snapped wax sample protrudes beyond the folded finger.
axis = seal_along = P(0.692, -0.613, 0.383).normalized()
across = axis.cross(Z).normalized()
cube(seal, axis * 0.054, across * 0.016, axis.cross(across) * 0.013, group("Wax"), clay)
for j in (0, 1):
    seam(seal + 0.027 * axis * j, axis, 0.016, group("Wax"), leather)


# Whitish throat and the soft underjaw.
def neck_fur(t, v):
    a = tau * v
    r = 0.089 + 0.036 * t + 0.018 * cos(t * 6)
    return (
        P(r * sin(a), (0.104 + 0.012 * t) * cos(a) + 0.005, 1.738 + 0.187 * t),
        mix("Chest", "Head", ease((t - 0.109) / 0.617)),
        uv(458 + 24 * sin(4 * a), 372 - 37 * t),
    )


grid(12, 24, neck_fur, painted)
for i in range(73):
    p, w, _ = neck_fur(rng.uniform(0.321, 0.928), rng.random())
    d = P(p.dot(R) * 0.184, p.dot(F) * 0.147, -rng.uniform(0.018, 0.057))
    tube(
        lambda t: p + d * t + Z * 0.011 * sin(pi * t),
        lambda t: 0.0064 * (1 - 0.962 * t),
        w,
        painted,
        4,
        4,
        tex(429, 342, 23, 26),
    )


def skull_surface(t, v):
    d, z, x, h = profile(
        [
            (-0.148, 0.019, 0.003, 0.004),
            (-0.106, 0.018, 0.106, 0.094),
            (-0.061, 0.008, 0.134, 0.124),
            (0, 0.003, 0.139, 0.134),
            (0.046, 0.001, 0.131, 0.121),
            (0.082, -0.009, 0.107, 0.097),
            (0.118, -0.024, 0.086, 0.071),
            (0.154, -0.041, 0.062, 0.041),
            (0.177, -0.046, 0.034, 0.022),
        ],
        t,
    )
    a = tau * v
    p = skull + P(x * sin(a), d, z - h * cos(a))
    return (
        p,
        head,
        uv(
            459 + 468 * abs(x * sin(a)) - 181 * d,
            281 - 498 * (z - h * cos(a)) + 2 * sin(a * 7),
        ),
    )


grid(24, 38, skull_surface, painted)
jaw = group("Jaw")
nose = skull + P(0, 0.185, -0.038)
oval(
    skull + P(0, 0.119, -0.089),
    R * 0.06,
    F * 0.063,
    Z * 0.028,
    painted,
    jaw,
    14,
    8,
    uv(447, 342),
)
for s in sides:
    c = skull + P(0.043 * s, 0.136, -0.061)
    oval(c, R * 0.047, F * 0.053, Z * 0.041, painted, head, 17, 11, uv(465, 327))
    for j in range(5):
        p = c + P(0.028 * s, 0.037, -0.009 + 0.005 * j)
        row = [
            p,
            p + P(s * 0.038, 0.028, 0.009),
            p + P(s * 0.082, 0.041, 0.012 * j - 0.022),
            p + P(s * (0.098 + 0.011 * j), 0.057, 0.017 * j - 0.061),
        ]
        arc(row, lambda t: 0.00153 * (1 - 0.972 * t), head, fleece, 9, 4)
        bead(p, 0.0026, head, mouse)
    arc(
        [
            nose - P(0, 0, 0.018),
            nose - P(0, 0.002, 0.043),
            c + P(0.003 * s, 0.041, -0.028),
            c + P(0.035 * s, 0.007, -0.019),
        ],
        0.0025,
        jaw,
        black,
        14,
        5,
    )
    for j in range(18):
        t = rng.random()
        p = c + P(0.031 * s, 0.024 * t, 0.023 * sin(j * 3))
        tube(
            lambda u: p + P(s * 0.019, -0.031, -0.023 * t) * u,
            lambda u: 0.0048 * (1 - 0.948 * u),
            head,
            painted,
            4,
            4,
            tex(457, 316, 17, 15),
        )


# A tapered septum with raised alar wings.
def pad(t, v):
    a = tau * v
    r = 0.006 + 0.026 * sin(pi * t * 0.712)
    return (
        nose + P(r * sin(a), 0.014 * cos(a) * sin(t * pi), -0.021 + 0.035 * t),
        head,
        (v, t),
    )


grid(9, 16, pad, mouse)
for s in sides:
    oval(
        nose + P(0.017 * s, 0.006, 0.001),
        R * 0.009,
        F * 0.009,
        Z * 0.006,
        pupil,
        head,
        10,
        6,
    )
    arc(
        [
            nose + P(0.005 * s, 0.024, 0.001),
            nose + P(0.019 * s, 0.016, 0.009),
            nose + P(0.026 * s, 0, 0.004),
        ],
        0.0021,
        head,
        clay,
        10,
        5,
    )
    # Burnished eyes inside a raised cream margin, brow descending at the nose.
    o = skull + P(s * 0.093, 0.084, 0.021)
    d = P(s * 0.7, 0.71, 0.062).normalized()
    x = Z.cross(d).normalized()
    oval(o, x * 0.037, Z * 0.027, d * 0.019, mouse, head, 17, 11)
    oval(o + d * 0.009, x * 0.031, Z * 0.023, d * 0.018, pupil, head, 17, 10)
    oval(
        o + d * 0.017 - s * 0.004 * x,
        x * 0.022,
        Z * 0.019,
        d * 0.014,
        amber,
        head,
        15,
        10,
    )
    oval(
        o + d * 0.026 - s * 0.005 * x,
        x * 0.014,
        Z * 0.014,
        d * 0.008,
        black,
        head,
        16,
        9,
    )
    bead(o + d * 0.036 + x * (0.005 - 0.005 * s) + Z * 0.003, 0.0042, head, dew)
    bead(o + d * 0.034 - x * (0.008 + 0.005 * s) - Z * 0.004, 0.0013, head, linen)
    for j in sides:

        def lash(t):
            a = pi * t
            return (
                o
                + x * s * 0.039 * cos(a)
                + Z * (0.009 * cos(a) + j * 0.022 * sin(a))
                + d * (0.008 + 0.015 * sin(a))
            )

        tube(
            lash,
            lambda t: (0.0074 + 0.0022 * j) * (0.26 + sin(pi * t)),
            head,
            painted,
            18,
            6,
            tex(473, 256, 17, 13),
        )
        tube(
            lambda t: lash(t) + d * 0.005 - j * Z * 0.003,
            0.0023,
            head,
            black if j > 0 else leather,
            18,
            4,
        )
        tube(
            lambda t: lash(t) + j * Z * 0.012 - d * 0.005,
            lambda t: 0.006 * (0.379 + sin(pi * t)),
            head,
            painted,
            16,
            6,
            tex(483, 253, 12, 9),
        )
    arc(
        [
            o - s * 0.051 * x + Z * 0.002,
            o - s * 0.026 * x + Z * 0.022 + d * 0.011,
            o + 0.023 * s * x + Z * 0.043,
            o + 0.054 * s * x + Z * 0.024,
        ],
        lambda t: 0.0088 * (0.273 + sin(pi * t)),
        head,
        chestnut,
        14,
        6,
    )
    # Hollow, tapered ear bowls. Tufts stop in irregular carbon tips.
    root = skull + P(0.081 * s, -0.048, 0.078)
    w = group(f"Ear.{s}")

    def ear(t, v):
        r, y = profile(
            [
                (0.016, -0.011),
                (0.557, -0.018),
                (0.923, -0.009),
                (1, 0.002),
                (0.904, 0.018),
                (0.745, 0.013),
                (0.424, 0.002),
                (0.014, 0.001),
            ],
            t,
        )
        a = tau * v
        q = r * sin(a)
        p = root + P(
            s * (0.029 + 0.038 * r * cos(a) * (1 - 0.43 * q) + 0.032 * q),
            y - 0.031 * q,
            0.078 + 0.107 * q,
        )
        return p, w, uv(511 + 14 * cos(a) * r, 187 - 52 * q)

    grid(15, 23, ear, painted, s < 0)
    tube(lambda v: ear(0.563, v)[0], 0.006, w, mouse, 24, 5)
    for j in range(34):
        b = root + P(
            s * (0.058 + 0.014 * cos(1.76 * j)),
            -0.027 + 0.009 * sin(2 * j),
            0.143 + 0.015 * sin(j),
        )
        length = rng.uniform(0.078, 0.173)
        d = P(s * 0.027, -0.006, length)
        row = [
            b,
            b + d * 0.39,
            b + d * 0.78 + P(0.013 * sin(j * 3), 0, 0),
            b + d + P(0.019 * sin(j), 0.027 * cos(j), 0),
        ]
        arc(row, lambda t: 0.005 * (1 - 0.957 * t), w, black if j % 4 else mouse, 8, 4)
    for i in range(47):
        p, w0, _ = ear(0.411, rng.random())
        tube(
            lambda t: p + P(0.011 * s, -0.025, 0.028) * t,
            lambda t: 0.0051 * (1 - 0.949 * t),
            w0,
            chestnut if i % 2 else cone,
            4,
            4,
        )
for j in range(248):
    t = rng.uniform(0.101, 0.677)
    v = rng.random()
    p, w, _ = skull_surface(t, v)
    a = v * tau
    if p.dot(F) > 0.058 and p.z > skull.z - 0.012 and abs(p.dot(R)) > 0.047:
        continue
    d = P(0.009 * sin(a), -0.021, -0.013 * cos(a))
    tube(
        lambda u: p + d * u + P(0.002 * sin(a), 0.001, -0.004 * cos(a)) * sin(pi * u),
        lambda u: 0.0047 * (1 - 0.958 * u),
        head,
        painted,
        4,
        3,
        tex(446, 244, 21, 29),
    )
ash.finish("Dilla Crimp")
counts = dict(Idle=108, Move=40, Attack=76, Hit=22, Victory=88, Yield=68)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    sniff = beat("Idle", 0.173, 0.326, 0.571, 0.807)
    judge = cue(1, 12, 14, 28)
    coil = cue(13, 26, 29, 38)
    hurl = cue(26, 40, 46, 63)
    spill = cue(33, 44, 49, 67)
    recoil = cue(44, 53, 57, 76)
    hit = beat("Hit", 0, 0.197, 0.249, 0.627)
    catch = beat("Hit", 0.202, 0.456, 0.536, 0.974)
    rise = beat("Victory", 0.044, 0.313, 0.513, 0.891)
    proof = beat("Victory", 0.217, 0.497, 0.668, 0.984)
    down = beat("Yield", 0.087, 0.656)
    sleep = beat("Yield", 0.281, 0.967)
    key("Root")
    shift = P(
        0.033 * step
        + 0.058 * coil
        - 0.067 * hurl
        + 0.048 * hit
        + 0.031 * rise
        - 0.054 * down,
        0.012 * air - 0.077 * coil + 0.108 * hurl - 0.068 * hit - 0.084 * down,
        -0.011
        + 0.009 * air
        - 0.027 * walk
        + 0.021 * walk * cos(phase * 2)
        - 0.106 * coil
        - 0.056 * spill
        - 0.049 * hit
        - 0.267 * down,
    )
    waist = Q(
        Z, 0.103 * step + 0.087 * coil - 0.123 * hurl - 0.132 * hit + 0.091 * down
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.116 * step
            - 0.071 * sniff
            - 0.069 * judge
            + 0.242 * coil
            - 0.387 * hurl
            + 0.117 * recoil
            + 0.239 * hit
            - 0.131 * catch
            - 0.252 * proof
            + 0.121 * sleep,
        )
        @ Q(
            R,
            0.03 * air
            + 0.069 * sniff
            + 0.143 * coil
            + 0.168 * hurl
            - 0.114 * recoil
            - 0.14 * hit
            + 0.094 * catch
            - 0.071 * proof
            + 0.364 * sleep,
        )
        @ Q(
            F, 0.042 * step + 0.131 * coil - 0.139 * spill - 0.107 * hit - 0.109 * sleep
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.672) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    smell = sniff + judge
    nod = (
        turn
        @ Q(
            Z,
            -0.568
            + 0.403 * walk
            + 0.174 * air
            - 0.158 * smell
            + 0.159 * coil
            + 0.867 * hurl
            + 0.183 * recoil
            - 0.293 * hit
            + 0.243 * catch
            + 0.369 * rise
            - 0.247 * proof
            + 0.278 * sleep,
        )
        @ Q(
            R,
            -0.071
            + 0.033 * air
            + 0.146 * smell
            + 0.255 * coil
            - 0.169 * hurl
            + 0.172 * spill
            - 0.077 * walk * cos(phase * 2)
            - 0.19 * hit
            - 0.273 * proof
            + 0.407 * sleep,
        )
        @ Q(
            F,
            -0.096
            - 0.146 * smell
            + 0.111 * hurl
            + 0.191 * hit
            - 0.144 * catch
            + 0.222 * proof
            + 0.184 * sleep,
        )
    )
    key("Head", nod, pivot - neck)
    key(
        "Jaw",
        Q(
            R,
            0.037
            + 0.041 * air
            + 0.084 * smell * (1 + 0.91 * sin(phase * 11))
            + 0.118 * hurl
            + 0.142 * hit
            + 0.171 * proof,
        ),
    )
    for s in sides:
        twitch = beat(
            "Idle",
            0.276 + 0.036 * s,
            0.331 + 0.036 * s,
            0.342 + 0.036 * s,
            0.437 + 0.036 * s,
        )
        key(
            f"Ear.{s}",
            Q(
                R,
                -0.037 * air
                - 0.119 * step * s
                - 0.139 * smell
                - 0.448 * twitch
                - 0.314 * coil
                + 0.126 * hurl
                - 0.728 * hit
                + 0.079 * catch
                + 0.091 * proof
                - 0.533 * sleep,
            )
            @ Q(
                F,
                s
                * (
                    0.046 * air
                    + 0.098 * twitch
                    - 0.209 * smell
                    - 0.268 * spill
                    - 0.094 * hit
                    + 0.105 * proof
                    - 0.217 * sleep
                ),
            ),
        )
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.586) / 0.414)
        dest = h + P(
            0.013 * s * walk * sin(pi * lift),
            walk * (0.147 - 0.294 * min(1, u / 0.586) + 0.294 * ease(lift))
            - 0.118 * down
            - 0.099 * s * down,
            0.104 * walk * sin(pi * lift) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.221 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.017 * idle * sin(phase + a)
            + 0.047 * walk * sin(phase - a)
            + 0.097 * spill
            + 0.056 * hit
            + 0.124 * down
            + 0.039 * rise
        )
        key(
            f"Hem.{i}",
            Q(),
            P(
                sin(a) * drag + 0.027 * step,
                cos(a) * drag - 0.11 * step * sin(a) + 0.039 * hurl + 0.07 * down,
                -0.151 * down
                + 0.031 * walk * sin(2 * phase + a)
                - 0.052 * coil
                + 0.026 * rise,
            ),
        )
    # The sieve and brush strike the apron a fraction after the box settles.
    for i, n in enumerate(("Apron", "Sieve", "Pouch", "Brush", "Towel")):
        lag = i * 0.424
        key(
            n,
            Q(
                R,
                -0.013
                - 0.047 * walk
                - 0.147 * walk * sin(phase + lag)
                - 0.134 * coil
                - 0.147 * spill
                - 0.019 * hit
                - 0.108 * rise
                - 0.293 * down,
            )
            @ Q(
                F,
                0.024 * air
                + 0.094 * step
                + 0.074 * coil
                - 0.123 * hurl
                + 0.161 * hit
                - 0.084 * proof
                + 0.057 * down,
            ),
        )
    # Sequential ripple from the rump to the white guard hairs.
    for i in range(9):
        b = i / 8
        gust = cue(9 + i, 18 + i, 25 + i, 34 + i)
        follow = cue(29 + i, 41 + i, 44 + i, 61 + i)
        lag = phase - b * 3.38
        fan = (
            0.025 * idle * sin(lag)
            + 0.042 * walk * sin(lag * 2)
            + 0.036 * walk * cos(lag)
            + 0.044 * gust
            - 0.05 * follow
            + 0.041 * recoil
            - 0.062 * hit
            + 0.058 * catch
            + 0.08 * rise
            - 0.067 * proof
            - 0.065 * sleep
        )
        curl = (
            0.026 * idle * cos(lag)
            + 0.036 * walk * sin(lag)
            + 0.081 * gust
            - 0.086 * follow
            + 0.037 * recoil
            - 0.119 * hit
            + 0.067 * catch
            + 0.054 * proof
            - 0.076 * down
        )
        key(
            f"Brush.{i}",
            Q(R, curl)
            @ Q(F, fan)
            @ Q(
                Z,
                0.017 * air
                + 0.042 * walk * cos(lag)
                + 0.05 * coil
                - 0.045 * hurl
                + 0.036 * hit
                + 0.063 * sleep,
            ),
        )
    # Sniff the edge of the wax at both the idle inspection and the tell.
    turn_wax = Q(
        Z,
        0.116 * air
        - 0.063 * step
        + 0.219 * coil
        - 0.573 * hurl
        + 0.17 * hit
        + 0.185 * proof,
    ) @ Q(
        R,
        0.083 * air
        + 0.148 * step
        - 0.121 * coil
        - 0.311 * spill
        + 0.374 * hit
        - 0.249 * proof
        + 0.329 * sleep,
    )
    nose_pos = pivot + nod @ (nose - neck)
    inspect = nose_pos - turn_wax @ ((seal_along * 0.087) + P(0, 0, 0.012))
    to_nose = (
        0.73
        + 0.27 * smell
        - 0.71 * max(walk, coil, hurl, recoil, hit, catch, rise, proof, down)
    )
    wax = seal + P(
        -0.046 * step
        - 0.116 * coil
        - 0.268 * hurl
        - 0.101 * hit
        + 0.11 * rise
        - 0.134 * down,
        0.033 * air
        - 0.063 * step
        + 0.043 * coil
        - 0.263 * hurl
        + 0.091 * hit
        + 0.156 * rise
        + 0.117 * down,
        0.027 * air
        - 0.147 * walk
        - 0.327 * coil
        - 0.371 * hurl
        - 0.158 * recoil
        - 0.134 * hit
        + 0.27 * proof
        - 0.693 * down,
    )
    wax = wax.lerp(inspect, max(0, to_nose))
    box = (
        Q(
            Z,
            0.044 * air
            + 0.071 * step
            + 0.249 * coil
            - 0.144 * hurl
            + 0.219 * hit
            - 0.109 * rise,
        )
        @ Q(
            R,
            0.157
            + 0.036 * air
            + 0.063 * walk * cos(phase * 2)
            - 0.283 * coil
            + 0.668 * spill
            - 0.253 * recoil
            - 0.217 * hit
            + 0.124 * catch
            - 0.151 * rise
            + 0.113 * sleep,
        )
        @ Q(
            F,
            0.04 * air
            + 0.097 * step
            + 0.13 * coil
            - 0.106 * hurl
            - 0.197 * hit
            + 0.101 * proof
            - 0.157 * down,
        )
    )
    offset = P(
        0.026 * air
        - 0.022 * step
        + 0.112 * coil
        - 0.102 * hurl
        - 0.017 * hit
        + 0.122 * rise
        + 0.049 * sleep,
        0.014 * air
        + 0.017 * walk * cos(phase * 2)
        - 0.067 * coil
        + 0.183 * hurl
        - 0.042 * hit
        + 0.012 * proof
        + 0.063 * down,
        0.019 * air
        - 0.044 * walk
        + 0.019 * walk * cos(phase * 2)
        - 0.187 * coil
        + 0.178 * hurl
        + 0.048 * hit
        - 0.131 * catch
        - 0.106 * rise
        - 0.311 * down,
    )
    start = shoulder + turn @ (arms[1][0] - chest)
    delta = tin + offset + box @ (arms[1][2] - tin) - start
    a, k, h = arms[1]
    offset -= delta.normalized() * max(
        0, delta.length - (a - k).length - (k - h).length + 0.006
    )
    key("Tin", box, offset)
    key(
        "Hinge",
        Q(
            R,
            0.071
            + 0.043 * air
            + 0.112 * walk * (1 + sin(phase * 2))
            + 0.204 * coil
            - 0.217 * hurl
            + 0.247 * recoil
            + 0.416 * hit
            + 0.132 * catch
            + 0.307 * rise
            + 1.647 * sleep,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        end = tin + offset + box @ (h - tin) if s > 0 else wax + turn_wax @ (h - seal)
        length = (a - k).length + (k - h).length - 0.007
        if (end - start).length > length and s < 0:
            end = start + (end - start).normalized() * length
        top, bottom, extra = solve(a, k, h, start, end, P(0.793 * s, 0.009, -0.739))
        assert extra.length < 0.0001, (name, f, s, extra.length)
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        if s < 0:
            key(f"Hand.{s}", turn_wax, end - h)
        else:
            key(f"Hand.{s}")
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    R,
                    (
                        0.019 * air
                        - 0.036 * coil
                        + 0.046 * hurl
                        - 0.058 * hit
                        + 0.048 * catch
                        - 0.039 * proof
                        + 0.043 * sleep
                    )
                    * (0.768 + 0.051 * j),
                ),
            )
    key("Wax")
    # Nine glowing apple charcoal lumps describe individual parabolic arcs.
    for i in range(9):
        n = f"Coals.{i}"
        a = i * tau / 8
        origin = (
            tin
            + offset
            + box @ P(0.063 * cos(a), 0.069 * sin(a), 0.101 + 0.014 * (i % 3))
        )
        fade = cue(28, 31, 56, 62)
        launch = (
            max(0, min(1, (f - 30 - i % 3) / (17 - i % 3))) if name == "Attack" else 0
        )
        bounce = cue(47, 49 + i % 3, 49 + i % 3, 54 + i % 3)
        depth = 0 if i == 8 else 0.694 * sin(a)
        x = 0 if i == 8 else 0.713 * cos(a)
        target = P(x, 2.866 + depth, 0.076 + 0.141 * bounce)
        p = origin.lerp(target, launch * fade) + Z * (
            (0.739 + 0.049 * (i % 3)) * 4 * launch * (1 - launch)
        )
        key(
            n,
            Q(R, (2 + 2 * (i % 2)) * pi * launch * fade) @ Q(Z, a + launch * pi * fade),
            p - tin,
        )
        b = rig.pose.bones[n]
        size = cue(29 + i % 3, 36 + i % 3, 47, 53 + i % 3)
        v = 0.001 + 1.94 * size
        b.scale = (v,) * 3
        b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
