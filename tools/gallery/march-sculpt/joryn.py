"""Fenn Joryn, Ember Ledger. Blender -- model.glb, 24 fps."""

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
    / "assets/characters/npcs/ember-ledger/fenn-joryn-v1.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new("Turnkey", bpy.data.armatures.new("Fenn Joryn"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 15 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(309)


def uv(x, y):
    return x / 887, 1 - y / 1774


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
silver = material("Salt", (0.216, 0.202, 0.309))
white = material("Sclera", (0.349, 0.272, 0.214))
iris = material("Storm", (0.064, 0.076, 0.078))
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
hip = P(0, 0, 1.151)
chest = P(0, 0.004, 1.643)
neck = P(0, 0.004, 1.871)
skull = P(0, 0.039, 2.013)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.134, 0, 1.152)
    k = P(s * 0.186, 0.081 + 0.06 * s, 0.588)
    h = P(s * 0.222, -0.029 + 0.116 * s, 0.129)
    legs[s] = p, k, h
    for n, c in zip(("Leg", "Calf", "Boot"), legs[s]):
        bone_at(f"{n}.{s}", c)
    a = P(0.244 * s, -0.012, 1.726)
    k = P(0.341 * s, -0.024, 1.403)
    h = P(0.387 * s, 0.146, 1.101)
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
bone_at("Key", grip, "Hand.-1")
bone_at("Bib", P(-0.028, 0.211, 1.189), "Pelvis")
bone_at("Rope", P(0.175, 0.162, 1.201), "Pelvis")
bone_at("Gloves", P(-0.201, 0.064, 1.201), "Pelvis")
bone_at("Cowl", P(0.021, 0.154, 1.811), "Chest")
bone_at("Flask", P(0.231, 0.084, 1.129), "Pelvis")
bone_at("Lens", P(0.186, 0.171, 1.157), "Pelvis")
bone_at("Rag", P(0.044, 0.201, 1.142), "Pelvis")
for s in sides:
    bone_at(f"Curl.{s}", skull + P(0.046 * s, 0.048, 0.088), "Head")
    bone_at(f"Cape.{s}", P(0.143 * s, 0, 1.799), "Chest")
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


