"""Saint Vespera, keeper of the second shadow. Blender -- model.glb, 24 fps."""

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
    "Second shadow",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/lucent-synod/saint-vespera-second-shadow-v3.png",
)
painted.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.669
rig = ash.rig = bpy.data.objects.new(
    "Lucent Synod", bpy.data.armatures.new("Borrowed rooms")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = ash.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -21 * pi / 180)
R = ash.R = turn @ X
F = ash.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(275)


def uv(x, y):
    return x / 720, 1 - y / 1080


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
silver = material("Salt", (0.216, 0.202, 0.275))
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
obsidian = material("Antechamber", (0.004, 0.003, 0.002))
pitch = material("Lacquer", (0.013, 0.011, 0.009))
pewter = material("Smoked iron", (0.026, 0.023, 0.021))
quill = material("Dry gold", (0.395, 0.248, 0.092))
linen = material("Pearl", (0.469, 0.403, 0.324))
silk = material("Ash satin", (0.297, 0.232, 0.167))
bone = material("Narrows", (0.148, 0.092, 0.055))
dusk = lightmat("Borrowed room", (0.102, 0.051, 0.343), 0.917)
lux = lightmat("Keyhole", (0.937, 0.511, 0.108), 1.067)
for m in (quill, brass, bronze, gold, pitch):
    m.metallic = 0.618
    m.roughness = 0.31
hip = P(0, 0, 1.197)
chest = P(0, -0.008, 1.722)
neck = P(0, -0.011, 2.034)
skull = P(0, 0.002, 2.194)
ash.root_at(hip, neck)


def bone_at(n, p, parent="Root"):
    joint(n, p, p + Z * 0.067, parent)


bone_at("Pelvis", hip)
bone_at("Chest", chest)
halo = skull - P(0, 0.159, -0.052)
bone_at("Halo", halo)
legs = {}
arms = {}
for s in sides:
    p = P(s * 0.127, 0, 1.192)
    k = P(s * 0.157, 0.067, 0.613)
    h = P(s * 0.197, 0.024 - 0.067 * s, 0.136)
    legs[s] = p, k, h
    bone_at(f"Leg.{s}", p)
    bone_at(f"Calf.{s}", k)
    bone_at(f"Boot.{s}", h)
    a = P(0.221 * s, -0.021, 1.864)
    k = P(-0.292, 0.054, 1.491) if s < 0 else P(0.316, -0.054, 1.478)
    h = P(-0.252, 0.354, 1.646) if s < 0 else P(0.346, 0.037, 1.119)
    arms[s] = a, k, h
    bone_at(f"Arm.{s}", a)
    bone_at(f"Forearm.{s}", k)
    bone_at(f"Hand.{s}", h)
    bone_at(f"Shawl.{s}", P(s * 0.162, -0.084, 1.871))
    for j in range(5):
        along = (
            P(-0.326, 0.674, 0.664) if s < 0 else P(-0.13, 0.19, -0.964)
        ).normalized()
        width = P(0.851, 0.496, -0.086) if s < 0 else P(0.393, 0.919, 0.007)
        width = along.cross(width).normalized().cross(along)
        base = (
            h
            + along * (0.098 if j else 0.04)
            + width * ((j - 2.5) * 0.024 if j else -0.036)
        )
        bone_at(f"Finger.{s}.{j}", base, f"Hand.{s}")
for i in range(10):
    a = i * tau / 10
    bone_at(f"Train.{i}", P(0.378 * sin(a), 0.337 * cos(a), 0.128))
# The woman the Synod borrowed is deliberately thin and gestures first.
S = Q(Z, 0.183) @ R
D = Q(Z, 0.183) @ F


def sh(x, y, d=0):
    return (
        P(-0.599, -0.148, 0)
        + S * ((x - 228) * 0.00268)
        + Z * ((970 - y) * 0.00268)
        + d * D
    )


spine = sh(255, 562)
hook = sh(163, 352)
elbow = sh(111, 338)
reach = sh(73, 267)
shadow_hand = sh(48, 229)
bone_at("Shadow", spine)
bone_at("Echo.Neck", sh(196, 309), "Shadow")
bone_at("Echo.Arm", hook, "Shadow")
bone_at("Echo.Elbow", elbow, "Echo.Arm")
bone_at("Echo.Hand", reach, "Echo.Elbow")
for s in sides:
    k = sh(224 if s < 0 else 302, 673)
    h = sh(207 if s < 0 else 343, 892)
    bone_at(f"Echo.Leg.{s}", k, "Shadow")
    bone_at(f"Echo.Foot.{s}", h, f"Echo.Leg.{s}")
bone_at("Threshold", sh(225, 348, 0.026), "Shadow")
bone_at("First", shadow_hand)
bone_at("Second", arms[-1][2])
ash.sculpt()
head = group("Head")
torso = group("Chest")
pelvis = group("Pelvis")


def hem(v, t):
    j = (v % 1) * 10
    i = int(j)
    return (
        (f"Train.{i}", t * (1 - j + i)),
        (f"Train.{(i+1)%10}", t * (j - i)),
        ("Pelvis", 1 - t),
    )


def arch(c, x, z, w, r=0.004, m=gold):
    for s in sides:
        arc(
            [c + s * x - z, c + s * x, c + s * x * 0.84 + z * 0.513, c + z],
            r,
            w,
            m,
            11,
            5,
        )
    bar(c - x - z, c + x - z, r, w, m)


def motif(c, x, d, z, w):
    oval(c, x * 0.937, d * 0.784, z * 0.979, pitch, w, 10, 7)
    arch(c + d, x, z, w)
    for s in sides:
        arc(
            [c + z + d, c + d + s * x * 1.58 + z * 0.674, c + 2 * x * s + d],
            0.0026,
            w,
            bronze,
        )
    bead(c + d + z, 0.009, w, gold)


