"""Mire Physicker, Origins. Blender -- model.glb, 24 fps."""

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
    Path(__file__).resolve().parents[3] / "assets/characters/mire-physicker-v2.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new("Fen glass", bpy.data.armatures.new("Distillate"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 14 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(301)


def uv(x, y):
    return x / 935, 1 - y / 1683


def tex(x, y, w, h):
    return lambda t, v: uv(x + v * w, y + h * t)


def ring(c, x, y, r, w, m=bronze, n=19, k=5):
    tube(lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, w, m, n, k)


def seam(c, d, r, w, m):
    x = d.orthogonal().normalized() * r
    ring(c, x, d.normalized().cross(x), 0.0036, w, m, 11, 4)


sable = material("Velvet", (0.013, 0.009, 0.008))
skin = material("Warm undertone", (0.275, 0.128, 0.076))
ridge = material("Crease", (0.134, 0.087, 0.056))
lip = material("Vermilion", (0.128, 0.061, 0.053))
crease = material("Lip break", (0.041, 0.019, 0.016))
brow = material("Soot", (0.036, 0.019, 0.014))
bone = material("Aged linen", (0.322, 0.273, 0.232))
cinder = material("Cold ash", (0.032, 0.034, 0.044))
silver = material("Salt", (0.216, 0.202, 0.301))
white = material("Sclera", (0.271, 0.205, 0.126))
iris = material("Storm", (0.143, 0.113, 0.037))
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
fire = material("Verdigris", (0.243, 0.492, 0.047))
fire.use_nodes = True
core = fire.node_tree.nodes["Principled BSDF"]
core.inputs["Emission Color"].default_value = (0.397, 0.921, 0.079, 1)
core.inputs["Emission Strength"].default_value = 1.21
hip = P(0, 0, 1.159)
chest = P(0, 0.004, 1.654)
neck = P(0, 0.004, 1.922)
skull = P(0, 0.084, 2.056)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.113, 0, 1.15)
    k = P(s * 0.178, 0.08 + 0.081 * s, 0.581)
    h = P(s * 0.239, -0.012 + 0.162 * s, 0.129)
    legs[s] = p, k, h
    for n, c in zip(("Leg", "Calf", "Boot"), legs[s]):
        bone_at(f"{n}.{s}", c)
    a = P(0.231 * s, -0.024, 1.778)
    k = P(0.301 * s, 0.049, 1.413)
    h = P(0.391 * s, 0.15 - 0.038 * s, 1.137)
    arms[s] = a, k, h
    for n, c in zip(("Arm", "Forearm", "Hand"), arms[s]):
        bone_at(f"{n}.{s}", c)
    bone_at(f"Lock.{s}", skull + P(0.085 * s, 0.064, 0.054), "Head")
    bone_at(f"Flap.{s}", P(0.201 * s, 0.021, 1.132), "Pelvis")
    for j in range(5):
        bone_at(
            f"Finger.{s}.{j}", h + P(-0.016 * s, 0.039 - 0.026 * j, -0.082), f"Hand.{s}"
        )
carrier = arms[1][2] + P(0, 0.034, -0.086)
bone_at("Carrier", carrier, "Hand.1")
bone_at("Herbs", carrier + P(0.097, -0.013, -0.241), "Carrier")
bone_at("Reed", arms[-1][2] + P(0, 0.053, -0.091), "Hand.-1")
bone_at("Pack", P(0, -0.184, 1.61), "Chest")
bone_at("Harness", P(0.155, 0.177, 1.668), "Chest")
bone_at("Filter", P(-0.087, 0.175, 1.728), "Chest")
bone_at("Vial", P(-0.182, 0.151, 1.569), "Chest")
bone_at("Sachet", P(0.185, 0.069, 1.205), "Pelvis")
for i in range(6):
    a = i * tau / 6
    bone_at(f"Hem.{i}", P(0.216 * sin(a), 0.224 * cos(a), 0.547))
drop = carrier + P(0.062, 0.062, -0.211)
for i in range(9):
    bone_at(f"Bud.{i}", drop)
bone_at("Orb", drop)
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


bronzed = material("Copper green", (0.061, 0.098, 0.084))
wicker = material("Bleached sedge", (0.231, 0.189, 0.092))
patina = material("Fen light", (0.012, 0.062, 0.061))
distillate = material("Potion", (0.101, 0.151, 0.016))
glass = material("Green glass", (0.173, 0.279, 0.117))
glass.use_nodes = True
shader = glass.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = (0.061, 0.097, 0.028, 1)
shader.inputs["Alpha"].default_value = 0.36
shader.inputs["Roughness"].default_value = 0.184
shader.inputs["Metallic"].default_value = 0.209
slime = material("Salve", (0.167, 0.142, 0.037))
sick = material("Ochre", (0.271, 0.237, 0.118))
ashhair = material("Wet hair", (0.013, 0.017, 0.018))
sable = material("Wet pitch", (0.009, 0.009, 0.011))
for m in (ashhair, sable, slime, distillate):
    m.roughness = 0.272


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
    tube(lambda t: p.lerp(k, t), lambda t: 0.111 - 0.039 * t, thigh, sable, 7, 11)

    def shin(t, v):
        a = tau * v
        r = 0.083 + 0.01 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(638 + 19 * cos(4 * a), 1355 + 92 * t),
        )

    grid(25, 15, shin, painted)
    for t in (0.086, 0.153, 0.776, 0.846):
        tube(lambda v: shin(t, v)[0], 0.004, calf, leather, 17, 5)

    def foot(t, v):
        z, r, d, y = profile(
            [
                (0, 0.073, 0.171, 0.07),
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
            h + P(r * cos(tau * v) + s * 0.53 * y, y - d * sin(tau * v), z - 0.129),
            boot,
            uv(659 + 21 * cos(tau * v), 1605 - 115 * t),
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
    # Splayed gaiters tied across the instep.
    for j in range(6):
        t = 0.138 + 0.083 * j
        p = foot(t, 0.706)[0]
        arc(
            [p + R * 0.048 - Z * 0.009, p + F * 0.009, p - R * 0.041 + Z * 0.011],
            0.0037,
            boot,
            leather,
            5,
            4,
        )


def body(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.10, 0.214, 0.166, 0.001),
            (1.235, 0.181, 0.139, 0),
            (1.383, 0.174, 0.147, -0.019),
            (1.556, 0.194, 0.163, -0.016),
            (1.691, 0.211, 0.161, 0.018),
            (1.772, 0.241, 0.153, 0.027),
            (1.816, 0.198, 0.138, 0.029),
            (1.873, 0.084, 0.071, 0.047),
        ],
        t,
    )
    r = 0.005 * sin(9 * a + 18 * t) + 0.004 * cos(21 * a)
    return (
        P((x + r) * sin(a), b + (d + r) * cos(a), z),
        mix("Pelvis", "Chest", ease((t - 0.074) / 0.635)),
        uv(577 + 23 * cos(7 * a), 596 - 273 * t),
    )