linen = material("Old linen", (0.227, 0.201, 0.163))
hemp = material("Hemp", (0.093, 0.068, 0.042))
pith = material("Brass recess", (0.052, 0.032, 0.019))
brindle = material("Umber", (0.073, 0.038, 0.021))
honey = material("Pale brass", (0.371, 0.248, 0.09))
honey.metallic = 0.663
honey.roughness = 0.338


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
        lambda t: 0.124 - 0.004 * t + 0.007 * sin(t * 39),
        thigh,
        painted,
        21,
        17,
        tex(482, 1038, 76, 174),
    )

    def shin(t, v):
        a = tau * v
        r = 0.083 + 0.011 * cos(t * 36) * (0.361 + 0.438 * sin(t * pi)) - 0.013 * t
        return (
            k.lerp(h, t) + P(r * cos(a), r * sin(a), 0.011 * cos(a * 2 + t * 14)),
            calf,
            uv(597 + 22 * cos(4 * a), 1327 + 139 * t),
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
            uv(574 + 24 * cos(tau * v), 1662 - 127 * t),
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
    for j in range(18):
        p = foot(0.181, 0.507 + j * 0.027)[0]
        q = foot(0.181, 0.523 + j * 0.027)[0]
        bar(p, q, 0.0021, boot, hemp, 1, 3)
    for j in range(4):
        t = 0.33 + 0.081 * j
        arc(
            [foot(t, v)[0] for v in (0.649, 0.684, 0.733, 0.779, 0.819)],
            0.0048,
            boot,
            hide,
            9,
            4,
        )
    w = mix(f"Leg.{s}", f"Calf.{s}", 0.584)
    oval(k, R * 0.124, F * 0.128, Z * 0.136, painted, w, 16, 11, uv(561, 1172))
    for j in range(3):

        def gaiter(t, v):
            a = tau * v
            r = 0.124 - 0.006 * j + 0.005 * cos(5 * a + 2 * t)
            return (
                k.lerp(h, 0.163 + 0.071 * j + 0.084 * t)
                + P(r * sin(a), r * cos(a), 0.016 * cos(2 * a)),
                calf,
                uv(544 + 36 * sin(4 * a), 1281 + 19 * j + 21 * t),
            )

        grid(5, 19, gaiter, painted, True)
        tube(lambda v: gaiter(0.909, v)[0], 0.005, calf, hide, 21, 5)
    clasp(gaiter(0.431, 0.211 * s)[0], F * 0.026, R * 0.004, Z * 0.019, calf)


def coat(t, v):
    a = tau * v
    z, x, d, b = profile(
        [
            (1.046, 0.238, 0.183, 0),
            (1.17, 0.206, 0.17, 0.003),
            (1.328, 0.222, 0.184, 0.009),
            (1.48, 0.226, 0.167, 0.012),
            (1.601, 0.244, 0.178, 0.024),
            (1.708, 0.263, 0.169, 0.018),
            (1.774, 0.218, 0.14, 0.011),
            (1.817, 0.087, 0.093, 0.018),
        ],
        t,
    )
    r = 0.006 * sin(11 * a + t * 14) + 0.006 * cos(7 * a - 16 * t)
    return (
        P((x + r) * sin(a), b + (d + r) * cos(a), z),
        mix("Pelvis", "Chest", ease((t - 0.043) / 0.629)),
        uv(402 + 47 * sin(3 * a), 639 - 193 * t),
    )


grid(26, 39, coat, painted)
for v in (0.002, 0.033, 0.129, 0.362, 0.638, 0.871):
    tube(
        lambda t: coat(t * 0.694, v)[0],
        0.0042,
        lambda t: coat(t * 0.694, v)[1],
        hide,
        19,
        5,
    )
for i in range(6):
    p, w, _ = coat(0.224 + 0.081 * i, 0.013)
    oval(p, R * 0.012, F * 0.008, Z * 0.012, bronze, w, 10, 6)
    bead(p + F * 0.009, 0.003, w, honey)


# Overlapping shoulders beneath a single arcing waxed cape. The seam rests
# on the collar. Independent outer hems slip over the moving upper arms.
def mantle(t, v):
    a = 0.247 - 0.219 * (1 - t) + (tau - 0.494 + 0.438 * (1 - t)) * v
    s = 1 if v < 0.5 else -1
    r = (
        0.014 * sin(a * 9 + 3 * t)
        + 0.006 * sin(a * 17 + 6 * t)
        + 0.0023 * sin(a * 23 - 3 * t)
    )
    x = 0.118 + 0.357 * t**0.824 + r * t
    d = 0.109 + 0.217 * t**0.813 + r * t
    z = 1.863 - 0.365 * t**1.451 - 0.076 * cos(a) - 0.033 * t * cos(4 * a)
    z += (
        0.057 * sin(pi * t) * sin(a) ** 2
        + 0.097 * t * sin(a) ** 2
        + 0.011 * cos(a * 6 + t * 6)
    )
    p = P(x * sin(a), d * cos(a), z)
    return (
        p,
        mix("Chest", f"Cape.{s}", ease((t - 0.126) / 0.759) * ease(abs(sin(a)) / 0.62)),
        uv(
            317 - 24 * t + 45 * sin(2 * a + 0.37 * t),
            323 + 101 * t + 11 * sin(5 * a + t),
        ),
    )


grid(29, 96, mantle, painted, True)
for t in (0.901, 0.988):
    tube(lambda v: mantle(t, v)[0], 0.0053, lambda v: mantle(t, v)[1], hide, 69, 5)
for v in (0.002, 0.019, 0.237, 0.503, 0.764, 0.981, 0.998):
    tube(lambda t: mantle(t, v)[0], 0.005, lambda t: mantle(t, v)[1], black, 26, 5)
for j in range(79):
    p, w, _ = mantle(0.921, j / 79)
    bar(p, mantle(0.921, (j + 0.616) / 79)[0], 0.0017, w, thread, 1, 3)


# A narrow underturn keeps the waxed cloth edge solid in rear and lifted arm views.
def turned(t, v):
    p, w, coord = mantle(0.987 - 0.119 * t, v)
    inset = 0.006 + 0.018 * sin(pi * t * 0.68)
    return p - inset * (p - P(0, 0, p.z)).normalized() - Z * 0.003, w, coord


grid(5, 96, turned, hide)
for v in (0.173, 0.336, 0.665, 0.823):
    for k in range(18):
        t = 0.213 + 0.037 * k
        p, w, _ = mantle(t, v)
        bar(p, mantle(t + 0.023, v + 0.0013)[0], 0.0013, w, thread, 1, 3)
for i in range(4):

    def cowl(t, v):
        a = tau * v
        r = 0.123 + 0.021 * i + 0.005 * cos(7 * a + t * 3)
        w = group("Cowl") if i > 1 else torso
        return (
            P(
                r * sin(a),
                r * cos(a),
                1.857
                - 0.041 * i
                + 0.042 * t
                - (0.036 + 0.024 * i) * cos(a + 0.181 * i)
                + 0.008 * cos(5 * a),
            ),
            w,
            uv(408 + 39 * sin(4 * a), 318 + 11 * i + 8 * t),
        )

    grid(6, 31, cowl, painted)
    tube(
        lambda v: cowl(0.015, v)[0],
        0.008,
        group("Cowl") if i > 1 else torso,
        black,
        32,
        5,
    )


def lining(t, v):
    a = tau * v
    r = 0.088 + 0.082 * t
    return (
        P(r * sin(a), r * cos(a), 1.875 - 0.148 * t - 0.054 * cos(a)),
        torso,
        uv(442 + 13 * cos(3 * a), 304 + 23 * t),
    )


grid(8, 28, lining, painted)
p = mantle(0.616, 0.008)[0] + F * 0.014
q = mantle(0.616, 0.992)[0] + F * 0.014
bar(p, q, 0.012, torso, leather, 6, 7)
for c in (p, q):
    ring(c, R * 0.019, Z * 0.018, 0.004, torso, bronze)
    bead(c + F * 0.006, 0.008, torso, honey)
for s in sides:
    for j in range(2):
        name = f"{'Skirt' if j else 'Flap'}.{s}"

        def skirt(t, v):
            a = s * ((1.334 + 1.844 * v) if j else (0.091 + 1.467 * v))
            r = 0.009 * sin(13 * a + 2 * t) + 0.006 * cos(4 * a)
            x = 0.226 + 0.112 * t
            d = 0.187 + 0.077 * t
            p = P(
                (x + r) * sin(a),
                (d + r) * cos(a) - 0.026 * t,
                1.218 - (0.431 + 0.369 * j) * t + 0.049 * t * sin(a * 2),
            )
            return (
                p,
                mix("Pelvis", name, ease(t / 0.337)),
                uv(306 + 46 * v, 791 + 129 * t),
            )

        grid(19, 27, skirt, painted, s > 0)
        for t in (0.949, 0.991):
            tube(lambda v: skirt(t, v)[0], 0.0047, group(name), hide, 29, 4)
        for v in (0.003, 0.965, 0.998):
            tube(
                lambda t: skirt(t, v)[0],
                0.0046,
                lambda t: skirt(t, v)[1],
                leather,
                21,
                5,
            )
        for i in range(7):
            p, w, _ = skirt(0.906, 0.071 + 0.122 * i)
            bead(p, 0.0047, w, bronze)


def band(t, v):
    a = tau * v
    return (
        P(0.255 * sin(a), 0.218 * cos(a), 1.158 + 0.072 * t + 0.011 * sin(2 * a)),
        pelvis,
        uv(322 + 26 * sin(a * 4), 682 - 28 * t),
    )


grid(6, 43, band, painted)
for t in (0.007, 0.994):
    tube(lambda v: band(t, v)[0], 0.0061, pelvis, black, 45, 5)
for i in range(1, 24):
    a = tau * i / 24
    c = band(0.5, i / 24)[0]
    if i % 4 == 2:
        cube(
            c,
            0.017 * (R * cos(a) - F * sin(a)),
            0.009 * (F * cos(a) + R * sin(a)),
            Z * 0.048,
            pelvis,
            painted,
            (291, 644),
        )
    else:
        bead(c, 0.005, pelvis, bronze)
clasp(P(-0.038, 0.227, 1.193), R * 0.046, F * 0.004, Z * 0.034, pelvis)
w = group("Bib")
cube(P(-0.064, 0.225, 1.111), R * 0.022, F * 0.014, Z * 0.072, w, painted, (315, 691))
ring(P(-0.064, 0.232, 1.041), R * 0.024, Z * 0.023, 0.005, w, bronze)
# Spare gloves loop over the belt at left.
w = group("Gloves")
for j in range(2):
    c = P(-0.171 - 0.022 * j, 0.201 + 0.029 * j, 1.071 - 0.037 * j)
    oval(
        c,
        P(0.067, 0, -0.019),
        F * 0.025,
        P(0.018, 0, 0.086),
        painted,
        w,
        14,
        8,
        uv(277, 741),
    )
    for i in range(5):
        p = c + P(-0.057 + 0.024 * i, 0.013, -0.061)
        q = p + P(-0.029, 0.014, -0.081 - 0.042 * cos(i * 0.91))
        bar(p, q, 0.013, w, black)
        oval(q, R * 0.013, F * 0.014, Z * 0.015, black, w, 8, 5)
        seam(p, q - p, 0.014, w, leather)
# White wiping cloth, rolled at top then hanging loose.
w = group("Rag")
ring(P(0.04, 0.226, 1.142), R * 0.029, Z * 0.029, 0.006, w, bronze)
for j in range(3):

    def rag(t, v):
        r = 0.042 + 0.011 * cos(6 * t + j)
        return (
            P(
                0.049 - 0.047 * t + r * (v - 0.5) + 0.021 * j,
                0.251 + 0.016 * cos(8 * v + t * 3) + 0.011 * j,
                1.124 - 0.269 * t - 0.036 * t * j + 0.019 * t * sin(4 * v),
            ),
            w,
            uv(377 + 18 * v, 795 + 112 * t),
        )

    grid(13, 12, rag, painted)
    for v in (0.002, 0.998):
        tube(lambda t: rag(t, v)[0], 0.0031, w, linen, 17, 4)
tube(
    lambda t: P(
        0.075 + 0.049 * t * cos(19 * t),
        0.26 + 0.041 * t * sin(19 * t),
        1.088 + 0.034 * t * sin(19 * t),
    ),
    0.012,
    w,
    linen,
    38,
    6,
)
# Broad ring and a heavy coil hanging clear of the thigh.
w = group("Rope")
p = P(0.174, 0.182, 1.159)
ring(p, R * 0.033, Z * 0.034, 0.006, w, bronze)
for j in range(6):

    def loop(t):
        a = t * tau
        return p + P(
            0.048 + (0.081 + 0.004 * cos(j * 4)) * sin(a),
            0.087 - 0.013 * j + 0.008 * cos(a * 3 + j),
            -0.189 + 0.143 * cos(a) + 0.016 * sin(j * 5 + a),
        )

    tube(loop, 0.0128, w, hemp if j % 3 else black, 31, 7)
    tube(
        lambda t: loop(t) + P(0.01 * cos(41 * t), 0.011 * sin(41 * t), 0),
        0.0027,
        w,
        leather,
        63,
        4,
    )
arc(
    [
        p,
        p + P(0.02, 0.044, -0.055),
        p + P(0.069, 0.087, -0.031),
        p + P(0.078, 0.061, -0.011),
        p,
    ],
    0.012,
    w,
    leather,
)
row = [
    p,
    p + P(0.043, 0.084, -0.131),
    p + P(0.079, 0.082, -0.311),
    p + P(0.044, 0.093, -0.418),
]
arc(row, 0.009, w, hemp)
for j in range(4):
    seam(row[-1] + Z * 0.009 * j, Z, 0.013, w, bronze)
# Recessed brass disk with a turned handle and a chained flask.
w = group("Lens")
p = P(0.214, 0.201, 1.146)
oval(p, R * 0.081, F * 0.033, Z * 0.088, bronze, w, 21, 12)
for i in range(3):
    ring(
        p + F * (0.011 + 0.012 * i),
        R * (0.077 - 0.012 * i),
        Z * (0.078 - 0.012 * i),
        0.0049,
        w,
        honey if i == 0 else bronze,
    )
oval(p + F * 0.043, R * 0.019, F * 0.014, Z * 0.019, honey, w, 11, 7)
w = group("Flask")
p = P(0.252, 0.097, 1.17)
for j in range(7):
    ring(
        p + P(j * 0.009, j * 0.006, -0.054 * j),
        Z * 0.036,
        R * 0.018 if j % 2 else F * 0.017,
        0.0051,
        w,
        bronze,
        14,
        5,
    )
c = p + P(0.073, 0.041, -0.482)


def flask(t, v):
    a = tau * v
    z, r = profile(
        [
            (-0.108, 0),
            (-0.095, 0.055),
            (0.059, 0.061),
            (0.081, 0.052),
            (0.107, 0.023),
            (0.146, 0.019),
            (0.146, 0.001),
        ],
        t,
    )
    return c + P(r * sin(a), r * cos(a), z), w, uv(586 + 23 * sin(4 * a), 1114 - 84 * t)


grid(14, 19, flask, painted)
for t in (0.176, 0.24, 0.397, 0.464, 0.739, 0.844):
    tube(lambda v: flask(t, v)[0], 0.0051, w, bronze, 21, 5)
ring(c + Z * 0.15, Z * 0.024, R * 0.016, 0.006, w, honey)
for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.102 - 0.009 * t + 0.006 * sin(t * 31) + 0.016 * sin(t * pi),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.271)),
        painted,
        23,
        17,
        tex(633, 495, 37, 103),
    )
    oval(
        a - Z * 0.018,
        R * 0.107,
        F * 0.116,
        Z * 0.092,
        painted,
        high,
        17,
        11,
        uv(619, 441),
    )
    oval(k, R * 0.091, F * 0.099, Z * 0.087, painted, low, 16, 11, uv(654, 559))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.066 + 0.007 * sin(t * pi * 2) - 0.017 * t,
        low,
        painted,
        18,
        15,
        tex(656, 664, 34, 38),
    )
    for j in range(8):

        def cuff(t, v):
            r = (
                (0.096 - 0.002 * j if j < 3 else 0.078 - 0.004 * (j - 3))
                + 0.003 * cos(tau * t)
                + 0.004 * sin(tau * v * 3 + t)
            )
            y = (
                -0.084 + 0.061 * j + 0.08 * t
                if j < 3
                else 0.402 + 0.104 * (j - 3) + 0.118 * t
            )
            patch = (
                uv(654 + 23 * v, 607 + 15 * t)
                if j < 3
                else uv(635 + 26 * v, 742 + 37 * t)
            )
            return (
                k.lerp(h, y + 0.014 * sin(tau * v))
                + r * (x * cos(tau * v) + u * sin(tau * v)),
                low,
                patch,
            )

        grid(5, 17, cuff, painted, True)
        tube(
            lambda v: cuff(0.971, v)[0], 0.0043, low, ashhair if j < 3 else hide, 19, 4
        )
        if j in (3, 5, 7):
            for i in range(9):
                bead(cuff(0.361, i / 9)[0], 0.0042, low, bronze)
    oval(h - n * 0.024, x * 0.056, u * 0.058, n * 0.043, black, low, 14, 7)
    palm = h + P(0.005 * s, 0.021, -0.051)
    oval(h, R * 0.046, F * 0.063, Z * 0.057, painted, hand, 15, 9, uv(641, 891))
    oval(palm, R * 0.046, F * 0.073, Z * 0.054, painted, hand, 17, 11, uv(636, 912))
    pivot = h + P(0, 0.033, -0.081)
    for j in range(5):
        w = group(f"Finger.{s}.{j}")
        if j == 0:
            row = [
                palm,
                pivot + P(-0.027 * s, 0.049, 0.055),
                pivot + P(-0.046 * s, 0.061, 0.019),
                pivot + P(-0.031 * s, 0.038, -0.012),
            ]
        else:
            y = 0.081 - 0.032 * j
            row = [
                palm + P(0.021 * s, y + 0.023, 0),
                pivot + P(0.037 * s, y, -0.011),
                pivot + P(0.026 * s, y, -0.034),
                pivot + P(-0.012 * s, y, -0.027),
            ]
            if s > 0:
                row[-2] = pivot + P(0.023, y, -0.065)
                row[-1] = pivot + P(-0.009, y, -0.086 + 0.012 * abs(j - 2))
        rad = 0.0184 if j == 0 else 0.0154
        tube(
            lambda t: path(row, t),
            lambda t: rad * (1 - 0.156 * t + 0.077 * cos(pi * 5 * t)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.317)),
            painted,
            13,
            8,
            tex(611, 892, 23, 31),
        )
        oval(
            row[-1],
            R * rad * 0.873,
            F * rad * 0.89,
            Z * rad * 0.891,
            painted,
            w,
            9,
            6,
            uv(635, 903),
        )
        oval(
            row[-1] + P(0.011 * s, 0.003, -0.004),
            R * 0.004,
            F * 0.009,
            Z * 0.008,
            bone,
            w,
            8,
            5,
        )
        for p, q in zip(row[1:3], row[2:]):
            arc(
                [
                    p + P(0.011 * s, -0.009, 0.003),
                    p + P(0.016 * s, 0, 0),
                    p + P(0.011 * s, 0.009, -0.003),
                ],
                0.0012,
                w,
                ridge,
                4,
                4,
            )
        if j > 0:
            arc(
                [
                    h + P(0.041 * s, 0.069 - 0.026 * j, 0.015),
                    palm + P(0.043 * s, y + 0.016, 0.002),
                    row[1],
                ],
                0.0016,
                hand,
                ridge,
                7,
                4,
            )