# Hand sectioned margins create a thin beveled silhouette. Closed back and
# perimeter let even the woman's far side catch a fine reflected line.
def margin(rows, weights, thickness=0.014):
    def spot(t, v):
        y, left, right = profile(rows, t)
        a = tau * v
        h = sin(a)
        d = thickness * (1 if h >= 0 else -1) * abs(h) ** 0.167
        x = (right + left) * 0.5 + (right - left) * 0.5 * cos(a)
        return sh(x, y, d), weights(t), uv(x, y)

    grid(len(rows) * 3, 16, spot, painted)
    for side in (0, 0.5):
        tube(lambda t: spot(t, side)[0], 0.00132, weights, brass, len(rows) * 3, 4)


shade = group("Shadow")
echohead = group("Echo.Neck")
margin(
    [
        (194, 187, 188),
        (202, 162, 208),
        (216, 152, 218),
        (235, 147, 222),
        (246, 151, 224),
        (257, 146, 228),
        (262, 151, 232),
        (271, 155, 235),
        (288, 159, 241),
        (301, 176, 231),
        (329, 181, 236),
    ],
    lambda t: mix("Echo.Neck", "Shadow", ease((t - 0.761) / 0.227)),
)
margin(
    [
        (287, 197, 211),
        (307, 172, 231),
        (325, 137, 253),
        (357, 135, 272),
        (394, 151, 284),
        (449, 182, 294),
        (501, 209, 309),
        (549, 215, 309),
        (614, 203, 298),
        (648, 195, 301),
        (685, 195, 302),
        (698, 218, 285),
    ],
    lambda t: shade,
)
margin(
    [
        (235, 58, 69),
        (259, 58, 76),
        (279, 73, 85),
        (306, 87, 114),
        (321, 93, 144),
        (342, 99, 169),
        (382, 133, 173),
        (412, 147, 181),
    ],
    lambda t: (
        mix("Echo.Elbow", "Echo.Arm", ease((t - 0.321) / 0.272))
        if t < 0.618
        else mix("Echo.Arm", "Shadow", ease((t - 0.618) / 0.387))
    ),
)
margin(
    [(228, 51, 58), (237, 47, 66), (251, 48, 74), (265, 57, 79), (273, 68, 74)],
    lambda t: group("Echo.Hand"),
    0.012,
)
for row in [
    [(66, 248), (62, 233), (51, 219)],
    [(61, 247), (52, 234), (36, 226)],
    [(56, 252), (44, 244), (31, 242)],
    [(56, 257), (42, 255), (38, 262)],
    [(73, 266), (68, 246), (60, 239)],
]:
    pts = [sh(*p) for p in row]
    arc(pts, lambda t: 0.009 * (1 - 0.797 * t), group("Echo.Hand"), pewter)
    arc([p + D * 0.006 for p in pts], 0.0016, group("Echo.Hand"), bronze, 9, 4)
for s in sides:
    if s < 0:
        rows = [
            (633, 207, 254),
            (665, 194, 262),
            (714, 198, 248),
            (790, 198, 241),
            (869, 183, 231),
            (922, 162, 225),
        ]
        foot = [
            (881, 181, 232),
            (901, 177, 243),
            (916, 166, 236),
            (947, 146, 212),
            (962, 128, 187),
            (968, 127, 148),
        ]
    else:
        rows = [
            (608, 258, 294),
            (679, 255, 301),
            (771, 308, 352),
            (819, 321, 355),
            (887, 321, 349),
        ]
        foot = [
            (843, 322, 354),
            (872, 318, 353),
            (887, 309, 349),
            (896, 294, 334),
            (899, 292, 313),
        ]
    margin(rows, lambda t: mix("Shadow", f"Echo.Leg.{s}", ease(t * 2.4)))
    margin(foot, lambda t: group(f"Echo.Foot.{s}"))
# Latched gothic doors on both sides. The sternum hatch really opens.
panel = [
    (168, 248, "Echo.Neck"),
    (206, 274, "Echo.Neck"),
    (105, 326, "Echo.Elbow"),
    (129, 358, "Echo.Arm"),
    (181, 352, "Shadow"),
    (225, 348, "Threshold"),
    (163, 404, "Shadow"),
    (204, 441, "Shadow"),
    (260, 401, "Shadow"),
    (278, 476, "Shadow"),
    (232, 503, "Shadow"),
    (276, 548, "Shadow"),
    (248, 601, "Shadow"),
    (224, 667, "Shadow"),
    (284, 656, "Shadow"),
    (228, 742, "Echo.Leg.-1"),
    (336, 793, "Echo.Leg.1"),
    (212, 855, "Echo.Leg.-1"),
    (199, 916, "Echo.Foot.-1"),
]
for i, (x, y, n) in enumerate(panel):
    if n == "Threshold":
        for s in sides:
            p = sh(x, y, 0.015 * s)
            oval(p, S * 0.031, D * 0.004, Z * 0.058, obsidian, shade, 14, 7)
            arch(p + D * 0.003 * s, S * 0.033, Z * 0.061, shade, 0.0041, bronze)
            bar(p + Z * 0.018, p - Z * 0.022, 0.002, shade, dusk)
    w = group(n)
    for s in sides:
        size = 0.793 if i in (2, 3, 16) else 1
        u = S * 0.032 * size
        z = Z * 0.062 * size
        p = sh(x, y, 0.016 * s)
        facing = D * s
        oval(p, u * 0.921, D * 0.003, z, obsidian, w, 10, 6)
        arch(p + facing * 0.003, u, z, w, 0.0026, brass)
        bar(
            p - u * 0.531 + facing * 0.006,
            p + u * 0.981 + facing * 0.006,
            0.0037,
            w,
            bronze,
            1,
            5,
        )
        ring(p + facing * 0.01 - u * 0.401, S * 0.009, Z * 0.009, 0.002, w, gold, 9, 4)
        bead(p + facing * 0.011 - u * 0.398, 0.004, w, brass)
        for j in (-1, 1):
            bead(p + u * 0.979 + z * (j * 0.426) + facing * 0.006, 0.005, w, bronze)