grid(27, 39, body, painted)


# Stand collar has a concave turn at both lapels.
def collar(t, v):
    a = (0.153 + 0.032 * t) + (tau - 0.306 - 0.064 * t) * v
    r = 0.127 + 0.036 * t + 0.009 * cos(6 * a)
    return (
        P(
            r * sin(a),
            0.034 + r * cos(a),
            1.806 + 0.197 * t - 0.081 * cos(a) - 0.014 * sin(a * 2),
        ),
        torso,
        uv(488 + 26 * cos(a * 3), 282 - 86 * t),
    )


grid(12, 38, collar, painted)
for t in (0.878, 0.997):
    tube(lambda v: collar(t, v)[0], 0.006, torso, bronze if t < 0.9 else black, 41, 5)
for v in (0, 0.013, 0.987, 1):
    tube(lambda t: collar(t, v)[0], 0.005, torso, black, 14, 5)
for j in range(31):
    bead(collar(0.914, j / 31)[0], 0.0047, torso, brass)


# Ragged, split greatcoat with a tarred bib under the harness.
def bib(t, v):
    a = (v - 0.5) * (0.224 - 0.042 * t)
    p, w, _ = body(t * 0.817, a)
    return p + F * 0.012, w, uv(372 + 92 * v, 613 - 248 * t)


grid(18, 21, bib, painted)
for v in (0.005, 0.995):
    tube(lambda t: bib(t, v)[0], 0.0047, lambda t: bib(t, v)[1], leather, 19, 5)


def hem(a, t):
    j = (a / tau % 1) * 6
    i = int(j)
    u = ease((t - 0.077) / 0.661)
    return (
        (f"Hem.{i}", u * (i + 1 - j)),
        (f"Hem.{(i+1)%6}", u * (j - i)),
        ("Pelvis", 1 - u),
    )


for panel in range(4):

    def skirt(t, v):
        if panel == 3:
            a = (v - 0.5) * 1.079 - 0.103
            x = 0.211 + 0.091 * t
            d = 0.194 + 0.084 * t
            patch = uv(362 + 106 * v, 696 + 528 * t)
            z = 1.24 - 0.89 * t - 0.101 * cos(pi * v * 2) * t**8
        elif panel == 2:
            a = (v - 0.51) * 2.123 + 0.008
            x = 0.208 + 0.097 * t
            d = 0.177 + 0.084 * t
            patch = uv(372 + 68 * v, 705 + 324 * t)
            z = 1.246 - 0.584 * t - 0.067 * t * sin(3 * v)
        else:
            s = 2 * panel - 1
            a = s * (0.337 + 0.137 * t + v * 2.763 + 0.049 * sin(pi * t))
            x = 0.216 + 0.129 * t
            d = 0.177 + 0.164 * t
            patch = uv(537 + 36 * sin(a * 4) + 18 * sin(a * 9), 702 + 535 * t)
            z = 1.219 - 0.962 * t + 0.062 * cos(3 * a) * t**3
        r = 0.008 * sin(21 * a + t * 2) + 0.011 * sin(6 * a + 2 * t)
        tear = 0.029 * sin(39 * v) + 0.013 * cos(88 * v) + 0.016 * sin(94 * v)
        return (
            P((x + r) * sin(a), (d + r) * cos(a) - 0.036 * t, z + tear * t**15),
            hem(a, t),
            patch,
        )

    grid(19, 49, skirt, painted, panel != 0)
    for v in (0.003, 0.025, 0.976, 0.997):
        tube(lambda t: skirt(t, v)[0], 0.0038, lambda t: skirt(t, v)[1], hide, 21, 5)
    for j in range(19):
        p, w, _ = skirt(1, rng.random())
        arc(
            [
                p,
                p + P(0.004, 0.003, -0.022),
                p + P(0.003, 0.003, -rng.uniform(0.026, 0.077)),
            ],
            0.0019,
            w,
            leather if j % 3 else black,
            4,
            4,
        )


def belt(t, v):
    a = v * tau
    return (
        P(0.219 * sin(a), 0.193 * cos(a), 1.173 + 0.072 * t + 0.019 * sin(2 * a)),
        pelvis,
        uv(415 + 18 * sin(a * 5), 675 - 27 * t),
    )


grid(5, 33, belt, painted)
for t in (0.004, 0.988):
    tube(lambda v: belt(t, v)[0], 0.005, pelvis, black, 38, 5)
for j in range(18):
    a = tau * j / 18
    c = belt(0.511, j / 18)[0]
    if j % 3 == 2:
        cube(
            c,
            0.014 * (R * cos(a) - F * sin(a)),
            0.012 * (F * cos(a) + R * sin(a)),
            Z * 0.043,
            pelvis,
            painted,
            (377, 638),
        )
    else:
        bead(c, 0.005, pelvis, bronze)
clasp(P(-0.02, 0.216, 1.208), R * 0.048, F * 0.007, Z * 0.034, pelvis)
# Recess a pair of narrow longitudinal stays into the backboard.
for s in sides:
    row = [
        P(0.129 * s, 0.158, 1.426),
        P(0.166 * s, 0.169, 1.629),
        P(0.182 * s, 0.124, 1.772),
        P(0.164 * s, 0.019, 1.838),
        P(0.153 * s, -0.104, 1.781),
        P(0.143 * s, -0.165, 1.594),
        P(0.117 * s, -0.142, 1.411),
    ]

    def strap(t, v):
        return (
            path(row, t) + R * (v - 0.5) * 0.072,
            torso,
            uv(531 + 19 * v, 444 - 138 * t),
        )

    grid(26, 5, strap, painted)
    for v in (0.004, 0.936):
        tube(lambda t: strap(t, v)[0], 0.0044, torso, black, 28, 4)
    for i in range(17):
        bead(strap(i / 17, 0.073)[0], 0.0046, torso, bronze)
    clasp(strap(0.164, 0.5)[0] + F * 0.009, R * 0.039, F * 0.005, Z * 0.024, torso)
    w = group(f"Flap.{s}")
    c = P(0.198 * s, -0.01, 1.079)
    oval(c, R * 0.061, F * 0.087, Z * 0.113, painted, w, 13, 9, uv(368, 684))
    ring(c + Z * 0.046, R * 0.064, F * 0.088, 0.006, w, hide)
    clasp(c + R * 0.062 * s, F * 0.024, R * 0.005, Z * 0.019, w)