# Twin open bows with relieved collars and the dark interior of the barrel.
w = group("Key")
D = F * cos(0.811) - Z * sin(0.811)
U = F * sin(0.811) + Z * cos(0.811)
bow = grip + D * 0.271
tube(
    lambda t: grip + D * (-0.071 + 0.276 * t),
    lambda t: 0.018 + 0.003 * sin(t * 19),
    w,
    bronze,
    14,
    12,
)
for t in (-0.068, 0.081, 0.096, 0.177, 0.191, 0.202):
    ring(grip + D * t, R * 0.021, U * 0.021, 0.0041, w, honey, 14, 4)
for s in sides:

    def lobes(t):
        a = t * tau
        r = 0.044 + 0.009 * cos(a)
        return bow + R * s * (0.047 + r * sin(a)) + D * 0.054 * cos(a)

    tube(lobes, 0.0115, w, bronze, 28, 8)
    tube(lambda t: lobes(t) + U * 0.009, 0.0024, w, honey, 27, 5)
    for i in range(7):
        bead(lobes(0.133 * i) + U * 0.011, 0.0038, w, honey)
for t in (-0.061, 0.059):
    c = bow + D * t
    bar(c - R * 0.035, c + R * 0.035, 0.014, w, bronze, 2, 9)
    ring(c, U * 0.024, R * 0.024, 0.005, w, honey)