# The broad black tether returns from the shadow to the train.
def tether(t, v):
    p = sh(252, 701, 0.024).lerp(P(-0.186, -0.13, 0.654), t)
    return (
        p + P(0, 0.017 * sin(pi * t), 0.115 * (v - 0.5) - 0.033 * sin(pi * t)),
        mix("Shadow", "Pelvis", t),
        uv(261 + 41 * t, 691 + 27 * v + 14 * t),
    )


grid(9, 3, tether, pitch)
for v in (0, 1):
    tube(lambda t: tether(t, v)[0], 0.004, lambda t: tether(t, v)[1], quill, 11, 4)
# Gilded slippers, split at each toe. The feet plant independently of the train.
for s, (p, k, h) in legs.items():
    calf = group(f"Calf.{s}")
    shoe = group(f"Boot.{s}")
    bar(p, k, 0.087, group(f"Leg.{s}"), linen)
    bar(k, h, 0.069, calf, silk)

    def foot(t, v):
        z, r, d, c = profile(
            [
                (0, 0.063, 0.149, 0.061),
                (0.016, 0.074, 0.155, 0.071),
                (0.044, 0.073, 0.153, 0.062),
                (0.079, 0.067, 0.112, 0.038),
                (0.138, 0.059, 0.068, 0.007),
                (0.208, 0.056, 0.065, 0),
            ],
            t,
        )
        return (
            h + P(r * cos(tau * v) + c * 0.21 * s, c - d * sin(v * tau), z - 0.136),
            shoe,
            uv(509 + 18 * cos(tau * v), 971 - 54 * t),
        )

    grid(13, 20, foot, painted)
    grid(
        1,
        20,
        lambda t, v: ((h + P(0, 0.061, -0.136)).lerp(foot(0, v)[0], t), shoe, (t, v)),
        pewter,
    )
    for t in (0.125, 0.674, 0.891):
        tube(lambda v: foot(t, v)[0], 0.0039, shoe, brass, 22, 4)
    for j in range(-2, 3):
        c = h + P(0.026 * j + 0.021 * s, 0.198 - 0.008 * j * j, -0.11)
        oval(c, R * 0.015, F * 0.048, Z * 0.021, linen, shoe, 9, 6)
        ring(c, R * 0.015, Z * 0.022, 0.0017, shoe, gold, 11, 4)
        bar(c + Z * 0.021, h + P(0.012 * j, 0.079, -0.031), 0.002, shoe, bronze)


# Train. A deep oval torso becomes a fluted stepped skirt, trailing behind.
def fall(t, v):
    a = tau * v
    h, r, d, trail = profile(
        [
            (1.647, 0.166, 0.137, 0),
            (1.483, 0.193, 0.157, 0),
            (1.344, 0.249, 0.187, 0),
            (1.098, 0.253, 0.209, 0.018),
            (0.767, 0.247, 0.221, 0.048),
            (0.426, 0.267, 0.248, 0.147),
            (0.217, 0.326, 0.287, 0.339),
            (0.093, 0.417, 0.344, 0.479),
            (0.037, 0.468, 0.381, 0.654),
        ],
        t,
    )
    flute = 0.017 * cos(a * 14 + 0.821 * sin(5 * t)) + 0.013 * cos(31 * a - 1.37 * t)
    x = (r + flute) * sin(a)
    y = (d + 0.8 * flute) * cos(a) - trail * (0.5 - 0.5 * cos(a)) ** 2.391
    z = h + (0.121 * max(0, cos(a)) ** 2 + 0.008 * cos(24 * a)) * t**4
    return (
        P(x, y, z),
        hem(v, ease((t - 0.157) / 0.671)),
        uv(379 + 44 * sin(a) + 9 * cos(a * 4), 913 - 340 * h + 8 * sin(a * 6)),
    )


grid(37, 99, fall, painted, True)
for j in range(13):
    v0 = (j + 0.415) / 13
    start = 0.181 if j % 2 else 0.389

    def opening(u, v):
        t = start + (1 - start) * u
        v = (
            v0
            + 0.014 * (2 * v - 1) * (0.047 + 0.953 * ease(u * 12) ** 0.541)
            + 0.034 * sin(t * 2.271)
        )
        p, w, q = fall(t, v)
        d = P(sin(v * tau), cos(v * tau), 0)
        return p + d * 0.006, w, q

    grid(18, 4, opening, pitch, True)
    for k in sides:
        edge = (1 + k) * 0.5
        tube(
            lambda t: opening(t, edge)[0],
            0.004,
            lambda t: opening(t, edge)[1],
            quill,
            19,
            4,
        )
        tube(
            lambda t: opening(t, edge + 0.203 * k)[0],
            0.0017,
            lambda t: opening(t, edge + 0.203 * k)[1],
            gold,
            19,
            4,
        )
        arcrow = [
            opening(t, v)
            for t, v in (
                (0.091, edge),
                (0.047, edge + 0.211 * k),
                (-0.005, edge + 0.264 * k),
                (-0.033, 0.5),
            )
        ]
        tube(
            lambda t: path([row[0] for row in arcrow], t),
            0.0027,
            arcrow[1][1],
            bronze,
            9,
            4,
        )
    for idx in range(2):
        h = 0.317 + 0.39 * idx
        c, w, _ = opening(h, 0.5)
        for k in sides:
            bar(c, opening(h + 0.061, 0.5 + 0.5 * k)[0], 0.0028, w, brass)
            bar(c, opening(h - 0.061, 0.5 + 0.5 * k)[0], 0.0028, w, bronze)
        bead(c, 0.005, w, gold)
    bead(opening(0, 0.5)[0], 0.009, opening(0, 0.5)[1], brass)