def bottle(c, x, y, z, w, r, h, roundness=0.28):
    # Inner broth has its own meniscus under an alpha glass skin.
    def vessel(t, v):
        a = tau * v
        b, k = profile(
            [
                (0.02, 0),
                (0.747, 0),
                (0.916, 0.073),
                (1, 0.246),
                (0.981, 0.636),
                (0.843, 0.741),
                (0.45, 0.814),
                (0.411, 0.964),
                (0.482, 1),
            ],
            t,
        )
        b *= 1 + roundness * sin(k * pi)
        return c + h * k * z + r * b * (x * sin(a) + y * cos(a)), w, (t, v)

    grid(15, 15, vessel, glass, x.cross(y).dot(z) > 0)

    def liquid(t, v):
        p = vessel(t * 0.569, v)[0]
        return c + 0.917 * (p - c) + z * 0.014 * h, w, (t, v)

    grid(11, 15, liquid, distillate, x.cross(y).dot(z) > 0)
    grid(
        1,
        15,
        lambda t, v: ((c + z * 0.637 * h).lerp(liquid(1, v)[0], t), w, (t, v)),
        distillate,
    )
    for t in (0.263, 0.668, 0.837, 0.962):
        tube(
            lambda v: vessel(t, v)[0],
            r * 0.117,
            w,
            bronze if t < 0.84 else brass,
            15,
            5,
        )
    bar(c + z * h * 0.894, c + z * h * 1.073, r * 0.432, w, hide, 2, 11)
    oval(
        c + z * h * 1.071,
        x * r * 0.439,
        y * r * 0.439,
        z * r * 0.114,
        leather,
        w,
        11,
        6,
    )
    wisp = [vessel(t, 0.107)[0] for t in (0.369, 0.388, 0.416, 0.438)]
    arc(wisp, 0.0018, w, sick, 6, 3)


# Three canisters ride behind the bottle rails. Copper hose winds through
# the filter at the breast, down to a single removable vial.
rack = group("Harness")
cube(P(0.157, 0.192, 1.553), R * 0.087, F * 0.021, Z * 0.096, rack, painted, (485, 475))
for j in range(3):
    c = P(0.092 + 0.066 * j, 0.234 - 0.019 * j, 1.458 - 0.014 * j)
    bottle(c, R, F, Z, rack, 0.026, 0.174, 0.031)
    for s in sides:
        bar(c + R * 0.03 * s, c + R * 0.03 * s + Z * 0.166, 0.0049, rack, bronze)
for z in (1.463, 1.564, 1.591):
    bar(P(0.063, 0.272, z), P(0.258, 0.218, z - 0.045), 0.006, rack, smoke)
w = group("Vial")
bottle(P(-0.184, 0.199, 1.458), R, F, Z, w, 0.031, 0.149)
arc(
    [P(-0.182, 0.196, 1.601), P(-0.184, 0.177, 1.65), P(-0.149, 0.203, 1.702)],
    0.009,
    w,
    bronze,
)
w = group("Sachet")
bottle(P(0.258, 0.141, 0.973), R, F, Z, w, 0.074, 0.239, 0.432)
for s in sides:
    bar(P(0.168, 0.129, 1.221), P(0.258 + 0.079 * s, 0.138, 1.089), 0.011, w, hide)
ring(P(0.258, 0.141, 1.089), R * 0.104, F * 0.104, 0.011, w, bronze)
w = group("Filter")
oval(
    P(-0.047, 0.228, 1.711),
    R * 0.074,
    F * 0.049,
    Z * 0.064,
    painted,
    w,
    17,
    9,
    uv(440, 318),
)
for j in range(4):
    a = tau * j / 4
    d = P(0.264 * cos(a), 0.153, 0.943 + 0.146 * sin(a)).normalized()
    c = P(-0.036 + 0.034 * (j - 1), 0.219, 1.697)
    bar(c, c + 0.134 * d, 0.017, w, bone, 4, 11)
    seam(c + 0.134 * d, d, 0.016, w, brass)
    for i in range(4):
        seam(c + (0.024 + 0.018 * i) * d, d, 0.017, w, leather)
row = [
    P(-0.131, 0.204, 1.701),
    P(-0.092, 0.274, 1.579),
    P(0.011, 0.284, 1.643),
    P(0.022, 0.257, 1.749),
    P(0.131, 0.154, 1.779),
]
arc(row, 0.018, w, smoke, 32, 8)
for i in range(31):
    seam(
        path(row, i / 31), path(row, (i + 1) / 31) - path(row, i / 31), 0.017, w, bronze
    )
# Stand-alone distiller, glass retorts visible through the copper cage.
pack = group("Pack")
cube(P(0, -0.188, 1.596), R * 0.178, F * 0.039, Z * 0.213, pack, painted, (559, 492))
for z in (1.391, 1.784):
    cube(P(0, -0.257, z), R * 0.243, F * 0.104, Z * 0.014, pack, painted, (581, 387))
    for s in sides:
        bar(
            P(-0.252, -0.254 + s * 0.104, z),
            P(0.251, -0.254 + s * 0.104, z),
            0.012,
            pack,
            bronze,
        )
        for j in sides:
            bead(P(0.216 * j, -0.254 + s * 0.104, z), 0.016, pack, brass)
for s in sides:
    for d in (-0.338, -0.183):
        bar(P(s * 0.219, d, 1.373), P(s * 0.219, d, 1.812), 0.012, pack, bronze)
        for j in range(4):
            seam(P(0.219 * s, d, 1.408 + 0.112 * j), Z, 0.014, pack, brass)
    for i in range(2):
        bottle(
            P(0.158 * s, -0.252 - 0.081 * i, 1.414),
            R,
            F,
            Z,
            pack,
            0.034,
            0.283 - 0.056 * i,
        )