tube(lambda t: bow + D * (0.049 + 0.08 * t), 0.026, w, bronze, 3, 16)
for t in (0.068, 0.082, 0.126):
    ring(bow + D * t, U * 0.026, R * 0.026, 0.0041, w, honey, 18, 5)
oval(bow + D * 0.129, U * 0.022, R * 0.022, D * 0.0017, obsidian, w, 16, 5)


# Lean jaw and long philtrum under a soft, asymmetric smile.
def portrait(x, y):
    return uv(331 + x * 0.4, 48 + y * 0.4)


sections = [
    (-0.143, 0.003, 0.062, 0.012, 0),
    (-0.14, 0.031, 0.073, 0.033, 0),
    (-0.133, 0.052, 0.046, 0.066, 0),
    (-0.121, 0.067, 0.037, 0.084, 0),
    (-0.113, 0.076, 0.023, 0.097, 0),
    (-0.1, 0.083, 0.011, 0.106, 0),
    (-0.089, 0.087, 0.006, 0.111, 0),
    (-0.081, 0.089, 0.001, 0.117, 0.002),
    (-0.073, 0.091, -0.001, 0.116, 0.006),
    (-0.062, 0.093, -0.003, 0.114, 0.019),
    (-0.052, 0.096, -0.004, 0.111, 0.034),
    (-0.045, 0.099, -0.004, 0.112, 0.033),
    (-0.041, 0.102, -0.006, 0.109, 0.033),
    (-0.032, 0.104, -0.006, 0.107, 0.034),
    (-0.016, 0.106, -0.009, 0.104, 0.026),
    (-0.006, 0.108, -0.011, 0.106, 0.022),
    (0.003, 0.109, -0.011, 0.111, 0.019),
    (0.014, 0.106, -0.013, 0.113, 0.014),
    (0.026, 0.104, -0.014, 0.117, 0.008),
    (0.041, 0.104, -0.013, 0.116, 0.002),
    (0.068, 0.104, -0.014, 0.117, 0),
    (0.091, 0.095, -0.016, 0.108, 0),
    (0.112, 0.079, -0.018, 0.087, 0),
    (0.127, 0.057, -0.018, 0.064, 0),
    (0.139, 0.003, -0.019, 0.007, 0),
]