for t in (0.973, 0.99):
    tube(lambda v: fall(t, v)[0], 0.004, lambda v: fall(t, v)[1], brass, 88, 5)


def bodice(t, v):
    a = tau * v
    z, x, y = profile(
        [
            (1.417, 0.211, 0.153),
            (1.499, 0.161, 0.117),
            (1.573, 0.146, 0.119),
            (1.648, 0.166, 0.14),
            (1.749, 0.208, 0.166),
            (1.846, 0.229, 0.162),
            (1.932, 0.158, 0.131),
            (2.043, 0.077, 0.088),
            (2.139, 0.081, 0.083),
        ],
        t,
    )
    p = P(x * sin(a), y * cos(a) - 0.019, z)
    return (
        p,
        mix("Pelvis", "Chest", ease((z - 1.422) / 0.191)),
        uv(353 + 19 * sin(a), 394 - 216 * t + 7 * cos(9 * a)),
    )


grid(21, 37, bodice, painted)
for s in sides:
    oval(
        P(0.094 * s, 0.108, 1.748),
        R * 0.109,
        F * 0.09,
        Z * 0.102,
        painted,
        torso,
        14,
        10,
        uv(362, 293),
    )
    for j in range(3):
        row = [
            P(s * 0.206, -0.036, 1.892 - 0.026 * j),
            P(s * 0.154, 0.144, 1.842 - 0.016 * j),
            P(s * 0.093, 0.205, 1.769 - 0.029 * j),
            P(0.025 * s, 0.184, 1.739 - 0.038 * j),
        ]
        arc(row, 0.0041, torso, brass)
        bead(row[2], 0.008, torso, gold)
    for j in range(5):
        c = P(s * 0.176, 0.002, 1.547 + 0.03 * j)
        arc(
            [
                c + P(0, -0.109, 0.097),
                c + P(0.009 * s, 0, 0),
                P(0.023 * s, 0.174, 1.468 + 0.037 * j),
            ],
            0.0035,
            torso,
            bronze,
        )
        bead(c, 0.006, torso, brass)
    for j in range(5):
        c = P(s * 0.127, -0.121, 1.609 + 0.041 * j)
        arc(
            [
                c,
                P(0.049 * s, -0.183, 1.652 + 0.034 * j),
                P(0, -0.191, 1.673 + 0.037 * j),
            ],
            0.003,
            torso,
            gold,
        )

    # Cascading shoulder cape with a contrasting lining.
    def drape(t, v):
        a = s * (1.628 + 1.516 * v + 0.271 * t)
        r = 0.259 + 0.184 * t + 0.027 * cos(v * 23) + 0.007 * sin(t * 19 + v * 4)
        p = P(
            r * sin(a),
            r * cos(a) - 0.04 - 0.169 * t,
            1.932
            - t * (0.887 + 0.713 * v + 0.077 * sin(v * 11))
            + 0.041 * cos(a * 7) * t,
        )
        return (
            p,
            mix("Chest", f"Shawl.{s}", ease(t / 0.496)),
            uv(527 + 24 * v, 284 + 443 * t),
        )

    grid(17, 31, drape, painted, s > 0)
    for v in (0.003, 0.066, 0.974):
        tube(lambda t: drape(t, v)[0], 0.0047, lambda t: drape(t, v)[1], brass, 24, 5)
    for t in (0.951, 0.994):
        tube(lambda v: drape(t, v)[0], 0.004, lambda v: drape(t, v)[1], quill, 33, 5)
    for i in range(12):
        p, w, _ = drape(1, i / 12)
        q = drape(0.921, (i + 0.5) / 12)[0]
        arc([p, p.lerp(q, 0.5) - F * 0.014, q], 0.0025, w, brass, 6, 4)
motif(P(0, 0.191, 1.646), R * 0.041, F * 0.017, Z * 0.093, torso)
motif(P(0, -0.183, 1.754), R * 0.061, -F * 0.017, Z * 0.122, torso)
for s in sides:
    bridge = [
        P(0, 0.211, 1.48),
        P(s * 0.07, 0.183, 1.633),
        P(s * 0.052, 0.197, 1.711),
        P(0, 0.204, 1.816),
    ]
    arc(bridge, 0.004, torso, gold, 14, 5)