bottle(P(0, -0.296, 1.414), R, F, Z, pack, 0.096, 0.319, 0.257)
for j in range(14):
    z = 1.431 + j * 0.021
    ring(P(0, -0.303, z), R * 0.132, F * 0.122, 0.005, pack, bronze)
for s in sides:
    c = P(s * 0.255, -0.231, 1.553 - 0.039 * s)
    bottle(c, R, F, Z, pack, 0.081, 0.249, 0.439)
    for j in range(3):
        ring(c + Z * (0.094 + j * 0.032), R * 0.111, F * 0.111, 0.006, pack, bronze)
    # Return coil follows the curve of the upper glasswork.
    row = [
        c + Z * 0.243,
        c + Z * 0.342 + F * 0.014,
        c + P(-0.041 * s, -0.019, 0.427),
        P(0.104 * s, -0.277, 1.921),
        P(0.066 * s, -0.388, 1.812),
        P(0, -0.316, 1.739),
    ]
    arc(row, 0.012, pack, bronze, 27, 9)
    for i in (0, 1, 3, 8, 14, 16, 22):
        p = path(row, i / 24)
        seam(p, path(row, (i + 1) / 24) - p, 0.014, pack, brass)
    arc(
        [
            c + Z * 0.175,
            c + P(0.118 * s, -0.011, 0.106),
            c + P(0.084 * s, -0.04, 0),
            P(0.207 * s, -0.332, 1.42),
        ],
        0.006,
        pack,
        bronze,
        15,
        6,
    )
    for j in range(4):
        bar(
            c + P(0.079 * s, 0.076, 0.074 + 0.019 * j),
            P(0.208 * s, -0.139, 1.576 + 0.02 * j),
            0.005,
            pack,
            smoke,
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
        lambda t: 0.081 - 0.011 * t + 0.007 * cos(t * 36),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.212)),
        painted,
        21,
        16,
        tex(610, 368, 38, 84),
    )
    oval(k, R * 0.074, F * 0.072, Z * 0.069, painted, low, 16, 11, uv(681, 541))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.072 - 0.023 * t + 0.006 * cos(48 * t),
        low,
        painted,
        19,
        15,
        tex(624, 507, 38, 61),
    )
    for j in range(5):

        def band(t, v):
            r = 0.073 - 0.0048 * j + 0.0019 * cos(tau * t)
            return (
                k.lerp(h, 0.152 + 0.154 * j + 0.134 * t)
                + r * (x * cos(tau * v) + u * sin(tau * v)),
                low,
                uv(665 + 27 * v, 682 + 38 * t),
            )

        grid(5, 16, band, painted, True)
        for t in (0, 1):
            tube(lambda v: band(t, v)[0], 0.0037, low, black, 15, 4)
        for i in range(7):
            bead(band(0.537, i / 7)[0], 0.0047, low, bronze)
    oval(h - n * 0.033, x * 0.048, u * 0.052, n * 0.045, black, low, 13, 7)

    def cap(t, v):
        b = tau * v
        p = a + P(
            s * 0.019 * t + 0.101 * sin(t * 1.54) * sin(b),
            0.106 * sin(t * 1.54) * cos(b),
            0.059 - 0.114 * t * t - 0.013 * cos(5 * b) * t**3,
        )
        return p, high, uv(577 + 21 * sin(b), 328 + 45 * t)

    grid(10, 23, cap, painted, True)
    for t in (0.911, 0.998):
        tube(lambda v: cap(t, v)[0], 0.004, high, black, 23, 4)
    for i in range(15):
        bead(cap(0.951, i / 15)[0], 0.0037, high, ashhair)
    palm = h + P(0.008 * s, 0.016, -0.059)
    oval(h, R * 0.047, F * 0.061, Z * 0.052, painted, hand, 15, 9, uv(712, 805))
    oval(palm, R * 0.047, F * 0.069, Z * 0.047, painted, hand, 17, 11, uv(718, 816))
    pivot = carrier if s > 0 else h + P(0, 0.053, -0.091)
    for j in range(5):
        w = group(f"Finger.{s}.{j}")
        if j == 0:
            row = [
                palm,
                pivot + P(-0.027 * s, 0.044, 0.053),
                pivot + P(-0.046 * s, 0.042, 0.023),
                pivot + P(-0.03 * s, 0.022, -0.009),
            ]
        else:
            y = 0.079 - 0.029 * j
            row = [
                palm + P(0.022 * s, y + 0.024, 0),
                pivot + P(0.038 * s, y, -0.007),
                pivot + P(0.022 * s, y, -0.032),
                pivot + P(-0.011 * s, y, -0.026),
            ]
        rad = 0.018 if j == 0 else 0.014
        tube(
            lambda t: path(row, t),
            lambda t: rad * (1 - 0.119 * t + 0.078 * cos(pi * 5 * t)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.258)),
            painted,
            12,
            7,
            tex(692, 808, 18, 23),
        )
        oval(row[-1], R * rad * 0.87, F * rad * 0.89, Z * rad * 0.89, black, w, 9, 6)
        for p, q in zip(row[1:3], row[2:]):
            seam(p, q - p, rad * 0.89, w, hide)
# Lidded apothecary case. The handle sweeps across its long axis through
# the grip. Swing only at the grip and leave the vial rows seated.
case = group("Carrier")
p = carrier
bar(p - F * 0.129, p + F * 0.129, 0.017, case, leather)
for s in sides:
    row = [
        p + F * s * 0.093,
        p + F * s * 0.148 - Z * 0.021,
        p + F * s * 0.176 - Z * 0.114,
        p + F * s * 0.174 - Z * 0.287,
    ]
    arc(row, 0.014, case, hide, 15, 8)
    seam(row[2], Z, 0.017, case, bronze)
    ring(row[3], R * 0.023, Z * 0.026, 0.005, case, bronze)
c = p - Z * 0.403
cube(c, R * 0.108, F * 0.176, Z * 0.083, case, painted, (656, 1059))
for s in sides:
    for j in sides:
        bar(
            c + P(0.107 * s, 0.171 * j, -0.087),
            c + P(0.107 * s, 0.171 * j, 0.091),
            0.009,
            case,
            hide,
        )
        bar(
            c + P(0.108 * s, 0.172 * j, 0.085),
            c + P(0.108 * s, -0.172 * j, 0.085),
            0.006,
            case,
            bronze,
        )
        bead(c + P(0.108 * s, 0.172 * j, 0.084), 0.011, case, brass)