def relief(x, z, bridge):
    u = abs(x)
    nose = bridge * exp(-((u / (0.017 + 0.005 * gauss(z, -0.042, 0.016))) ** 2.19))
    wing = 0.017 * gauss(z, -0.049, 0.008) * gauss(u, 0.018, 0.009)
    browbone = 0.008 * gauss(z, 0.019, 0.013) * gauss(u, 0.035, 0.034)
    orbit = -0.008 * gauss(u, 0.04, 0.021) * gauss(z, 0, 0.012)
    cheek = 0.008 * gauss(u, 0.064, 0.028) * gauss(z, -0.026, 0.034)
    cheek -= 0.004 * gauss(u, 0.065, 0.012) * gauss(z, -0.074, 0.019)
    smile = (
        -0.004 * gauss(u, 0.022 - 0.56 * (z + 0.044), 0.004) * gauss(z, -0.068, 0.021)
    )
    smile -= 0.003 * gauss(u, 0.041, 0.005) * gauss(z, -0.079, 0.008)
    return nose + wing + browbone + orbit + cheek + smile


def face_point(t, v):
    z, r, b, d, bridge = profile(sections, t)
    a = tau * (v - 0.5)
    x = r * sin(a)
    depth = b + d * cos(a) + max(0, cos(a)) * relief(x, z, bridge)
    sx = 229 - 1319 * abs(x) + 1067 * depth
    sy = 323 - 1609 * z - 98 * x
    blend = ease((0.657 - cos(a)) / 0.51)
    sx = (1 - blend) * sx + blend * (214 + 14 * cos(4 * a) + 67 * z)
    sy = (1 - blend) * sy + blend * (318 - 1278 * z + 6 * cos(4 * a))
    return (
        skull + P(x, depth, z),
        head,
        portrait(max(176, min(405, sx)), min(522, max(161, sy))),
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
            (1.922, 0.074, 0.085, 0.005),
            (1.964, 0.071, 0.068, 0.009),
        ],
        t,
    )
    p = P(x * sin(a), d * cos(a) + b, z)
    return (
        p,
        mix("Chest", "Head", ease((t - 0.194) / 0.548)),
        uv(418 + 11 * sin(a * 3), 286 - 49 * t + 5 * sin(a)),
    )