for s, (a, k, h) in arms.items():
    high = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    n = (h - k).normalized()
    u = R.cross(n).normalized()
    x = n.cross(u)
    tube(
        lambda t: a.lerp(k, t),
        lambda t: 0.091 - 0.03 * t + 0.005 * sin(37 * t),
        lambda t: mix("Chest", f"Arm.{s}", ease(t / 0.255)),
        painted,
        22,
        17,
        tex(464, 289, 17, 86),
    )
    oval(k, R * 0.064, F * 0.066, Z * 0.073, painted, low, 14, 9, uv(481, 369))
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.048 + 0.016 * sin((t + 0.146) * pi) + 0.006 * cos(21 * t),
        low,
        painted,
        23,
        17,
        tex(459, 356, 19, 68),
    )
    for j in range(4):
        r = 0.066 - 0.006 * j
        ring(k.lerp(h, 0.091 + 0.291 * j), x * r, u * r, 0.0043, low, brass, 19, 5)
    mid = k.lerp(h, 0.548)
    axis = n.cross(R).normalized()
    motif(mid + x * s * 0.058, axis * 0.029, x * s * 0.008, n * 0.093, low)
    for j in range(3):
        a0 = a - P(0, 0, 0.047 * j)
        r = 0.119 - 0.012 * j

        def pauldron(t, v):
            b = v * tau
            envelope = sin(pi * t * 0.56)
            p = a0 + P(
                r * envelope * sin(b),
                r * envelope * cos(b),
                0.096 - 0.123 * t + 0.029 * cos(3 * b) * t,
            )
            return p, high, uv(467 + 17 * sin(b), 246 + 27 * t + 13 * j)

        grid(9, 21, pauldron, painted, True)
        tube(lambda t: pauldron(1, t)[0], 0.004, high, brass, 27, 5)
        for q in range(6):
            row = [pauldron(1, (q + offset) / 6)[0] for offset in (0, 1)]
            arc(
                [row[0], (row[0] + row[1]) * 0.5 + Z * 0.046, row[1]],
                0.0026,
                high,
                quill,
                7,
                4,
            )
    c = a + P(0.034 * s, 0.107, 0.041)
    oval(c, R * 0.039, F * 0.037, Z * 0.041, obsidian, high, 15, 9)
    ring(c + F * 0.022, R * 0.04, Z * 0.044, 0.004, high, gold)
    oval(h, x * 0.036, u * 0.033, n * 0.049, painted, hand, 11, 9, uv(493, 479))
    # The unsealed hand reaches beyond the sleeve. Each finger has a hinged base.
    if s < 0:
        along = P(-0.326, 0.674, 0.664).normalized()
        width = P(0.851, 0.496, -0.086).normalized()
    else:
        along = P(-0.13, 0.19, -0.964).normalized()
        width = P(0.393, 0.919, 0.007).normalized()
    normal = along.cross(width).normalized()
    width = normal.cross(along)
    palm = h + along * 0.061
    oval(
        palm,
        width * 0.055,
        normal * 0.03,
        along * 0.067,
        painted,
        hand,
        15,
        9,
        uv(495, 526),
    )
    for j in range(5):
        w = group(f"Finger.{s}.{j}")
        d = [0.061, 0.092, 0.105, 0.087, 0.072][j]
        p = palm + width * ((j - 2.5) * 0.024) + along * 0.037
        if j:
            b = p + along * (d * 0.418) + width * (j - 2) * 0.004
            c = b + along * (d * 0.282) - normal * (d * 0.226)
            end = c + along * (d * 0.116) - normal * (d * 0.259)
        else:
            p = palm - width * 0.036 - along * 0.021
            b = p - width * 0.024 - normal * 0.021
            c = b + along * 0.023 - normal * 0.031
            end = c + along * 0.021 - normal * 0.004
        row = [p, b, c, end]
        tube(
            lambda t: path(row, t),
            lambda t: 0.012 * (1 - 0.397 * t + 0.091 * cos(t * pi * 5)),
            lambda t: mix(f"Hand.{s}", f"Finger.{s}.{j}", ease(t / 0.413)),
            painted,
            13,
            7,
            tex(488, 517, 11, 34),
        )
        oval(end, R * 0.007, F * 0.007, Z * 0.009, linen, w, 8, 5)
        if j in (1, 3):
            v = (c - p).normalized()
            b0 = v.orthogonal().normalized()
            ring(b, b0 * 0.012, v.cross(b0) * 0.012, 0.0029, w, quill, 10, 4)
# The face is an empty recess behind four lancets. Center it in the cowl,
# then frame the darkness with both a deep lining and an outer brocade.
mask = skull + P(0, 0.056, 0.003)
oval(mask, R * 0.092, F * 0.095, Z * 0.129, obsidian, head, 28, 16)


def cowl(t, v):
    a = (v - 0.5) * (tau - 2 * gap(t))
    z, x, y, b = profile(
        [
            (0.166, 0.001, 0.001, 0.017),
            (0.154, 0.083, 0.087, 0.007),
            (0.129, 0.112, 0.124, -0.002),
            (0.077, 0.125, 0.146, -0.014),
            (0.011, 0.126, 0.156, -0.009),
            (-0.067, 0.141, 0.159, -0.011),
            (-0.136, 0.151, 0.173, -0.012),
            (-0.216, 0.177, 0.182, -0.027),
            (-0.292, 0.252, 0.218, -0.036),
        ],
        t,
    )
    r = 0.008 * sin(a * 11 + t * 5) * sin(pi * t) + 0.021 * cos(9 * a) * t**3
    p = skull + P(
        (x + r) * sin(a), -(y + r) * cos(a) + b, z - 0.036 * t**4 * sin(6 * a)
    )
    return (
        p,
        mix("Head", "Chest", ease((t - 0.668) / 0.427)),
        uv(419 + 17 * sin(a) + 8 * t, 126 + 125 * t + 6 * cos(a * 6)),
    )


def gap(t):
    return 0.782 * ease((t - 0.117) / 0.42) + 0.187 * ease((t - 0.586) / 0.319)