for j in (-1, 0, 1):
    for s in sides:
        cube(
            c + P(0.107 * s, 0.123 * j, 0), R * 0.009, F * 0.011, Z * 0.087, case, hide
        )
        clasp(c + P(0.119 * s, 0.123 * j, 0.043), F * 0.017, R * 0.003, Z * 0.019, case)
        for t in (-0.071, 0.073):
            bead(c + P(0.117 * s, 0.123 * j, t), 0.005, case, brass)
for j in range(4):
    bottle(c + P(0.066, 0.119 - 0.078 * j, 0.071), R, F, Z, case, 0.029, 0.113, 0.071)
bottle(c + P(-0.047, 0.077, 0.061), R, F, Z, case, 0.051, 0.184, 0.141)
w = group("Herbs")
for i in range(13):
    d = P(0.11 * cos(i * 4), 0.134 * sin(i * 4), rng.uniform(0.212, 0.376))
    b = c + P(-0.029, -0.086, 0.06)
    bar(b, b + d, 0.0032, w, wicker)
    oval(
        b + d,
        R * 0.013 + F * 0.004,
        F * 0.006,
        d * 0.122,
        wicker if i % 3 else sick,
        w,
        9,
        6,
    )
# An old crescent of darkened marsh horn hangs from the opposite glove.
w = group("Reed")
p = arms[-1][2] + P(0, 0.053, -0.091)
bar(p - F * 0.111, p + F * 0.111, 0.016, w, hide)
row = [
    p + F * 0.104,
    p + P(-0.039, 0.154, -0.083),
    p + P(-0.077, 0.201, -0.168),
    p + P(-0.104, 0.221, -0.187),
]
arc(row, 0.019, w, leather)
for j in range(7):
    seam(path(row, j / 7), path(row, (j + 1) / 7) - path(row, j / 7), 0.021, w, bronze)


def crescent(t, v):
    a = t * pi * 1.251
    d = R * cos(a) - Z * sin(a)
    return (
        row[-1]
        + P(-0.186 * sin(a), 0.111 * sin(a), 0.174 * (cos(a) - 1))
        + (0.853 + 0.212 * cos(t * 16) - 0.697 * t**5)
        * (d * 0.033 * cos(tau * v) + F * 0.009 * sin(tau * v)),
        w,
        uv(119 + 11 * sin(tau * v), 1081 + 46 * t),
    )


grid(33, 11, crescent, painted)
tube(lambda t: crescent(t, 0.514)[0], 0.0039, w, bronze, 35, 5)
# A falling drop coalesces at the mouth of the vial, turning into a circle
# of bent fen reeds, each with three light-catching seed pearls.
orb = group("Orb")
oval(drop, R * 0.006, F * 0.006, Z * 0.007, glass, orb, 14, 9)
oval(drop, R * 0.0047, F * 0.0047, Z * 0.0054, fire, orb, 13, 9)
for i in range(9):
    w = group(f"Bud.{i}")
    a = i * tau / 8
    u = R * cos(a) - F * sin(a)
    d = F * cos(a) + R * sin(a)
    z = rng.uniform(0.011, 0.023) if i < 8 else 0.029
    radius = 0.0062 if i == 8 else 0.0053
    oval(drop + Z * 0.00154, d * radius, u * radius, Z * 0.00151, distillate, w, 13, 7)
    ring(drop + Z * 0.0013, u * radius, d * radius, 0.00026, w, fire)
    for j in range(5):
        b = j * tau / 5
        y = u * sin(b) + d * cos(b)
        x = u * cos(b) - d * sin(b)

        def reed(t):
            return (
                drop
                + y * 0.0049 * t * t
                + Z * (0.001 + t * z * (0.725 + 0.216 * sin(i + j * 6.711)))
            )

        def leaf(t, v):
            k = 2 * v - 1
            return (
                reed(t) + (x * 0.0017 * k + y * 0.00089 * (1 - k * k)) * sin(t * pi),
                w,
                (v, t),
            )

        grid(9, 4, leaf, distillate)
        tube(reed, 0.00018, w, fire, 9, 4)
        if j < 3:
            c = reed(1) + Z * rng.uniform(0.0005, 0.0033)
            bead(c, 0.0011, w, glass)
            bead(c, 0.00067, w, fire)


# Asymmetric scalp and exceptionally lean cheek. Portrait measured at 2x.
def portrait(x, y):
    return uv(320 + x * 0.5, 12 + y * 0.5)


sections = [
    (-0.149, 0.003, 0.069, 0.008, 0),
    (-0.145, 0.021, 0.079, 0.031, 0),
    (-0.137, 0.034, 0.056, 0.063, 0),
    (-0.129, 0.048, 0.039, 0.081, 0),
    (-0.116, 0.061, 0.021, 0.095, 0),
    (-0.102, 0.072, 0.011, 0.096, 0),
    (-0.094, 0.077, 0.003, 0.108, 0),
    (-0.084, 0.079, 0.001, 0.11, 0.002),
    (-0.073, 0.083, 0, 0.106, 0.008),
    (-0.061, 0.086, -0.004, 0.104, 0.021),
    (-0.054, 0.09, -0.005, 0.102, 0.041),
    (-0.049, 0.092, -0.005, 0.104, 0.047),
    (-0.043, 0.095, -0.006, 0.103, 0.046),
    (-0.035, 0.097, -0.006, 0.104, 0.044),
    (-0.015, 0.101, -0.008, 0.101, 0.036),
    (-0.006, 0.105, -0.011, 0.104, 0.029),
    (0.003, 0.103, -0.012, 0.108, 0.025),
    (0.014, 0.104, -0.013, 0.112, 0.018),
    (0.026, 0.101, -0.014, 0.115, 0.009),
    (0.041, 0.099, -0.012, 0.116, 0.003),
    (0.068, 0.098, -0.015, 0.114, 0),
    (0.091, 0.093, -0.015, 0.103, 0),
    (0.118, 0.071, -0.017, 0.08, 0),
    (0.136, 0.043, -0.021, 0.047, 0),
    (0.143, 0.002, -0.017, 0.003, 0),
]


