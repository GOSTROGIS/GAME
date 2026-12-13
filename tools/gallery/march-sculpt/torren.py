"""Torren Vale · Senior Bell-Warden of Hearthmere.
blender -t 1 -b -P torren.py -- torren-vale-cast-rig.glb /tmp/torren_vale/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["geometry_0"]
assert len(old.data.vertices) == 20071
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Torren Vale"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(60403)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.013, 1.011))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
waist = V((0, 0.003, 1.143))
chest = V((0, -0.013, 1.352))
neck = V((0, -0.051, 1.608))
head = V((0, -0.068, 1.767))

grip = V((-0.327, -0.226, 1.042))
strap = V((0.357, -0.181, 0.982))
tool = -Z
bell = V((0.103, -0.167, 1.093))
joint("Waist", waist, chest, "Root")
joint("Chest", chest, neck, "Waist")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + Z * 0.112, "Neck")
joint("Jaw", head - Z * 0.047, head + F * 0.075 - Z * 0.104, "Head")

joint("Bell", bell, bell - Z * 0.175, "Root")
legs = {}
arms = {}
eyepos = {}
for s in sides:
    k = f".{s}"
    a, b, c = (
        V((0.101 * s, 0.015, 0.987)),
        V((0.152 * s, -0.067 - 0.053 * s, 0.548)),
        V((0.194 * s, 0.026 - 0.093 * s, 0.114)),
    )
    legs[s] = a, b, c
    joint("Thigh" + k, a, b, "Root")
    joint("Shin" + k, b, c, "Thigh" + k)
    joint("Foot" + k, c, c + F * 0.166 - Z * 0.044, "Shin" + k)
    shoulder = V((0.225 * s, -0.012, 1.521))
    elbow = V((0.341 * s, 0.038 if s < 0 else 0.04, 1.193))
    hand = grip if s < 0 else strap
    arms[s] = shoulder, elbow, hand
    joint("Arm" + k, shoulder, elbow, "Chest")
    joint("Forearm" + k, elbow, hand, "Arm" + k)
    joint("Hand" + k, hand, hand + F * 0.107, "Forearm" + k)
    eyepos[s] = head + V((0.032 * s, -0.064, 0.017))
    joint("Blink" + k, eyepos[s], eyepos[s] + Z * 0.022, "Head")
    joint("Skirt" + k, a, a - Z * 0.319, "Root")
    joint("Apron" + k, a + F * 0.152, a + F * 0.152 - Z * 0.347, "Root")
joint("Implement", grip, grip + tool * 0.283, "Hand.-1")
joint("Bight", strap, strap - Z * 0.203, "Hand.1")
joint("Loop", strap - Z * 0.203, strap - Z * 0.428, "Bight")
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/bell-wardens/torren-vale-v1.png"
)
h.front = feathers = paint("Charcoal wool", master)


def tex(x, y):
    return x / 653, 1 - y / 980


def crop(x, y):
    return (438 + x / 2.4) / 1024, 1 - (49 + y / 2.4) / 1536


def layer(title, r=0.669, m=0.0):
    mat = feathers.copy()
    mat.name = title
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = r
    node.inputs["Metallic"].default_value = m
    return mat


def pbr(title, color, r=0.66, m=0):
    a = material(title, color)
    a.roughness = r
    a.metallic = m
    return a


skin = layer("Wind burned skin", 0.698)
hat = layer("Warden scarf", 0.716)
mantle = layer("Charred crimson", 0.817)
wool = layer("Twill", 0.848)
leather = layer("Waxed cowhide", 0.571)
hide = layer("Harness", 0.538)
kit = layer("Hammered steel", 0.411, 0.286)
wicker = layer("Hemp", 0.759)
glove = layer("Reinforced palms", 0.506)
hair = pbr("Slate", (0.027, 0.024, 0.022), 0.716)
low = pbr("Soot", (0.006, 0.004, 0.003))
bronze = pbr("Old brass", (0.196, 0.109, 0.048), 0.472, 0.614)
gold = pbr("Worn brass", (0.428, 0.261, 0.119), 0.381, 0.547)
rust = pbr("Ember seam", (0.153, 0.039, 0.017))
string = pbr("Flax", (0.207, 0.136, 0.073))
wood = pbr("Ash", (0.076, 0.035, 0.014))
coal = pbr("Black wool", (0.016, 0.014, 0.013))
iron = pbr("Cloudy steel", (0.077, 0.069, 0.061), 0.426, 0.614)
bright = pbr("Steel edge", (0.289, 0.26, 0.21), 0.316, 0.687)
copper = pbr("Oxide", (0.114, 0.056, 0.029), 0.441)
pale = pbr("Warm sclera", (0.184, 0.137, 0.107), 0.243)
iris = pbr("Cold grey iris", (0.037, 0.046, 0.048), 0.192)
pupil = pbr("Pupil", (0.004, 0.002, 0.001), 0.118)
catch = pbr("Tear glint", (0.746, 0.653, 0.537), 0.112)
warm = pbr("Weathered cheek", (0.179, 0.096, 0.061))
lidcolor = pbr("Lid", (0.106, 0.054, 0.032))
crease = pbr("Furrow", (0.042, 0.019, 0.011))
mouth = pbr("Lip", (0.114, 0.054, 0.037))

fibers = [
    hair,
    low,
    pbr("Pewter", (0.064, 0.063, 0.062)),
    pbr("Salt", (0.177, 0.163, 0.152)),
]
plate = layer("Temple plate", 0.462, 0.408)
coalcord = layer("Charred loop", 0.766)
face = group("Head")
spine = group("Chest")
hip = group("Root")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


# Measure the cheek facing the light. The last two values in each section
# locate the midline in the three-quarter portrait, including the nose tip.
sections = [
    (-0.099, 0.004, 0.059, 0.033, 240, 444),
    (-0.093, 0.031, 0.083, -0.006, 246, 430),
    (-0.086, 0.048, 0.089, -0.021, 246, 418),
    (-0.073, 0.061000000000000006, 0.086, -0.043, 245, 397),
    (-0.062, 0.065, 0.083, -0.059, 245, 380),
    (-0.052, 0.067, 0.089, -0.072, 244, 355),
    (-0.039, 0.069, 0.086, -0.082, 245, 331),
    (-0.029, 0.074, 0.083, -0.087, 246, 312),
    (-0.021, 0.076, 0.08, -0.093, 244, 299),
    (-0.011, 0.076, 0.08, -0.096, 242, 278),
    (0.001, 0.077, 0.079, -0.098, 240, 253),
    (0.017, 0.075, 0.078, -0.102, 238, 222),
    (0.029, 0.076, 0.084, -0.104, 236, 198),
    (0.043, 0.078, 0.084, -0.102, 233, 169),
    (0.056, 0.078, 0.083, -0.098, 231, 146),
    (0.074, 0.074, 0.077, -0.091, 228, 111),
    (0.093, 0.058, 0.062, -0.079, 220, 73),
    (0.116, 0.031, 0.042, -0.044, 209, 31),
    (0.121, 0.001, 0.002, -0.003, 191, 18),
]


def relief(x, z):
    u = abs(x)

    def lobe(x0, z0, w, d):
        return exp(-(((u - x0) / w) ** 2) - ((z - z0) / d) ** 2)

    # Aquiline bridge, asymmetric tip, septum and both alar wings.
    return (
        0.017 * lobe(0, -0.001, 0.0107, 0.035)
        + 0.016 * lobe(0, -0.018, 0.0128, 0.011)
        + 0.008 * lobe(0.013, -0.023, 0.008, 0.006)
        + 0.004 * lobe(0.001, -0.027, 0.005, 0.007)
        - 0.009 * lobe(0.032, 0.017, 0.018, 0.011)
        + 0.008 * lobe(0.028, 0.033, 0.022, 0.009)
        + 0.011 * lobe(0.046, -0.003, 0.019, 0.013)
        - 0.004 * lobe(0.052, -0.036, 0.018, 0.019)
        + 0.004 * lobe(0.004, 0.036, 0.005, 0.013)
        - 0.002 * lobe(0.011, 0.041, 0.002, 0.016)
        - 0.002 * lobe(0.026 + (-z - 0.031) * 0.313, -0.044, 0.003, 0.018)
        + 0.003 * lobe(0.008, -0.043, 0.008, 0.007)
        - 0.003 * lobe(0, -0.062, 0.012, 0.007)
        + 0.002 * lobe(0.016, -0.076, 0.019, 0.009)
    )


def section(z):
    for i, (z0, *a) in enumerate(sections[:-1]):
        z1, *b = sections[i + 1]
        if z <= z1:
            break
    t = min(1, max(0, (z - z0) / (z1 - z0)))
    return [a[j] * (1 - t) + b[j] * t for j in range(5)]


def flesh(x, z):
    w, f, b, px, py = section(z)
    c = sqrt(max(0, 1 - (x / w) ** 2))
    return (
        head
        + X * x
        + F * ((f + b + (f - b) * c) * 0.5 + relief(x, z) * ease(c / 0.45))
        + Z * z
    )


def cheek(t, v):
    z = -0.099 + 0.22 * t
    w, f, b, px, py = section(z)
    a = tau * v
    x = w * sin(a)
    y = 0.5 * (f + b + (f - b) * cos(a)) + relief(x, z) * ease(cos(a) / 0.45)
    q = head + V((x, -y, z))
    pos = px - abs(x) * 1744 + (y - f) * 586
    if cos(a) < 0.12:
        pos = 101 + 8 * sin(a)
    wt = mix("Head", "Jaw", ease((-z - 0.049) / 0.029) * ease((cos(a) + 0.079) / 0.766))
    return q, wt, crop(max(83, pos), py)


grid(94, 132, cheek, skin)
# Orbital tissue wraps the eyeball in a narrow almond. Keep the sclera
# warm under the prominent brow, and sit the iris behind the moving lid.
for s in sides:
    k = f".{s}"
    p = eyepos[s]
    n = (F + X * s * 0.318).normalized()
    x = Z.cross(n).normalized()

    def orbital(t, upper):
        u = 2 * t - 1
        z = (0.00396 if upper else -0.0043) * sin(t * pi) ** 0.802 + 0.001 * s * u
        return (
            p
            + x * (u * 0.0142)
            + Z * z
            + n * (0.0118 - 0.0061 * u * u - 0.0009 * abs(z / 0.0045))
        )

    def eye(t, v):
        q = orbital(v, False).lerp(orbital(v, True), t)
        return q + n * 0.0008 * sin(pi * t), face, (0.5, 0.5)

    grid(9, 21, eye, pale)
    center = p + n * 0.0122 - x * s * 0.00182
    oval(center, x * 0.00513, n * 0.00117, Z * 0.0049, iris, face, 18, 11)
    oval(center + n * 0.001, x * 0.00251, n * 0.00065, Z * 0.0029, pupil, face, 17, 10)
    bead(center + n * 0.0016 + Z * 0.00157 - X * 0.00089, 0.00079, face, catch)
    for top in [True, False]:

        def fold(t, v):
            q = orbital(v, top)
            z = (q - head).z + (0.011 if top else -0.008) * t
            end = flesh(q.x + s * 0.002 * t, z)
            point = q.lerp(end, t) + n * 0.0012 * sin(pi * t) * sin(pi * v)
            return (
                point,
                face,
                crop(160 + 58 * v, 196 + 21 * (1 - t) if top else 229 + 14 * t),
            )

        grid(10, 25, fold, skin, not top)
        tube(
            lambda t: orbital(t, top) + n * 0.0004,
            lambda t: 0.00061 + 0.00109 * sin(pi * t),
            face,
            crease if top else lidcolor,
            19,
            5,
        )

    def eyelid(t, v):
        q = orbital(v, True)
        return (
            p + Q(x, -0.941 * t) @ (q - p) + n * 0.0018,
            group("Blink" + k),
            crop(216 - 55 * v, 204 + 14 * t),
        )

    grid(10, 22, eyelid, skin)
    for j in range(19):
        u = rf(-0.004, 0.0027)

        def brow(t):
            return (
                flesh(
                    (0.012 + 0.042 * t) * s,
                    0.026 + u + 0.004 * sin(pi * t) + 0.0082 * t,
                )
                + F * 0.0011
            )

        tube(
            brow, lambda t: 0.00037 + 0.00059 * sin(pi * t), face, fibers[j % 3], 12, 4
        )
    for j in range(4):
        tube(
            lambda t: flesh((0.043 + 0.019 * t) * s, 0.012 - 0.002 * j - 0.009 * t)
            + F * 0.0003,
            lambda t: 0.00031 * sin(pi * t),
            face,
            crease,
            11,
            3,
        )
    q = flesh(0.011 * s, -0.025)
    oval(q + F * 0.001, X * 0.0043, F * 0.002, Z * 0.00194, crease, face, 12, 7)
    # Short, uneven stubble, clipped away from the lip line.
    for i in range(540):
        z = rf(-0.091, -0.034)
        x0 = rf(0.001, 0.063)
        if x0 > section(z)[0] * 0.967 or (0.026 > x0 and -0.06 < z < -0.047):
            continue
        q = flesh(s * x0, z)
        v = V((s * rf(-0.002, 0.002), 0.002, rf(-0.006, -0.002)))
        tube(
            lambda t: q + F * 0.00037 + v * t,
            lambda t: 0.00103 * (1 - 0.931 * t),
            face if z > -0.051 else group("Jaw"),
            fibers[i % 4],
            3,
            3,
        )
    for i in range(31):
        x0 = rf(0.003, 0.026)
        q = flesh(x0 * s, rf(-0.046, -0.039))
        arc(
            [
                q,
                q + X * s * 0.002 - Z * 0.004 + F * 0.001,
                q + X * s * 0.004 - Z * 0.009,
            ],
            lambda t: 0.00117 * (1 - t),
            face,
            fibers[i % 4],
            5,
            3,
        )


def lip(t):
    x = (t - 0.5) * 0.052
    return (
        flesh(x, -0.052 - 0.0021 * (x / 0.027) ** 2 + 0.00078 * sin(7 * t)) + F * 0.001
    )


tube(lip, lambda t: 0.00048 + 0.00144 * sin(t * pi), face, low, 31, 6)
for s in sides:
    tube(
        lambda t: lip(t) + Z * s * 0.003 * sin(pi * t) + F * 0.00046,
        lambda t: 0.00034 + 0.00203 * sin(t * pi),
        group("Jaw") if s == -1 else face,
        mouth,
        34,
        7,
    )


# Chipped hairline receding above the temples. Compress hair near the ears.
def cropcut(t, v):
    a = tau * v
    edge = (
        0.005
        + 0.071 * cos(a)
        - 0.009 * cos(3 * a)
        + 0.003 * cos(5 * a)
        - 0.004 * cos(9 * a)
        + 0.0021 * sin(27 * a)
    )
    z = edge + (0.121 - edge) * t
    w, f, b, px, py = section(z)
    s = sin(a)
    c = cos(a)
    r = 0.005 + 0.0018 * sin(51 * a + 8 * t) * sin(pi * t)
    q = (
        head
        + X * (w + r) * s
        + F * ((b + f + (f - b + 2 * r) * c) * 0.5)
        + Z * (z + 0.006 * t)
    )
    return q, face, crop(167 + 83 * sin(a), 42 + 9 * cos(4 * a) + 8 * (1 - t))


grid(24, 78, cropcut, skin)
for i in range(701):
    a = rf(0, 1)
    z = rf(0, 0.887)
    tube(
        lambda t: cropcut(z + 0.083 * t, a - 0.022 * t)[0] + Z * 0.0014,
        lambda t: 0.00162 * (1 - t),
        face,
        fibers[i % 4 if i % 6 == 0 else i % 3],
        4,
        3,
    )
for s in sides:
    c = head + X * s * 0.077 + Y * 0.009 - Z * 0.004
    d = (s * X + F * 0.592).normalized()
    a = Z.cross(d)
    oval(c, a * 0.017, d * 0.009, Z * 0.029, skin, face, 19, 11, crop(43, 272))
    oval(c + d * 0.008, a * 0.01, d * 0.002, Z * 0.019, crease, face)
    arc(
        [
            c + d * 0.008 + Z * z + a * x
            for z, x in [
                (-0.022, 0.002),
                (-0.013, 0.012),
                (0.008, 0.016),
                (0.028, 0.011),
                (0.029, -0.003),
                (0.018, -0.014),
                (0.007, -0.01),
            ]
        ],
        lambda t: 0.0038 + 0.001 * sin(4 * t),
        face,
        warm,
        21,
    )
    arc(
        [
            c + d * 0.011 - Z * 0.013,
            c + d * 0.012 + a * 0.008 + Z * 0.004,
            c + d * 0.011 + Z * 0.016,
        ],
        0.0029,
        face,
        lidcolor,
    )
    for j in range(3):
        tube(
            lambda t: flesh(
                s * (0.019 + 0.026 * t), 0.007 - 0.006 * sin(t * pi) - 0.002 * j
            )
            + F * 0.00032,
            lambda t: 0.00038 * sin(pi * t),
            face,
            lidcolor,
            15,
            4,
        )
for i in range(3):
    tube(
        lambda t: flesh(0.098 * (t - 0.5), 0.049 + 0.009 * i + 0.0011 * cos(t * 13))
        + F * 0.00032,
        lambda t: 0.00046 * sin(pi * t),
        face,
        lidcolor,
        24,
        4,
    )
tube(
    lambda t: neck.lerp(head + Y * 0.023, t),
    lambda t: 0.069 - 0.022 * t,
    lambda t: mix("Neck", "Head", ease(t)),
    skin,
    15,
    24,
    lambda t, v: crop(108 + 12 * cos(tau * v), 338 - 67 * t),
)


def wrap(c, a, b, d, w, m, patch=(324, 566), n=23):
    def section(t, v):
        q = c + (2 * t - 1) * d + a * sin(v * tau) - b * cos(v * tau)
        return q, w, tex(patch[0] + 15 * sin(v * tau), patch[1] - 22 * t)

    grid(4, n, section, m)
    for s in sides:
        ring(c + d * s, a, b, 0.0024, w, wood, n, 5)


def buckle(c, x, y, w):
    a = x.normalized()
    b = y.normalized()
    tube(
        lambda t: c
        + x * (sin(t * tau) * 1.5 - 0.5 * sin(t * tau) ** 3)
        + y * (cos(t * tau) * 1.5 - 0.5 * cos(t * tau) ** 3),
        0.0033,
        w,
        bronze,
        24,
    )
    arc([c - x, c, c + x * 0.63], 0.002, w, gold, 4)


def torso(t, v):
    z, x, y, b = profile(
        [
            (0.905, 0.174, 0.126, 0.017),
            (1.006, 0.221, 0.164, 0.014),
            (1.11, 0.193, 0.136, 0.002),
            (1.205, 0.198, 0.15, 0),
            (1.421, 0.239, 0.18, -0.015),
            (1.525, 0.238, 0.159, -0.016),
            (1.591, 0.144, 0.113, -0.029),
            (1.634, 0.079, 0.078, -0.052),
        ],
        t,
    )
    a = tau * v
    r = 1 + 0.011 * sin(13 * a - t * 3) + 0.009 * cos(27 * a + t * 9)
    p = V((x * sin(a) * r, b - y * cos(a) * r, z))
    w = (
        mix("Root", "Waist", ease((z - 1.033) / 0.128))
        if z < 1.22
        else mix("Waist", "Chest", ease((z - 1.223) / 0.163))
    )
    return p, w, tex(317 + 51 * sin(a), 353 - 107 * t)


grid(33, 48, torso, wool)
# Overlapping back lames. Shoulders stay free as the trainer turns.
for i in range(4):

    def shell(t, v):
        a = (v - 0.5) * 2.46
        r = 0.017 + 0.009 * (1 - t) + 0.004 * i
        h = 0.432 + 0.083 * i + 0.109 * t + 0.043 * abs(sin(a)) - 0.034 * cos(a * 2)
        q, w, _ = torso(h, 0.5 + a / tau)
        return (
            q + V((-sin(a) * r, cos(a) * r, 0)),
            w,
            tex(416 + 26 * sin(a), 180 + 27 * (1 - t)),
        )

    grid(7, 36, shell, plate)
    for t in [0, 0.956]:
        tube(
            lambda v: shell(t, v)[0],
            0.0047,
            lambda v: shell(t, v)[1],
            iron if t else bright,
            36,
        )
    for v in [0.058, 0.21, 0.79, 0.942]:
        q, w, _ = shell(0.121, v)
        bead(q, 0.0067, w, bronze)
for s in sides:
    for rear in [False, True]:

        def cross(t, v):
            x = s * (0.369 * t - 0.184) + (v - 0.5) * 0.051
            h = 0.394 + 0.423 * t
            a = min(1, max(-1, x / (0.216 if t < 0.34 else 0.238)))
            from math import asin

            q, w, _ = torso(h, (pi - asin(a) if rear else asin(a)) / tau)
            return (
                q
                + V(
                    (
                        x - q.x,
                        (1 if rear else -1)
                        * (
                            (0.045 if rear else 0.016)
                            + 0.008 * s
                            - 0.03 * ((2 * t - 1) ** 8)
                        ),
                        0.01,
                    )
                ),
                w,
                tex(387 + 22 * (v - 0.5), 423 - 46 * t),
            )

        grid(24, 6, cross, leather, rear)
        for v in [0, 1]:
            tube(lambda t: cross(t, v)[0], 0.0035, lambda t: cross(t, v)[1], coal, 26)
        for t in [0.107, 0.396, 0.433, 0.771, 0.908]:
            q, w, _ = cross(t, 0.5)
            bead(q, 0.0059, w, bronze)
        if not rear:
            q, w, _ = cross(0.683, 0.5)
            buckle(q + F * 0.007, (X - Z * s) * 0.021, (Z + X * s) * 0.018, w)
# Cowl with alternating fold directions over the two straps.
for i in range(5):

    def stole(t):
        a = t * tau
        return (
            neck
            + X * (0.172 - i * 0.019) * sin(a)
            + F * (0.171 - i * 0.018) * cos(a)
            + Z * (-0.05 + 0.026 * i - 0.027 * cos(a) + 0.026 * sin(2 * a + i))
        )

    tube(
        stole,
        0.024,
        spine,
        hat,
        38,
        11,
        lambda t, v: tex(297 + 16 * cos(t * tau), 191 + 8 * sin(tau * v)),
    )
    tube(lambda t: stole(t) + Z * 0.022, 0.0032, spine, rust if i == 1 else coal, 39)
for j in range(2):
    z = 1.098 + 0.048 * j
    wrap(Z * z, X * 0.229, Y * 0.177, Z * 0.022, hip, hide, (305, 394))
    buckle(Z * z + X * (-0.048 - 0.033 * j) + F * 0.176, X * 0.035, Z * 0.024, hip)
    for i in range(16):
        a = tau * i / 16
        bead(Z * z + X * 0.23 * sin(a) + Y * 0.179 * cos(a), 0.0044, hip, bronze)
# His missing border bell is remembered in a palm-sized bell at his hip.
w = group("Bell")
ring(bell, X * 0.021, Z * 0.027, 0.005, w, bronze)
arc([bell - Z * 0.021, bell - Z * 0.066], 0.009, w, iron)


def chime(t, v):
    z, r = profile(
        [
            (0.148, 0.004),
            (0.145, 0.038),
            (0.153, 0.043),
            (0.144, 0.045),
            (0.126, 0.036),
            (0.081, 0.028),
            (0.069, 0.018),
            (0.068, 0.004),
        ],
        t,
    )
    return bell - Z * z + (X * sin(v * tau) + F * cos(v * tau)) * r, w, (0.5, 0.5)


grid(19, 28, chime, iron)
bead(bell - Z * 0.154, 0.012, w, bronze)
for z, r in [(0.08, 0.028), (0.121, 0.034), (0.144, 0.045)]:
    ring(bell - Z * z, X * r, Y * r, 0.0031, w, gold)
for s in sides:
    q = V((s * 0.218, -0.059, 1.026))
    oval(q, X * 0.054, Y * 0.084, Z * 0.115, leather, hip, 22, 13, tex(389, 428))
    for z in [0.04, 0.059, -0.067]:
        ring(q + Z * z, X * 0.052, Y * 0.085, 0.0041, hip, wood)
    buckle(q + X * s * 0.055, Y * 0.024, Z * 0.021, hip)
# The vertical honor cord marks the surviving border guard.
p = V((0.138, -0.167, 1.55))
ring(p, X * 0.025, Z * 0.025, 0.004, spine, bright)
oval(p, X * 0.024, F * 0.01, Z * 0.024, iron, spine)
bead(p + F * 0.009, 0.009, spine, bright)
for i in range(3):
    tube(
        lambda t: p
        + F * (0.012 + 0.032 * sin(t * pi))
        + X * (i * 0.003 - 0.003)
        - Z * t * 0.153,
        0.0014,
        spine,
        string,
        16,
        4,
    )
    arc(
        [
            p + F * 0.012 - Z * 0.144,
            p + F * 0.013 - Z * 0.159,
            p + F * 0.011 - Z * 0.191 + X * 0.005 * (i - 1),
        ],
        lambda t: 0.004 * (0.5 + t),
        spine,
        string,
        6,
        4,
    )
for s in sides:
    k = f".{s}"
    a, b, c = legs[s]
    top, lowleg, sole = group("Thigh" + k), group("Shin" + k), group("Foot" + k)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: 0.118 - 0.036 * t + 0.004 * sin(27 * t),
        top,
        wool,
        20,
        17,
        lambda t, v: tex(376 + 12 * cos(tau * v), 494 + 111 * t),
    )
    oval(b, X * 0.083, Y * 0.091, Z * 0.096, wool, top, 16, 10, tex(265, 686))
    tube(
        lambda t: b.lerp(c, t),
        lambda t: 0.068 + 0.016 * sin(t * pi) + 0.005 * cos(39 * t),
        lowleg,
        wool,
        23,
        17,
        lambda t, v: tex(418 + 13 * cos(tau * v), 723 + 102 * t),
    )
    for i in range(7):
        u = 0.102 + i * 0.129
        r = 0.08 + 0.008 * sin(pi * u)
        q = b.lerp(c, u)
        wrap(
            q,
            X * r,
            Y * r,
            (Z + Y * 0.141 * sin(i * 2) + X * 0.204 * cos(i)) * 0.017,
            lowleg,
            leather,
            (414, 806),
            18,
        )
    fw = (F + X * s * 0.194).normalized()
    sx = Z.cross(fw)

    def boot(t, v):
        z, r, front, back = profile(
            [
                (0, 0.001, 0.054, -0.05),
                (0.001, 0.07, 0.201, 0.082),
                (0.031, 0.073, 0.206, 0.087),
                (0.047, 0.074, 0.204, 0.083),
                (0.078, 0.069, 0.191, 0.078),
                (0.096, 0.065, 0.157, 0.069),
                (0.121, 0.068, 0.091, 0.073),
                (0.173, 0.069, 0.068, 0.069),
            ],
            t,
        )
        d = tau * v
        f = (front - back + (front + back) * cos(d)) * 0.5
        return (
            c + Z * (z - 0.114) + fw * f + sx * r * sin(d) * (1 + 0.103 * cos(d)),
            sole,
            tex(404 + 17 * sin(d), 919 - t * 66),
        )

    grid(20, 27, boot, leather)
    for i in [0.178, 0.271, 0.417, 0.882]:
        tube(lambda t: boot(i, t)[0], 0.0046, sole, low if i < 0.32 else wood, 26)
    wrap(c + Z * 0.029, sx * 0.076, -fw * 0.087, Z * 0.022, sole, hide, (412, 864))
    buckle(c + Z * 0.023 + sx * 0.077 * s, fw * 0.021, Z * 0.018, sole)
    for i in range(5):
        z = 0.042 + i * 0.016
        arc(
            [
                c + Z * z + fw * 0.116 - sx * 0.035,
                c + Z * (z + 0.007) + fw * (0.154 - 0.018 * i),
                c + Z * (z + 0.015) + fw * (0.12 - 0.013 * i) + sx * 0.035,
            ],
            0.0025,
            sole,
            string,
            6,
            4,
        )
    # Articulated knee cops and rolled edges.
    oval(
        b + F * 0.057,
        X * 0.083,
        F * 0.058,
        Z * 0.092,
        plate,
        lowleg,
        19,
        12,
        tex(394, 653),
    )
    for i in [-1, 1]:
        q = b + F * 0.037 + Z * 0.064 * i
        ring(q, X * 0.085, Y * 0.075, 0.005, lowleg, iron)
        bead(b + X * 0.083 * i + F * 0.044, 0.008, lowleg, bright)
    for front in [False, True]:

        def leaf(t, v):
            a = (0.051 + 0.117 * (1 - t) + v * 1.49) if front else (1.347 + 1.753 * v)
            r = 0.013 * sin(a * 11 + 3 * t) + 0.007 * cos(a * 27 + t)
            # Shorter slit over the leading knee, ragged inset gusset.
            length = (
                0.678
                - 0.179 * (s > 0 and front)
                - 0.106 * sin(a) ** 2
                + 0.033 * sin(a * 4)
                + 0.021 * sin(a * 29)
            )
            q = V(
                (
                    s * (0.217 + 0.078 * (1 - t) + r) * sin(a),
                    0.005 - (0.166 + 0.091 * (1 - t) + r) * cos(a),
                    1.087 - length * (1 - t),
                )
            )
            w = mix("Root", ("Apron" if front else "Skirt") + k, ease((1 - t) * 2.36))
            return (
                q,
                w,
                tex(
                    (249 if s < 0 else 313) + 17 * sin(a * 3),
                    (670 if s < 0 else 566) - t * (236 if s < 0 else 126),
                ),
            )

        grid(23, 43, leaf, mantle, s < 0)
        for v in [0, 0.093, 1]:
            tube(
                lambda t: leaf(t, v)[0],
                0.0023,
                lambda t: leaf(t, v)[1],
                rust if v == 0.093 and front else coal,
                22,
                4,
            )
        for i in range(17):
            q, w, _ = leaf(0, rf(0, 1))
            d = V((rf(-0.008, 0.008), -0.005, rf(-0.034, -0.008)))
            tube(lambda t: q + t * d, lambda t: 0.002 * (1 - t), w, wood, 3, 3)
for s in sides:
    k = f".{s}"
    a, b, c = arms[s]
    top, guard, hand = group("Arm" + k), group("Forearm" + k), group("Hand" + k)
    oval(
        a - Z * 0.035, X * 0.104, Y * 0.106, Z * 0.112, wool, top, 19, 12, tex(445, 295)
    )
    tube(
        lambda t: a.lerp(b, t),
        lambda t: 0.096 - 0.024 * t + 0.006 * cos(34 * t),
        top,
        wool,
        26,
        21,
        lambda t, v: tex(445 + 18 * sin(tau * v), 284 + 43 * t),
    )
    oval(b, X * 0.081, Y * 0.082, Z * 0.081, wool, top, 17, 10, tex(443, 331))
    n = (c - b).normalized()
    u = Z.cross(n).normalized()
    v = n.cross(u)
    tube(
        lambda t: b.lerp(c, t),
        lambda t: 0.079 - 0.042 * t + 0.004 * sin(41 * t),
        guard,
        wool,
        23,
        18,
        lambda t, v: tex(441 + 16 * sin(tau * v), 342 + 16 * t),
    )
    p = b.lerp(c, 0.296)
    for t in [0.203, 0.266, 0.414]:
        ring(
            a.lerp(b, t), X * 0.099, Y * 0.097, 0.004, top, rust if t == 0.414 else hair
        )

    def bracer(t, vv):
        a = vv * tau
        r = 0.077 - 0.026 * t
        return (
            b.lerp(c, 0.151 + 0.704 * t) + (u * sin(a) - v * cos(a)) * r,
            guard,
            tex(456 + 5 * t, 391 + 15 * sin(a)),
        )

    grid(15, 23, bracer, plate)
    for t in [0.015, 0.216, 0.764, 0.994]:
        r = 0.077 - 0.026 * t
        q = b.lerp(c, 0.151 + 0.704 * t)
        wrap(
            q, u * (r + 0.004), v * (r + 0.004), n * 0.011, guard, hide, (436, 344), 17
        )
        for j in range(6):
            bead(
                q + (u * cos(j * tau / 6) + v * sin(j * tau / 6)) * (r + 0.006),
                0.0036,
                guard,
                bronze,
                7,
            )
    oval(
        c - n * 0.042,
        X * 0.055,
        Y * 0.05,
        Z * 0.053,
        glove,
        hand,
        17,
        10,
        tex(194, 404),
    )
    axis = tool if s < 0 else -Z
    side = (X - axis * axis.x).normalized() * s
    front = (axis.cross(side) * s).normalized()
    palm = c + side * 0.026
    oval(
        palm,
        side * 0.033,
        front * 0.043,
        axis * 0.062,
        glove,
        hand,
        18,
        13,
        tex(191, 409),
    )
    for i in range(4):
        q = c + axis * (i - 1.5) * 0.024
        pts = [
            q + side * 0.039,
            q + side * 0.018 + front * 0.032,
            q - side * 0.014 + front * 0.033,
            q - side * 0.029 + front * 0.018,
            q - side * 0.028 - front * 0.004,
        ]
        tube(
            lambda t: path(pts, t),
            lambda t: 0.0146 - 0.0041 * t,
            hand,
            skin,
            14,
            9,
            lambda t, v: tex(191 + 3 * cos(tau * v), 423 + 22 * t),
        )
        arc(
            [pts[0] + side * 0.012, pts[1] + front * 0.012, pts[2] + front * 0.012],
            0.0011,
            hand,
            wood,
            8,
            4,
        )
        oval(pts[-1] - side * 0.009, X * 0.002, Y * 0.007, Z * 0.007, warm, hand, 9, 5)
        ring(pts[1], axis * 0.013, (side + front) * 0.009, 0.0013, hand, crease, 11, 4)
    tube(
        lambda t: path(
            [
                palm - front * 0.027,
                palm - side * 0.035 - front * 0.04 - axis * 0.023,
                c - axis * 0.049 - side * 0.025,
                c - axis * 0.037 - side * 0.029 + front * 0.022,
            ],
            t,
        ),
        0.0165,
        hand,
        skin,
        12,
        9,
        lambda t, v: tex(189 + 3 * cos(tau * v), 424 + 16 * t),
    )
    # Three descending overlapping lames over the leather upper sleeve.
    d = (b - a).normalized()
    ex = d.cross(Y).normalized()
    ey = d.cross(ex)
    for j in range(3):

        def lame(t, vv):
            z, r = profile(
                (
                    [
                        (-0.132, 0.007),
                        (-0.108, 0.069),
                        (-0.068, 0.115),
                        (0.011, 0.133),
                        (0.061, 0.142),
                        (0.064, 0.134),
                        (0.026, 0.104),
                    ]
                    if not j
                    else [
                        (-0.041, 0.084),
                        (-0.013, 0.097),
                        (0.033, 0.111),
                        (0.061, 0.116),
                        (0.061, 0.11),
                        (0.043, 0.096),
                    ]
                ),
                t,
            )
            phi = tau * vv
            q = (
                a
                + d * (z + 0.077 * j + 0.013 * s * sin(phi))
                + (ex * sin(phi) - ey * cos(phi)) * (r - 0.006 * j)
            )
            return q, top, tex(421 + 29 * sin(phi), 167 + 32 * t + 36 * j)

        grid(13, 30, lame, plate)
        lipT = 0.66 if not j else 0.6
        tube(lambda t: lame(lipT, t)[0], 0.005, top, iron, 32)
        for i in range(9):
            bead(lame(lipT - 0.091, i / 9)[0], 0.006, top, bronze, 8)
# Two turns of hand-laid rope. Both turns share a knot at the palm,
# with a slower pendulum below the join for the heavy beads.
for j in range(2):

    def turn(t):
        a = t * tau
        return (
            strap
            + (X * 0.041 + Y * 0.077) * sin(a) * (1 + 0.29 * j)
            + X * 0.017 * j
            - Z * (1 - cos(a)) * (0.165 + 0.055 * j)
        )

    def hemp(t):
        z = strap.z - turn(t).z
        return (
            mix("Hand.1", "Bight", ease((z - 0.028) / 0.084))
            if z < 0.165
            else mix("Bight", "Loop", ease((z - 0.165) / 0.106))
        )

    for i in range(3):

        def ply(t):
            a = 37 * tau * t + i * tau / 3
            d = (turn(t + 0.0001) - turn(t - 0.0001)).normalized()
            return turn(t) + 0.0053 * (
                (X * 0.89 - Y * 0.455) * cos(a) + d.cross(X * 0.89 - Y * 0.455) * sin(a)
            )

        tube(
            ply,
            0.0052,
            hemp,
            wicker,
            188,
            5,
            lambda t, v: tex(425 + 1.9 * sin(tau * v), 533 + 51 * t),
        )
    if j:
        for i in range(5):
            t = 0.211 + 0.028 * i
            bead(turn(t), 0.019, hemp(t), wood, 12)
            ring(turn(t), X * 0.019, Y * 0.019, 0.0015, hemp(t), bronze, 12, 4)
# Studded fluted clapper. Preserve clearance above the floor for the two
# short strokes at the start of his demonstration.
w = group("Implement")


def clapper(t, v):
    z, r = profile(
        [
            (1.004, 0.001),
            (1.002, 0.044),
            (0.929, 0.042),
            (0.676, 0.029),
            (0.615, 0.026),
            (0.578, 0.017),
            (0.163, 0.017),
            (0.151, 0.022),
            (-0.051, 0.022),
            (-0.067, 0.025),
            (-0.078, 0.002),
        ],
        t,
    )
    a = tau * v
    return (
        grip + tool * z + (X * sin(a) + F * cos(a)) * r,
        w,
        tex(188 + 5 * sin(a), 458 + 201 * (1 - t)),
    )


grid(54, 23, clapper, kit)
for i in range(9):
    a = i * tau / 9
    d = X * sin(a) + F * cos(a)
    arc(
        [
            grip + tool * z + d * r
            for z, r in [(0.612, 0.022), (0.691, 0.029), (0.934, 0.042), (0.999, 0.042)]
        ],
        0.006,
        w,
        iron,
    )
    for z, r in [(0.699, 0.032), (0.781, 0.035), (0.869, 0.04), (0.942, 0.043)]:
        bead(grip + tool * z + d * r, 0.008, w, bright, 8)
for z, r in [
    (-0.062, 0.023),
    (0.103, 0.023),
    (0.162, 0.021),
    (0.581, 0.02),
    (0.611, 0.027),
    (0.671, 0.03),
    (0.937, 0.044),
    (0.993, 0.046),
]:
    ring(grip + tool * z, X * r, Y * r, 0.004, w, iron if z > 0.6 else bronze)
tube(
    lambda t: grip
    + tool * (t * 0.161 - 0.058)
    + 0.022 * (X * sin(t * 14 * tau) + F * cos(t * 14 * tau)),
    0.0032,
    w,
    wood,
    112,
    5,
)
for q in h.verts:
    q.z = max(0.0004, q.z)
h.finish("The Bell He Left")

counts = {"Idle": 104, "Move": 32, "Attack": 76, "Hit": 22, "Victory": 74, "Yield": 58}


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    inhale = idle * sin(p)
    glance = beat("Idle", 0.116, 0.374, 0.61, 0.897)
    sway = move * sin(p)
    bob = move * sin(p) ** 2

    def at(*f):
        return beat("Attack", *(i / 76 for i in f))

    tap = at(0, 3, 3, 6) + at(6, 10, 10, 13)
    tense = at(13, 19, 22, 31)
    backswing = at(15, 26, 28, 39)
    lunge = at(27, 39, 40, 65)
    catch = at(39, 45, 46, 63)
    step = at(21, 34, 53, 69)
    follow = at(34, 38, 45, 53)
    shock = beat("Hit", 0, 0.194, 0.266, 0.61)
    hurt = beat("Hit", 0.188, 0.475, 0.531, 1)
    lift = beat("Victory", 0.061, 0.452, 0.681, 0.914)
    inspect = beat("Victory", 0.338, 0.544, 0.709, 0.946)
    soften = beat("Victory", 0.66, 0.79, 0.806, 1)
    bow = beat("Yield", 0, 0.352, 0.416, 0.827)
    kneel = beat("Yield", 0.233, 0.865)
    fall = beat("Yield", 0.622, 0.899)
    blink = (
        beat("Idle", 0.383, 0.408, 0.417, 0.46)
        + beat("Idle", 0.863, 0.882, 0.898, 0.931)
        + beat("Hit", 0.052, 0.174, 0.401, 0.637)
        + beat("Victory", 0.672, 0.706, 0.724, 0.781)
        + fall
    )
    shift = V(
        (
            -0.011 * inhale
            + 0.042 * sway
            + 0.033 * tense
            - 0.054 * lunge
            + 0.087 * shock
            + 0.093 * kneel,
            0.012 * inhale
            - 0.018 * move
            + 0.082 * backswing
            - 0.412 * lunge
            + 0.122 * shock
            + 0.059 * hurt
            + 0.039 * lift
            + 0.092 * bow
            + 0.139 * kneel,
            -0.006 * inhale
            - 0.057 * move
            + 0.044 * bob
            - 0.043 * tense
            - 0.033 * backswing
            - 0.172 * lunge
            - 0.029 * catch
            - 0.076 * shock
            - 0.127 * hurt
            - 0.044 * soften
            - 0.127 * bow
            - 0.323 * kneel,
        )
    )
    twist = (
        0.061 * inhale
        - 0.054 * glance
        + 0.151 * sway
        - 0.422 * backswing
        + 0.39 * lunge
        + 0.178 * catch
        - 0.391 * shock
        - 0.172 * hurt
        + 0.297 * lift
        - 0.222 * bow
        - 0.225 * kneel
    )
    pitch = (
        0.032 * inhale
        + 0.127 * move
        + 0.174 * tense
        - 0.073 * backswing
        + 0.268 * lunge
        + 0.092 * catch
        - 0.261 * shock
        + 0.233 * hurt
        - 0.064 * lift
        + 0.127 * inspect
        + 0.384 * bow
        + 0.462 * kneel
        + 0.21 * fall
    )
    lean = (
        0.016 * inhale
        + 0.063 * sway
        - 0.091 * backswing
        - 0.081 * lunge
        + 0.115 * shock
        + 0.072 * hurt
        - 0.114 * lift
        + 0.211 * kneel
    )
    rootQ = Q(Z, 0.342 * twist) @ Q(X, 0.267 * pitch) @ Q(Y, 0.393 * lean)
    waistQ = Q(Z, 0.713 * twist) @ Q(X, 0.661 * pitch) @ Q(Y, 0.661 * lean)
    chestQ = Q(Z, twist) @ Q(X, pitch) @ Q(Y, lean)
    key("Root", rootQ, shift)
    key("Waist", rootQ.inverted() @ waistQ)
    key("Chest", waistQ.inverted() @ chestQ)
    key(
        "Bell",
        Q(
            X,
            0.26 * sway
            + 0.3 * lunge
            - 0.2 * catch
            + 0.27 * lift
            - 0.426 * kneel
            + 0.3 * shock,
        ),
    )
    key("Neck", Q(X, -0.394 * pitch + 0.074 * fall))
    key(
        "Head",
        Q(
            Z,
            0.214
            + 0.37 * glance
            - 0.612 * twist
            - 0.287 * lunge
            - 0.618 * lift
            - 0.417 * bow
            - 0.242 * kneel
            - 0.228 * move,
        )
        @ Q(
            X,
            -0.411 * pitch
            - 0.083 * glance
            - 0.274 * shock
            + 0.171 * hurt
            + 0.194 * inspect
            + 0.294 * bow
            + 0.241 * fall,
        )
        @ Q(Y, -0.453 * lean + 0.131 * glance - 0.117 * inspect),
    )
    key(
        "Jaw",
        Q(
            X,
            0.033 * inhale
            + 0.154 * shock
            + 0.069 * hurt
            + 0.087 * lunge
            + 0.077 * tap
            + 0.066 * lift,
        ),
    )
    chestC = root + shift + rootQ @ (waist - root) + waistQ @ (chest - waist)
    for s in sides:
        k = f".{s}"
        key("Blink" + k, Q((X + Y * s * 0.318).normalized(), 0.931 * blink))
        a, b, c = legs[s]
        height = move * max(0, s * cos(p)) ** 1.55
        travel = step * 0.527 if s < 0 else follow * 0.261
        liftstep = (
            (at(21, 27, 27, 34) + at(53, 61, 61, 69))
            if s < 0
            else (at(34, 36, 36, 38) + at(45, 49, 49, 53))
        )
        ankle = c + V(
            (
                s * (0.061 * (step if s < 0 else follow)),
                -travel
                - s * 0.173 * sway
                + 0.254 * beat("Yield", 0.24, 0.48) * (s < 0)
                - 0.182 * beat("Yield", 0.48, 0.73) * (s > 0),
                0.102 * height
                + 0.086 * liftstep
                + (
                    0.082 * beat("Yield", 0.24, 0.36, 0.36, 0.48)
                    if s < 0
                    else 0.091 * beat("Yield", 0.48, 0.58, 0.58, 0.73)
                ),
            )
        )
        origin = root + shift + rootQ @ (a - root)
        top, bottom, offset = solve(
            a, b, c, origin, ankle, F + X * s * (0.239 + 0.531 * kneel)
        )
        key("Thigh" + k, rootQ.inverted() @ top, rootQ.inverted() @ offset)
        key("Shin" + k, top.inverted() @ bottom)
        key("Foot" + k, bottom.inverted() @ Q(X, -0.221 * height - 0.124 * liftstep))
        key(
            "Skirt" + k,
            rootQ.inverted() @ rootQ.slerp(top, 0.605) @ Q(Y, -s * 0.058 * kneel),
        )
        key(
            "Apron" + k,
            rootQ.inverted() @ rootQ.slerp(top, 0.812) @ Q(Y, -s * 0.154 * kneel),
        )
        a, b, c = arms[s]
        origin = chestC + chestQ @ (a - chest)
        if s < 0:
            # Two taps, lift to high guard, step into the descending arc.
            angle = (
                0.066 * inhale
                + 0.21 * sway
                + 0.452 * move
                + 0.824 * tense
                + 2.03 * backswing
                + 1.214 * lunge
                - 0.451 * catch
                + 1.017 * shock
                + 0.693 * hurt
                + 1.25 * lift
                + 0.192 * inspect
                + 0.172 * soften
                + 0.763 * bow
                + 1.326 * kneel
            )
            handQ = (
                Q(
                    Y,
                    0.118 * move
                    + 0.162 * backswing
                    + 0.213 * shock
                    + 0.184 * lift
                    + 0.237 * kneel,
                )
                @ Q(Z, 0.123 * lunge + 0.283 * catch + 0.316 * lift)
                @ Q(X, -angle)
            )
            target = c + V(
                (
                    -0.025 * move
                    - 0.109 * tense
                    - 0.049 * backswing
                    + 0.218 * lunge
                    + 0.184 * catch
                    - 0.134 * shock
                    - 0.108 * hurt
                    + 0.035 * lift
                    - 0.12 * bow
                    - 0.156 * kneel,
                    0.112 * sway
                    - 0.06 * move
                    - 0.156 * tense
                    - 0.158 * backswing
                    - 0.911 * lunge
                    + 0.149 * catch
                    - 0.14 * shock
                    - 0.117 * hurt
                    - 0.272 * lift
                    - 0.082 * bow
                    - 0.153 * kneel,
                    0.012 * inhale
                    + 0.054 * move
                    + 0.093 * tap
                    - 0.0337 * (at(4, 6, 6, 8) + at(11, 13, 13, 15))
                    + 0.133 * tense
                    + 0.703 * backswing
                    + 0.016 * lunge
                    - 0.106 * catch
                    + 0.196 * shock
                    + 0.066 * hurt
                    + 0.304 * lift
                    + 0.044 * soften
                    - 0.118 * bow
                    - 0.383 * kneel,
                )
            )
        else:
            target = c + V(
                (
                    0.013 * inhale
                    + 0.031 * move
                    + 0.061 * tense
                    + 0.148 * backswing
                    + 0.129 * lunge
                    + 0.064 * catch
                    + 0.074 * shock
                    - 0.207 * lift
                    + 0.092 * bow
                    + 0.08 * kneel,
                    -0.178 * sway
                    - 0.064 * move
                    - 0.154 * tense
                    - 0.187 * backswing
                    - 0.013 * lunge
                    - 0.078 * catch
                    + 0.102 * shock
                    - 0.104 * hurt
                    - 0.096 * lift
                    - 0.106 * bow
                    - 0.334 * kneel,
                    0.022 * inhale
                    + 0.036 * move
                    + 0.126 * tense
                    + 0.187 * backswing
                    - 0.117 * lunge
                    + 0.112 * shock
                    + 0.354 * lift
                    - 0.091 * bow
                    - 0.173 * kneel,
                )
            )
            handQ = Q(Y, -0.041 * move - 0.13 * lift - 0.087 * kneel)
        delta = target - origin
        target = origin + delta.normalized() * min(
            delta.length, (a - b).length + (b - c).length - 0.002
        )
        top, bottom, offset = solve(
            a, b, c, origin, target, Y + X * s * 0.426 - Z * 0.39
        )
        key("Arm" + k, chestQ.inverted() @ top, chestQ.inverted() @ offset)
        key("Forearm" + k, top.inverted() @ bottom)
        key("Hand" + k, bottom.inverted() @ handQ)
    key("Implement")
    swing = (
        -0.246 * sway
        + 0.054 * inhale
        + 0.214 * tense
        - 0.461 * backswing
        + 0.522 * lunge
        - 0.344 * catch
        + 0.517 * shock
        - 0.218 * hurt
        + 0.109 * lift
        + 0.215 * bow
        - 0.134 * kneel
    )
    key("Bight", Q(X, swing) @ Q(Y, -0.166 * lift - 0.215 * kneel - 0.071 * shock))
    key(
        "Loop",
        Q(
            X,
            0.235 * move * cos(p)
            - 0.039 * inhale
            - 0.17 * tense
            + 0.178 * at(22, 30, 31, 39)
            - 0.248 * at(38, 45, 46, 54)
            + 0.168 * at(45, 56, 56, 71)
            - 0.193 * shock
            + 0.139 * hurt
            - 0.128 * inspect
            + 0.147 * kneel,
        ),
    )


bake(rig, tuple(counts.values()), pose)