grid(27, 53, cowl, painted)
for s in sides:
    edge = 0 if s < 0 else 1
    tube(lambda t: cowl(t, edge)[0], 0.0056, lambda t: cowl(t, edge)[1], brass, 34, 6)
    tube(
        lambda t: cowl(t, 0.5 * (1 + s * 0.963))[0],
        0.0027,
        lambda t: cowl(t, 0.5 * (1 + s * 0.963))[1],
        gold,
        31,
        5,
    )

    def lining(t, v):
        p, w, _ = cowl(t, edge)
        return (
            p.lerp(skull + P(s * 0.067, -0.008, 0.142 - 0.389 * t), v),
            w,
            uv(392 + v * 12, 133 + 128 * t),
        )

    grid(23, 6, lining, silk, s < 0)
    for i in range(9):
        p, w, _ = cowl(0.38 + i * 0.068, 0.5 * (1 + s * 0.952))
        bead(p, 0.0046, w, brass)
for t in (0.942, 0.995):
    tube(lambda v: cowl(t, v)[0], 0.0047, lambda v: cowl(t, v)[1], brass, 56, 5)
for j in range(3):

    def band(v):
        a = pi * (v - 0.5)
        return skull + P(
            0.123 * sin(a), 0.141 * cos(a) - 0.007, 0.061 + 0.022 * j + 0.041 * cos(a)
        )

    tube(band, 0.0053, head, quill, 31, 6)
    for i in range(12):
        bead(band((i + 0.5) / 12), 0.005, head, brass if j != 1 else gold)
for j in range(4):
    a = (j - 1.5) * 0.038
    p = mask + P(a, 0.101 - 2.13 * a * a, 0.012)
    z = Z * (0.086 - 0.194 * abs(a))
    arch(p, R * 0.018, z, head, 0.0031, quill)
    bead(p + z, 0.0045, head, gold)
    bead(p + Z * 0.026, 0.003, head, brass)
for s in sides:
    arc(
        [
            mask + P(0, 0.091, 0.118),
            mask + P(0.079 * s, 0.088, 0.065),
            mask + P(0.072 * s, 0.088, -0.053),
            mask + P(0, 0.091, -0.104),
        ],
        0.0045,
        head,
        gold,
        17,
        5,
    )
# Asymmetric armillary and crescent, carried by two uprights from the nape.
# The temple rails return into the cowl instead of floating above the fabric.
for s in sides:
    p = skull + P(0.123 * s, -0.007, 0.088)
    ring(p, R * 0.014, Z * 0.032, 0.004, head, gold)
    bar(p, skull + P(0.073 * s, -0.024, 0.068), 0.016, head, bronze)
    for z in (-0.044, 0.054):
        arc(
            [
                mask + P(0.071 * s, 0.092, z),
                mask + P(0.089 * s, 0.049, z + 0.012),
                skull + P(0.087 * s, 0.046, z + 0.031),
            ],
            0.004,
            head,
            brass,
        )
        bead(mask + P(0.071 * s, 0.092, z), 0.005, head, quill)
disc = group("Halo")
for r in (0.174, 0.213):
    ring(halo, R * r, Z * r, 0.004, disc, gold, 49)
for j in range(17):
    a = tau * j / 17
    n = R * sin(a) + Z * cos(a)
    bar(halo + n * 0.152, halo + n * (0.258 + 0.028 * cos(j * pi)), 0.0024, disc, brass)
    bead(halo + n * 0.231, 0.004, disc, quill)


def crescent(t, v):
    a = -0.319 - (pi - 0.426) * t
    p = (
        halo
        + (R * sin(a) + Z * cos(a)) * (0.329 + 0.024 * cos(tau * v))
        + F * 0.011 * sin(v * tau)
    )
    return p, disc, uv(297 + 11 * sin(tau * v), 117 + t * 78)


grid(45, 11, crescent, painted, True)
for t in (0, 1):
    tube(lambda v: crescent(t, v)[0], 0.005, disc, gold, 13, 4)
for v in (0.018, 0.398, 0.596):
    tube(lambda t: crescent(t, v)[0], 0.003, disc, gold, 42, 4)
for i in range(9):
    t = i / 8
    p = crescent(t, 0.249)[0]
    bead(p, 0.007, disc, brass)
    if i % 2:
        bar(p, halo + (p - halo) * 0.561, 0.0027, disc, gold)
for s in sides:
    arc(
        [
            P(0.121 * s, -0.154, 1.836),
            P(0.144 * s, -0.214, 1.979),
            halo + P(0.126 * s, 0, -0.172),
        ],
        0.009,
        torso,
        quill,
        9,
    )
for i, n in enumerate(("First", "Second")):
    p = shadow_hand if i == 0 else arms[-1][2]
    w = group(n)
    arc0 = dusk if i == 0 else lux
    arch(p, R * 0.013, Z * 0.023, w, 0.0012, arc0)
    arch(p, R * 0.009, Z * 0.016, w, 0.0009, arc0)
    for s in sides:
        for j in range(4):
            b = p + P(s * 0.014, 0, 0.008 * (j - 2))
            arc(
                [b, b + P(0.004 * s, 0, 0.003), b + P(0.006 * s, 0, 0.009)],
                0.00074,
                w,
                arc0,
                6,
                4,
            )
    bead(p, 0.0034, w, arc0)
