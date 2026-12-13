"""Nelle Latchford. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the kettle, ears and torn veil independently.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new(
    "Nelle Latchford", bpy.data.armatures.new("Petitioner for a Kitchen")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Wedding day", bpy.data.meshes.new("Nelle Latchford"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1597)
rand = rng.uniform
panel = paint(
    "Nelle Latchford's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/pelt_court/nelle_latchford.png",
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


coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.083, 0.064, 0.052), 0.59, 0.45)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
S = 548


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1179 - y) / S))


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
            return x / 800, 1 - y / 1200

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
        n = max(3, round(n * 0.779))
        m = max(4, m - 2)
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


ivory = enamel("Bone comb", (0.417, 0.331, 0.261), 0.02, 0.47)
dentin = enamel("Twisted hemp", (0.246, 0.153, 0.097))
velvet = enamel("Velvet fold", (0.009, 0.007, 0.009))
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)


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


D = V((0, 1, 0))
root = (388, 612, 4)
cage = (399, 406, 29)
neck = (383, 233, 53)
ears = {
    -1: ((353, 149, 79), (344, 106, 63), (320, 61, 34), (305, 15, 11)),
    1: ((412, 147, 59), (453, 94, 33), (487, 114, 58), (512, 169, 124)),
}
arms = {
    -1: ((315, 328, 113), (246, 479, 149), (395, 541, 257)),
    1: ((467, 334, 29), (556, 486, 98), (463, 538, 254)),
}
legs = {
    -1: ((349, 604, 39), (327, 844, 116), (338, 1102, 76)),
    1: ((434, 614, -63), (452, 842, 14), (429, 1104, -91)),
}
grip = (436, 593, 301)
pot = (436, 658, 301)
lidpivot = (436, 651, 301)
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (411, 223, 134), "Head")
joint("Breathe", (419, 207, 158), "Head")
joint("Veil", (368, 154, 17), "Head")
joint("Handle", grip)
joint("Kettle", pot, "Handle")
joint("Lid", lidpivot, "Kettle")
joint("Bodice", (403, 431, 72), "Spine")
joint("Skirt", root, "Root")
joint("Train", root, "Root")
for s in (-1, 1):
    k = "." + str(s)
    joint("Ear" + k, ears[s][0], "Head")
    joint("EarTip" + k, ears[s][2], "Ear" + k)
    joint("Lid" + k, (404 + s * 27, 176, 127), "Head")
    joint("Whisker" + k, (421 + s * 12, 219, 153), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Handle")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Panel" + k, root, "Root")
    joint("Wimple" + k, (383 + s * 43, 199, 31), "Head")
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.006, 0.002, 0.001), 0, 0.54)
jet = enamel("Jet bead", (0.008, 0.003, 0.002), 0, 0.279)
fur = enamel("Guard hair", (0.218, 0.113, 0.056))
tips = enamel("Tawny", (0.147, 0.073, 0.032))
under = enamel("Winter coat", (0.342, 0.212, 0.124))
satin = enamel("Cream", (0.421, 0.284, 0.169))
earpink = enamel("Ear", (0.206, 0.066, 0.043))
hair = enamel("Umber", (0.073, 0.036, 0.016))
nose = enamel("Nose", (0.129, 0.048, 0.027), 0, 0.371)
amber = enamel("Hazel", (0.167, 0.058, 0.006), 0, 0.317)
flare = enamel("Reflected hearth", (0.834, 0.629, 0.341), light=0.361)
seam = enamel("Russet", (0.073, 0.017, 0.014))
silk = enamel("Old rose", (0.143, 0.037, 0.026))
hemp = enamel("Cord", (0.153, 0.051, 0.013))
linen = enamel("Weft", (0.276, 0.159, 0.081))
suede = enamel("Suede", (0.113, 0.051, 0.021))
soot = enamel("Hob black", (0.026, 0.016, 0.012), 0.51, 0.481)


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


# Build the portrait around two lateral eyes. The changing width of
# the nasal bridge lets the muzzle advance almost beyond the far eye.
def skull(x, y, d):
    a = 0.437
    return V((384 + x * cos(a) + d * sin(a), y, 71 + d * cos(a) - x * sin(a)))


b.bone = "Spine"


def throat(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (381, 182, 59, 51, 49),
            (377, 211, 53, 47, 52),
            (376, 248, 51, 29, 38),
            (385, 287, 42, 37, 46),
            (397, 319, 43, 73, 66),
            (399, 362, 36, 79, 64),
        ],
        v,
    )
    f = 1.41 * sin(13 * a + 4 * v) + 1.11 * cos(a * 41 - 7 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Collar",
    throat,
    53,
    29,
    panel,
    lambda t, v: (382 + 22 * sin(tau * t), 244 + 68 * v),
)
for j in range(81):
    t = rand(-0.282, 0.282)
    v = rand(0.31, 0.71)
    p = throat(t, v)
    q = throat(t + 0.017, v + 0.103) + Z * 4
    line(
        [p, p.lerp(q, 0.517) + Z * 3, q + D * 3],
        (rand(0.39, 1.09), 0.079),
        [fur, under, tips][j % 3],
        7,
        4,
    )
b.bone = "Head"


def visage(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (129, -6, 0.01, 0.01),
            (133, -7, 21, 23),
            (141, -6, 39, 42),
            (159, 2, 49, 52),
            (175, 8, 48, 53),
            (189, 11, 48, 54),
            (202, 17, 46, 56),
            (213, 26, 42, 58),
            (222, 34, 36, 51),
            (231, 41, 28, 38),
            (239, 44, 19, 27),
            (241, 46, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    u = abs(x)
    brow = 6.93 * peak(u, 27, 13) * peak(y, 164, 7)
    socket = -10 * peak(u, 27, 11) * peak(y, 176, 8)
    cheek = 5.81 * peak(u, 33, 12) * peak(y, 191, 7)
    bridge = 11 * peak(u, 3, 11) * peak(y, 198, 14)
    pads = 6.29 * peak(u, 13, 9) * peak(y, 216, 7)
    d += h * cos(a) + max(0, cos(a)) ** 0.43 * (brow + socket + cheek + bridge + pads)
    return skull(x, y, d)


def coat(t, v):
    a = t * tau
    x = 401 + 10 * sin(a) + 2 * sin(7 * a + 13 * v)
    y = 143 + 59 * v + 4 * cos(11 * a - 9 * v)
    return (x, y)


grid("Petitioner", visage, 121, 84, panel, coat)
for s in (-1, 1):
    k = "." + str(s)

    def orbit(t, v):
        u = t * 2 - 1
        return skull(
            s * (28 + 10.61 * u),
            176 - 1.46 * u + (v - 0.5) * 15.71 * sin(t * pi) ** 0.657,
            51 - 8.71 * u - 8.16 * u * u,
        )

    grid("Eye", orbit, 31, 17, jet)

    def iris(t, v):
        x = 7.41 * v * sin(t * tau)
        y = 7.37 * v * cos(t * tau)
        return skull(s * (27.73 + x), 175.41 + y, 54.41 - 0.781 * x - 3.031 * v * v)

    grid("Honey", iris, 41, 11, amber)
    for j in range(19):
        a = j / 19
        line(
            lambda t: iris(a, 0.66 + 0.29 * t) + Z * 0.14,
            (0.487, 0.089),
            hair if j % 2 else tips,
            6,
            4,
        )
    grid("Pupil", lambda t, v: iris(t, v * 0.713) + Z * 0.41, 29, 11, jet)
    orb(iris(0.846, 0.439) + Z * 0.89, 0.791, 0.87, 0.713, flare, 12)
    orb(iris(0.193, 0.341) + Z * 0.69, 0.61, 0.61, 0.74, satin, 8)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid" + k

        def lid(t, v):
            q = orbit(t, j)
            return q + V(
                (
                    s * v * 3.61 * (2 * t - 1),
                    (2 * j - 1) * v * 8.56,
                    1.46 - 8.51 * v + 3.71 * sin(pi * v),
                )
            )

        grid(
            "Eye ring",
            lid,
            27,
            9,
            panel,
            lambda t, v: (369 + 13 * t, 164 + 29 * j - 4 * v),
        )
        line(
            lambda t: lid(t, 0),
            lambda t: (1.37 - 0.47 * j) * sin(pi * t) ** 0.396,
            black,
            26,
        )
        line(lambda t: lid(t, 0.571), lambda t: 1.17 * sin(pi * t) ** 0.571, under, 26)
        if not j:
            for i in range(16):
                t = i / 16
                p = lid(t, 0.019)
                line(
                    [p, p - D * 2 + X * s, p - X * s * 2 - D * 4 + Z * 2],
                    (0.689, 0.044),
                    hair,
                    7,
                    4,
                )
    b.bone = "Head"
    for i in range(86):
        u = rand(0.146, 0.36) * s
        v = rand(0.323, 0.827)
        p = visage(u, v)
        q = visage(u + s * 0.034, v + 0.043)
        line(
            [p, p.lerp(q, 0.471) + X * s * 1.68, q + X * s * 2],
            (rand(0.24, 0.731), 0.08),
            [hair, tips, fur, under][i % 4],
            7,
            4,
        )
    for i in range(21):
        p = skull(s * rand(14, 34), rand(163, 167), rand(37, 51))
        q = skull(s * rand(31, 46), rand(156, 163), rand(26, 42))
        line(
            [p, p.lerp(q, 0.513) - D * 3, q],
            (0.571, 0.064),
            under if i % 3 else satin,
            8,
            4,
        )
# A dark double groove under the nose continues between the two
# cushions of the lip. Whiskers follow the breath in loose fans.
b.bone = "Breathe"
for s in (-1, 1):
    k = "." + str(s)

    def cushion(t, v):
        a = tau * t
        h = sin(pi * v)
        x = s * (10.63 + 12.41 * sin(a) * h)
        y = 218.46 - 12.86 * cos(pi * v)
        d = 79 + 14.21 * h * cos(a)
        return skull(x, y, d)

    grid(
        "Lip",
        cushion,
        29,
        19,
        panel,
        lambda t, v: (423 + s * (9 + 5 * sin(tau * t)), 211 + 13 * v),
    )
    for j in range(43):
        u = rand(-0.137, 0.233)
        v = rand(0.203, 0.714)
        p = cushion(u, v)
        q = cushion(u + 0.076, v + 0.086)
        line(
            [p, p.lerp(q, 0.513) + Z * 2, q + X * s * 3],
            (0.61, 0.039),
            satin if j % 4 else under,
            5,
            4,
        )
    b.bone = "Whisker" + k
    for j in range(15):
        p = cushion(rand(0.033, 0.158), rand(0.241, 0.589))
        q = p + V((rand(29, 73) * s, rand(-24, 46), rand(-16, 27)))
        path = curve(
            [p, p.lerp(q, 0.34) - D * 9 + Z * 6, p.lerp(q, 0.71) - D * 7 + Z * 7, q]
        )
        line(path, (rand(0.19, 0.413), 0.044), satin if j % 3 == 2 else hair, 16, 4)
    b.bone = "Breathe"
    line(
        [skull(s * 12, 204, 86), skull(s * 8, 208, 91), skull(0, 211, 94)],
        (2.39, 1.97),
        nose,
        14,
    )
    line(
        [skull(s * 11, 204, 88), skull(s * 8, 207, 94), skull(s, 211, 96)],
        (1.26, 0.73),
        black,
        11,
    )
    line(
        [skull(s * 13, 203, 84), skull(s * 7, 205, 91), skull(0, 207, 93)],
        (1.31, 1.17),
        under,
        12,
    )
b.bone = "Breathe"
line([skull(0, 210, 95), skull(0, 217, 92), skull(0, 225, 89)], (1.79, 0.741), hair, 14)
b.bone = "Jaw"
for s in (-1, 1):
    line(
        [skull(0, 224, 89), skull(s * 8, 230, 86), skull(s * 19, 227, 79)],
        (1.19, 0.51),
        hair,
        13,
    )
    for j in range(14):
        p = skull(s * rand(0, 13), rand(229, 232), rand(71, 82))
        line([p, p + D * 7 - Z * 6], (0.61, 0.047), satin if j % 2 else under, 5)
# The right pinna breaks at two thirds length. Transport an oval
# through the bend and fold both long edges over the recessed bowl.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Ear" + k
    path = curve(ears[s])

    def blade(t, v):
        a = tau * t
        tangent = (path(min(1, v + 0.003)) - path(max(0, v - 0.003))).normalized()
        side = Z.cross(tangent).normalized()
        out = tangent.cross(side)
        width = rows([(10,), (16,), (18,), (22,), (23,), (18,), (12,), (0,)], v)[0]
        if s > 0:
            width *= 0.83
        bowl = (0.14 + 0.86 * sin(pi * v) ** 0.56) * cos(a)
        depth = 8.11 * bowl + 3.11 * abs(sin(a)) - 14 * max(0, bowl) ** 4
        return path(v) + side * (width * sin(a)) + out * depth

    def texture(t, v):
        p = blade(t, v)
        return (p.x, p.y) if s < 0 else (454 + 41 * (v - 0.43), 99 + 7 * sin(tau * t))

    grid("Pinna", blade, 36, 47, panel, texture)
    for j in (-1, 1):
        for i in range(3):
            a = j * (0.161 + i * 0.029)
            line(
                lambda t: blade(a, t),
                lambda t: (1.91 - 0.27 * i) * sin(t * pi) ** 0.47,
                under if i == 0 else (hair if i == 2 else tips),
                27,
            )
        for i in range(43):
            v = rand(0.083, 0.97)
            p = blade(j * rand(0.109, 0.246), v)
            q = blade(j * 0.226, min(0.997, v + 0.076))
            line(
                [p, q + X * j * 1.91 + Z * 1.46],
                (rand(0.74, 1.49), 0.03),
                under if i % 3 else fur,
                5,
                4,
            )
# The stays narrow at the natural waist. Paired eyelets anchor each
# turn of an unbroken lace. The apron is cut away at the forward foot.
b.bone = "Spine"


def gown(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (391, 289, 49, 48, 46),
            (391, 306, 46, 78, 56),
            (393, 327, 41, 91, 76),
            (397, 359, 34, 99, 83),
            (398, 389, 27, 91, 79),
            (399, 429, 23, 79, 68),
            (398, 471, 16, 87, 76),
            (396, 513, 7, 96, 87),
        ],
        v,
    )
    f = 2.11 * cos(a * 16 - 9 * v) + 1.89 * sin(a * 26 + 4 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Dress",
    gown,
    67,
    33,
    panel,
    lambda t, v: (375 + 16 * sin(3 * tau * t), 351 + 53 * v),
)
for j in range(3):
    line(lambda t: gown(t, 0.677 + j * 0.017), 2.67, seam if j != 1 else silk, 58)
b.bone = "Bodice"


def lacing(t, v):
    return gown((t * 2 - 1) * (0.052 - 0.022 * v), 0.287 + 0.43 * v) + Z * 11


grid("Stays", lacing, 19, 22, panel, lambda t, v: (411 + 7 * t, 353 + 61 * v))
for s in (0, 1):
    line(lambda t: lacing(s, t), 2.93, hemp, 21)
    for j in range(7):
        p = lacing(s, j / 7)
        braid(p, 3.31, 3.67, 1.36, brass, 12)
        q = lacing(1 - s, (j + 1) / 7)
        line([p, p.lerp(q, 0.471) + Z * (3 + 2 * s), q], 1.39, hemp, 9)


def band(t, v):
    return gown((t * 2 - 1) * 0.196, 0.187 + 0.081 * v) + Z * 6


grid("Low square neck", band, 41, 9, panel, lambda t, v: (379 + 69 * t, 319 + 14 * v))
for j in (0, 1):
    line(lambda t: band(t, j), 1.31, brass, 41)
b.bone = "Skirt"


def dress(t, v):
    a = t * tau
    r = (
        81
        + 91 * v
        + 37 * v * v
        + 11 * cos(17 * a + 4 * v)
        + 5 * sin(41 * a - 6 * v)
        + 3 * sin(61 * a + 4 * v)
    )
    h = (
        429
        + v * 647
        + v**5 * (17 * sin(9 * a) + 7 * cos(46 * a) + 8 * sin(a * 33) - 41 * cos(a))
    )
    return V((402 + r * sin(a) - 43 * v, h, 16 - 53 * v + (r + 16 * v) * cos(a)))


grid(
    "Gathered silk",
    dress,
    137,
    47,
    panel,
    lambda t, v: (330 + 33 * sin(tau * t * 6), 531 + 452 * v),
)
for j in range(61):
    t = j / 61
    p = dress(t, 0.966)
    q = dress(t, 1)
    line([p, q, q + D * rand(2, 19) + X * 4], (4.77, 0.11), seam if j % 3 else silk, 6)
for s in (-1, 1):
    b.bone = "Panel." + str(s)

    def overskirt(t, v):
        u = (t * 0.39 + 0.019) * s
        f = v * (0.798 + 0.052 * cos(t * 7) + 0.054 * sin(t * 14) + 0.017 * sin(t * 41))
        if s < 0:
            f += v * (0.023 - 0.143 * peak(t, 0, 0.223))
        return dress(u, f) + V(
            (s * (16 + 7 * sin(29 * t + 4 * v)), 13, 13 * cos(t * pi))
        )

    grid(
        "Apron",
        overskirt,
        78,
        37,
        panel,
        lambda t, v: (312 + 31 * sin(7 * tau * t), 529 + 436 * v),
    )
    for i in range(27):
        p = overskirt(i / 27, 0.957)
        q = overskirt(i / 27, 1)
        line([p, q, q + D * rand(4, 21)], (6.11, 0.11), silk if i % 3 else seam, 7)
b.bone = "Train"


def train(t, v):
    a = 0.836 + 4.661 * t
    r = 113 + 93 * v + 72 * v**3 + 16 * cos(a * 16 + 9 * v) + 6 * sin(a * 27 - 9 * v)
    y = 596 + v * (469 + 19 * cos(a * 5) + 13 * sin(a * 33) + 9 * cos(a * 12))
    return V((383 - r * sin(a) - 51 * v, y, -34 + r * cos(a)))


grid(
    "Train",
    train,
    97,
    31,
    panel,
    lambda t, v: (351 + 19 * sin(4 * tau * t), 783 + 197 * v),
)
for j in range(36):
    p = train(j / 36, 0.913)
    q = train(j / 36, 1)
    line([p, q, q + D * rand(7, 23) - X * 18], (7.31, 0.14), silk if j % 3 else seam, 7)
b.bone = "Veil"


def linenfall(t, v):
    u = t * 2 - 1
    x, y, d, r = rows(
        [
            (378, 131, 36, 16),
            (374, 147, 21, 46),
            (372, 181, -7, 58),
            (371, 233, -28, 68),
            (366, 296, -43, 91),
            (364, 373, -61, 103),
            (366, 487, -83, 119),
            (339, 641, -107, 127),
        ],
        v,
    )
    return V(
        (
            x + u * r,
            y + v**6 * (63 * sin(11 * t) + 14 * cos(37 * t) + 9 * sin(96 * t)),
            d + u * u * 38 + 7 * cos(t * 41 + v * 9) + 4 * sin(t * 73 - 4 * v),
        )
    )


grid(
    "Veil",
    linenfall,
    51,
    41,
    panel,
    lambda t, v: (319 + 16 * sin(t * 21), 238 + 68 * v),
)
for i in range(41):
    p = linenfall(i / 41, 0.943)
    q = linenfall(i / 41, 1)
    line(
        [p, q, q + D * rand(7, 31) + X * 4], (5.31, 0.12), linen if i % 3 else suede, 7
    )
for s in (-1, 1):
    b.bone = "Wimple." + str(s)

    def lace(t, v):
        p = curve(
            [
                (381 + s * 24, 141, 57),
                (383 + s * 51, 164, 67),
                (386 + s * 56, 226, 71),
                (388 + s * 78, 291, 86),
                (397 + s * 91, 372, 99),
            ]
        )
        return p(v) + V(
            (
                s * (11 * cos(t * pi * 3 + v * 6) + 21 * (t - 0.5)),
                t * 23 + v**4 * (18 * sin(t * 9) + 9 * cos(33 * t)),
                (1.21 * v + 0.341) * (48 * t - 36 + 7 * sin(t * 21)),
            )
        )

    grid("Edging", lace, 23, 34, panel, lambda t, v: (306 + 27 * t, 268 + 31 * v))
    for i in (0, 1):
        line(lambda t: lace(i, t), 1.23, linen, 29)
    for i in range(13):
        p = lace(i / 13, 0.93)
        q = lace(i / 13, 1)
        line(
            [p, q, q + D * rand(7, 21) + X * 6],
            (3.71, 0.07),
            suede if i % 2 else linen,
            7,
        )
# Full sleeves are tailored around the elbow. Narrow gauze trimming
# drapes behind the right paw, exposing a longer embroidered cuff.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve(
        [a.lerp(e, -0.213), a, a.lerp(e, 0.497) + X * s * 7, e, e.lerp(w, 0.109)]
    )
    upper = baton(
        path,
        lambda t, v: 38
        + 7 * sin(pi * t)
        + 5 * sin(11 * tau * v + 4 * t)
        + 4.61 * cos(31 * t + 5 * tau * v),
        lambda t, v: (311 + 19 * sin(tau * v), 324 + 104 * t),
        31,
        24,
    )
    for j in range(3):
        line(
            lambda t: upper(0.691 + j * 0.091 + 0.021 * cos(11 * t), t),
            2.91,
            seam if j % 2 else silk,
            27,
        )
    b.bone = "Forearm" + k
    path = curve([e.lerp(w, -0.104), e, e.lerp(w, 0.637), w])
    lower = baton(
        path,
        lambda t, v: 44 - 26 * t + 4 * cos(7 * tau * v + 4 * t),
        lambda t, v: (312 + 13 * sin(v * tau), 442 + 31 * t),
        24,
        23,
    )

    def cuff(t, v):
        p = lower(0.561 + 0.353 * v, t)
        return path(0.561 + 0.353 * v).lerp(p, 1.33 + 0.09 * cos(t * 7 * tau))

    grid(
        "Cuff",
        cuff,
        33,
        14,
        panel,
        lambda t, v: (358 + 14 * sin(t * tau), 494 + 26 * v),
    )
    for j in range(4):
        line(lambda t: cuff(t, 0.147 + 0.251 * j), 1.59, hemp if j % 2 else brass, 33)
    for i in range(13):
        line(
            lambda t: cuff(
                (i + 0.51 + 0.31 * cos(t * tau)) / 13, 0.521 + 0.21 * sin(t * tau)
            ),
            1.36,
            brass,
            17,
        )
    b.bone = "Sleeve" + k

    def fall(t, v):
        a = t * tau
        r = (53 - 21 * v) + 7 * cos(a * 7 + 4 * v)
        h = 227 if s < 0 else 133
        return e + V(
            (
                r * sin(a) - 11 * v,
                -39 + (h + 26 * sin(3 * a) + 14 * cos(a * 21)) * v,
                r * cos(a) - 67 * v,
            )
        )

    grid(
        "Sleeve",
        fall,
        41,
        21,
        panel,
        lambda t, v: (292 + 17 * sin(2 * t * tau), 463 + 136 * v),
    )
    for i in range(19):
        p = fall(i / 19, 0.924)
        q = fall(i / 19, 1)
        line([p, q, q + D * rand(7, 31)], (5.71, 0.04), linen if i % 3 else silk, 6)
    b.bone = "Hand" + k
    m = V((436 + 19 * s, 583, 301))
    path = curve([w - D * 16 - Z * 23, w, m, m + D * 6])
    wrist = baton(
        path,
        lambda t, v: (16.74 + 4.11 * sin(pi * t) + 0.91 * cos(v * tau * 11 + t * 3))
        * (1 - t**7),
        lambda t, v: (408 + 12 * sin(v * tau), 558 + 27 * t),
        22,
        17,
    )
    orb(w, 17, 16, 17, tips, 13)
    for i in range(4):
        p = m + X * (i - 1.5) * 8.91
        path = curve(
            [
                w.lerp(p, 0.276),
                p - D * 4 + Z * 6,
                p + D * 8 + Z * 13,
                p + D * 19 + Z * 6,
                p + D * 21 - Z * 6,
            ]
        )
        baton(
            path,
            lambda t, v: (6.17 - 0.61 * t + 0.74 * cos(t * 11)) * (1 - t**14),
            lambda t, v: (419 + 4 * sin(v * tau), 576 + 21 * t),
            19,
            9,
        )
        line(
            [path(0.761) + Z * 4, path(0.937) + D * 4, path(1) - Z * 5],
            (3.21, 0.21),
            hair,
            9,
        )
    for i in range(54):
        t = rand(0.19, 0.871)
        v = rand(0.01, 0.991)
        p = wrist(t, v)
        q = wrist(t + 0.101, v)
        line(
            [p, q + D * 4 + Z * 3],
            (rand(0.61, 1.51), 0.071),
            tips if i % 3 else under,
            6,
        )
# The bail is a continuous free arc. Its lower ends turn around the
# two fixed lugs on the kettle neck. Only the lid can lift off its seat.
b.bone = "Handle"


def bail(t):
    return V((436 + 56 * cos(pi * t), 658 - 66 * sin(pi * t), 301))


line(bail, 5.16, soot, 36, 13)
line(lambda t: bail(t) + Z * 4, 1.28, iron, 36)
b.bone = "Kettle"


def bowl(t, v):
    a = t * tau
    y, r = rows(
        [
            (648, 51),
            (657, 55),
            (667, 52),
            (678, 53),
            (699, 71),
            (713, 76),
            (727, 75),
            (751, 65),
            (761, 56),
            (765, 36),
            (768, 33),
            (770, 31),
            (771, 0),
        ],
        v,
    )
    r += 0.61 * cos(41 * a + 7 * v) + 0.37 * cos(53 * v + 17 * a)
    return V((436 + r * sin(a), y, 301 + r * cos(a)))


grid(
    "Cast iron",
    bowl,
    79,
    51,
    panel,
    lambda t, v: (437 + 49 * sin(t * tau), 663 + 91 * v),
)
for y, r in ((653, 57), (659, 56), (677, 54), (764, 39)):
    line(
        lambda t: V((436 + r * sin(t * tau), y, 301 + r * cos(t * tau))),
        2.11,
        soot,
        53,
        8,
    )
for j in range(121):
    p = bowl(rand(-0.471, 0.479), rand(0.147, 0.677))
    orb(p, rand(0.51, 1.87), rand(0.63, 1.27), 1.24, soot if j % 3 else iron, 6)
for s in (-1, 1):
    p = V((436 + s * 57, 658, 301))
    line([p - X * 13 * s, p + X * 7 * s], 7.61, soot, 7, 11)
    orb(p + X * 8 * s, 4.71, 8.11, 8.11, iron, 11)
    line(
        lambda t: p + V((s * 11, 11 * sin(t * tau), 9 * cos(t * tau))), 1.81, brass, 17
    )
    if s < 0:
        line(
            [p, p + D * 12 - X * 3, p + D * 19 - X * 12, p + D * 29 - X * 8],
            1.86,
            soot,
            16,
        )
        braid(p + D * 31 - X * 8, 5, 7, 1.29, iron, 17)
b.bone = "Lid"
profile(
    "Lid",
    [
        (436, y, 301, r, r)
        for y, r in [
            (650, 0),
            (651, 54),
            (647, 54),
            (641, 38),
            (638, 23),
            (636, 7),
            (629, 6),
            (627, 9),
            (623, 7),
            (621, 0),
        ]
    ],
    panel,
    lambda t, v: (437 + 34 * sin(tau * t), 651 - 19 * v),
    41,
)
line(
    lambda t: V((436 + 56 * sin(t * tau), 650, 301 + 56 * cos(t * tau))),
    1.84,
    iron,
    44,
    7,
)
orb((436, 626, 301), 9.11, 6.31, 9.11, iron, 13)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 23, a, e], (39, 31), seam, 18, 14)
    b.bone = "Calf" + k
    path = curve([e - D * 11, e, e.lerp(w, 0.697) - Z * 41, w])
    baton(
        path,
        lambda t, v: 33 - 13 * t + 3.61 * cos(v * tau * 9 + 3 * t),
        lambda t, v: (339 + 13 * sin(tau * v), 1117 + 29 * t),
        21,
        19,
    )
    b.bone = "Foot" + k
    path = curve(
        [w - D * 19, w, w + V((7, 1138 - w.y, 29)), w + V((19, 1154 - w.y, 67))]
    )
    heel = baton(
        path,
        lambda t, v: 20.21 + 4.66 * t + 1.11 * sin(tau * v * 9),
        lambda t, v: (339 + 9 * sin(tau * v), 1113 + 31 * t),
        24,
        19,
    )
    for i in range(4):
        u = i - 1.5
        p = w + V((17 + u * 13, 1150 - w.y, 69))
        q = p + V((13 + u * 3, 16, 42 - 7 * abs(u)))
        path = curve([p - Z * 19, p, p.lerp(q, 0.513) - D * 3, q, q + Z * 7])
        baton(
            path,
            lambda t, v: (11.71 - 2.41 * t) * (1 - t**9),
            lambda t, v: (354 + 9 * sin(tau * v), 1146 + 21 * t),
            21,
            13,
        )
        nail = V((q.x + 6, 1179, q.z + 21))
        line([q - D * 2, q.lerp(nail, 0.41) - D * 3, nail], (6.14, 0), suede, 11, 8)
    for j in range(61):
        u = rand(0.171, 0.741)
        v = rand(0, 1)
        p = heel(u, v)
        q = heel(u + 0.121, v)
        line([p, q + Z * 3], (1.27, 0.044), tips if j % 3 else under, 6)
finish(body, rig, None)
groups = body.vertex_groups
for g in ("Root", "EarTip.-1", "EarTip.1"):
    groups.new(name=g)
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    y = 1179 - v.co.z * S
    s = 1 if label.endswith(".1") else -1
    if label in ("Spine", "Bodice") and y > 396:
        other = "Root"
        t = (y - 396) / 119
    elif label.startswith("Panel.") or label in ("Train", "Skirt"):
        other = "Root"
        t = (717 - y) / 191
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[s][-1])
        t = (0.117 - (v.co - w).length) / 0.071
    elif label.startswith("Ear."):
        other = label.replace("Ear.", "EarTip.")
        d = (world(ears[s][-1]) - world(ears[s][-2])).normalized()
        t = 0.5 + (v.co - world(ears[s][-2])).dot(d) / 0.077
    elif label.startswith("Wimple.") or label == "Veil":
        other = "Head"
        t = (297 - y) / 104
    elif label == "Head" and y > 222:
        other = "Jaw"
        t = (y - 222) / 13
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=113, Move=56, Attack=92, Hit=26, Victory=101, Yield=78)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.033, 0.189, 0.237, 0.457)
    listen = beat("Idle", 0.311, 0.562, 0.658, 0.947)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    gather = act(0, 21, 24, 36)
    backswing = act(11, 29, 30, 44)
    drive = act(28, 44, 48, 69)
    swing = act(31, 47, 47, 66)
    clack = act(46, 53, 54, 61)
    recoil = act(51, 69, 70, 91)
    flinch = beat("Hit", 0, 0.29, 0.321, 0.656)
    duck = beat("Hit", 0.223, 0.531, 0.612, 0.996)
    hold = beat("Victory", 0, 0.264, 0.337, 0.572)
    cheer = beat("Victory", 0.31, 0.563, 0.773, 0.995)
    trip = beat("Yield", 0, 0.157, 0.183, 0.342)
    sag = beat("Yield", 0.118, 0.516)
    fold = beat("Yield", 0.361, 0.869)
    shift = V(
        (
            0.011 * breath
            + 0.047 * step
            - 0.029 * gather
            - 0.061 * backswing
            + 0.017 * drive
            + 0.044 * recoil
            + 0.057 * flinch
            - 0.021 * duck
            + 0.036 * hold
            - 0.033 * cheer
            + 0.077 * trip
            - 0.051 * sag,
            0.008 * breath
            - 0.009 * sniff
            + 0.019 * step
            + 0.023 * gather
            + 0.017 * backswing
            - 0.382 * drive
            - 0.037 * recoil
            + 0.031 * flinch
            - 0.043 * duck
            + 0.017 * hold
            + 0.011 * cheer
            + 0.044 * trip
            - 0.071 * sag,
            -0.005 * abs(breath)
            - 0.007 * sniff
            - 0.021 * rock
            - 0.029 * step**2
            - 0.041 * gather
            - 0.027 * backswing
            - 0.127 * drive
            - 0.021 * recoil
            - 0.026 * flinch
            - 0.047 * duck
            - 0.037 * hold
            - 0.017 * cheer
            - 0.023 * trip
            - 0.134 * sag
            - 0.034 * fold,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.022 * breath
        + 0.048 * sniff
        - 0.041 * listen
        + 0.046 * step
        + 0.127 * gather
        + 0.039 * backswing
        + 0.219 * drive
        + 0.15 * recoil
        - 0.161 * flinch
        + 0.201 * duck
        + 0.147 * hold
        - 0.172 * cheer
        - 0.097 * trip
        + 0.161 * sag
        + 0.182 * fold
    )
    yaw = (
        0.057 * listen
        + 0.091 * step
        - 0.131 * gather
        - 0.213 * backswing
        - 0.241 * drive
        + 0.173 * recoil
        + 0.167 * flinch
        - 0.091 * duck
        + 0.161 * hold
        - 0.193 * cheer
        - 0.134 * trip
        + 0.202 * fold
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.043 * step
            - 0.091 * backswing
            + 0.079 * recoil
            + 0.142 * flinch
            - 0.11 * hold
            + 0.137 * sag,
        )
    )
    key("Spine", spine)
    key(
        "Bodice",
        Q(
            X,
            0.023 * breath
            + 0.021 * step
            + 0.037 * gather
            - 0.062 * drive
            + 0.091 * flinch
            - 0.069 * cheer
            + 0.059 * sag,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.201 * sniff
            + 0.313 * listen
            - 0.047 * step
            + 0.14 * gather
            + 0.09 * backswing
            - 0.168 * drive
            - 0.171 * recoil
            + 0.137 * flinch
            - 0.219 * duck
            - 0.166 * hold
            + 0.27 * cheer
            + 0.131 * fold,
        )
        @ Q(
            X,
            0.027 * breath
            + 0.119 * sniff
            - 0.073 * listen
            + 0.031 * step
            + 0.069 * gather
            - 0.079 * backswing
            - 0.151 * drive
            + 0.166 * recoil
            - 0.101 * flinch
            + 0.092 * duck
            + 0.166 * hold
            - 0.183 * cheer
            + 0.161 * fold,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.029 * breath
            + 0.081 * sniff
            + 0.043 * step
            + 0.071 * drive
            + 0.083 * flinch
            + 0.057 * hold
            + 0.113 * cheer
            + 0.071 * fold,
        ),
    )
    key(
        "Breathe",
        Q(
            X,
            0.043 * breath
            + 0.071 * sniff * sin(7 * p)
            + 0.069 * step
            + 0.093 * gather
            + 0.117 * drive
            + 0.093 * flinch
            + 0.103 * cheer
            - 0.081 * sag,
        ),
    )
    key(
        "Veil",
        Q(
            X,
            0.037 * breath
            - 0.063 * step
            - 0.159 * backswing
            + 0.198 * drive
            - 0.128 * recoil
            + 0.143 * flinch
            - 0.26 * cheer
            - 0.191 * fold,
        ),
    )
    blink = (
        beat("Idle", 0.604, 0.63, 0.644, 0.677)
        + act(30, 33, 34, 37)
        + beat("Hit", 0, 0.104, 0.314, 0.482)
        + beat("Victory", 0.192, 0.224, 0.235, 0.271)
        + fold
    )
    # Model the swing as a freely suspended kettle. The hands carry the
    # bail forward while the body lags. The lid bounces once at contact.
    handle = Q(
        X,
        0.071 * breath
        + 0.139 * step
        + 0.147 * gather
        + 0.517 * backswing
        - 0.657 * swing
        + 0.231 * recoil
        + 0.276 * flinch
        - 0.19 * duck
        + 0.217 * hold
        - 0.307 * cheer
        + 0.191 * sag,
    )
    kettle = Q(
        X,
        -0.03 * breath
        + 0.059 * step
        - 0.171 * backswing
        - 0.176 * swing
        + 0.136 * clack
        - 0.187 * recoil
        + 0.157 * flinch
        + 0.13 * hold
        - 0.161 * cheer
        - 0.109 * sag,
    )
    contact = V((0.02, -1.42, 0.81))
    base = (
        world(grip)
        + shift
        + V(
            (
                0.016 * breath
                + 0.026 * step
                - 0.056 * gather
                - 0.177 * backswing
                + 0.077 * recoil
                + 0.111 * flinch
                - 0.042 * duck
                - 0.067 * hold
                + 0.074 * cheer
                + 0.063 * trip
                - 0.067 * fold,
                0.012 * step
                - 0.047 * gather
                + 0.13 * backswing
                - 0.067 * recoil
                + 0.077 * flinch
                - 0.036 * duck
                - 0.071 * hold
                - 0.076 * cheer
                + 0.032 * fold,
                0.019 * breath
                + 0.033 * step
                + 0.061 * gather
                + 0.073 * backswing
                + 0.091 * recoil
                + 0.077 * flinch
                - 0.061 * duck
                + 0.121 * hold
                + 0.332 * cheer
                - 0.101 * sag,
            )
        )
    )
    target = contact - handle @ (
        world(pot) - world(grip) + kettle @ (world((436, 751, 366)) - world(pot))
    )
    carry = base.lerp(target, swing)
    key("Handle", handle, carry - world(grip))
    key("Kettle", kettle)
    key(
        "Lid",
        Q(
            X,
            0.047 * breath
            + 0.103 * step
            + 0.109 * backswing
            - 0.083 * swing
            + 0.277 * clack
            - 0.091 * recoil
            + 0.194 * flinch
            + 0.129 * cheer
            + 0.108 * fold,
        ),
        Z * (0.047 * clack + 0.007 * step**2 + 0.011 * flinch),
    )
    lift = (
        0.034 * rock
        + 0.044 * backswing
        + 0.029 * gather
        + 0.147 * drive
        + 0.039 * duck
        + 0.169 * sag
        + 0.039 * fold
    )
    key(
        "Skirt",
        Q(X, 0.044 * step - 0.12 * drive + 0.047 * recoil - 0.077 * sag),
        Z * lift,
    )
    key(
        "Train",
        Q(
            X,
            0.031 * step
            - 0.076 * backswing
            - 0.14 * drive
            + 0.064 * recoil
            + 0.073 * flinch
            - 0.074 * cheer
            - 0.079 * fold,
        ),
        Z * (lift + 0.083 * drive + 0.051 * fold),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.063 * breath
                    + 0.091 * sniff
                    - 0.207 * listen
                    + 0.113 * step
                    - 0.147 * gather
                    + 0.214 * drive
                    - 0.107 * recoil
                    + 0.167 * flinch
                    - 0.16 * hold
                    + 0.263 * cheer
                    + 0.061 * fold
                ),
            )
            @ Q(
                X,
                0.087 * breath
                - 0.163 * sniff
                + 0.167 * listen * s
                + 0.132 * step
                - 0.277 * backswing
                + 0.163 * drive
                - 0.271 * recoil
                - 0.329 * flinch
                + 0.127 * duck
                - 0.211 * cheer
                - 0.449 * sag,
            ),
        )
        key(
            "EarTip" + k,
            Q(
                X,
                s
                * (
                    -0.066 * breath
                    + 0.111 * sniff
                    - 0.347 * listen
                    + 0.21 * step
                    + 0.261 * backswing
                    - 0.367 * swing
                    + 0.217 * recoil
                    + 0.269 * flinch
                    + 0.33 * cheer
                    + 0.374 * fold
                ),
            ),
        )
        key(
            "Lid" + k,
            Q(
                X,
                0.067 * sniff
                + 0.081 * step
                + 0.119 * drive
                + 0.127 * duck
                + 0.099 * cheer
                - 0.31 * blink,
            ),
            -Z * (0.022 * blink),
        )
        key(
            "Whisker" + k,
            Q(
                Y,
                s
                * (
                    0.067 * breath
                    + 0.122 * sniff * sin(p * 7)
                    + 0.091 * step
                    - 0.136 * backswing
                    + 0.144 * drive
                    + 0.136 * flinch
                    - 0.16 * cheer
                    + 0.17 * fold
                ),
            ),
        )
        key(
            "Wimple" + k,
            Q(
                X,
                0.041 * breath
                + 0.031 * listen
                + 0.081 * step
                - 0.133 * backswing
                + 0.14 * drive
                + 0.119 * flinch
                - 0.176 * cheer
                - 0.127 * sag,
            ),
        )
        key(
            "Panel" + k,
            Q(
                Y,
                s
                * (
                    -0.019 * breath
                    + 0.039 * step
                    - 0.081 * drive
                    + 0.039 * flinch
                    - 0.067 * cheer
                    - 0.09 * fold
                ),
            )
            @ Q(
                X,
                0.057 * step
                - 0.124 * drive
                + 0.049 * recoil
                + 0.031 * flinch
                - 0.077 * fold,
            ),
            Z * (lift + 0.037 * drive),
        )
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                target = carry + handle @ (w - world(grip))
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.091 * s * step - 0.149 * drive * (s > 0),
                        0.083 * max(0, -s * step),
                    )
                )
                parent = Q()
                key("Foot" + k, Q(), target - w)
            u, v = e - a, w - e
            axis = target - top
            d = axis.length
            n = axis.normalized()
            pole = (u + v).rotation_difference(axis) @ u
            h = (d * d + u.length_squared - v.length_squared) / (2 * d)
            mid = n * h + (pole - n * pole.dot(n)).normalized() * sqrt(
                max(1e-9, u.length_squared - h * h)
            )
            upper = u.rotation_difference(mid)
            lower = v.rotation_difference(axis - mid)
            key(up + k, parent.inverted() @ upper)
            key(lo + k, upper.inverted() @ lower)
            if arm:
                key(
                    "Sleeve" + k,
                    lower.inverted()
                    @ Q(
                        X,
                        0.036 * breath
                        + 0.119 * step
                        + 0.197 * backswing
                        - 0.217 * drive
                        + 0.139 * recoil
                        + 0.183 * flinch
                        - 0.193 * cheer
                        + 0.133 * fold,
                    ),
                )
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
