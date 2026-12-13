"""Dol Veyra. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the back of the cope, sleeves and train independently.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp, atan2
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new(
    "Dol", bpy.data.armatures.new("Princess of the Witness Glass")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The well rope", bpy.data.meshes.new("Dol"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1621)
rand = rng.uniform
panel = paint(
    "Dol's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/dol_veyra.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.92
shader.inputs["Specular IOR Level"].default_value = 0.148


def enamel(name, color, metal=0, rough=0.58, light=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if light:
        m.use_nodes = True
        s = m.node_tree.nodes["Principled BSDF"]
        s.inputs["Base Color"].default_value = (*color, 1)
        s.inputs["Emission Color"].default_value = (*color, 1)
        s.inputs["Emission Strength"].default_value = light
    return m


soot = enamel("Wick", (0.014, 0.008, 0.006))
coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.038, 0.031, 0.029), 0.63, 0.49)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
S = 788


def world(p):
    x, y, d = p
    return V(((x - 512) / S, -d / S, (1490 - y) / S))


def blend(a, b, t):
    return a * (1 - t) + b * t


def peak(t, mid, width):
    return exp(-(((t - mid) / width) ** 2))


def grid(name, fn, n, m, mat, uvfn=None):
    obj = b.grid(name, lambda u, v: world(fn(u, v)), n, m, mat)
    if uvfn:

        def texture(i):
            u = (i % (n + 1)) / n
            v = (i // (n + 1)) / m
            x, y = uvfn(u, v)
            return x / 1024, 1 - y / 1536

        uv(obj, texture)
    return obj


def orb(p, rx, ry, rd, mat, n=10):
    x, y, z = p
    grid(
        "Drop",
        lambda u, v: (
            x + rx * cos(tau * u) * sin(pi * v),
            y - ry * cos(pi * v),
            z - rd * sin(tau * u) * sin(pi * v),
        ),
        n,
        max(4, n // 2),
        mat,
    )


def curve(points):
    pts = list(map(V, points))

    def at(t):
        f = max(0, min(0.999999, t)) * (len(pts) - 1)
        i = int(f)
        u = f - i
        a, c, d, e = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        return c + 0.5 * u * (
            (d - a) + u * (2 * a - 5 * c + 4 * d - e + u * (-a + 3 * c - 3 * d + e))
        )

    return at


def line(fn, r, mat, n=16, m=6):
    if not callable(fn):
        fn = curve(fn)
    if m <= 6:
        n = max(3, round(n * 0.86))
        m = max(4, m - 1)
    if not callable(r):
        start, end = r if isinstance(r, tuple) else (r, r)
        r = lambda t: blend(start, end, t)
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (V(fn(min(1, t + 0.0001))) - V(fn(max(0, t - 0.0001)))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def section(t, v):
        u, w = frame[round(t * n)]
        return V(fn(t)) + r(t) * (u * cos(tau * v) + w * sin(tau * v))

    return grid("Thread", section, n, m, mat)


def hoop(fn, rad, mat, n=32, m=6):
    line(fn, rad, mat, n, m)


def rows(data, v):
    f = v * (len(data) - 1)
    i = min(int(f), len(data) - 2)
    return [blend(x, y, f - i) for x, y in zip(data[i], data[i + 1])]


def profile(name, data, mat, uvfn=None, n=36, modify=None):
    def fn(t, v):
        x, y, d, rx, rd = rows(data, v)
        a = tau * t
        if modify:
            return modify(a, v, x, y, d, rx, rd)
        return (x + rx * sin(a), y, d + rd * cos(a))

    return grid(name, fn, n, len(data) - 1, mat, uvfn)


bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, parent=None, end=None):
    bone = bones.new(name)
    bone.head = world(p)
    bone.tail = world(end) if end is not None else bone.head + Z * 0.088
    if parent:
        bone.parent = bones[parent]


joint("Root", (512, 802, 0))
joint("Spine", (512, 708, 0), "Root")
joint("Head", (512, 197, 16), "Spine")
joint("Halo", (512, 313, 0), "Spine")
joint("Tear", (512, 118, 152))
eyes = [(484, 87), (545, 89), (515, 70), (487, 61), (541, 61), (515, 45)]
arms = {
    -1: ((338, 436, 4), (268, 666, 61), (362, 889, 191), (409, 924, 236)),
    1: ((677, 444, 11), (742, 653, 43), (711, 579, 261), (740, 524, 301)),
}
for i, (x, y) in enumerate(eyes):
    joint(f"Lid.{i}", (x, y - 8, 92), "Head")
for s, pts in arms.items():
    arm, elbow, wrist, fist = pts
    joint(f"Arm.{s}", arm, "Spine")
    joint(f"Forearm.{s}", elbow, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, f"Forearm.{s}")
    joint(f"Cuff.{s}", wrist, f"Forearm.{s}")
    joint(f"Foot.{s}", (512 + s * 112, 1352, 83), "Root")
    joint(f"Pendant.{s}", (512 + 94 * s, 161, 56), "Head")
for j in range(12):
    joint(f"Train.{j}", (512, 718, 0), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
glass = enamel("Polished horn", (0.032, 0.026, 0.034), 0.83, 0.156)
oil = enamel("Well oil", (0.009, 0.004, 0.007), 0.31, 0.19)
pupil = enamel("Noon", (0.004, 0.002, 0.001), 0, 0.22)
warm = enamel("Amber iris", (0.228, 0.077, 0.023), 0.23, 0.24)
milk = enamel("Old ivory", (0.469, 0.316, 0.218))
star = enamel("Window", (0.88, 0.696, 0.507), light=0.78)
lip = enamel("Wine", (0.147, 0.032, 0.017))
black = enamel("Blue velvet", (0.016, 0.013, 0.023))
twine = enamel("Well hemp", (0.156, 0.078, 0.033))
hair = enamel("Chestnut", (0.044, 0.019, 0.012))


def mapped(fn, n, m):
    grid("Painted relief", fn, n, m, panel, lambda u, v: fn(u, v)[:2])


def turn(data, groove=lambda a, v: 0, n=84, m=64):
    def surface(u, v):
        x, y, z, w, d = rows(data, v)
        a = tau * u
        f = groove(a, v)
        return (x + (w + f) * sin(a), y, z + (d + f) * cos(a))

    mapped(surface, n, m)
    return surface


b.bone = "Spine"
turn(
    [
        (512, 148, 0, 27, 38),
        (512, 201, 0, 32, 43),
        (512, 294, 0, 30, 37),
        (512, 348, 0, 49, 61),
        (512, 393, 0, 126, 89),
    ],
    lambda a, v: 2 * sin(11 * a + 3 * v),
)
b.bone = "Head"
face = [
    (512, 11, 12, 17, 29),
    (512, 27, 8, 52, 61),
    (512, 61, 6, 66, 79),
    (512, 98, 9, 65, 84),
    (512, 123, 14, 55, 73),
    (512, 145, 24, 46, 61),
    (512, 162, 31, 34, 54),
    (512, 176, 42, 23, 41),
    (512, 183, 46, 8, 17),
]


def skull(u, v):
    a = tau * u
    x, y, z, w, r = rows(face, v)
    x += w * sin(a)
    z += r * cos(a)
    if cos(a) > 0:
        z += peak(x, 512, 9) * (14 * peak(y, 118, 24) + 19 * peak(y, 138, 8))
        z += peak(abs(x - 512), 31, 13) * 7 * peak(y, 120, 14) + 5 * peak(
            y, 151, 5
        ) * peak(x, 512, 19)
    return x, y, z


mapped(skull, 112, 72)
for s in (-1, 1):
    orb((512 + s * 7, 139, 99), 2.8, 1.3, 1.4, soot)
    orb((512 + s * 61, 121, 0), 12, 24, 13, hair)


# The blindfold is a curved shell with a raised bevel at both edges.
def lens(t, v):
    a = (t - 0.5) * 2.75
    return (
        512 + 71 * sin(a),
        92 + 26 * v + 8 * sin(a) ** 2 - 8 * peak(a, 0, 0.19) * v,
        10 + (99 + 4 * sin(v * pi)) * cos(a),
    )


grid("Looking glass", lens, 72, 12, glass)
for v in (0, 1):
    line(lambda t: lens(t, v), 1.18, coal, 62)
for i, (x, y) in enumerate(eyes):
    d = 93 - 0.009 * (x - 512) ** 2 - 0.007 * (y - 85) ** 2
    b.bone = "Head"
    orb((x, y, d - 7), 13, 10, 9, lip, 20)
    orb((x, y, d), 9, 7.6, 6.7, milk, 20)
    orb((x, y, d + 5), 5.5, 6.2, 2.9, warm, 20)
    orb((x, y, d + 7), 2.6, 4, 1.8, pupil, 16)
    orb((x - 2, y - 2, d + 8.5), 1.15, 1.14, 0.85, star)
    line([(x - 11, y, d), (x, y + 7, d + 1), (x + 11, y, d)], 1.4, hair)
    line(
        [(x, y + 7, d), (x - 1, y + 11, d), (x + 1, y + 21, d - 3)],
        (0.94, 0.36),
        oil,
        10,
    )
    b.bone = f"Lid.{i}"

    def lid(t, v):
        a = pi * t
        return x - 11 * cos(a), y - 8 + v * (1 + 2 * sin(a)), d + 10 * sin(a) + v + 2

    grid("Blink", lid, 22, 5, brass)
    line(lambda t: lid(t, 1), 1.1, oil)
b.bone = "Head"
for s in (-1, 1):
    for j in range(3):
        x = 512 + s * (20 + 9 * j)
        line(
            [
                (x, 116, 107 - 5 * j),
                (x - 2, 126, 98 - 6 * j),
                (x, 145 + j * 5, 80 - j * 7),
                (x - 1, 169 + j * 8, 75 - j * 7),
            ],
            (1.32, 0.5),
            oil,
        )
    horn = curve(
        [
            (512 + s * 56, 120, 35),
            (512 + s * 96, 116, 44),
            (512 + s * 144, 144, 14),
            (512 + s * 171, 124, -18),
            (512 + s * 152, 82, -24),
            (512 + s * 114, 29, -10),
            (512 + s * 119, 7, 34),
        ]
    )
    line(
        horn, lambda t: (32 + 1.75 * sin(204 * t)) * (1 - t) ** 0.82 + 0.3, coal, 76, 18
    )
    for j in range(7):
        p = horn(0.09 + j * 0.053)
        length = rand(17, 74)
        q = p + V((2, length, 23))
        line([p, q], 0.86, gold, 5)
        orb(q, 2.1, 4, 2.1, gold)
    b.bone = f"Pendant.{s}"
    for j in range(4):
        x = 512 + s * (79 + j * 6)
        y = rand(196, 253)
        line([(x, 125, 30), (x + s * 3, y, 55)], 0.91, brass)
        orb((x + s * 3, y, 55), 3, 6, 3, gold)
    b.bone = "Head"
# Dense curls tied behind the horns, without obscuring the oil tracks.
orb((510, 81, -59), 108, 91, 76, soot, 32)
# Ringlets laid over the chignon, descending in tiers around the crown.
wave = random.Random(89)
umber = enamel("Umber", (0.023, 0.011, 0.009), 0.02, 0.63)
ash = enamel("Ash", (0.037, 0.024, 0.019), 0.04, 0.62)
for j in range(168):
    a = j * 2.39996 + wave.uniform(-0.15, 0.15)
    theta = 0.08 + 1.88 * (j / 168)
    phase = wave.uniform(0, tau)
    bend = wave.uniform(-0.38, 0.38)
    cycles = wave.uniform(7, 14)
    lift = wave.uniform(-2, 9)
    size = wave.uniform(6.2, 10)

    def curl(t):
        r = theta + 0.62 * t
        angle = a + bend * t + 0.072 * sin(t * cycles + phase)
        flounce = lift + 6 * cos(t * cycles + phase)
        return (
            512 + (109 + flounce) * sin(r) * sin(angle),
            81 - (91 + flounce) * cos(r) + 15 * t,
            -59 - (79 + flounce) * sin(r) * cos(angle),
        )

    tint = rng.choice([umber, hair, ash])
    line(curl, lambda t: size * (1 - t**3) + 0.65, tint, 19, 6)
    for k in range(3):
        side = wave.uniform(-6, 6)
        line(
            lambda t: V(curl(t))
            + V(
                (
                    side + size * sin(a) * 0.7,
                    -0.8 * size * cos(theta) + 1.4 * k,
                    -size * 0.91 * cos(a),
                )
            ),
            (1.38, 0.15),
            [umber, hair, ash][k],
            19,
            4,
        )
for j in range(144):
    a = rand(-pi, pi)
    x = 512 + rand(77, 107) * sin(a)
    y = 93 + 86 * cos(a)
    d = rand(-83, -30)
    line(
        lambda t: (
            x + 11 * cos(11 * t + a),
            y + 36 * t + 9 * sin(11 * t + a),
            d + 39 * t,
        ),
        lambda t: 8 * (1 - 0.88 * t),
        rng.choice([hair, umber, ash]),
        14,
        5,
    )
b.bone = "Halo"


def ring(a):
    return (512 + 129 * sin(a), 313 + 13 * cos(a), 118 * cos(a))


line(lambda t: ring(t * tau), 5, iron, 110, 9)
for j in range(27):
    p = V(ring(tau * j / 27))
    line([p, p + V((0, rand(16, 34), 0))], (4.7, 0.32), coal, 4, 7)
    orb(p, 2.8, 3, 3, gold)
for s in (-1, 1):
    x = 512 + s * 115
    line([(x, 312, 0), (x, 278, 0)], 4, gold)
    orb((x, 279, 0), 10, 11, 12, brass)
    orb((x, 279, 9), 6, 7, 6, gold)
# Portrait panels carry into a twelve-gore court train.
b.bone = "Spine"
turn(
    [
        (512, 364, 0, 72, 51),
        (512, 391, 0, 157, 108),
        (512, 464, 0, 181, 143),
        (512, 506, 4, 158, 128),
        (512, 619, 6, 114, 101),
        (512, 710, 0, 132, 119),
        (512, 803, 0, 179, 144),
    ],
    lambda a, v: 3 * cos(20 * a + v * 5),
)
for s in (-1, 1):
    line(
        [
            (512 + s * 72, 715, 98),
            (512 + s * 85, 608, 87),
            (512 + s * 106, 522, 102),
            (512 + s * 168, 423, 71),
        ],
        3,
        brass,
        29,
    )
    line(
        [
            (512, 534, 121),
            (512 + s * 45, 485, 142),
            (512 + s * 110, 458, 116),
            (512 + s * 137, 399, 93),
        ],
        lambda t: 15 * sin(pi * t) + 1,
        coal,
        34,
        11,
    )
    for j in range(13):
        y = 542 + j * 12
        orb((512 + s * (34 + j), y, 117), 3.5, 3.6, 3.6, gold)
b.bone = "Train.0"


def gown(a, t):
    w = 126 + 303 * t**1.47
    d = 111 + 223 * t**1.38
    f = (6 + 21 * t) * cos(16 * a + 1.3 * sin(5 * a + 3 * t)) + 6 * sin(37 * a + 7 * t)
    y = 675 + 776 * t + (9 * cos(14 * a) + 6 * sin(a * 23)) * t**6
    return (512 + (w + f) * sin(a), y, (d + f) * cos(a) - 141 * t * t)


grid(
    "Witness gown",
    lambda u, v: gown(tau * u, v),
    182,
    44,
    panel,
    lambda u, v: gown(tau * u, v)[:2],
)
for j in range(12):
    a = tau * j / 12

    def seam(t):
        k = a + 0.027 * sin(7 * t + j)
        return V(gown(k, t)) + V((sin(k), 0, cos(k))) * 4

    line(seam, 2.3, brass, 54)
    for k in range(10):
        t = (k + 0.41) / 10
        p = seam(t)
        orb(p, 3.6, 5, 3.6, gold)
        if j in (0, 1, 11, 5, 6, 7):
            for sign in [-1, 1]:
                line(
                    lambda u: V(
                        gown(
                            a + sign * (0.042 + 0.041 * cos(tau * u)),
                            t - 0.034 * sin(tau * u),
                        )
                    )
                    + V((sin(a), 0, cos(a))) * 6,
                    1.73,
                    brass,
                    13,
                    4,
                )
for j in range(26):
    a = tau * j / 26
    start = rand(0.24, 0.76)

    def ripple(t, v):
        u = start + (1 - start) * t
        k = a + v * 0.132 + 0.128 * sin(4 * u + a)
        return (
            V(gown(k, u))
            + V((sin(k), 0, cos(k))) * (17 + 18 * sin(t * pi) + 6 * sin(v * 9))
            + V((0, 9 * sin(31 * v + j) * t**4 - 25, 0))
        )

    grid("Silk pennant", ripple, 19, 11, panel, lambda u, v: ripple(u, v)[:2])
    line(lambda t: ripple(t, 0), 1.67, coal, 26)
# Two hands bound by a single braided rope.
for s in [-1, 1]:
    a, k, h, g = map(V, arms[s])
    b.bone = f"Arm.{s}"

    def sleeve(start, end, r1, r2):
        axis = (end - start).normalized()
        u = axis.orthogonal().normalized()
        v = u.cross(axis)

        def fn(t, r):
            ang = tau * r
            w = blend(r1, r2, t) * (
                1 + 0.086 * sin(10 * ang + 7 * t) + 0.052 * cos(33 * t)
            )
            return start.lerp(end, t) + w * (u * cos(ang) + v * sin(ang))

        mapped(fn, 28, 26)

    sleeve(a, k, 71, 48)
    orb(a, 78, 61, 84, black, 22)
    mapped(
        lambda u, v: a
        + V(
            (
                82 * sin(tau * u) * sin(v * 2.35),
                -68 * cos(v * 2.35),
                89 * cos(tau * u) * sin(v * 2.35),
            )
        ),
        34,
        17,
    )
    for j in range(15):
        angle = tau * j / 15
        p = a + V((74 * cos(angle), 16, 80 * sin(angle)))
        line([a - Z * 55, p, p + V((s * 6, 55, -4))], (3, 1), brass, 10)
    b.bone = f"Forearm.{s}"
    orb(k, 52, 51, 53, black, 16)
    sleeve(k, h, 56, 34)
    b.bone = f"Cuff.{s}"

    def lace(t, v):
        ang = tau * t
        spread = 44 + 59 * v + 9 * cos(13 * ang + v * 4)
        return h + V(
            (
                spread * cos(ang) - s * 42 * v,
                v * (195 + 38 * cos(5 * ang) + 16 * sin(22 * ang)),
                spread * sin(ang) - 61 * v,
            )
        )

    grid("Cuff", lace, 84, 19, panel, lambda u, v: (192 + 91 * u, 787 + 241 * v))
    line(lambda t: lace(t, 1), 2.1, brass, 78)
    b.bone = f"Hand.{s}"
    line([h, g], (32, 38), coal, 13, 14)
    for j in range(4):
        p = g + V((s * (j * 13 - 19), 0, 16))
        line(
            [
                p + V((0, 13, -20)),
                p + V((s * 7, -8, 21)),
                p + V((s * 9, -27, 10)),
                p + V((s * 12, -29, -6)),
            ],
            (8, 5),
            hair,
            16,
            9,
        )
    line(
        [
            g + V((-s * 29, 12, -7)),
            g + V((-s * 39, -16, 28)),
            g + V((-s * 10, -26, 31)),
        ],
        (12, 7),
        hair,
        15,
        9,
    )
    b.bone = f"Foot.{s}"
    x = 512 + 112 * s
    orb((x, 1441, 125), 53, 48, 113, black, 26)
    orb((x, 1478, 128), 54, 11.6, 115, coal, 26)
    line([(x - 32, 1438, 211), (x, 1411, 206), (x + 32, 1438, 211)], 5, brass, 10)
b.bone = "Spine"
b.bone = "Hand.1"
rope = curve(
    [
        (413, 889, 231),
        arms[-1][-1],
        (515, 956, 305),
        (650, 840, 347),
        arms[1][-1],
        (773, 511, 294),
        (826, 658, 311),
        (849, 831, 302),
        (831, 943, 314),
    ]
)
for j in range(4):
    line(
        lambda t: rope(t)
        + V(
            (
                9 * sin(146 * t + j * pi / 2),
                4 * cos(146 * t + j * pi / 2),
                9 * cos(146 * t + j * pi / 2),
            )
        ),
        6.4,
        [twine, hair, twine, brass][j],
        244,
        6,
    )
for j in range(12):
    p = rope(1)
    line(
        [
            p,
            p + V((rand(-17, 17), 35, rand(-12, 12))),
            p + V((rand(-21, 21), rand(53, 112), rand(-14, 14))),
        ],
        (3.8, 0.5),
        twine,
        14,
    )
b.bone = "Tear"
orb((512, 118, 152), 33, 32, 54, oil, 32)
line([(512, 118, 177), (512, 118, 103), (512, 118, 29)], (26, 0.7), glass, 16, 12)
orb((499, 108, 193), 5, 6, 8, star)
finish(body, rig, None)
groups = body.vertex_groups
for vert in body.data.vertices:
    label = groups[vert.groups[0].group].name
    if label == "Hand.1" and vert.co.z < 0.96:
        share = max(0, min(1, (vert.co.x * S + 512 - 444) / 275))
        groups[label].add([vert.index], share, "REPLACE")
        groups["Hand.-1"].add([vert.index], 1 - share, "REPLACE")
    if label != "Train.0":
        continue
    x, y, z = vert.co
    h = max(0, min(1, (1490 - z * S - 686) / 714))
    f = (atan2(x * S, -y * S + 141 * h * h) % tau) * 12 / tau
    j = int(f)
    groups[label].remove([vert.index])
    for part, weight in [
        ("Spine", 1 - h),
        ("Train." + str(j), h * (1 - f + j)),
        ("Train." + str((j + 1) % 12), h * (f - j)),
    ]:
        if weight > 1e-6:
            (groups.get(part) or groups.new(name=part)).add(
                [vert.index], weight, "REPLACE"
            )
counts = dict(Idle=112, Move=44, Attack=92, Hit=22, Victory=96, Yield=80)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    move = float(name == "Move")
    idle = float(name == "Idle")
    breathe = idle * sin(p)
    load = beat("Attack", 0.01, 0.37, 0.416, 0.531)
    cast = beat("Attack", 0.411, 0.541, 0.582, 0.94)
    flinch = beat("Hit", 0, 0.249, 0.31, 0.86)
    victory = beat("Victory", 0.012, 0.335, 0.57, 0.982)
    sink = beat("Yield", 0.07, 0.836)
    sway = move * sin(p)
    key("Root", Q(Z, 0.051 * sway + 0.15 * sink))
    key(
        "Spine",
        Q(
            X,
            0.023 * breathe
            + 0.153 * load
            - 0.242 * cast
            + 0.217 * flinch
            - 0.64 * sink
            + 0.074 * victory,
        )
        @ Q(
            Z,
            0.063 * sway - 0.264 * load + 0.212 * cast + 0.34 * flinch + 0.39 * victory,
        ),
    )
    key(
        "Head",
        Q(
            X,
            -0.048 * breathe
            - 0.083 * load
            + 0.182 * cast
            + 0.26 * flinch
            + 0.112 * victory
            - 0.41 * sink,
        )
        @ Q(
            Z,
            -0.14 * idle * sin(p)
            - 0.15 * sway
            + 0.4 * load
            - 0.2 * cast
            - 0.74 * victory,
        ),
    )
    key(
        "Halo",
        Q(
            X,
            0.09 * breathe
            + 0.131 * sway
            + 1.197 * load
            - 0.137 * cast
            + 0.22 * flinch
            + 0.67 * victory
            + 0.37 * sink,
        ),
    )
    for i in range(6):
        closed = (
            beat("Attack", (6 + 5 * i) / 92, (11 + 5 * i) / 92, 0.68, 0.83 + i * 0.026)
            + beat(
                "Idle",
                0.42 + 0.01 * i,
                0.45 + 0.01 * i,
                0.46 + 0.01 * i,
                0.52 + 0.01 * i,
            )
            + sink
            + flinch
        )
        key(f"Lid.{i}")
        eyelid = rig.pose.bones[f"Lid.{i}"]
        eyelid.scale = (1, 1 + 4.45 * closed, 1)
        eyelid.keyframe_insert("scale", frame=round(f))
    for s in (-1, 1):
        for part in ("Arm", "Forearm", "Hand"):
            flex = (
                0.023 * breathe
                + 0.074 * sway * s
                + 0.31 * load
                - 0.24 * cast
                + 0.19 * flinch
                + 0.32 * victory
                - 0.24 * sink
            )
            key(
                f"{part}.{s}",
                Q(X, flex * {"Arm": 0.35, "Forearm": 0.72, "Hand": -0.12}[part]),
            )
        key(
            f"Pendant.{s}",
            Q(
                X,
                0.081 * breathe
                + 0.142 * sway
                - 0.3 * load
                + 0.38 * cast
                - 0.26 * flinch
                + 0.38 * sink,
            ),
        )
        key(
            f"Cuff.{s}",
            Q(
                X,
                0.074 * breathe
                + 0.23 * s * sway
                - 0.32 * load
                + 0.26 * cast
                + 0.45 * flinch
                + 0.5 * sink,
            ),
        )
        step = max(0, s * sin(p)) * move
        key(f"Foot.{s}", Q(), V((0, 0.087 * s * move * cos(p), 0.071 * step * step)))
    for j in range(12):
        k = j * tau / 12
        key(
            f"Train.{j}",
            Q(
                Z,
                0.032 * breathe
                + 0.103 * sway
                + 0.071 * load
                - 0.112 * cast
                + 0.073 * flinch
                - 0.17 * sink
                + 0.11 * victory,
            ),
            V((0.011 * cos(k) * load, 0.042 * move * sin(p + k), 0)),
        )
    # A single tear travels from the blindfold to the reflection.
    visible = beat("Attack", 0.386, 0.465, 0.569, 0.596)
    reach = beat("Attack", 0.451, 52 / 92, 0.596, 0.86)
    key("Tear", Q(), V((0, -0.82 * reach, -1.04 * reach)))
    tear = rig.pose.bones["Tear"]
    tear.scale = (0.0001 + visible,) * 3
    tear.keyframe_insert("scale", frame=round(f))


bake(rig, counts.values(), pose)
