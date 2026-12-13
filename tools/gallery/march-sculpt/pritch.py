"""Pritch Glass · Glasswood harvester of the Cinder Compact.
blender -t 1 -b -P pritch.py -- pritch-glass-cast-rig.glb /tmp/pritch_glass/model.glb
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
assert len(old.data.vertices) == 32259
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Pritch Glass"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(6058)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.013, 1.011))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
waist = V((0, 0.003, 1.143))
chest = V((0, -0.013, 1.352))
neck = V((0, -0.051, 1.608))
head = V((0, -0.084, 1.777))
pack = V((0.071, 0.214, 1.36))
grip = V((-0.329, -0.272, 0.941))
strap = V((0.139, -0.219, 1.374))
tool = (F * 0.361 - X * 0.267 - Z * 0.863).normalized()
joint("Waist", waist, chest, "Root")
joint("Chest", chest, neck, "Waist")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + Z * 0.112, "Neck")
joint("Jaw", head - Z * 0.047, head + F * 0.075 - Z * 0.104, "Head")
joint("Pack", pack, pack + Z * 0.163, "Chest")
joint("Strap", strap, strap + Z * 0.113, "Chest")
joint("Screen", V((0.263, 0.022, 1.072)), V((0.309, -0.011, 0.887)), "Root")
legs = {}
arms = {}
eyepos = {}
for s in sides:
    k = f".{s}"
    a, b, c = (
        V((0.101 * s, 0.015, 0.987)),
        V((0.134 * s, -0.067 - 0.053 * s, 0.548)),
        V((0.161 * s, 0.026 - 0.093 * s, 0.114)),
    )
    legs[s] = a, b, c
    joint("Thigh" + k, a, b, "Root")
    joint("Shin" + k, b, c, "Thigh" + k)
    joint("Foot" + k, c, c + F * 0.166 - Z * 0.044, "Shin" + k)
    shoulder = V((0.211 * s, -0.012, 1.521))
    elbow = V((0.324 * s, -0.034 if s < 0 else 0.017, 1.193))
    hand = grip if s < 0 else strap
    arms[s] = shoulder, elbow, hand
    joint("Arm" + k, shoulder, elbow, "Chest")
    joint("Forearm" + k, elbow, hand, "Arm" + k)
    joint("Hand" + k, hand, hand + F * 0.107, "Forearm" + k)
    eyepos[s] = head + V((0.032 * s, -0.064, 0.017))
    joint("Blink" + k, eyepos[s], eyepos[s] + Z * 0.022, "Head")
    joint("Skirt" + k, a, a - Z * 0.319, "Root")
    joint("Apron" + k, a + F * 0.152, a + F * 0.152 - Z * 0.347, "Root")
    joint(
        "Lock" + k,
        head + Y * 0.069 + X * s * 0.066,
        head + Y * 0.091 - Z * 0.107 + X * s * 0.067,
        "Head",
    )
joint("Implement", grip, grip + tool * 0.283, "Hand.-1")
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/cinder-compact/pritch-glass-v1.png"
)
h.front = feathers = paint("Charcoal wool", master)


def tex(x, y):
    return x / 653, 1 - y / 980


def crop(x, y):
    return (398 + x / 2.405) / 1024, 1 - (60 + y / 2.405) / 1536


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
hat = layer("Padded hood", 0.716)
mantle = layer("Ash mantle", 0.817)
wool = layer("Twill", 0.848)
leather = layer("Waxed cowhide", 0.571)
hide = layer("Harness", 0.538)
kit = layer("Horn fittings", 0.411, 0.286)
wicker = layer("Wicker", 0.759)
glove = layer("Reinforced palms", 0.506)
hair = pbr("Chestnut", (0.022, 0.012, 0.008), 0.716)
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
iris = pbr("Hazel iris", (0.055, 0.028, 0.014), 0.192)
pupil = pbr("Pupil", (0.004, 0.002, 0.001), 0.118)
catch = pbr("Tear glint", (0.746, 0.653, 0.537), 0.112)
warm = pbr("Weathered cheek", (0.179, 0.096, 0.061))
lidcolor = pbr("Lid", (0.106, 0.054, 0.032))
crease = pbr("Furrow", (0.042, 0.019, 0.011))
mouth = pbr("Lip", (0.114, 0.054, 0.037))
fibers = [
    hair,
    low,
    pbr("Burnt umber", (0.053, 0.022, 0.011)),
    pbr("Oxidized hair", (0.084, 0.047, 0.031)),
]


def glass(label, color, opacity):
    m = pbr(label, color, 0.149)
    m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*color, 1)
    n.inputs["Roughness"].default_value = 0.163
    n.inputs["Alpha"].default_value = opacity
    n.inputs["Metallic"].default_value = 0.311
    m.surface_render_method = "BLENDED"
    return m


lens = glass("Smoky lens", (0.057, 0.052, 0.044), 0.736)
sample = glass("Living glasswood", (0.136, 0.154, 0.149), 0.621)
gleam = glass("Cooled bark", (0.322, 0.341, 0.301), 0.437)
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
    (-0.099, 0.004, 0.059, 0.033, 342, 486),
    (-0.093, 0.031, 0.083, -0.006, 343, 478),
    (-0.086, 0.045, 0.089, -0.021, 347, 461),
    (-0.073, 0.058, 0.086, -0.043, 349, 438),
    (-0.062, 0.062, 0.083, -0.059, 348, 422),
    (-0.052, 0.064, 0.089, -0.072, 348, 403),
    (-0.039, 0.066, 0.086, -0.082, 348, 381),
    (-0.029, 0.071, 0.083, -0.087, 349, 363),
    (-0.021, 0.073, 0.08, -0.093, 349, 348),
    (-0.011, 0.076, 0.08, -0.096, 349, 329),
    (0.001, 0.077, 0.079, -0.098, 346, 305),
    (0.017, 0.075, 0.078, -0.102, 344, 272),
    (0.029, 0.076, 0.084, -0.104, 342, 247),
    (0.043, 0.078, 0.084, -0.102, 340, 222),
    (0.056, 0.078, 0.083, -0.098, 337, 198),
    (0.074, 0.074, 0.077, -0.091, 334, 178),
    (0.093, 0.058, 0.062, -0.079, 329, 164),
    (0.116, 0.031, 0.042, -0.044, 322, 131),
    (0.121, 0.001, 0.002, -0.003, 320, 118),
]


def relief(x, z):
    u = abs(x)

    def lobe(x0, z0, w, d):
        return exp(-(((u - x0) / w) ** 2) - ((z - z0) / d) ** 2)

    # Aquiline bridge, asymmetric tip, septum and both alar wings.
    return (
        0.024 * lobe(0, -0.001, 0.0107, 0.035)
        + 0.023 * lobe(0, -0.018, 0.0128, 0.011)
        + 0.008 * lobe(0.013, -0.023, 0.008, 0.006)
        + 0.004 * lobe(0.001, -0.027, 0.005, 0.007)
        - 0.009 * lobe(0.032, 0.017, 0.018, 0.011)
        + 0.008 * lobe(0.028, 0.033, 0.022, 0.009)
        + 0.012 * lobe(0.046, -0.003, 0.019, 0.013)
        - 0.009 * lobe(0.052, -0.036, 0.018, 0.019)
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
    pos = px - abs(x) * 1661 + (y - f) * 611
    if cos(a) < 0.12:
        pos = 204 + 8 * sin(a)
    wt = mix("Head", "Jaw", ease((-z - 0.049) / 0.029) * ease((cos(a) + 0.079) / 0.766))
    return q, wt, crop(max(191, pos), py)


grid(94, 132, cheek, skin)
# Orbital tissue wraps the eyeball in a narrow almond. Keep the sclera
# warm under the rim of the hood, and sit the iris behind the moving lid.
for s in sides:
    k = f".{s}"
    p = eyepos[s]
    n = (F + X * s * 0.318).normalized()
    x = Z.cross(n).normalized()

    def orbital(t, upper):
        u = 2 * t - 1
        z = (0.0049 if upper else -0.0043) * sin(t * pi) ** 0.802 + 0.001 * s * u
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
    center = p + n * 0.0122 + x * 0.0023
    oval(center, x * 0.00494, n * 0.00117, Z * 0.0049, iris, face, 18, 11)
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
                crop(319 - 73 * v, 246 + 11 * (1 - t) if top else 283 + 14 * t),
            )

        grid(10, 25, fold, skin, not top)
        tube(
            lambda t: orbital(t, top) + n * 0.0004,
            lambda t: 0.00061 + 0.00081 * sin(pi * t),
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
            crop(314 - 55 * v, 234 + 14 * t),
        )

    grid(10, 22, eyelid, skin)
    for j in range(19):
        u = rf(-0.004, 0.0038)

        def brow(t):
            return (
                flesh(
                    (0.012 + 0.042 * t) * s,
                    0.031 + u + 0.006 * sin(pi * t) + 0.0018 * t,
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
    for i in range(232):
        z = rf(-0.091, -0.034)
        x0 = rf(0.001, 0.063)
        if x0 > section(z)[0] * 0.967 or (0.026 > x0 and -0.06 < z < -0.047):
            continue
        q = flesh(s * x0, z)
        v = V((s * rf(-0.002, 0.002), 0.002, rf(-0.006, -0.002)))
        tube(
            lambda t: q + F * 0.00037 + v * t,
            lambda t: 0.00048 * (1 - 0.931 * t),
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
            lambda t: 0.0007 * (1 - t),
            face,
            fibers[i % 3],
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


# Padded cap and ear flaps with the soot-tinted double lenses pushed up.
def cap(t, v):
    a = v * tau
    b = 0.041 + 1.526 * t
    z = 0.127 * sin(b) + (0.038 * cos(a) + 0.019) * (1 - t) ** 2
    q = head + V((0.096 * sin(a) * cos(b), -0.114 * cos(a) * cos(b) + 0.006, z))
    q += Z * 0.0014 * sin(13 * a + 6 * t)
    return q, face, crop(241 + 32 * sin(a), 128 - 61 * t)


grid(34, 58, cap, hat)
for t, m in [(0, low), (0.048, wood), (0.253, rust)]:
    tube(lambda v: cap(t, v)[0], 0.0031, face, m, 58, 6)
for i in range(9):
    tube(lambda t: cap(t, i / 9)[0], 0.0017, face, coal, 19, 5)
for s in sides:
    k = f".{s}"
    w = group("Lock" + k)
    p = head + X * 0.089 * s - Y * 0.006
    oval(p, X * 0.019, F * 0.052, Z * 0.069, hat, face, 21, 12, crop(146, 217))
    ring(p + X * s * 0.013, F * 0.045, Z * 0.064, 0.004, face, wood)
    for i in range(13):
        a = i / 13
        q = p + Y * (0.013 + 0.069 * a) + X * s * 0.005

        def strand(t):
            return q + V(
                (
                    s * (0.004 * sin(17 * t + i) - 0.015 * t * t),
                    0.04 * t + 0.019 * sin(7 * t + i),
                    -0.157 * t - 0.023 * sin(4 * t + i),
                )
            )

        tube(strand, lambda t: 0.009 * (1 - t**1.29) + 0.0004, w, fibers[i % 3], 14, 6)
        tube(
            lambda t: strand(t) + X * 0.006 * s,
            lambda t: 0.00093 * (1 - t),
            w,
            fibers[3],
            15,
            4,
        )
    for j in range(4):
        q = p + F * (0.041 - 0.003 * j)
        arc(
            [
                q + Z * 0.029,
                q + F * 0.009 - Z * 0.029,
                q + Y * 0.022 - Z * 0.092,
                q + F * 0.006 - Z * 0.136,
            ],
            0.0038,
            face,
            wood if j % 3 == 0 else hair,
            21,
            5,
        )
    p = head + X * s * 0.037 + F * 0.098 + Z * 0.091
    n = (F + X * s * 0.403 + Z * 0.403).normalized()
    x = Z.cross(n).normalized()
    y = n.cross(x)
    oval(p, x * 0.036, y * 0.036, n * 0.016, low, face, 24, 14)
    for j, r in enumerate([0.034, 0.032, 0.029]):
        ring(
            p + n * 0.008 * j, x * r, y * r, 0.003, face, [bronze, iron, gold][j], 27, 6
        )
    oval(p + n * 0.015, x * 0.028, y * 0.028, n * 0.005, lens, face, 23, 13)
    arc(
        [
            p + n * 0.017 + x * 0.021,
            p + n * 0.019 + x * 0.017 + y * 0.013,
            p + n * 0.017 + x * 0.004 + y * 0.022,
        ],
        0.0011,
        face,
        bright,
    )
    arc(
        [p - X * 0.027 * s, p - X * 0.039 * s + F * 0.011, p - X * 0.052 * s],
        0.004,
        face,
        bronze,
    )
    arc(
        [
            p + X * 0.031 * s,
            head + X * 0.089 * s + F * 0.059 + Z * 0.069,
            head + X * 0.091 * s + Y * 0.018 + Z * 0.042,
            head + X * 0.056 * s + Y * 0.089 + Z * 0.029,
            head + Y * 0.108 + Z * 0.032,
        ],
        0.012,
        face,
        wood,
        29,
        8,
    )
    q = head + X * 0.089 * s + F * 0.034 + Z * 0.056
    ring(q, Y * 0.014, Z * 0.011, 0.0023, face, gold)


# Seam allowances follow the wool beneath. Plate, fittings and soft folds
# keep separate controls so small hard parts never stretch into the cloth.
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
    return p, w, tex(303 + 36 * sin(a), 354 - 86 * t)


grid(33, 48, torso, wool)
for i in [-1, 0, 1]:
    tube(
        lambda t: torso(0.201 + 0.594 * t, 0.005 * i)[0] + F * 0.004,
        0.004 if i == 0 else 0.0016,
        lambda t: torso(0.201 + 0.594 * t, 0)[1],
        hair if i == 0 else rust,
        25,
        5,
    )
for i in range(5):
    p, w, _ = torso(0.324 + 0.075 * i, 0)
    arc([p - X * 0.029, p + F * 0.005, p + X * 0.029], 0.004, w, wood)
    bead(p - X * 0.021 + F * 0.006, 0.005, w, bronze)
oval(
    neck + Z * 0.04,
    X * 0.074,
    Y * 0.08,
    Z * 0.11,
    skin,
    group("Neck"),
    22,
    11,
    crop(243, 377),
)
for i in range(5):
    r = 0.137 - i * 0.0078

    def twist(v):
        a = v * tau
        return neck + V(
            (
                (r + 0.006 * cos(5 * a + i)) * sin(a),
                -(r + 0.014 + 0.007 * cos(4 * a - i)) * cos(a),
                -0.059
                + i * 0.026
                - 0.029 * cos(a)
                + 0.025 * sin(a + i * 0.72)
                + 0.006 * sin(5 * a + i),
            )
        )

    tube(
        twist,
        lambda v: 0.023 + 0.004 * sin(8 * v + i) + 0.004 * cos(29 * v - i),
        spine if i < 3 else group("Neck"),
        wool,
        42,
        8,
        lambda t, v: tex(308 + 17 * cos(v * tau), 188 + 8 * sin(t * tau)),
    )
    tube(
        lambda v: twist(v) + V((0.022 * sin(v * tau), -0.022 * cos(v * tau), 0.007)),
        0.0022,
        spine if i < 3 else group("Neck"),
        rust if i == 2 else hair,
        45,
        5,
    )


def cloak(t, v):
    a = 0.302 * (1 - t) + v * (tau - 0.604 * (1 - t))
    x, y, z = profile(
        [
            (0.365, 0.208, 1.396),
            (0.347, 0.2, 1.457),
            (0.304, 0.181, 1.534),
            (0.217, 0.154, 1.585),
            (0.124, 0.127, 1.613),
        ],
        t,
    )
    fold = 0.007 * sin(17 * a + t * 3) + 0.003 * sin(27 * a - t)
    pt = V(
        (
            (x + fold) * sin(a),
            -0.014 - 0.026 * t - (y + fold) * cos(a),
            z + 0.021 * sin(a) ** 2 * (1 - t) + 0.009 * sin(4 * a) * (1 - t),
        )
    )
    return pt, spine, tex(424 + 21 * sin(a * 4), 258 - 43 * t)


grid(17, 75, cloak, mantle)
for t in [0, 0.044]:
    tube(
        lambda v: cloak(t, v)[0],
        0.006 if not t else 0.002,
        spine,
        hair if not t else wood,
        80,
    )
for v in [0, 1, 0.127, 0.89, 0.42, 0.58]:
    tube(lambda t: cloak(t, v)[0], 0.004, spine, wood if v in (0, 1) else coal, 20)
buckle(V((0, -0.214, 1.527)), X * 0.032, Z * 0.014, spine)
arc(
    [V((-0.114, -0.184, 1.516)), V((0, -0.212, 1.527)), V((0.114, -0.184, 1.516))],
    0.011,
    spine,
    wood,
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
        lambda t, v: tex(259 + 11 * cos(tau * v), 641 + 76 * t),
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
    # Staggered undercoat and separate waxed apron leaves, with a walking slit.
    for outer in (False, True):
        w = group(("Apron" if outer else "Skirt") + k)

        def leaf(t, v):
            a = (
                (0.023 + 0.097 * (1 - t) ** 3 + v * 1.571)
                if outer
                else (0.099 + v * 3.022)
            )
            x = 0.215 + 0.081 * (1 - t) + (0.016 if outer else 0)
            y = 0.165 + 0.116 * (1 - t) + (0.022 if outer else 0)
            f = 0.013 * sin(9 * a + t) + 0.005 * sin(23 * a - t * 2)
            z = 1.105 - (1 - t) * (
                (0.735 if outer else 0.631) + 0.02 * sin(3 * a + 0.714 * s)
            )
            q = V(((x + f) * s * sin(a), 0.01 - (y + f) * cos(a), z))
            return q, w, tex(301 + 77 * v, 742 - 252 * t)

        grid(17, 28, leaf, leather if outer else wool, s < 0)
        for edge in [0, 1]:
            tube(lambda t: leaf(t, edge)[0], 0.004, w, wood if outer else coal, 17, 5)
        tube(lambda v: leaf(0.016, v)[0], 0.0024, w, wood, 32)
        if outer:
            for i in range(32):
                tube(
                    lambda t: leaf(0.026, (i + 0.61 * t) / 32)[0],
                    0.00088,
                    w,
                    string,
                    2,
                    3,
                )
wrap(root + Z * 0.078, X * 0.234, Y * 0.201, Z * 0.034, hip, hide, (371, 520))
buckle(V((-0.027, -0.194, 1.089)), X * 0.035, Z * 0.024, hip)
for s in sides:
    for i in range(4):
        a = s * (0.359 + 0.282 * i)
        p = root + V((0.239 * sin(a), -0.204 * cos(a), 0.08))
        bead(p, 0.006, hip, bronze)
        if i % 2 == 1:
            arc([p + Z * 0.038, p + F * 0.01, p - Z * 0.042], 0.009, hip, wood)

# Split cane pannier. Alternate the warp around the ribs and tie the
# harvest to the upper rail with soft collars between metal and glass.
basket = group("Pack")
base = V((0.089, 0.302, 1.037))


def pan(t, v, offset=0):
    a = v * tau
    return base + V(
        (
            (0.206 + 0.021 * t + offset) * sin(a),
            -(0.114 + 0.018 * t + offset) * cos(a),
            0.452 * t,
        )
    )


wrap(base + Z * 0.224, X * 0.212, Y * 0.118, Z * 0.227, basket, wicker, (505, 339))
oval(base, X * 0.21, Y * 0.118, Z * 0.023, wicker, basket, 24, 8, tex(507, 337))
oval(base + Z * 0.452, X * 0.219, Y * 0.125, Z * 0.014, hair, basket, 21, 7)
for i in range(34):
    tube(
        lambda v: pan(
            0.015 + 0.029 * i, v, 0.004 + 0.0043 * cos(14 * tau * v + i * pi)
        ),
        0.0071,
        basket,
        wicker,
        84,
        5,
        lambda t, v: tex(
            502 + 11 * sin(8 * tau * t), 416 - 135 * i / 34 + 4 * cos(tau * v)
        ),
    )
for i in range(28):
    tube(
        lambda t: pan(t, i / 28, 0.004), 0.006, basket, wood if i % 4 else bronze, 9, 6
    )
    if i % 4 == 0:
        for t in [0, 0.56, 0.994]:
            bead(pan(t, i / 28, 0.012), 0.011, basket, gold)
for t in [0, 0.05, 0.56, 0.943, 1]:
    tube(
        lambda v: pan(t, v, 0.012),
        0.009,
        basket,
        bronze if t in (0, 1, 0.56) else wood,
        36,
        7,
    )
for s in sides:
    p = pan(1, s * 0.25, 0.01)
    arc(
        [
            p - Z * 0.119,
            p,
            p + Z * 0.138,
            p + Z * 0.158 - X * s * 0.033,
            base + Z * 0.61,
        ],
        0.008,
        basket,
        bronze,
    )
    tube(lambda t: p + Z * 0.073 * t, 0.012, basket, wood, 4)
for i in range(8):
    o = base + V(((i % 4 - 1.5) * 0.092, 0.048 * (1 - 2 * (i // 4)), 0.411))
    d = V(
        (
            (i % 4 - 1.4) * 0.053,
            0.045 * (1 - 2 * (i // 4)),
            [0.278, 0.209, 0.318, 0.255, 0.209, 0.272, 0.226, 0.307][i],
        )
    )
    n = d.normalized()
    u = Y.cross(n).normalized()
    b = n.cross(u)

    def branch(t, v):
        a = v * tau
        r = 0.029 * (1 - 0.171 * t + 0.087 * cos(9 * a + t))
        return (
            o
            + d * t
            + (u * cos(a) + b * sin(a)) * r
            + Z * 0.011 * t**5 * sin(3 * a + i),
            basket,
            tex(495 + 5 * sin(a), 182 - 32 * t),
        )

    grid(9, 9, branch, sample)
    oval(o + d, u * 0.026, b * 0.026, n * 0.007, gleam, basket, 10, 5)
    tube(
        lambda t: o + d * t,
        0.011,
        basket,
        kit,
        8,
        7,
        lambda t, v: tex(495 + 4 * sin(tau * v), 184 - 39 * t),
    )
    for j in range(4):
        tube(lambda t: branch(t, j / 4)[0], 0.0019, basket, gleam, 10, 4)
    for m, t in [(wood, 0.176), (bronze, 0.232), (hair, 0.571), (gold, 0.604)]:
        ring(o + d * t, u * 0.032, b * 0.032, 0.006, basket, m, 15, 5)
    arc([o + d * 0.581, base + Z * 0.61 + X * d.x * 2.71], 0.005, basket, wood, 4)
for s in sides:
    w = group("Strap")
    p = strap if s > 0 else V((-0.13, -0.205, 1.36))
    points = [
        V((0.188 * s, 0.208, 1.412)),
        V((0.176 * s, 0.128, 1.536)),
        V((0.161 * s, -0.023, 1.602)),
        V((0.148 * s, -0.167, 1.531)),
        p,
        V((0.175 * s, -0.146, 1.226)),
        V((0.218 * s, -0.023, 1.141)),
        V((0.196 * s, 0.178, 1.199)),
    ]

    def sling(t, v):
        u = 2 * v - 1
        return (
            path(points, t) + X * 0.019 * u + Y * 0.003 * u * u,
            w,
            tex(379 + 7 * u, 219 + t * 32),
        )

    grid(35, 6, sling, hide)
    for v in [0, 1]:
        tube(lambda t: sling(t, v)[0], 0.0036, w, wood, 36, 5)
    buckle(path(points, 0.454) + F * 0.004, X * 0.021, Z * 0.014, w)
    for i in range(4):
        bead(path(points, 0.483 + 0.014 * i) + F * 0.003, 0.0025, w, bronze)
# Resin flasks and measuring loops sit on the belt above the rolled screen.
for i in range(3):
    u = 0.298 + i * 0.305
    e = V((sin(u), -cos(u), 0))
    p = root + e * 0.239 + Z * 0.012
    r = 0.027 + i * 0.003
    tube(
        lambda t: p + Z * (0.122 * t - 0.052),
        r,
        hip,
        kit,
        7,
        13,
        lambda t, v: tex(360 + 8 * cos(tau * v), 465 - 52 * t),
    )
    for z in [-0.05, -0.029, 0.023, 0.061, 0.069]:
        ring(p + Z * z, X * r, Y * r, 0.004, hip, bronze, 13, 5)
    if i:
        oval(p + Z * 0.08, X * r * 0.841, Y * r * 0.841, Z * 0.014, wood, hip)
        ring(p + Z * 0.082, X * r * 0.847, Y * r * 0.847, 0.003, hip, gold, 14)
    else:
        for s in sides:
            q = p + Z * 0.104 + X * s * 0.014
            ring(q, X * 0.01, Z * 0.02, 0.0027, hip, bright, 13)
            arc(
                [q - Z * 0.019, p + Z * 0.062, p - Z * 0.016 - X * 0.017 * s],
                0.0028,
                hip,
                bronze,
            )
    arc(
        [
            p - e * 0.06 + Z * 0.085,
            p + Z * 0.027 + e * r,
            p + e * r - Z * 0.021,
            p - e * 0.053 - Z * 0.064,
        ],
        0.01,
        hip,
        wood,
    )
screen = group("Screen")
p = V((0.247, 0.023, 1.074))
d = V((0.104, -0.079, -0.241))
u = Y.cross(d).normalized()
b = d.normalized().cross(u)
tube(
    lambda t: p + t * d,
    0.062,
    screen,
    leather,
    9,
    16,
    lambda t, v: tex(323 + 13 * cos(v * tau), 546 + 111 * t),
)
for end in [p, p + d]:
    oval(end, u * 0.063, b * 0.063, d * 0.012, hair, screen, 16, 6)
    tube(
        lambda t: end
        + d * 0.016
        + (u * cos(6 * pi * t) + b * sin(6 * pi * t)) * 0.062 * t,
        0.006,
        screen,
        wood,
        55,
        5,
    )
for t in [0.207, 0.811]:
    ring(p + d * t, u * 0.063, b * 0.063, 0.008, screen, bronze)
    buckle(p + d * t + F * 0.065, X * 0.014, Z * 0.013, screen)
q = V((-0.221, -0.079, 1.138))
arc(
    [q, q - Z * 0.144, q - X * 0.037 - Z * 0.297],
    lambda t: 0.031 - 0.016 * t,
    hip,
    hair,
)
for i in range(3):
    ring(q - Z * 0.041 * i, X * 0.031, Y * 0.032, 0.004, hip, bronze)
# Cuffs, thumb gussets and curled finger pads. The off hand holds the sling.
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
            tex(440 - 37 * t, 343 + 15 * sin(a)),
        )

    grid(15, 23, bracer, leather)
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
        tex(373, 319),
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
        tex(375, 319),
    )
    for i in range(4):
        q = c + axis * (i - 1.5) * 0.024
        pts = [
            q + side * 0.039,
            q + side * 0.018 + front * 0.029,
            q - side * 0.018 + front * 0.03,
            q - side * 0.026 + front * 0.012,
            q - side * 0.021 - front * 0.003,
        ]
        tube(
            lambda t: path(pts, t),
            lambda t: 0.0143 - 0.003 * t,
            hand,
            glove,
            13,
            9,
            lambda t, v: tex(360 + 11 * t, 303 + 9 * i + 4 * sin(tau * v)),
        )
        arc(
            [pts[0] + side * 0.011, pts[1] + front * 0.011, pts[2] + front * 0.011],
            0.001,
            hand,
            wood,
            9,
            4,
        )
    arc(
        [
            palm - front * 0.027,
            palm - side * 0.033 - front * 0.038 - axis * 0.022,
            c - axis * 0.049 - side * 0.024,
            c - axis * 0.037 - side * 0.017 + front * 0.02,
        ],
        0.016,
        hand,
        hair,
    )
# Curved pruning hook, weighted entirely to the gripping glove.
w = group("Implement")
u = (X - tool * tool.x).normalized()
b = tool.cross(u)
tube(lambda t: grip + tool * (0.663 * t - 0.096), 0.014, w, wood, 13, 12)
for t in [-0.084, 0.083, 0.146, 0.473, 0.496, 0.555]:
    ring(
        grip + tool * t,
        u * 0.016,
        b * 0.016,
        0.0043,
        w,
        gold if t == 0.083 else bronze,
        15,
    )
for i in range(8):
    ring(grip - tool * (0.065 - 0.018 * i), u * 0.015, b * 0.015, 0.004, w, hair, 11, 5)


def crook(t):
    d, x, r = profile(
        [
            (0.542, 0, 0.011),
            (0.589, -0.013, 0.019),
            (0.635, -0.009, 0.018),
            (0.676, 0.014, 0.014),
            (0.687, 0.057, 0.011),
            (0.66, 0.095, 0.006),
            (0.631, 0.101, 0.0004),
        ],
        t,
    )
    return grip + tool * d + u * x, r


def edge(t, v):
    a = v * tau
    p, r = crook(t)
    tangent = (crook(min(1, t + 0.002))[0] - crook(max(0, t - 0.002))[0]).normalized()
    return (
        p + (b.cross(tangent) * cos(a) + b * 0.348 * sin(a)) * r,
        w,
        tex(73 + 6 * sin(a), 755 + 57 * t),
    )


grid(32, 11, edge, kit)
for v in [0, 0.5]:
    tube(lambda t: edge(t, v)[0], 0.0017, w, bright if v == 0 else iron, 31, 5)
for q in h.verts:
    q.z = max(0.0004, q.z)
h.finish("Glasswood harvester")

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

    tense = at(0, 13, 21, 32)
    backswing = at(8, 25, 26, 36)
    lunge = at(24, 36, 39, 66)
    catch = at(36, 44, 47, 63)
    step = at(19, 31, 52, 67)
    follow = at(31, 36, 44, 52)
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
            - 0.466 * lunge
            + 0.122 * shock
            + 0.059 * hurt
            + 0.039 * lift
            + 0.092 * bow
            + 0.139 * kneel,
            -0.006 * inhale
            - 0.057 * move
            + 0.044 * bob
            - 0.082 * tense
            - 0.103 * backswing
            - 0.172 * lunge
            - 0.029 * catch
            - 0.076 * shock
            - 0.127 * hurt
            - 0.044 * soften
            - 0.127 * bow
            - 0.357 * kneel,
        )
    )
    twist = (
        0.061 * inhale
        - 0.054 * glance
        + 0.151 * sway
        - 0.422 * backswing
        + 0.523 * lunge
        + 0.329 * catch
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
        + 0.157 * shock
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
    key("Pack")
    key("Strap")
    key(
        "Screen",
        Q(
            X,
            0.178 * sway
            + 0.199 * backswing
            - 0.143 * catch
            + 0.125 * hurt
            + 0.215 * kneel,
        )
        @ Q(Y, -0.145 * lunge - 0.316 * kneel),
    )
    key("Neck", Q(X, -0.394 * pitch + 0.074 * fall))
    key(
        "Head",
        Q(
            Z,
            0.304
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
            + 0.476 * fall,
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
            + 0.077 * lunge
            + 0.066 * lift,
        ),
    )
    chestC = root + shift + rootQ @ (waist - root) + waistQ @ (chest - waist)
    for s in sides:
        k = f".{s}"
        key("Blink" + k, Q((X + Y * s * 0.318).normalized(), 0.931 * blink))
        key(
            "Lock" + k,
            Q(
                X,
                -0.038 * inhale
                - 0.147 * sway
                - 0.204 * backswing
                + 0.316 * lunge
                - 0.296 * catch
                - 0.226 * shock
                + 0.195 * hurt
                - 0.132 * lift
                + 0.374 * fall,
            )
            @ Q(Y, s * 0.068 * glance),
        )
        a, b, c = legs[s]
        height = move * max(0, s * cos(p)) ** 1.55
        travel = step * 0.593 if s < 0 else follow * 0.261
        liftstep = (
            (at(19, 25, 25, 31) + at(52, 59, 59, 67))
            if s < 0
            else (at(31, 33, 33, 36) + at(44, 48, 48, 52))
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
        if s > 0:
            for part in ["Arm", "Forearm", "Hand"]:
                key(part + k)
            continue
        a, b, c = arms[s]
        origin = chestC + chestQ @ (a - chest)
        target = c + V(
            (
                -0.019 * inhale
                - 0.034 * move
                - 0.098 * tense
                - 0.292 * backswing
                + 0.139 * lunge
                + 0.31 * catch
                - 0.174 * shock
                - 0.107 * hurt
                + 0.131 * lift
                - 0.097 * soften
                - 0.189 * bow
                - 0.334 * kneel,
                -0.027 * inhale
                + 0.189 * sway
                - 0.079 * move
                - 0.159 * tense
                + 0.451 * backswing
                - 0.984 * lunge
                + 0.084 * catch
                + 0.074 * shock
                - 0.239 * hurt
                - 0.189 * lift
                - 0.108 * soften
                - 0.13 * bow
                - 0.211 * kneel,
                0.023 * inhale
                + 0.041 * move
                + 0.099 * bob
                + 0.187 * tense
                + 0.486 * backswing
                - 0.037 * lunge
                + 0.083 * catch
                + 0.213 * shock
                + 0.044 * hurt
                + 0.473 * lift
                + 0.127 * soften
                - 0.132 * bow
                - 0.331 * kneel,
            )
        )
        delta = target - origin
        target = origin + delta.normalized() * min(
            delta.length, (a - b).length + (b - c).length - 0.002
        )
        top, bottom, offset = solve(a, b, c, origin, target, Y - X * 0.542 - Z * 0.427)
        key("Arm" + k, chestQ.inverted() @ top, chestQ.inverted() @ offset)
        key("Forearm" + k, top.inverted() @ bottom)
        aim = tool + V(
            (
                -0.067 * inhale
                - 0.091 * move
                - 0.191 * tense
                - 0.632 * backswing
                + 0.461 * lunge
                + 0.583 * catch
                - 0.147 * shock
                + 0.289 * lift
                - 0.321 * bow
                - 0.329 * kneel,
                0.041 * inhale
                + 0.257 * sway
                - 0.059 * move
                - 0.346 * tense
                + 0.112 * backswing
                - 0.597 * lunge
                + 0.089 * catch
                - 0.196 * shock
                - 0.21 * hurt
                - 0.953 * lift
                - 0.276 * bow
                - 0.506 * kneel,
                0.05 * inhale
                + 0.041 * move
                + 0.109 * tense
                + 1.317 * backswing
                + 0.681 * lunge
                + 0.048 * catch
                + 0.632 * shock
                + 0.284 * hurt
                + 1.771 * lift
                + 0.087 * inspect
                + 0.201 * bow
                + 0.551 * kneel,
            )
        )
        handQ = tool.rotation_difference(aim.normalized())
        key("Hand" + k, bottom.inverted() @ handQ)
        key("Implement")


bake(rig, tuple(counts.values()), pose)