ash.finish("Saint Vespera")
counts = dict(Idle=114, Move=48, Attack=86, Hit=24, Victory=92, Yield=76)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])

    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    def resize(n, size):
        b = rig.pose.bones[n]
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=f)

    idle = name == "Idle"
    walk = name == "Move"
    air = idle * sin(phase)
    step = walk * sin(phase)
    hear = beat("Idle", 0.198, 0.369, 0.549, 0.859)
    knock = cue(1, 19, 22, 37)
    call = cue(17, 33, 41, 58)
    draw = cue(11, 28, 33, 44)
    cast = cue(30, 46, 52, 77)
    echo = cue(46, 61, 68, 86)
    hit = beat("Hit", 0, 0.287, 0.291, 0.722)
    catch = beat("Hit", 0.246, 0.49, 0.637, 1)
    rise = beat("Victory", 0.039, 0.333, 0.53, 0.814)
    crown = beat("Victory", 0.247, 0.573, 0.721, 0.987)
    bend = beat("Yield", 0.054, 0.596)
    sleep = beat("Yield", 0.351, 0.981)
    key("Root")
    shift = P(
        0.031 * step + 0.027 * draw - 0.031 * cast - 0.043 * hit + 0.016 * rise,
        0.012 * air - 0.061 * draw + 0.085 * cast - 0.061 * hit - 0.125 * bend,
        -0.013
        + 0.012 * air
        - 0.018 * walk
        + 0.018 * walk * cos(phase * 2)
        - 0.029 * draw
        - 0.062 * cast
        - 0.046 * hit
        - 0.284 * bend,
    )
    waist = Q(
        Z, 0.087 * step + 0.098 * draw - 0.118 * cast + 0.173 * hit - 0.109 * bend
    )
    key("Pelvis", waist, shift)
    turn = (
        Q(
            Z,
            -0.132 * step
            + 0.21 * draw
            - 0.295 * cast
            + 0.079 * echo
            + 0.247 * hit
            - 0.152 * catch
            - 0.171 * hear
            - 0.139 * rise
            + 0.191 * sleep,
        )
        @ Q(
            R,
            0.027 * air
            - 0.092 * draw
            + 0.177 * cast
            - 0.126 * hit
            + 0.078 * catch
            - 0.079 * crown
            + 0.383 * sleep,
        )
        @ Q(F, 0.036 * step + 0.077 * draw - 0.127 * cast + 0.118 * hit + 0.096 * bend)
    )
    shoulder = hip + shift + waist.slerp(turn, 0.697) @ (chest - hip)
    key("Chest", turn, shoulder - chest)
    pivot = shoulder + turn @ (neck - chest)
    nod = (
        turn
        @ Q(
            Z,
            0.118 * air
            - 0.329 * hear
            - 0.26 * knock
            + 0.219 * cast
            - 0.147 * step
            + 0.263 * hit
            + 0.222 * crown
            - 0.21 * sleep,
        )
        @ Q(
            R,
            0.031 * air
            + 0.124 * hear
            - 0.12 * call
            + 0.157 * draw
            - 0.12 * cast
            + 0.176 * echo
            - 0.046 * walk * cos(phase * 2)
            - 0.144 * hit
            - 0.199 * crown
            + 0.416 * sleep,
        )
        @ Q(F, 0.12 * hear - 0.17 * hit + 0.139 * catch - 0.111 * rise)
    )
    key("Head", nod, pivot - neck)
    key(
        "Halo",
        turn @ Q(F, 0.066 * air + 0.231 * draw - 0.126 * cast - 0.339 * crown),
        shoulder + turn @ (halo - chest) - halo,
    )
    for s, (p, k, h) in legs.items():
        start = hip + shift + waist @ (p - hip)
        u = (t + 0.5 * (s > 0)) % 1
        lift = max(0, (u - 0.604) / 0.396)
        dest = h + P(
            0.013 * s * walk * sin(pi * lift),
            walk * (0.162 - 0.324 * min(1, u / 0.604) + 0.324 * ease(lift))
            - 0.171 * bend
            + 0.086 * s * bend,
            0.097 * walk * sin(pi * lift) ** 2,
        )
        high, low, extra = solve(p, k, h, start, dest, F + 0.177 * R * s)
        key(f"Leg.{s}", high, start + extra - p)
        key(f"Calf.{s}", low, start + extra + high @ (k - p) - k)
        key(f"Boot.{s}", Q(), dest - h)
        mount = P(s * 0.162, -0.084, 1.871)
        key(
            f"Shawl.{s}",
            Q(
                R,
                0.027 * air
                - 0.076 * walk
                - 0.046 * step * s
                - 0.134 * cast
                + 0.131 * hit
                - 0.175 * rise
                - 0.189 * sleep,
            )
            @ Q(
                F,
                s
                * (
                    -0.061 * walk
                    - 0.129 * call
                    - 0.065 * cast
                    + 0.054 * hit
                    - 0.156 * crown
                    - 0.091 * bend
                ),
            )
            @ Q(Z, 0.041 * air - 0.131 * step - 0.121 * cast + 0.118 * catch),
            shoulder + turn @ (mount - chest) - mount,
        )
    for i in range(10):
        a = tau * i / 10
        drag = (
            0.02 * idle * sin(phase + a)
            + 0.041 * walk * sin(phase - a)
            + 0.129 * cast
            + 0.056 * hit
            + 0.179 * bend
            + 0.056 * rise
        )
        key(
            f"Train.{i}",
            Q(),
            P(
                sin(a) * drag + 0.038 * step,
                cos(a) * drag - 0.117 * step * sin(a) - 0.136 * cast + 0.058 * bend,
                0.018 * walk * (1 + sin(2 * phase + a)) + 0.028 * cast + 0.032 * crown,
            ),
        )
    # The mortal opens her door before the Synod can intervene.
    first = beat("Idle", 0.053, 0.227, 0.42, 0.747)
    ache = beat("Hit", 0, 0.153, 0.185, 0.509)
    shadow = Q(
        Z,
        0.071 * air
        + 0.156 * step
        - 0.171 * knock
        + 0.816 * call
        + 0.262 * first
        + 0.313 * ache
        - 0.364 * rise
        + 0.401 * sleep,
    )
    drift = P(
        -0.022 * air
        + 0.054 * walk * cos(phase)
        - 0.14 * knock
        + 0.033 * call
        - 0.153 * rise
        - 0.091 * ache
        + 0.128 * sleep,
        0.036 * step + 0.253 * call + 0.147 * rise,
        0.023 * first + 0.059 * call + 0.108 * rise,
    )
    key("Shadow", shadow, drift)
    arm = Q(
        F,
        -0.141 * air
        + 0.138 * step
        + 0.327 * first
        - 0.422 * knock
        + 0.657 * call
        - 0.364 * ache
        + 0.424 * rise
        - 0.974 * sleep,
    ) @ Q(Z, -0.35 * call - 0.136 * first)
    low = Q(
        F,
        0.181 * first
        - 0.419 * knock
        - 0.391 * call
        + 0.219 * step
        + 0.191 * catch
        + 0.327 * rise
        - 0.446 * bend,
    )
    palm = Q(
        F,
        0.214 * air
        + 0.33 * first
        - 0.273 * knock
        + 0.424 * call
        - 0.254 * ache
        + 0.328 * rise
        - 0.552 * sleep,
    )
    key("Echo.Arm", arm)
    key("Echo.Elbow", low)
    key("Echo.Hand", palm)
    key(
        "Echo.Neck",
        Q(
            F,
            0.072 * air
            + 0.138 * step
            + 0.226 * first
            + 0.25 * call
            - 0.269 * ache
            + 0.217 * rise
            - 0.239 * bend,
        )
        @ Q(Z, 0.144 * first - 0.161 * call + 0.143 * sleep),
    )
    hinge = Q(Z, 1.331 * call + 0.323 * first + 0.807 * rise + 0.698 * sleep)
    key("Threshold", hinge, S * 0.032 - hinge @ (S * 0.032))
    for s in sides:
        u = walk * sin(phase + 1.327) * s
        key(f"Echo.Leg.{s}", Q(F, 0.119 * u - 0.079 * rise * s), Z * 0.025 * abs(u))
        key(f"Echo.Foot.{s}", Q(F, -0.112 * u), Z * 0.049 * max(0, u))
    mortal = (
        spine
        + drift
        + shadow
        @ (
            hook
            - spine
            + arm
            @ (elbow - hook + low @ (reach - elbow + palm @ (shadow_hand - reach)))
        )
    )
    for s, (a, k, h) in arms.items():
        start = shoulder + turn @ (a - chest)
        if s < 0:
            end = h + P(
                0.026 * step
                + 0.021 * air
                + 0.164 * draw
                + 0.232 * cast
                - 0.151 * hit
                - 0.159 * crown
                + 0.117 * sleep,
                0.031 * air
                + 0.048 * step
                - 0.117 * draw
                + 0.395 * cast
                - 0.092 * hit
                + 0.067 * crown
                + 0.096 * bend,
                0.035 * air
                + 0.112 * hear
                + 0.136 * draw
                + 0.196 * cast
                + 0.062 * echo
                - 0.136 * catch
                + 0.532 * crown
                - 0.507 * bend,
            )
            hand = Q(
                R,
                0.081 * air
                + 0.149 * step
                + 0.62 * draw
                - 0.694 * cast
                - 0.194 * hit
                + 0.31 * crown
                - 0.731 * bend,
            ) @ Q(
                F,
                0.192 * hear
                - 0.253 * draw
                - 0.11 * cast
                - 0.181 * hit
                + 0.277 * crown
                + 0.29 * bend,
            )
        else:
            end = h + P(
                0.013 * air
                + 0.037 * step
                + 0.172 * draw
                + 0.161 * cast
                + 0.103 * hit
                + 0.304 * rise
                - 0.218 * sleep,
                -0.179 * step
                + 0.024 * air
                - 0.147 * cast
                + 0.203 * echo
                + 0.115 * hit
                + 0.197 * rise
                + 0.298 * sleep,
                0.063
                + 0.021 * air
                + 0.028 * walk
                + 0.096 * cast
                + 0.038 * hit
                + 0.066 * catch
                + 0.592 * rise
                - 0.073 * bend
                + 0.273 * sleep,
            )
            hand = Q(
                R,
                0.087 * air
                - 0.219 * step
                + 0.126 * draw
                + 0.294 * cast
                - 0.255 * hit
                - 0.281 * rise
                - 0.813 * bend,
            ) @ Q(
                F,
                0.061 * air
                - 0.151 * draw
                - 0.334 * cast
                - 0.148 * hit
                - 0.926 * rise
                + 0.691 * sleep,
            )
        length = (k - a).length + (h - k).length - 0.007
        if (end - start).length > length:
            end = start + (end - start).normalized() * length
        top, bottom, extra = solve(a, k, h, start, end, P(0.548 * s, -0.181, -0.816))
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
                        0.019 * air
                        + 0.124 * draw
                        - 0.151 * cast
                        + 0.111 * catch
                        - 0.097 * crown
                        + 0.137 * sleep
                    )
                    * (0.692 + 0.126 * j),
                ),
            )
        if s < 0:
            saint = end + hand @ P(-0.025, 0.079, 0.089)
    # Two doorframes advance along the same line thirteen frames apart.
    for i, (n, origin, source) in enumerate(
        (("First", shadow_hand, mortal), ("Second", arms[-1][2], saint))
    ):
        impact = 38 + 13 * i
        u = cue(impact - 13, impact, impact + 1, impact + 13)
        size = cue(impact - 14, impact - 2, impact + 1, impact + 9)
        p = source.lerp(P(0, 1.8215, 1.146), u) + Z * (0.197 * sin(pi * u))
        key(n, Q(F, (1 - 2 * i) * 0.393 * sin(pi * u)), p - origin)
        resize(n, 0.001 + 20.8 * size)


bake(rig, tuple(counts.values()), pose)