grid(19, 29, throat, painted)
for s in sides:
    # Carved concha, tragus and rolled outer edge.
    c = skull + P(0.104 * s, -0.012, -0.033)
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
        return pinna(x, h + 0.191 * x, z), head, portrait(128 - x * 921, 398 - z * 1184)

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
        portrait(146, 438),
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
        portrait(129, 396),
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
            tex(384, 218, 4, 9),
        )
    # Wet cornea behind almond lids. Rise at the outer corner is deliberate.
    x = s * 0.04
    c = local(x, 0, 0.001)
    axis = P(s * 0.182, 0.984, 0.007).normalized()
    tangent = Z.cross(axis)
    oval(c, tangent * 0.0177, axis * 0.009, Z * 0.008, white, head, 18, 10)
    oval(
        c + R * s * -0.00124 + axis * 0.009,
        tangent * 0.0089,
        axis * 0.004,
        Z * 0.008,
        iris,
        head,
        16,
        10,
    )
    oval(
        c + R * s * -0.00124 + axis * 0.012,
        tangent * 0.0058,
        axis * 0.002,
        Z * 0.0054,
        pupil,
        head,
        12,
        8,
    )
    bead(
        c + R * s * -0.00124 + axis * 0.014 + Z * 0.003 + tangent * 0.003,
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
                + Z * (0.002 * cos(q) + (0.0068 if j == 1 else -0.0051) * sin(q))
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
                portrait(289 - 31 * cos(t * pi), 324 - j * (12 * sin(t * pi) + 19 * v)),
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
            s * (0.013 + 0.058 * t), 0.018 + 0.007 * sin(t * pi) - 0.008 * t, 0.001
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
    p = local(s * 0.014, -0.057, 0.0004)
    oval(p, R * 0.005, F * 0.0025, Z * 0.0016, crease, head, 11, 6)
    tube(
        lambda t: local(s * (0.018 + 0.006 * sin(pi * t)), -0.042 - 0.016 * t, 0.001),
        0.00079,
        head,
        ridge,
        13,
        4,
    )


def lip_edge(t):
    x = 0.041 * (2 * t - 1)
    return local(
        x, -0.079 - 0.0048 * sin(pi * t) - 0.0011 * cos(4 * pi * t) + 0.003 * t, 0.0022
    )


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
            p.lerp(q, v) + F * (0.0034 * sin(pi * v) * sin(pi * t)),
            head,
            portrait(344 - 57 * cos(pi * t), 459 - j * 10 * v),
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
    wrinkle(0.039, -0.076, 0.003, -0.014, 0.001, crease, 0.00078)
    for j in range(3):
        wrinkle(0.004, 0.042 + 0.013 * j, 0.071, -0.004, 0.002, ridge, 0.00066)
    for j in range(3):
        wrinkle(0.059, -0.004, 0.029, -0.009 + j * 0.009, -0.0024, ridge, 0.00047)
    # The smile creases meet the dimple, not the corner of the lip.
    wrinkle(0.051, -0.069, 0.009, -0.034, 0.004, ridge, 0.00067)
    wrinkle(0.021, -0.052, 0.027, -0.032, 0.003, ridge, 0.00052)
    wrinkle(0.026, -0.014, 0.047, -0.006, -0.007, ridge, 0.00071)


# Waves and ringlets grow out from a swept part to the nape.
def scalp(t, v):
    a = tau * (v - 0.5)
    stop = (
        0.824
        - 0.536 * cos(a)
        + 0.163 * gauss(abs(a), 1.269, 0.239)
        - 0.166 * gauss(abs(a), 1.615, 0.173)
        + 0.029 * sin(7 * a)
    )
    p = face_point(1 - 0.431 * stop * t, v)[0]
    return (
        skull + (p - skull) * (1 + 0.153 * (1 - 0.637 * t**4)),
        head,
        portrait(211 + 53 * sin(a * 3), 107 + 34 * t),
    )


grid(23, 39, scalp, painted)


def wave(row, w, r, m):
    tube(
        lambda t: path(row, t),
        lambda t: r * (0.022 + 0.978 * sin(pi * t) ** 0.72),
        w,
        m,
        len(row) * 2,
        5,
        tex(391, 84, 29, 16),
    )


for i in range(121):
    v = i / 121
    t0 = rng.uniform(0.061, 0.728)
    b = rng.uniform(0.066, 0.109) * (1 if i % 3 else -1)
    row = []
    for j in range(9):
        angle = j * 0.764 + i
        p = scalp(t0 + (0.257 + 0.023 * sin(i)) * j / 8, v + b * j / 8)[0]
        row.append(
            p
            + (p - skull) * (0.013 + 0.036 * sin(angle))
            + P(0.004 * sin(angle), 0.004 * cos(angle * 2), 0.005 * cos(angle))
        )
    wave(row, head, 0.0071, painted)
    for k in range(2):
        wave(
            [
                p
                + (p - skull) * 0.046
                + P(0.003 * cos(k + i), 0.006 * sin(j + k), 0.005 * cos(k + j))
                for j, p in enumerate(row)
            ],
            head,
            0.00164,
            rng.choice([brindle, sable, ashhair, pitch]),
        )
for s in sides:
    for i in range(16):
        u = i / 15
        row = [
            P(0.022, -0.085, 0.134),
            P(0.019, 0.016, 0.156),
            P(0.016, 0.079, 0.142),
            P(0.052 * s, 0.101, 0.128),
            P(0.091 * s, 0.066, 0.117),
            P(0.102 * s, 0.046, 0.091),
            P(0.111 * s, 0.026, 0.041),
            P(0.105 * s, 0.018, -0.032),
        ]
        row = [
            skull + p + P(0.011 * cos(j * 0.9 + i), -0.057 * u, 0.011 * sin(j + i))
            for j, p in enumerate(row)
        ]
        wave(row, head, 0.0088, painted)
        wave(
            [p + (p - skull) * 0.069 for p in row],
            head,
            0.0016,
            brindle if i % 2 else ashhair,
        )
    for i in range(7):
        u = i / 7
        row = [
            P(0.028, 0.059, 0.136),
            P(0.015, 0.096, 0.122),
            P(0.022 * s, 0.122, 0.104),
            P(0.018 * s, 0.123, 0.083),
            P(0.027 * s, 0.121, 0.065),
            P(0.044 * s, 0.116, 0.069),
            P(0.058 * s, 0.106, 0.078),
        ]
        row = [
            skull
            + p
            + P(
                0.013 * u * s + 0.004 * cos(j + i),
                0.005 * cos(j * 2 + i),
                0.005 * sin(i) + (0.026 if s > 0 else 0),
            )
            for j, p in enumerate(row)
        ]
        wave(
            row,
            lambda t: mix("Head", f"Curl.{s}", ease((t - 0.139) / 0.471)),
            0.0029,
            sable if i % 4 else brindle,
        )
for s in sides:
    for i in range(22):
        u = i / 21
        row = [
            P(0.013, -0.028, 0.143),
            P(0.082 * s, -0.061, 0.107),
            P(0.099 * s, -0.076, 0.056),
            P(0.076 * s, -0.103, 0.021),
            P(0.061 * s, -0.111, -0.019),
            P(0.046 * s, -0.098, -0.053),
            P(0.037 * s, -0.073, -0.067),
        ]
        row = [
            skull
            + p
            + P(0.01 * cos(i + j), 0.003 * cos(i * 2) - 0.014 * u, 0.004 * sin(i + j))
            for j, p in enumerate(row)
        ]
        wave(row, head, 0.0087, painted)
        wave(
            [p + (p - skull) * 0.056 for p in row],
            head,
            0.0014,
            brindle if i % 3 else sable,
        )
ash.finish("Fenn Joryn")
counts = dict(Idle=112, Move=46, Attack=78, Hit=26, Victory=88, Yield=76)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 78, b / 78, c / 78, d / 78)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    look = beat("Idle", 0.103, 0.353, 0.556, 0.938)
    weigh = beat("Idle", 0.228, 0.421, 0.557, 0.858)
    offer = cue(2, 19, 27, 44)
    draw = cue(21, 33, 35, 46)
    drive = cue(35, 49, 52, 67)
    twist = cue(42, 49, 54, 63)
    rebound = cue(50, 58, 62, 77)
    foot = cue(29, 44, 59, 74)
    toe = cue(29, 36, 37, 44) + cue(59, 66, 67, 74)
    hit = beat("Hit", 0, 0.193, 0.262, 0.685)
    sway = beat("Hit", 0.171, 0.527, 0.693, 0.989)
    salute = beat("Victory", 0.044, 0.341, 0.601, 0.947)
    turn_key = beat("Victory", 0.234, 0.438, 0.621, 0.846)
    bow = beat("Yield", 0.056, 0.611)
    hush = beat("Yield", 0.227, 0.961)
    key("Root")
    shift = P(
        0.039 * step
        - 0.041 * offer
        - 0.057 * draw
        + 0.074 * drive
        + 0.053 * rebound
        + 0.069 * hit
        - 0.047 * sway
        - 0.064 * bow,
        0.014 * air
        + 0.011 * offer
        - 0.088 * draw
        + 0.144 * foot
        + 0.246 * drive
        + 0.076 * rebound
        - 0.114 * hit
        - 0.146 * bow,
        -0.021
        + 0.012 * air
        - 0.021 * walk
        + 0.018 * walk * cos(phase * 2)
        - 0.036 * offer
        - 0.101 * draw
        - 0.049 * foot
        - 0.106 * drive
        - 0.056 * rebound
        - 0.068 * hit
        - 0.041 * sway
        - 0.351 * bow,
    )
    waist = Q(
        Z,
        0.096 * step
        - 0.113 * offer
        - 0.161 * draw
        + 0.245 * drive
        + 0.083 * rebound
        + 0.154 * hit
        - 0.088 * bow,
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.154 * step
            - 0.147 * look
            + 0.104 * offer
            - 0.349 * draw
            + 0.458 * drive
            + 0.146 * rebound
            + 0.316 * hit
            - 0.139 * sway
            + 0.267 * salute
            - 0.124 * hush,
        )
        @ Q(
            R,
            0.022 * air
            + 0.152 * weigh
            + 0.104 * offer
            + 0.068 * draw
            + 0.396 * drive
            + 0.129 * rebound
            - 0.147 * hit
            + 0.178 * sway
            - 0.104 * salute
            + 0.357 * hush,
        )
        @ Q(
            F,
            0.027 * step
            + 0.076 * draw
            + 0.089 * offer
            - 0.114 * drive
            + 0.045 * rebound
            - 0.186 * hit
            + 0.062 * salute
            - 0.086 * hush,
        )
    )
    shoulder = hip + shift + waist.slerp(turn, 0.728) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.361
            - 0.341 * walk
            - 0.746 * look
            - 0.397 * offer
            - 0.074 * draw
            - 0.769 * drive
            - 0.421 * rebound
            + 0.213 * hit
            - 0.294 * sway
            - 0.701 * salute
            - 0.277 * hush,
        )
        @ Q(
            R,
            -0.093
            + 0.039 * air
            + 0.413 * weigh
            + 0.126 * offer
            + 0.176 * draw
            - 0.132 * drive
            + 0.056 * rebound
            - 0.047 * walk * cos(phase * 2)
            - 0.203 * hit
            + 0.247 * sway
            - 0.149 * salute
            + 0.424 * hush,
        )
        @ Q(
            F, 0.173 * look - 0.119 * hit + 0.121 * sway - 0.151 * salute - 0.116 * draw
        )
    )
    key("Head", nod, pivot - neck)
    key(
        "Cowl",
        Q(
            R,
            0.019 * air
            + 0.031 * step
            + 0.076 * draw
            - 0.074 * drive
            + 0.046 * rebound
            - 0.079 * hit
            + 0.049 * salute
            - 0.079 * hush,
        ),
    )
    key(
        "Bib",
        Q(
            R,
            -0.044
            - 0.141 * walk
            - 0.179 * foot
            - 0.214 * drive
            + 0.046 * rebound
            - 0.076 * hit
            - 0.431 * bow,
        ),
    )
    for i, n in enumerate(("Gloves", "Rag", "Rope", "Lens", "Flask")):
        d = 0.51 + 0.151 * i
        sign = -1 if i > 1 else 1
        key(
            n,
            Q(
                R,
                d
                * (
                    0.062 * air
                    + 0.212 * walk * sign * cos(phase - 0.19 * i)
                    - 0.036 * offer
                    - 0.111 * draw
                    - 0.236 * foot
                    + 0.091 * drive
                    - 0.308 * rebound
                    - 0.216 * hit
                    + 0.107 * salute
                    - 0.396 * hush
                ),
            )
            @ Q(
                F,
                d
                * (
                    0.034 * air
                    + 0.161 * step
                    + 0.116 * offer
                    - 0.177 * draw
                    - 0.156 * drive
                    + 0.189 * rebound
                    + 0.169 * hit
                    - 0.124 * salute
                    - 0.097 * bow
                ),
            ),
        )
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.568) / 0.432)
        lead = s > 0
        dest = h + P(
            0.013 * s * walk * sin(pi * lift) + 0.034 * lead * foot,
            walk * (0.203 - 0.406 * min(1, u / 0.568) + 0.406 * ease(lift))
            + 0.502 * lead * foot
            - 0.121 * bow
            + 0.169 * s * bow,
            0.118 * walk * sin(pi * lift) ** 2 + 0.099 * toe * lead,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.236 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        key(
            f"Skirt.{s}",
            Q(
                R,
                0.123 * walk * cos(phase) * s
                + 0.144 * draw
                + 0.172 * foot
                + 0.138 * drive
                + 0.099 * rebound
                + 0.093 * sway
                + 0.226 * bow,
            )
            @ Q(F, -s * (0.073 + 0.054 * foot + 0.168 * bow)),
        )
        key(
            f"Flap.{s}",
            Q(
                R,
                0.262 * walk * cos(phase) * s
                - 0.113 * draw
                - 0.372 * lead * foot
                - 0.231 * lead * drive
                - 0.136 * hit
                - 0.453 * bow,
            )
            @ Q(F, -s * (0.053 + 0.073 * step * s + 0.091 * foot + 0.152 * bow)),
        )
        key(
            f"Curl.{s}",
            Q(
                R,
                0.077 * air
                + 0.141 * step * s
                + 0.077 * look
                + 0.151 * offer
                - 0.229 * drive
                + 0.192 * rebound
                + 0.263 * hit
                - 0.118 * salute
                - 0.314 * hush,
            ),
        )
        key(
            f"Cape.{s}",
            Q(
                R,
                0.026 * air
                + 0.104 * walk * s * cos(phase)
                + 0.179 * draw
                - 0.087 * drive
                + 0.106 * rebound
                + 0.178 * hit
                - 0.116 * salute
                - 0.182 * hush,
            )
            @ Q(
                F,
                -s
                * (
                    0.073 * walk
                    + 0.077 * offer
                    + 0.087 * draw
                    + 0.201 * drive
                    + 0.093 * hit
                    + 0.171 * salute
                    + 0.192 * bow
                ),
            ),
        )
    # Rotate the ironwork through the wrist as the elbow opens.
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        swing = Q(
            R,
            -0.057 * air
            - 0.242 * walk * s * cos(phase)
            + 0.041 * draw
            - 0.142 * hit
            - 0.186 * sway
            - 0.111 * hush,
        )
        if s < 0:
            swing = (
                Q(
                    F,
                    0.029
                    + 0.146 * weigh
                    + 0.116 * offer
                    + 0.223 * draw
                    + 0.171 * hit
                    + 0.17 * hush,
                )
                @ Q(
                    R,
                    -0.487 * weigh
                    - 0.826 * offer
                    - 0.536 * draw
                    - 0.873 * drive
                    - 0.387 * rebound
                    - 1.645 * salute
                    - 0.311 * bow,
                )
                @ swing
            )
            shorten = (
                0.024
                + 0.156 * weigh
                + 0.209 * offer
                + 0.221 * draw
                + 0.048 * hit
                + 0.123 * salute
                + 0.164 * bow
            )
        else:
            swing = (
                Q(
                    F,
                    -0.058
                    - 0.197 * offer
                    - 0.211 * draw
                    - 0.309 * drive
                    - 0.123 * hit
                    - 0.183 * hush,
                )
                @ Q(
                    R,
                    -0.296 * offer
                    - 0.774 * draw
                    + 0.676 * drive
                    + 0.133 * rebound
                    - 0.214 * hit
                    - 0.773 * salute,
                )
                @ swing
            )
            shorten = (
                0.037
                + 0.102 * offer
                + 0.141 * draw
                + 0.084 * hit
                + 0.213 * salute
                + 0.062 * bow
            )
        delta = swing @ (h - a)
        dest = start + turn @ (delta.normalized() * (delta.length - shorten))
        wrist = turn.slerp(Q(), 0.447) @ Q(
            R,
            0.128 * step * s
            + 0.056 * draw
            - 0.148 * rebound
            + 0.264 * hit
            - 0.863 * salute
            - 0.127 * hush,
        )
        if s < 0:
            wrist = (
                wrist
                @ Q(R, -0.389 * weigh - 0.531 * offer - 0.397 * draw)
                @ Q(D, 0.884 * turn_key - 0.322 * offer)
            )
            wrist = wrist.slerp(Q(F, 1.342 * twist) @ Q(R, -0.811), drive)
            dest = dest.lerp(P(0, 1.201, 1.299), drive)
        else:
            dest = dest.lerp(shoulder + turn @ P(0.163, 0.33, -0.146), salute)
            wrist = wrist @ Q(F, 0.676 * salute)
        top, bottom, _ = solve(a, k, h, start, dest, P(0.814 * s, -0.737, -0.544))
        key(f"Arm.{s}", top, start - a)
        key(f"Forearm.{s}", bottom, start + top @ (k - a) - k)
        key(f"Hand.{s}", wrist, start + top @ (k - a) + bottom @ (h - k) - h)
        for j in range(5):
            bend = (
                0.026 * air
                + 0.046 * draw
                - 0.059 * drive
                - 0.039 * hit
                + 0.041 * salute
                + 0.019 * hush
            )
            if s > 0:
                bend += 0.216 * salute - 0.264 * draw - 0.145 * weigh + 0.239 * hit
            key(f"Finger.{s}.{j}", Q(F, s * bend))
    key(
        "Key",
        Q(R, 0.029 * air + 0.023 * step + 0.026 * draw + 0.033 * hit - 0.031 * salute),
    )


bake(rig, tuple(counts.values()), pose)