def relief(x, z, bridge):
    u = abs(x)
    nose = bridge * exp(-((u / (0.016 + 0.004 * gauss(z, -0.048, 0.015))) ** 2.19))
    wing = 0.021 * gauss(z, -0.053, 0.008) * gauss(u, 0.016, 0.008)
    browbone = 0.011 * gauss(z, 0.018, 0.013) * gauss(u, 0.036, 0.034)
    orbit = -0.011 * gauss(u, 0.038, 0.021) * gauss(z, 0, 0.013)
    cheek = 0.009 * gauss(u, 0.068, 0.027) * gauss(z, -0.019, 0.017) - 0.013 * gauss(
        u, 0.061, 0.027
    ) * gauss(z, -0.056, 0.024)
    fold = (
        -0.005 * gauss(u, 0.018 - 0.49 * (z + 0.044), 0.004) * gauss(z, -0.072, 0.023)
    )
    return nose + wing + browbone + orbit + cheek + fold


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    depth = b + d * cos(a) + max(0, cos(a)) * relief(x, z, bridge)
    sx = max(189 * ease((-z - 0.084) / 0.029), 297 + 794 * abs(x) - 1111 * depth)
    sy = 283 - 1276 * z
    blend = ease((0.531 - cos(a)) / 0.49)
    sx = (1 - blend) * sx + blend * (302 + 11 * sin(4 * a))
    sy = (1 - blend) * sy + blend * (171 - 221 * z + 9 * sin(2 * a))
    return (
        skull + P(x, depth, z),
        head,
        portrait(max(154, min(326, sx)), min(462, max(105, sy))),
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
            (1.741, 0.129, 0.108, -0.012),
            (1.819, 0.098, 0.092, -0.012),
            (1.878, 0.077, 0.081, -0.014),
            (1.931, 0.069, 0.069, 0.023),
            (1.991, 0.07, 0.072, 0.045),
            (2.012, 0.071, 0.072, 0.058),
        ],
        t,
    )
    p = P(x * sin(a), d * cos(a) + b, z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.194) / 0.548)),
        uv(448 + 7 * sin(a * 3), 279 - 22 * t + 5 * sin(a)),
    )


