"""Sister Orra. Build in Blender 4.3 with -- output/model.glb.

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
rig = bpy.data.objects.new("Orra", bpy.data.armatures.new("Cantor of the Stifled Mass"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The unending hymn", bpy.data.meshes.new("Orra"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1331)
rand = rng.uniform
panel = paint(
    "Orra's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/sister_orra.png",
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


ivory = enamel("Rib ivory", (0.417, 0.331, 0.261), 0.02, 0.47)
pearl = enamel("Earthenware", (0.588, 0.503, 0.399), 0.04, 0.39)
tooth = enamel("Milk teeth", (0.705, 0.595, 0.442), 0.03, 0.334)
dentin = enamel("Dentine", (0.246, 0.153, 0.097))
velvet = enamel("Habit lining", (0.009, 0.007, 0.009))
satin = enamel("Silk piping", (0.046, 0.038, 0.032), 0.13, 0.46)
skin = enamel("Soot scorched", (0.036, 0.023, 0.02), 0.12, 0.47)
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)
wine = enamel("Gusset", (0.079, 0.003, 0.005))
red = enamel("Coated hide", (0.234, 0.009, 0.012), 0.03, 0.514)
breath = enamel("Vespers", (0.557, 0.391, 0.216), light=1.74)
hymn = enamel("A breath saved", (0.76, 0.707, 0.54), light=2.05)
D = V((0, 1, 0))
root = (512, 704, 0)
column = (512, 531, 0)
crown = (526, 191, 84)
joint("Root", root)
joint("Spine", column, "Root")
joint("Head", crown, "Spine")
joint("Jaw", (519, 161, 128), "Head")
joint("Halo", (512, 302, -141), "Spine")
arms = {
    -1: ((365, 306, 8), (279, 541, 116), (340, 446, 294)),
    1: ((674, 314, -18), (828, 420, 112), (918, 232, 158)),
}
for s in (-1, 1):
    x = "." + str(s)
    arm, elbow, wrist = arms[s]
    joint("Arm" + x, arm, "Spine")
    joint("Forearm" + x, elbow, "Arm" + x)
    joint("Hand" + x, wrist, "Forearm" + x)
    joint("Fingers" + x, (394, 419, 331) if s < 0 else (901, 171, 185), "Hand" + x)
    joint("Sleeve" + x, elbow, "Arm" + x)
    joint("Foot" + x, (512 + s * 107, 1392, -s * 57), "Root")
    joint("Lung" + x, (512 + s * 145, 318, -183), "Halo")
    joint("Bellows" + x, (512 + s * 145, 318, -183), "Halo")
    joint("Veil" + x, (512 + s * 57, 154, 97), "Head")
for j in range(12):
    joint(f"Train.{j}", column, "Root")
pulse = (512, 748, 284)
for i in range(2):
    joint(f"Pulse.{i}", pulse)
bpy.ops.object.mode_set(mode="OBJECT")


def baton(fn, r, tex, n=24, m=14):
    # Swept oval with continuous material around the whole limb.
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (fn(min(1, t + 0.0001)) - fn(max(0, t - 0.0001))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def point(t, v):
        u, w = frame[round(t * n)]
        return fn(t) + r(t, v) * (u * cos(tau * v) + w * sin(tau * v))

    grid("Coursing folds", point, n, m, panel, tex)
    return point


# Angled, sightless porcelain. Its hinged lower lip takes half the teeth.
def head(x, y, d):
    return V((512 + 0.973 * x + 0.229 * y, 145 - 0.229 * x + 0.973 * y, 148 + d))


b.bone = "Head"


def visage(a, v):
    y, rx, depth, z = rows(
        [
            (-78, 2, 2, -12),
            (-74, 26, 29, -11),
            (-60, 41, 39, -9),
            (-44, 46, 48, -6),
            (-26, 45, 51, -2),
            (-11, 43, 51, -1),
            (3, 41, 49, 1),
            (14, 38, 45, 2),
            (22, 34, 40, 5),
            (26, 30, 36, 8),
        ],
        v,
    )
    x = rx * sin(a)
    d = z + depth * cos(a)
    y -= 5.4 * sin(a) ** 2
    d += peak(a if a < pi else a - tau, 0, 0.192) * peak(y, -2, 14) * 5
    return head(x, y, d)


grid(
    "Veiled porcelain",
    lambda u, v: visage(u * tau, v),
    54,
    45,
    panel,
    lambda u, v: (494 + 16 * sin(tau * u), 108 + 39 * v),
)
for s in (-1, 1):
    p = head(s * 3.6, 7.2, 52.7)
    line(
        [p + V((-0.3, -3.2, 0.5)), p, p + V((1, 3, 0.2))],
        lambda t: 1.6 * sin(pi * t) ** 0.55,
        soot,
        11,
        8,
    )
    line(
        [p + V((s * 2, -2, 0)), p + V((s * 2.4, 2, 0.1)), p + V((s * 1, 4, 0.3))],
        0.641,
        ivory,
        10,
    )


def seam(u, y):
    return head(u * 35, y - 5.4 * u * u, 42 - 22 * u * u - 5 * u**6)


line(
    lambda t: seam(t * 2 - 1, 29),
    lambda t: 4.1 * sin(pi * t) ** 0.31 + 0.6,
    soot,
    39,
    11,
)
for row in range(2):
    b.bone = "Jaw" if row else "Head"
    for j in range(19):
        x = (j - 9 + 0.17 * row) / 9
        p = seam(x, 26.5 + 5.3 * row) + Z * 4.9
        orb(
            p,
            1.74 - 0.26 * abs(x),
            2.44 - 0.64 * abs(x),
            2.5,
            tooth if (j + row) % 4 else ivory,
            10,
        )
    line(lambda t: seam(2 * t - 1, 23.2 + 11.4 * row) + Z * 2, (1.1, 0.61), dentin, 32)
for j in (-2, 2, 6):
    for a in (-1, 1):
        line(
            [
                seam((j - a * 0.48) / 9, 20.6) + Z * 3,
                seam(j / 9, 29) + Z * 7.6,
                seam((j + a * 0.48) / 9, 38) + Z * 2,
            ],
            0.62,
            brass,
            13,
        )


def jaw(u, v):
    y, rx, r, d = rows(
        [
            (26, 33, 37, 4),
            (33, 32, 36, 5),
            (41, 26, 33, 6),
            (51, 19, 24, 8),
            (57, 10, 14, 13),
            (58, 0.2, 0.2, 14),
        ],
        v,
    )
    return head(rx * sin(u * tau), y - 6 * sin(u * tau) ** 2, r * cos(u * tau) + d)


grid(
    "Canticle", jaw, 41, 21, panel, lambda u, v: (516 + 12 * sin(tau * u), 187 + 12 * v)
)
b.bone = "Head"
orb(head(0, 22, 1), 32, 34, 36, velvet, 30)
b.bone = "Spine"
neck = curve([(546, 335, 61), (539, 263, 78), (526, 199, 101), (510, 153, 122)])
baton(
    neck,
    lambda t, v: 34 - 12 * sin(pi * t) + 4 * sin(v * tau * 7 - t * 2),
    lambda t, v: (534 + 9.4 * cos(v * tau), 281 - 66 * t),
    24,
    32,
)
for i in (-1, 1):
    line(
        [head(i * 26, 26, -17), (536 + i * 21, 244, 87), (548 + i * 4, 297, 103)],
        (4.5, 2.8),
        dentin,
        17,
        8,
    )
# The sternum carries an ivory process that hangs free below the ribs.
spine = curve([(551, 286, 135), (558, 365, 158), (563, 433, 149), (565, 546, 136)])
line(spine, lambda t: 3 + 9 * (1 - t) + 1.77 * cos(16 * pi * t), ivory, 63, 16)
for s in (-1, 1):
    for j in range(10):
        p = spine(0.035 + j * 0.061)
        width = 84 + 13 * sin(j * 0.48) - 1.26 * j
        y = p.y
        rs = curve(
            [
                p + V((6 * s, 0, 0)),
                (p.x + s * 31, y + j * 3.1, 158 - j * 0.94),
                (p.x + s * (width - 17), y + 3 + j * 6.7, 111),
                (p.x + s * width, y + 1 + j * 4.4, 49),
                (537 + width * s, y - j * 2, 3),
                (531 + s * 21, y - 9, -41),
            ]
        )
        line(
            rs,
            lambda t: (6.4 + 2.7 * cos(2 * pi * t) - 0.19 * j + 1.11 * sin(3 * t * pi)),
            ivory,
            25,
            11,
        )
        orb(p + V((9 * s, 0, 2)), 7.4, 7.3, 7.9, pearl, 11)
    for j in range(6):
        p = spine(0.649 + j * 0.061)
        line([p, p + V((8 * s, -1, 1)), p + V((11 * s, -4, 4))], (3, 0.4), ivory, 7)
# Inverted reliquary supporting both lungs. Alternate plain and pierced
# finials, with clover braces under the iron and points down to the cross.
b.bone = "Halo"


def wheel(a, r=354, z=-208):
    return V((512 + 1.108 * r * sin(a), 370 - r * cos(a), z))


for r, z, w, m in [
    (354, -210, 11, iron),
    (361, -192, 3.6, coal),
    (346, -192, 2, brass),
    (354, -220, 4.8, brass),
]:
    hoop(lambda t: wheel(t * tau, r, z), w, m, 99, 10)
for j in range(28):
    a = tau * j / 28
    k = wheel(a)
    length = 148 if j == 14 else 41 + 32 * (j % 2)
    p = k + D * length
    line(
        [k - D * 19, k + D * 22, p],
        lambda t: 8.3 * (1 - t**2) + 1.24 * sin(t * 31),
        iron,
        14,
        8,
    )
    orb(k + Z * 11, 8.1, 9.2, 8.1, brass, 10)
    for s in (-1, 1):
        line(
            [
                k + D * (length * 0.58),
                k + D * 14 + X * (s * 13),
                wheel(a + s * pi / 28),
            ],
            (3.8, 3),
            iron,
            10,
        )
        line([k, k - D * 14, k - D * 21 + X * s * 6], (4.1, 0.4), coal, 7)
for d in (-42, 21):
    line([(339, 168 + d, -197), (512, 166 + d, -192), (688, 168 + d, -197)], 8, iron)
    for i in (-1, 1):
        orb((512 + i * 96, 166 + d, -192), 14, 18, 14, brass)
for s in (-1, 1):
    k = "." + str(s)
    pivot = V((512 + s * 145, 318, -183))
    line(
        [pivot - D * 19, pivot + V((s * 23, 49, -67)), wheel(s * pi * 0.64)],
        13,
        iron,
        16,
        10,
    )
    for i in (0, 1):
        edge = -0.112 + i * 2.179
        side = V((s * cos(edge), sin(edge), 0))
        axis = V((s * sin(edge), -cos(edge), 0))
        b.bone = ("Bellows" if i else "Lung") + k

        def fin(t, u=0, d=0):
            return pivot + axis * (t * 233) + side * u + Z * d

        for r, m in [(27, coal), (18, iron)]:
            line(lambda t: fin(t), r, m, 3, 10)
        for d in (-1, 1):
            for u in (-1, 1):
                line(
                    [fin(0.009, 20 * u, d * 19), fin(0.992, 20 * u, d * 19)],
                    3.8,
                    brass,
                    5,
                )
                line(
                    [fin(0.079, 14 * u, d * 24), fin(0.936, 14 * u, d * 24)],
                    1.8,
                    gold,
                    5,
                )
            for j in range(9):
                p = fin(0.117 + j * 0.1, 0, d * 28)
                line(
                    [p - D * 7, p + side * 7, p + D * 7, p - side * 7, p - D * 7],
                    1.5,
                    brass,
                    10,
                )
            for t in (0.02, 0.96):
                orb(fin(t, 0, d * 22), 11, 10, 9, brass)
                orb(fin(t, 0, d * 30), 5, 6, 7, gold)
        orb(fin(0.967), 26, 28, 29, coal, 14)
    b.bone = "Bellows" + k

    def pleat(u, t, d):
        a = -0.112 + u * 2.179
        fold = cos(13 * tau * u)
        r = 42 + t * (169 + 13 * fold)
        return pivot + V(
            (s * sin(a) * r, -cos(a) * r, d * (18 + 13 * t + fold * (3 + 15 * t)))
        )

    def tex(u, t):
        v = pleat(0.04 + 0.9 * u, 0.24 + 0.68 * t, 1)
        return v.x, v.y

    for d in (-1, 1):
        grid(
            "Bellows",
            lambda t, u: pleat(u, t, d),
            9,
            104,
            panel,
            lambda t, u: tex(u, t),
        )
        for j in range(14):
            line(lambda t: pleat(j / 13, t, d), lambda t: 1.3 + 1.03 * t, red, 12)
            line(lambda t: pleat(j / 13, t, d) + Z * (d * 1.49), 0.64, brass, 9)
        line(lambda u: pleat(u, 1, d), 3, wine, 104)
    grid("Damask", lambda t, u: pleat(u, 1, 2 * t - 1), 5, 104, wine)
    orb(pivot, 44, 49, 47, iron, 21)
    orb(pivot + Z * 37, 35, 35, 14, brass, 16)
    orb(pivot + Z * 48, 21, 21, 9, coal, 14)
# Rear suspension. A pierced vesica and lancet windows mark the silent
# gallery from the back. Four stays connect it to the outer iron ring.
b.bone = "Halo"


def tracery(t):
    a = tau * t
    return V((512 + 73 * sin(a) * (1 - 0.42 * cos(a) ** 2), 369 + 172 * cos(a), -258))


for inset, r, metal in [(1, 5.2, iron), (0.934, 1.68, gold), (0.803, 2.9, brass)]:
    line(lambda t: V((512, 369, -258)).lerp(tracery(t), inset), r, metal, 64, 8)
for s in (-1, 1):
    for up in (1, -1):
        p = wheel(pi * 0.43 * s if up < 0 else pi * 0.727 * s)
        q = tracery(0.28 * s if up < 0 else 0.11 * s)
        line(
            [q, q + V((s * 43, 7 * up, -9)), p.lerp(q, 0.57) - D * 48, p], 5.4, iron, 23
        )
        line(
            [
                q + X * s * 7,
                q + V((s * 43, 6 * up, -16)),
                p.lerp(q, 0.575) - D * 56,
                p - Z * 4,
            ],
            1.6,
            brass,
            23,
        )
        line(
            [
                q,
                q + V((s * 2, 24 * up, -6)),
                q + V((-19 * s, 41 * up, -12)),
                q + V((-42 * s, 27 * up, -13)),
                q + V((-37 * s, 16 * up, -13)),
            ],
            (4.3, 0.1),
            brass,
            18,
        )
line(
    [
        (512, 8, -211),
        (512, 103, -266),
        (512, 365, -266),
        (512, 603, -242),
        (512, 757, -218),
    ],
    6.2,
    iron,
    26,
)
for i in range(15):
    p = (512, 193 + i * 23, -275)
    orb(p, 5.3, 6.2, 4, gold if i % 2 else brass, 9)
for i in range(11):
    a = (0.686 + 0.0628 * i) * pi
    p = wheel(a, 367)
    line(
        [p, p + D * 29, p + D * (66 + 55 * (i % 2))],
        lambda t: 4.3 * (1 - t) + 2.6 * peak(t, 0.43, 0.16),
        iron,
        12,
    )
    orb(p + D * 26, 8.3, 9.4, 9.4, brass)
# Black wool and gold tape. A single fitted panel spans the pelvis,
# with twelve sectors at the hem that can follow the steps in waves.
b.bone = "Train.0"


def drape(a, t):
    x, y, z, w, d = rows(
        [
            (527, 249, 29, 64, 56),
            (527, 286, 17, 133, 69),
            (527, 338, 1, 168, 92),
            (527, 435, -4, 137, 97),
            (520, 519, -14, 122, 104),
            (513, 678, -14, 119, 124),
            (512, 846, -15, 138, 143),
            (512, 996, -31, 152, 151),
            (512, 1131, -49, 184, 179),
            (512, 1255, -74, 206, 206),
            (512, 1347, -87, 251, 246),
            (512, 1412, -91, 321, 289),
            (512, 1453, -96, 426, 367),
            (512, 1462, -99, 478, 411),
        ],
        t,
    )
    a += 0.063 * sin(6 * t) + 0.109 * t**4
    p = (
        sin(23 * a + 2.4 * t)
        + 0.69 * cos(42 * a - 1.4 * t)
        + 0.44 * sin(9 * a + 15 * t)
    )
    f = p * (3 + 6 * t + 13 * t**5)
    return V(
        (
            x + (w + f) * sin(a),
            y + t**8 * (7 * p + 3 * sin(67 * a)),
            z + (d + f) * cos(a),
        )
    )


grid(
    "Train",
    lambda t, v: drape(t * tau, v),
    243,
    74,
    panel,
    lambda u, v: (
        433 + 28 * cos(u * tau * 3) + 21 * sin(u * tau * 7),
        570 + 805 * v + 14 * sin(u * tau),
    ),
)
for s in (-1, 1):

    def stripe(u, v):
        a = s * (0.26 + 0.45 * u + 0.103 * sin(v * 4))
        return drape(a, 0.267 + 0.492 * v) + V((s * 5, 0, 8))

    grid("Breviary", stripe, 22, 40, panel, lambda u, v: (510 + u * 21, 494 + 244 * v))
    for u in (0.01, 0.13, 0.98):
        line(lambda v: stripe(u, v), 1.63, brass, 53)
    for i in range(31):
        line(
            lambda t: stripe(
                0.57 + 0.19 * sin(t * tau), 0.031 + i * 0.03 + 0.011 * cos(t * tau)
            )
            + Z * 2,
            1.14,
            brass,
            12,
        )
    for j in range(3):
        line(
            lambda t: drape(s * t * pi, 0.972 + j * 0.013) + Z * 4,
            1.54,
            iron if j == 0 else satin,
            127,
        )
    b.bone = "Foot." + str(s)
    x = 512 + s * 107
    # Leather soles barely visible as the hem rolls forward.
    profile(
        "Shoe",
        [
            (x, 1333, 3 - s * 57, 19, 22),
            (x, 1396, 6 - s * 57, 29, 29),
            (x, 1443, 41 - s * 57, 36, 81),
            (x, 1479, 52 - s * 57, 43, 110),
            (x, 1490, 52 - s * 57, 41, 109),
            (x, 1490, 52 - s * 57, 0.1, 0.1),
        ],
        skin,
    )
    b.bone = "Train.0"
# Opening around the face follows its slant while the back spreads
# across the shoulder blades. Selvedges hang clear of the clavicles.
b.bone = "Head"


def hood(u, v):
    x, y, d, width, r, cut = rows(
        [
            (493, 47, 101, 3, 4, 0),
            (494, 58, 104, 37, 68, 0),
            (497, 78, 107, 59, 108, 0.07),
            (506, 126, 89, 81, 151, 0.685),
            (512, 168, 74, 96, 155, 0.642),
            (519, 204, 47, 106, 157, 0.561),
            (519, 261, 17, 136, 152, 0.549),
            (516, 302, 12, 179, 156, 0.529),
            (516, 363, 0, 207, 166, 0.485),
        ],
        v,
    )
    a = cut + u * (tau - 2 * cut)
    f = (sin(13 * a - 3 * v) * 6 + cos(21 * a + v) * 4) * v
    return V(
        (
            x + (width + f) * sin(a),
            y + v**2 * (17 * sin(a * 3) + 8 * sin(a * 14) - 27 * cos(a)),
            d + (r + f) * cos(a),
        )
    )


grid(
    "Cowl",
    hood,
    116,
    51,
    panel,
    lambda u, v: (381 + 39 * cos(u * 4 * tau), 841 + 234 * v),
)
for s in (-1, 1):
    e = 0 if s == 1 else 1
    line(lambda t: hood(e, t), 2.4, satin, 56)
    line(lambda t: hood(e + 0.013 * s, t), 0.88, brass, 56)
    b.bone = "Veil." + str(s)

    def veil(u, v):
        p = hood(e + s * 0.206 * u, 0.457 + 0.543 * v)
        p.y += v**1.8 * (279 - 199 * u + 18 * sin(41 * u) + 4 * cos(96 * u))
        p.z += 2.5 + v * 30 * cos(10 * u + v)
        p.x += s * v * 9
        return p

    grid(
        "Scapular",
        veil,
        66,
        39,
        panel,
        lambda u, v: (374 + 45 * sin(tau * u), 898 + 232 * v),
    )
    line(lambda t: veil(t, 0.997), 1.47, satin, 97)
    for i in range(46):
        t = rand(0.018, 0.975)
        p = veil(t, 0.999)
        q = p + D * rand(7, 76) + X * rand(-11, 11)
        line(
            [p, p.lerp(q, 0.7) + X * 3, q],
            (0.962, 0.14),
            brass if i % 6 == 0 else satin,
            6,
        )
    b.bone = "Head"
# A conductor's opposing gestures. Index and thumb open wider on the
# high side while the low hand curls over the congregation.
for s, (sh, el, wr) in arms.items():
    k = "." + str(s)
    shoulder, elbow, wrist = map(V, (sh, el, wr))
    b.bone = "Arm" + k
    path = curve([shoulder, shoulder.lerp(elbow, 0.49) + D * 21, elbow])
    baton(
        path,
        lambda t, v: 52 + 19 * t + 7 * sin(v * tau * 11 + 2 * t),
        lambda t, v: (412 + 29 * cos(v * tau * 2), 566 + 128 * t),
        35,
        56,
    )
    b.bone = "Sleeve" + k

    def hanging(u, t):
        a = u * tau
        r = 84 - 35 * sin(2 * t) + 7 * sin(a * 13 + 4 * t) + 6 * sin(a * 7 - t)
        return elbow + V(
            (
                r * sin(a) - 58 * s * t,
                568 * t
                + t**4 * (94 * sin(a * 4) + 36 * cos(12 * a))
                - 33
                + 25 * sin(a),
                r * cos(a) + 11 - 81 * t,
            )
        )

    grid(
        "Sleeve",
        hanging,
        108,
        37,
        panel,
        lambda u, v: (370 + 32 * sin(3 * tau * u), 634 + 347 * v),
    )
    line(lambda t: hanging(t, 0.993), 1.54, satin, 164)
    for j in range(61):
        p = hanging(rand(0.01, 0.99), 0.998)
        q = p + D * rand(21, 63) + X * rand(-9, 11)
        line([p, p.lerp(q, 0.7) + X * 6, q], (0.98, 0.09), satin, 7)
    b.bone = "Forearm" + k
    path = curve([elbow, elbow.lerp(wrist, 0.43) + X * 6, wrist])
    baton(
        path,
        lambda t, v: 20
        + 17 * (1 - t) ** 2
        + 3.3 * sin(t * 6)
        + 2.3 * sin(7 * v * tau + t * 2),
        lambda t, v: (902 + 8 * sin(tau * v), 277 - 66 * t),
        27,
        30,
    )
    for j in range(5):
        line(
            lambda t: path(t)
            + Z * (16 - abs(j - 2) * 2 + 12 * (1 - t) ** 2)
            + X * ((j - 2) * 6),
            lambda t: 1.63 * sin(pi * t),
            satin,
            19,
        )
    b.bone = "Hand" + k
    knuckle = V((394, 419, 331) if s < 0 else (901, 171, 185))
    U = (knuckle - wrist).normalized()
    W = U.cross(Z).normalized()

    def hand(t):
        return wrist.lerp(knuckle, t) + Z * (5 * sin(pi * t))

    def palm(t, v):
        a = tau * v
        return (
            hand(t)
            + W * (15.5 + 11.2 * t + 2 * cos(2 * pi * t)) * sin(a)
            + Z * (14.7 + 0.84 * cos(a * 4) - 2 * t + 1.2 * cos(3 * pi * t)) * cos(a)
        )

    grid("Palm", palm, 23, 29, skin)
    orb(wrist, 17.8, 17.8, 17, skin, 18)
    for turn in range(4):
        axis = turn * 1.571
        n = Z * cos(axis) + W * sin(axis)
        line(
            [wrist - U * 10 + n * 15, wrist + n * 17.6, wrist + U * 12 + n * 14],
            (1.5, 0.48),
            skin,
            10,
        )
    for j in range(3):
        line(lambda t: palm(0.117 + 0.041 * j, t), 1.28, satin, 25)
    for j in range(-2, 3):
        line(
            lambda t: palm(t, j * 0.071) + Z * 0.56,
            lambda t: 1.9 * sin(pi * t),
            satin,
            17,
        )

    orb(knuckle, 18, 19, 14, skin, 16)
    b.bone = "Fingers" + k
    tips = (
        [
            (428, 469, 341),
            (457, 463, 348),
            (455, 443, 354),
            (471, 426, 349),
            (430, 408, 346),
        ]
        if s < 0
        else [
            (851, 198, 205),
            (832, 167, 203),
            (825, 133, 212),
            (851, 93, 188),
            (895, 115, 197),
        ]
    )
    for j, p in enumerate(tips):
        a = knuckle - W * (j - 2) * 11 * s
        end = V(p)
        t = end - a
        m1 = a + t * 0.366 + V((6 * s, -9, 9))
        m2 = a + t * 0.76 + V((2 * s, 5 * s, 7))
        line(
            [a - U * 14, a, m1, m2, end],
            lambda t: (8.6 - 4.1 * t + 0.7 * sin(t * 27)),
            skin,
            21,
            10,
        )
        for r, c in [(8.6, a), (6.8, m1), (5.2, m2)]:
            orb(c, r, r * 0.86, r, skin, 10)
        line(
            [m2.lerp(end, 0.43) + Z * 4, end + Z * 3.8, end + t * 0.131 + Z * 1.8],
            (4.3, 0.31),
            nail,
            8,
        )
        if j in (1, 3):
            d = (m1 - a).normalized()
            center = a.lerp(m1, 0.548)
            line([center - d * 4, center + d * 4], 9.4, brass, 4, 14)
            orb(center + Z * 8.1, 8.6, 8.6, 4.3, gold, 12)
            orb(center + Z * 12, 4.6, 4.6, 3.1, wine, 12)
# The air travels as a pair of passing antiphons. Their irregular silver
# loops read edge-on and off axis even when played from behind the cantor.
for i in (0, 1):
    b.bone = f"Pulse.{i}"

    def note(a, r, w=0):
        return V(pulse) + V((r * cos(a), r * sin(a), w))

    for j in range(5):

        def path(t):
            a = t * tau + 0.51 * j
            return note(
                a,
                225 + 43 * cos(3 * a + j) + 9 * sin(7 * a + i * 2),
                29 * sin(4 * a + 2 * j) + 21 * (j - 2),
            )

        line(
            path, lambda t: 2 + 1.9 * cos(t * tau * 3), breath if j < 4 else hymn, 94, 6
        )
        for k in range(12):
            p = path((k + 0.5) / 12)
            orb(p, 4, 4, 4, hymn, 7)
    for j in range(9):
        a = tau * j / 9
        for s in (-1, 1):
            line(
                lambda t: note(
                    a + s * (0.418 * t), 17 + 183 * t, 123 - 107 * t + 39 * cos(10 * t)
                ),
                lambda t: 7 * sin(pi * t) ** 0.4,
                breath if j % 2 else hymn,
                23,
            )
        line(
            [note(a, 240), note(a + 0.048, 256, -26), note(a + 0.092, 280, -89)],
            (3, 0.03),
            hymn,
            7,
        )
finish(body, rig, None)
groups = body.vertex_groups


def weigh(v, label, parts):
    groups[label].remove([v.index])
    for name, amount in parts:
        if amount > 1e-6:
            group = groups.get(name) or groups.new(name=name)
            group.add([v.index], amount, "REPLACE")


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    x, y, d = (v.co.x * S + 512, 1490 - v.co.z * S, -v.co.y * S)
    if label == "Train.0":
        f = (atan2(x - 512, d + 83) % tau) * 12 / tau
        i = int(f)
        h = max(0, min(1, (y - 479) / 690))
        weigh(
            v,
            label,
            [
                ("Spine", 1 - h),
                (f"Train.{i}", h * (1 - f + i)),
                (f"Train.{(i+1)%12}", h * (f - i)),
            ],
        )
    elif label.startswith("Bellows."):
        s = int(label.split(".")[1])
        a = atan2(s * (x - 512) - 145, 318 - y)
        r = min(1, max(0, (a + 0.112) / 2.179))
        weigh(v, label, [("Lung." + str(s), 1 - r), (label, r)])
    elif label.startswith("Veil."):
        h = max(0, min(1, (y - 144) / 218))
        weigh(v, label, [("Head", 1 - h), (label, h)])
counts = dict(Idle=112, Move=50, Attack=98, Hit=22, Victory=94, Yield=76)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    idle = float(name == "Idle")
    air = idle * sin(p)
    listen = beat("Idle", 0.115, 0.356, 0.487, 0.766)
    move = float(name == "Move")
    step = move * sin(p)
    sway = move * cos(p)
    prepare = beat("Attack", 0.03, 0.234, 0.246, 0.317)
    first = beat("Attack", 0.235, 0.313, 0.384, 0.479)
    inhale = beat("Attack", 0.37, 0.456, 0.47, 0.54)
    last = beat("Attack", 0.456, 0.524, 0.637, 0.823)
    shiver = beat("Attack", 0.626, 0.735, 0.841, 0.987)
    pain = beat("Hit", 0, 0.223, 0.284, 0.76)
    gasp = beat("Hit", 0.16, 0.49, 0.584, 0.993)
    lift = beat("Victory", 0.024, 0.248, 0.622, 0.996)
    chorale = beat("Victory", 0.211, 0.418, 0.555, 0.713)
    rest = beat("Victory", 0.512, 0.736, 0.793, 0.973)
    bend = beat("Yield", 0.022, 0.37, 0.513, 0.923)
    bow = beat("Yield", 0.314, 0.977)
    shift = V(
        (
            0.011 * air
            + 0.051 * sway
            + 0.068 * first
            - 0.031 * last
            - 0.022 * pain
            + 0.018 * bow,
            -0.036 * move - 0.037 * first - 0.114 * last + 0.079 * pain + 0.047 * bow,
            -0.021 * step**2
            - 0.034 * first
            + 0.012 * inhale
            - 0.057 * last
            - 0.043 * gasp
            - 0.044 * rest
            - 0.351 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.019 * air
        + 0.079 * move
        - 0.156 * prepare
        + 0.154 * first
        - 0.125 * inhale
        + 0.299 * last
        - 0.25 * pain
        + 0.157 * gasp
        - 0.113 * lift
        + 0.151 * rest
        - 0.103 * bend
        + 0.817 * bow
    )
    spine = (
        Q(
            Z,
            0.158 * step
            + 0.098 * listen
            - 0.235 * prepare
            + 0.216 * first
            + 0.092 * inhale
            - 0.116 * last
            + 0.102 * shiver
            - 0.224 * pain
            + 0.218 * lift
            - 0.168 * chorale
            - 0.152 * bow,
        )
        @ Q(X, pitch)
        @ Q(
            Y,
            0.037 * sway
            - 0.061 * first
            + 0.11 * last
            - 0.118 * pain
            + 0.16 * bend
            - 0.08 * bow,
        )
    )
    key("Spine", spine)
    high = (
        0.092 * air
        - 0.176 * listen
        - 0.054 * sway
        - 0.224 * prepare
        + 0.111 * first
        - 0.222 * inhale
        - 0.04 * last
        + 0.168 * shiver
        + 0.22 * pain
        - 0.236 * lift
        + 0.131 * rest
        - 0.227 * bend
        + 0.103 * bow
    )
    key(
        "Head",
        Q(
            Z,
            -0.306 * listen
            - 0.174 * step
            + 0.161 * prepare
            - 0.252 * first
            + 0.188 * last
            + 0.262 * pain
            - 0.373 * lift
            + 0.192 * chorale
            + 0.146 * bow,
        )
        @ Q(X, high)
        @ Q(
            Y,
            0.107 * air
            + 0.23 * listen
            + 0.111 * step
            - 0.115 * last
            + 0.131 * gasp
            + 0.161 * lift
            - 0.21 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.043 * (air + idle)
            - 0.046 * move
            - 0.213 * prepare
            - 0.451 * first
            - 0.241 * inhale
            - 0.617 * last
            - 0.04 * shiver
            - 0.38 * gasp
            - 0.24 * lift
            - 0.41 * chorale
            - 0.27 * bend,
        ),
    )
    key(
        "Halo",
        Q(X, -0.41 * pitch)
        @ Q(
            Z,
            0.153 * air
            - 0.11 * step
            + 0.183 * prepare
            - 0.177 * first
            + 0.248 * last
            + 0.204 * pain
            + 0.164 * lift
            - 0.258 * bow,
        )
        @ Q(
            Y,
            0.056 * air
            + 0.085 * sway
            + 0.129 * first
            - 0.19 * last
            + 0.147 * lift
            - 0.124 * bend,
        ),
    )
    for s in (-1, 1):
        k = "." + str(s)
        sound = first if s < 0 else last
        openlung = (
            0.117 * air
            + 0.112 * step * s
            + 0.137 * prepare
            + 0.109 * inhale
            - 0.662 * sound
            - 0.313 * pain
            - 0.171 * gasp
            + 0.211 * lift
            - 0.162 * chorale
            - 0.43 * bow
        )
        key("Bellows" + k, Q(Y, s * 0.75 * openlung))
        key("Lung" + k, Q(Y, -s * 0.25 * openlung))
        key(
            "Veil" + k,
            Q(
                Y,
                s
                * (
                    0.044 * air
                    + 0.089 * sway
                    + 0.127 * first
                    + 0.195 * last
                    + 0.129 * lift
                    + 0.131 * bow
                ),
            )
            @ Q(X, -high * 0.73 + 0.132 * move - 0.092 * last + 0.171 * gasp),
        )
        up = Q(
            X,
            0.038 * air
            + s * 0.242 * step
            - 0.29 * prepare
            - 0.31 * first
            - 0.49 * last
            + 0.27 * pain
            - 0.43 * lift
            + 0.087 * rest
            + 0.223 * bow,
        ) @ Q(
            Y,
            s
            * (
                0.11 * air
                - 0.191 * listen
                + 0.163 * sway
                + 0.477 * prepare
                + 0.153 * inhale
                - 0.381 * sound
                - 0.172 * pain
                + 0.642 * lift
                - 0.174 * rest
                - 0.182 * bow
            ),
        )
        down = Q(
            Z,
            s
            * (
                0.134 * air
                - 0.222 * step
                + 0.411 * prepare
                - 0.322 * sound
                + 0.173 * inhale
                - 0.23 * gasp
                + 0.255 * lift
                - 0.241 * chorale
                - 0.158 * bow
            ),
        ) @ Q(
            X,
            0.113 * air
            + 0.148 * step
            + 0.422 * prepare
            + 0.549 * sound
            - 0.229 * inhale
            - 0.262 * pain
            + 0.129 * lift
            + 0.267 * rest
            + 0.884 * bow,
        )
        key("Arm" + k, up)
        key("Forearm" + k, down)
        key(
            "Hand" + k,
            Q(
                Y,
                s
                * (
                    0.158 * air
                    + 0.194 * step
                    + 0.446 * listen
                    - 0.296 * prepare
                    + 0.36 * sound
                    - 0.34 * pain
                    + 0.314 * chorale
                    - 0.466 * bow
                ),
            )
            @ Q(
                X,
                0.181 * air
                + 0.197 * step
                - 0.293 * prepare
                + 0.436 * sound
                + 0.277 * lift
                + 0.151 * rest
                + 0.31 * bow,
            ),
        )
        key(
            "Fingers" + k,
            Q(
                Z,
                s
                * (
                    0.162 * air
                    + 0.148 * sway
                    + 0.25 * listen
                    + 0.318 * prepare
                    - 0.44 * sound
                    + 0.34 * gasp
                    + 0.31 * chorale
                    + 0.44 * bow
                ),
            ),
        )
        key(
            "Sleeve" + k,
            (spine @ up).inverted()
            @ Q(
                X,
                0.04 * air
                + 0.161 * s * step
                - 0.19 * prepare
                + 0.238 * sound
                - 0.126 * pain
                + 0.236 * lift
                + 0.731 * bow,
            )
            @ Q(Y, s * (0.041 * step + 0.134 * last + 0.161 * lift - 0.094 * bow)),
        )
        rise = max(0, s * sway)
        key(
            "Foot" + k,
            Q(),
            V((0, -s * 0.147 * step - 0.042 * first - 0.095 * last, 0.069 * rise))
            - shift,
        )
    for j in range(12):
        a = tau * j / 12
        wave = idle * sin(a + p) + move * sin(2 * a + p)
        lateral = (
            0.021 * wave
            + 0.046 * step
            + 0.034 * first
            - 0.046 * last
            - 0.022 * pain
            + 0.033 * lift
        )
        tail = (
            0.021 * wave
            - 0.119 * step * sin(a)
            - 0.071 * first
            + 0.043 * shiver
            + 0.118 * bow
        )
        key(
            f"Train.{j}",
            Q(
                Z,
                0.024 * wave + 0.065 * first - 0.12 * last + 0.117 * lift - 0.076 * bow,
            ),
            V(
                (
                    lateral,
                    tail,
                    0.018 * move * (1 + cos(a + p)) + 0.022 * last * (1 + cos(a)),
                )
            )
            - shift,
        )

    def ramp(a, b):
        h = min(1, max(0, (f - a) / (b - a)))
        return h * h * (3 - 2 * h) if name == "Attack" else 0

    for i, target in enumerate((39, 59)):
        bone = f"Pulse.{i}"
        travel = ramp(target - 12, target) - ramp(target + 10, target + 24)
        intensity = (ramp(target - 13, target - 1) - ramp(target, target + 7)) * (
            0.933 + i * 0.067
        )
        center = V((0, -0.391, 1.45)).lerp(V((0, -1.37, 0.744)), travel)
        center.y -= 0.17 * (ramp(target, target + 9) - ramp(target + 10, target + 24))
        key(bone, Q(Y, (1 - 2 * i) * pi * 1.74 * travel), center - world(pulse))
        pb = rig.pose.bones[bone]
        pb.scale = (max(0.0001, intensity),) * 3
        pb.keyframe_insert("scale", frame=round(f))


bake(rig, counts.values(), pose)