grid(19, 29, throat, painted)
for s in sides:
    # Carved concha, tragus and rolled outer edge.
    c = skull + P(0.097 * s, -0.018, -0.006)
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
        return pinna(x, h + 0.191 * x, z), head, portrait(357 - x * 759, 282 - z * 857)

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
        portrait(345, 314),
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
        portrait(349, 303),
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
            tex(485, 155, 4, 9),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.037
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
                portrait(219 + 25 * cos(t * pi), 285 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.016 + 0.007 * sin(t * pi) - 0.008 * t, 0.001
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
    p = local(s * 0.012, -0.061, 0.0004)
    oval(p, R * 0.005, F * 0.0025, Z * 0.0016, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.043 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.035 * (2 * t - 1)
    return local(x, -0.092 + 0.0033 * sin(pi * t) - 0.0012 * cos(4 * pi * t), 0.0022)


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
            portrait(194 + 28 * cos(pi * t), 401 - j * 10 * v),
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
    # Salve freckles and raised lesions around the temple.
    for j in range(17 if s > 0 else 6):
        x = rng.uniform(0.052, 0.079) * s
        z = rng.uniform(-0.065, 0.071)
        d = rng.uniform(0.0015, 0.005)
        oval(
            local(x, z, -d * 0.27),
            R * d,
            F * d * 0.847,
            Z * d * 1.231,
            slime if j % 3 else sick,
            head,
            8,
            5,
        )


def strand(row, w, r, m):
    tube(
        lambda t: path(row, t),
        lambda t: r * (0.081 + 0.919 * sin(t * pi) ** 0.853),
        w,
        m,
        len(row) * 2,
        5 if r > 0.004 else 3,
    )


# Wet locks are swept over the left eye. Follow the opposite temple with
# thin single strands, leaving the receded side and the ear exposed.
for s in sides:
    for j in range(47 if s < 0 else 15):
        u = j / (46 if s < 0 else 14)
        row = [
            P(0.021, -0.113, 0.022),
            P(0.026, -0.076, 0.112),
            P(0.016, -0.012, 0.142),
            P(0.019, 0.047, 0.119),
            P(0.063 * s, 0.086, 0.078),
            P(0.091 * s, 0.077, 0.011),
            P(0.103 * s, 0.079, -0.071),
            P(0.096 * s, 0.069, -0.186),
        ]
        if s > 0:
            row[-3:] = [
                P(0.087, 0.059, 0.041),
                P(0.093, 0.054, 0.004),
                P(0.104, 0.031, -0.068),
            ]
        for i, p in enumerate(row):
            row[i] = (
                skull
                + p
                + P(
                    s * (0.032 * u - 0.009) * sin(i * 0.733) + 0.006 * cos(i * 0.6 + j),
                    -0.043 * u * ease((i - 2) / 2) + 0.005 * sin(i + j),
                    0.006 * cos(j + i * 0.628) + (0.087 * u if i == 7 else 0),
                )
            )
        if s < 0:
            row[4] = skull + P(
                -0.023 - 0.068 * u, 0.093 - 0.024 * u, 0.071 + 0.009 * cos(3 * j)
            )
            row[5] = skull + P(
                -0.031 - 0.08 * u + 0.008 * cos(j),
                0.121 - 0.071 * u,
                0.009 + 0.013 * sin(4 * j),
            )
            row[6] = skull + P(
                -0.037 - 0.081 * u + 0.009 * cos(j),
                0.135 - 0.078 * u,
                -0.072 + 0.014 * cos(j),
            )
            row[7] = skull + P(
                -0.059 - 0.053 * u + 0.012 * sin(j),
                0.146 - 0.069 * u,
                -0.158 + 0.063 * sin(j),
            )
        strand(
            row,
            lambda t: mix("Head", f"Lock.{s}", ease((t - 0.512) / 0.274)),
            (0.0042 if j % 4 == 0 else 0.0014) if s < 0 else 0.0018,
            ashhair if j % 3 else sable,
        )
for j in range(39):
    x = 0.099 * sin(j * 0.483)
    row = [
        P(0.009 * x, 0.069, 0.112),
        P(0.63 * x, 0.001, 0.141 - 0.211 * abs(x)),
        P(x, -0.082, 0.103 - 0.773 * abs(x)),
        P(0.811 * x, -0.127 + 0.401 * abs(x), 0.019),
        P(0.51 * x, -0.119, -0.029),
        P(0.319 * x, -0.091, -0.097),
    ]
    strand(
        [
            skull
            + p
            + P(0.006 * sin(i + j), 0.008 * cos(j), 0.009 * sin(i * 3 + j * 0.516))
            for i, p in enumerate(row)
        ],
        head,
        0.0033 if j % 2 else 0.002,
        ashhair if j % 3 else black,
    )
for j in range(21):
    u = j / 20
    row = [
        P(0.021, -0.089, -0.052),
        P(0.031, -0.108, 0.062),
        P(0.019, -0.049, 0.141),
        P(0.016 - 0.049 * u, 0.062, 0.129),
        P(-0.018 - 0.073 * u, 0.092 - 0.029 * u, 0.069),
        P(-0.026 - 0.085 * u, 0.121 - 0.064 * u, 0.018),
    ]
    strand(
        [
            skull
            + p
            + P(
                0.008 * sin(i + j),
                0.007 * sin(i + j * 3),
                0.004 * sin(i * 3 + j * 0.509),
            )
            for i, p in enumerate(row)
        ],
        head,
        0.0046,
        ashhair if j % 3 else black,
    )
ash.finish("Mire Physicker")
counts = dict(Idle=108, Move=44, Attack=78, Hit=24, Victory=86, Yield=72)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    idle = name == "Idle"
    walk = name == "Move"
    breath = idle * sin(phase)
    step = walk * sin(phase)
    watch = beat("Idle", 0.123, 0.371, 0.527, 0.991)
    draw = cue(1, 14, 18, 33)
    hoist = cue(8, 24, 28, 41)
    cast = cue(25, 37, 42, 57)
    settle = cue(40, 53, 59, 76)
    hit = beat("Hit", 0, 0.237, 0.282, 0.763)
    catch = beat("Hit", 0.168, 0.519, 0.592, 0.971)
    display = beat("Victory", 0.044, 0.257, 0.752, 0.954)
    taste = beat("Victory", 0.269, 0.456, 0.564, 0.716)
    bow = beat("Yield", 0.024, 0.557)
    hush = beat("Yield", 0.242, 0.964)
    key("Root")
    shift = P(
        0.032 * step
        - 0.052 * draw
        + 0.046 * cast
        - 0.062 * hit
        + 0.028 * catch
        + 0.094 * bow,
        0.006 * breath - 0.069 * draw + 0.126 * cast - 0.097 * hit - 0.122 * bow,
        -0.022
        + 0.014 * breath
        - 0.017 * walk
        + 0.017 * walk * cos(phase * 2)
        - 0.084 * draw
        - 0.071 * cast
        - 0.074 * hit
        - 0.061 * catch
        - 0.218 * bow,
    )
    waist = Q(Z, 0.119 * step + 0.122 * draw - 0.19 * cast - 0.135 * hit + 0.104 * bow)
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.131 * step
            + 0.303 * draw
            + 0.128 * hoist
            - 0.396 * cast
            - 0.179 * settle
            + 0.322 * hit
            - 0.086 * catch
            - 0.178 * watch
            - 0.272 * display
            + 0.241 * hush,
        )
        @ Q(
            R,
            0.028 * breath
            + 0.093 * watch
            + 0.137 * draw
            - 0.028 * hoist
            + 0.244 * cast
            + 0.144 * settle
            - 0.19 * hit
            + 0.156 * catch
            - 0.118 * taste
            + 0.304 * hush,
        )
        @ Q(
            F,
            0.032 * step
            + 0.134 * draw
            + 0.067 * hoist
            - 0.128 * cast
            - 0.029 * settle
            + 0.188 * hit
            + 0.151 * hush,
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.698) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            -0.347
            + 0.269 * walk
            + 0.071 * breath
            + 0.824 * watch
            + 0.317 * draw
            + 0.223 * hoist
            + 0.641 * cast
            + 0.493 * settle
            - 0.288 * hit
            + 0.094 * catch
            + 0.863 * display
            - 0.313 * taste
            - 0.218 * hush,
        )
        @ Q(
            R,
            0.045
            + 0.024 * breath
            + 0.278 * watch
            + 0.212 * draw
            - 0.044 * hoist
            - 0.226 * cast
            + 0.071 * settle
            - 0.048 * walk * cos(phase * 2)
            - 0.214 * hit
            + 0.124 * display
            - 0.301 * taste
            + 0.441 * hush,
        )
        @ Q(
            F,
            0.127 * watch
            - 0.212 * hit
            + 0.17 * catch
            - 0.128 * display
            + 0.091 * hoist,
        )
    )
    key("Head", nod, pivot - neck)
    key(
        "Pack",
        Q(
            F,
            0.012 * breath
            + 0.039 * step
            + 0.052 * draw
            - 0.037 * cast
            + 0.048 * hit
            + 0.045 * display
            - 0.068 * hush,
        ),
    )
    key(
        "Harness",
        Q(
            F,
            0.021 * breath
            + 0.059 * step
            - 0.042 * hoist
            + 0.076 * cast
            - 0.064 * hit
            + 0.044 * display,
        ),
    )
    key(
        "Filter",
        Q(
            R,
            0.026 * breath
            + 0.043 * step
            + 0.072 * hoist
            - 0.083 * cast
            + 0.069 * hit
            - 0.04 * display
            - 0.082 * hush,
        ),
    )
    key(
        "Vial",
        Q(
            R,
            -0.036
            + 0.036 * breath
            - 0.119 * step
            - 0.093 * hoist
            - 0.213 * cast
            + 0.074 * settle
            - 0.159 * hit
            + 0.161 * display
            - 0.26 * hush,
        )
        @ Q(
            F,
            0.072 * step + 0.118 * draw - 0.167 * cast + 0.242 * hit - 0.129 * display,
        ),
    )
    key(
        "Sachet",
        Q(
            F,
            -0.039
            + 0.039 * breath
            + 0.142 * step
            - 0.073 * hoist
            - 0.262 * cast
            + 0.047 * settle
            - 0.183 * hit
            - 0.111 * display
            - 0.186 * hush,
        ),
    )
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.579) / 0.421)
        dest = h + P(
            0.011 * s * walk * sin(pi * lift),
            walk * (0.191 - 0.382 * min(1, u / 0.579) + 0.382 * ease(lift))
            - 0.062 * bow
            + 0.043 * s * bow,
            0.106 * walk * sin(pi * lift) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.219 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        key(
            f"Lock.{s}",
            Q(
                R,
                0.016 * breath
                + 0.137 * step * s
                + 0.079 * draw
                - 0.104 * cast
                + 0.061 * settle
                + 0.157 * hit
                - 0.036 * display
                - 0.251 * hush,
            )
            @ Q(F, -0.059 * walk + 0.079 * cast - 0.111 * hit + 0.101 * display),
        )
        key(
            f"Flap.{s}",
            Q(
                R,
                0.04 * breath
                + 0.152 * step * s
                + 0.088 * draw
                + 0.083 * hoist
                - 0.173 * cast
                + 0.11 * settle
                - 0.21 * hit
                - 0.128 * display
                - 0.094 * hush,
            ),
        )
    for i in range(6):
        a = tau * i / 6
        drag = (
            0.014 * idle * sin(phase + a)
            + 0.049 * walk * sin(phase - a)
            + 0.08 * cast
            + 0.076 * hit
            + 0.073 * bow
            + 0.037 * display
        )
        key(
            f"Hem.{i}",
            Q(),
            P(
                sin(a) * drag + 0.041 * step,
                cos(a) * drag
                + (0.094 - 0.172 * walk * cos(phase - 0.219)) * sin(a)
                + 0.065 * cast
                + 0.039 * bow,
                -0.061 * bow
                + 0.027 * walk * sin(2 * phase + a)
                - 0.029 * draw
                - 0.049 * cast
                + 0.016 * display,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        # Direct each wrist along a shoulder-relative arc. Maintain a constant
        # radius at the casting release and draw the case in under the elbow.
        swing = Q(
            R,
            -0.062 * breath
            - 0.164 * walk * s * cos(phase)
            + 0.113 * draw
            - 0.078 * hit
            - 0.151 * catch
            - 0.287 * hush,
        )
        if s > 0:
            swing = (
                Q(
                    F,
                    -0.033
                    - 0.078 * watch
                    - 0.136 * draw
                    - 0.356 * hoist
                    + 0.179 * cast
                    - 0.258 * hit
                    - 0.219 * display
                    - 0.174 * hush,
                )
                @ Q(
                    R,
                    -0.083 * watch
                    - 0.769 * hoist
                    - 1.083 * cast
                    - 0.147 * settle
                    - 0.831 * display
                    - 0.347 * taste,
                )
                @ swing
            )
            drop_in = (
                0.012
                + 0.063 * watch
                + 0.121 * hoist
                + 0.031 * cast
                + 0.046 * hit
                + 0.182 * display
                + 0.101 * taste
            )
        else:
            swing = (
                Q(
                    F,
                    0.041
                    + 0.123 * draw
                    + 0.128 * hoist
                    + 0.206 * cast
                    + 0.109 * hit
                    + 0.153 * display
                    + 0.199 * hush,
                )
                @ Q(R, -0.078 * draw + 0.238 * cast - 0.221 * hit - 0.23 * display)
                @ swing
            )
            drop_in = 0.028 + 0.061 * draw + 0.038 * hit + 0.071 * display
        delta = swing @ (h - a)
        dest = start + turn @ (delta.normalized() * (delta.length - drop_in))
        top, bottom, extra = solve(a, k, h, start, dest, P(0.502 * s, -1, -0.281))
        assert extra.length < 0.0003
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        wrist = turn.slerp(Q(), 0.461) @ Q(
            R,
            0.056 * step * s
            + 0.048 * draw
            - 0.136 * hoist
            - 0.147 * cast
            + 0.117 * settle
            + 0.213 * hit
            - 0.064 * display
            - 0.023 * hush,
        )
        key(f"Hand.{s}", wrist, dest - h)
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    F,
                    s
                    * (
                        0.039 * breath
                        + 0.053 * hoist
                        - 0.041 * cast
                        - 0.049 * hit
                        + 0.058 * display
                        + 0.018 * hush
                    ),
                ),
            )
        if s < 0:
            key(
                "Reed",
                Q(
                    F,
                    -0.081
                    + 0.053 * breath
                    + 0.061 * step
                    + 0.094 * hoist
                    + 0.081 * cast
                    - 0.144 * hit
                    + 0.192 * display
                    + 0.061 * hush,
                ),
            )
        else:
            pour = Q(
                R,
                -0.037 * breath
                + 0.171 * walk * cos(phase - 0.391)
                + 0.132 * draw
                - 0.042 * hoist
                - 1.216 * cast
                + 0.262 * settle
                + 0.237 * hit
                - 0.121 * display
                + 0.132 * taste
                - 0.253 * hush,
            )
            key("Carrier", pour)
            key(
                "Herbs",
                Q(
                    F,
                    -0.039
                    + 0.069 * breath
                    + 0.106 * step
                    + 0.112 * hoist
                    - 0.283 * cast
                    + 0.317 * settle
                    + 0.351 * hit
                    - 0.197 * display
                    + 0.126 * hush,
                ),
            )
            source = dest + wrist @ (carrier - h + pour @ (drop - carrier))
    # The orb rises from the spout, crosses the lane and falls to the soil.
    center = P(0, 2.078, 0.005)

    def ignite(n, p, q, u):
        key(n, q, p - drop)
        b = rig.pose.bones[n]
        b.scale = (0.001 + u,) * 3
        b.keyframe_insert("scale", frame=f)

    travel = cue(33, 46, 48, 55)
    p = source.lerp(center + Z * 0.041, travel) + Z * (0.373 * sin(pi * travel))
    ignite("Orb", p, Q(), cue(27, 36, 43, 46) * 15.9)
    for i in range(9):
        a = i * tau / 8
        n = i % 4 if i < 8 else -1
        p = center + P(sin(a), cos(a), 0) * (0.414 if i < 8 else 0)
        rise = cue(42 + n, 48, 50 + n, 59 + n)
        ignite(
            f"Bud.{i}",
            source.lerp(p, cue(37 + n, 42 + n, 59 + n, 65 + n)),
            Q(Z, 1 - rise),
            rise * 31,
        )


bake(rig, tuple(counts.values()), pose)
