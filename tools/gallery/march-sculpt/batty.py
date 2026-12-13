"""Batty Latchford. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the bread, peel and patchwork cap independently.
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
rig = bpy.data.objects.new("Batty Latchford", bpy.data.armatures.new("Night baker"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Wedding bread", bpy.data.meshes.new("Batty Latchford"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1611)
rand = rng.uniform
panel = paint(
    "Batty Latchford's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/pelt_court/batty_latchford.png",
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
S = 537


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1172 - y) / S))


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
root = (398, 547, -21)
cage = (399, 382, 16)
neck = (381, 241, 73)
ears = {
    -1: ((353, 151, 64), (343, 102, 47), (322, 61, 26), (312, 11, 13)),
    1: ((404, 143, 34), (421, 99, 23), (447, 57, 16), (465, 22, 9)),
}
arms = {
    -1: ((286, 353, 19), (163, 471, 41), (188, 369, 198)),
    1: ((497, 359, -13), (606, 462, 71), (559, 497, 239)),
}
legs = {
    -1: ((335, 574, 15), (307, 875, 103), (300, 1069, 93)),
    1: ((477, 573, -92), (448, 843, -76), (457, 1061, -149)),
}
grip = (215, 339, 232)
loaf = (501, 457, 273)
peel = (196, 9, 241)
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (411, 223, 134), "Head")
joint("Breathe", (419, 207, 158), "Head")
joint("Cap", (376, 137, 61), "Head")
joint("Peel", grip)
joint("Crust", loaf)
joint("Knot", (394, 531, 159), "Root")
joint("Apron", (398, 529, 101), "Root")
joint("Jacket", root, "Root")
joint("Tie", (387, 544, 169), "Knot")
for s in (-1, 1):
    k = "." + str(s)
    joint("Ear" + k, ears[s][0], "Head")
    joint("EarTip" + k, ears[s][2], "Ear" + k)
    joint("Lid" + k, (404 + s * 27, 176, 127), "Head")
    joint("Whisker" + k, (421 + s * 12, 219, 153), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Peel" if s < 0 else "Crust")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Breeches" + k, legs[s][0], "Thigh" + k)
    joint("Cuff" + k, arms[s][1], "Arm" + k)
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.006, 0.002, 0.001), 0, 0.54)
jet = enamel("Jet bead", (0.007, 0.003, 0.002), 0, 0.357)
fur = enamel("Guard hair", (0.337, 0.243, 0.147))
tips = enamel("Tawny", (0.243, 0.161, 0.093))
under = enamel("Winter coat", (0.451, 0.347, 0.237))
satin = enamel("Cream", (0.561, 0.437, 0.329))
earpink = enamel("Ear", (0.206, 0.066, 0.043))
hair = enamel("Umber", (0.073, 0.036, 0.016))
nose = enamel("Nose", (0.129, 0.048, 0.027), 0, 0.371)
amber = enamel("Hazel", (0.127, 0.048, 0.009), 0, 0.317)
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


# The baker squints from a long night by his oven. A broader stop at
# the nose and a square chin distinguish him from his wife.
def skull(x, y, d):
    a = 0.357
    return V((386 + x * cos(a) + d * sin(a), y + 4, 78 + d * cos(a) - x * sin(a)))


b.bone = "Spine"


def throat(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (386, 182, 77, 26, 24),
            (383, 211, 72, 41, 43),
            (376, 252, 58, 43, 54),
            (385, 296, 39, 59, 61),
            (401, 333, 22, 91, 77),
            (408, 368, 13, 89, 71),
        ],
        v,
    )
    f = 1.81 * sin(13 * a + 4 * v) + 1.11 * cos(a * 41 - 7 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Collar",
    throat,
    53,
    29,
    panel,
    lambda t, v: (382 + 18 * sin(tau * t), 225 + 34 * v),
)
for j in range(81):
    t = rand(-0.282, 0.282)
    v = rand(0.284, 0.57)
    p = throat(t, v)
    q = throat(t + 0.017, v + 0.103) + Z * 4
    line(
        [p, p.lerp(q, 0.517) + Z * 3, q + D * 3],
        (rand(0.31, 0.71), 0.079),
        [fur, under, tips][j % 3],
        7,
        4,
    )
b.bone = "Head"


def visage(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (116, -6, 0.01, 0.01),
            (123, -7, 24, 29),
            (136, -6, 44, 53),
            (157, 0, 56, 59),
            (175, 6, 52, 54),
            (189, 9, 51, 56),
            (202, 15, 53, 58),
            (213, 23, 48, 59),
            (222, 27, 43, 58),
            (233, 34, 36, 47),
            (241, 42, 24, 29),
            (246, 41, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    u = abs(x)
    brow = 8.39 * peak(u, 29, 16) * peak(y, 164, 7)
    socket = -11 * peak(u, 29, 13) * peak(y, 176, 8)
    cheek = 7.73 * peak(u, 37, 13) * peak(y, 191, 7)
    bridge = 9 * peak(u, 3, 13) * peak(y, 198, 14)
    pads = 6.29 * peak(u, 13, 9) * peak(y, 216, 7)
    d += h * cos(a) + max(0, cos(a)) ** 0.43 * (brow + socket + cheek + bridge + pads)
    return skull(x, y, d)


def coat(t, v):
    a = t * tau
    p = visage(t, v)
    q = max(0, min(1, (cos(a) + 0.47) / 0.86))
    mapped = blend(359 + 8 * sin(tau * t), min(435, max(342, p.x)), q)
    return (mapped, blend(186 + 43 * v, p.y, q))


grid("Baker", visage, 121, 84, panel, coat)
for s in (-1, 1):
    k = "." + str(s)

    def orbit(t, v):
        u = t * 2 - 1
        return skull(
            s * (29 + 9.71 * u),
            177 + 1.41 * u + (v - 0.5) * 10.71 * sin(t * pi) ** 0.657,
            50 - 8.11 * u - 7.17 * u * u,
        )

    grid("Eye", orbit, 31, 17, jet)

    def iris(t, v):
        x = 5.71 * v * sin(t * tau)
        y = 5.07 * v * cos(t * tau)
        return skull(s * (28.36 + x), 176.37 + y, 52.93 - 0.781 * x - 3.031 * v * v)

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
    orb(iris(0.846, 0.439) + Z * 0.89, 0.761, 0.79, 0.667, flare, 12)
    orb(iris(0.193, 0.341) + Z * 0.69, 0.61, 0.61, 0.74, satin, 8)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid" + k

        def lid(t, v):
            q = orbit(t, j)
            return q + V(
                (
                    s * v * 3.61 * (2 * t - 1),
                    (2 * j - 1) * v * 9.11,
                    1.46 - 9.11 * v + 3.71 * sin(pi * v),
                )
            )

        grid(
            "Eye ring",
            lid,
            27,
            9,
            panel,
            lambda t, v: (371 + 13 * t, 176 + 14 * j - 4 * v),
        )
        line(
            lambda t: lid(t, 0),
            lambda t: (1.51 - 0.51 * j) * sin(pi * t) ** 0.396,
            black,
            26,
        )
        line(lambda t: lid(t, 0.571), lambda t: 1.17 * sin(pi * t) ** 0.571, tips, 26)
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
            [p, p.lerp(q, 0.471) + X * s * 1.68, q + X * s * 1.11],
            (rand(0.19, 0.481), 0.08),
            [hair, tips, fur, under][i % 4],
            7,
            4,
        )
    for i in range(21):
        p = skull(s * rand(17, 36), rand(166, 169), rand(37, 51))
        q = skull(s * rand(31, 46), rand(161, 164), rand(26, 42))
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
        x = s * (11.41 + 13.43 * sin(a) * h)
        y = 219.67 - 13.42 * cos(pi * v)
        d = 79 + 14.21 * h * cos(a)
        return skull(x, y, d)

    grid(
        "Lip",
        cushion,
        29,
        19,
        panel,
        lambda t, v: (419 + s * (11 + 6 * sin(tau * t)), 217 + 18 * v),
    )
    for j in range(51):
        u = rand(-0.137, 0.233)
        v = rand(0.203, 0.714)
        p = cushion(u, v)
        q = cushion(u + 0.076, v + 0.086)
        line(
            [p, p.lerp(q, 0.513) + Z * 2, q + X * s * 3],
            (0.341, 0.039),
            satin if j % 4 else under,
            5,
            4,
        )
    b.bone = "Whisker" + k
    for j in range(15):
        p = cushion(rand(0.033, 0.158), rand(0.241, 0.589))
        q = p + V((rand(43, 102) * s, rand(-27, 53), rand(-16, 27)))
        path = curve(
            [p, p.lerp(q, 0.34) - D * 9 + Z * 6, p.lerp(q, 0.71) - D * 7 + Z * 7, q]
        )
        line(path, (rand(0.169, 0.367), 0.044), satin if j % 3 == 2 else hair, 16, 4)
    b.bone = "Breathe"
    line(
        [skull(s * 12, 204, 86), skull(s * 8, 208, 91), skull(0, 211, 94)],
        (2.49, 1.97),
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
# Flour caught in the cleft above two exposed lower incisors.
b.bone = "Breathe"
for j in range(37):
    s = rand(-1, 1)
    p = skull(16 * s, rand(215, 225), 91.2 - 3 * s * s)
    orb(p, rand(0.27, 0.96), rand(0.37, 1.26), 0.74, satin, 6)
b.bone = "Jaw"
for s in (-1, 1):
    line(
        [skull(s * 1.71, 224, 86), skull(s * 1.93, 231, 84)], (2.16, 1.71), under, 7, 8
    )
# Both pinnae rise through the cap. Keep the tips black.
# The long edges shelter the recessed bowl inside each ear.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Ear" + k
    path = curve(ears[s])

    def blade(t, v):
        a = tau * t
        tangent = (path(min(1, v + 0.003)) - path(max(0, v - 0.003))).normalized()
        side = Z.cross(tangent).normalized()
        out = tangent.cross(side)
        width = rows([(14,), (21,), (25,), (26,), (21,), (18,), (12,), (0,)], v)[0]
        width *= 1.16
        bowl = (0.14 + 0.86 * sin(pi * v) ** 0.56) * cos(a)
        depth = 8.11 * bowl + 3.11 * abs(sin(a)) - 14 * max(0, bowl) ** 4
        return path(v) + side * (width * sin(a)) + out * depth

    def texture(t, v):
        p = blade(t, v)
        return (p.x, p.y)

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
                hair if v > 0.792 else (under if i % 3 else fur),
                5,
                4,
            )
# The wool cap is worn on a slant. It has been patched heavily on
# the side that brushes the oven door.
b.bone = "Cap"


def hood(t, v):
    a = tau * t
    h, d, w, r = rows(
        [
            (114, 63, 1, 1),
            (119, 67, 41, 39),
            (134, 69, 59, 56),
            (146, 71, 67, 63),
            (158, 74, 68, 64),
            (169, 78, 64, 66),
        ],
        v,
    )
    f = 4 * cos(a * 8 + 3 * v) + 3.41 * sin(3 * a + v * 9)
    return V(
        (
            365 + 7 * v + (w + f) * sin(a),
            h - v * (34 * sin(a) + 14 * cos(a)),
            d + (r + f) * cos(a),
        )
    )


grid("Cap", hood, 69, 33, panel, lambda t, v: (359 + 29 * sin(t * tau), 143 + 18 * v))
for i in range(4):
    line(lambda t: hood(t, 0.918 + 0.026 * i), 2.67, hemp if i % 3 else seam, 57)
path = curve([(352, 151, 61), (323, 164, 52), (313, 194, 42), (296, 218, 63)])
baton(
    path,
    lambda t, v: (29 + 4 * sin(tau * v * 7 + 4 * t)) * (1 - t**4),
    lambda t, v: (333 + 14 * sin(v * tau), 152 + 28 * t),
    19,
    21,
)


def patch(t, v):
    return hood(0.796 + 0.091 * t, 0.39 + 0.34 * v) - X * 4 + Z * 2


grid("Patch", patch, 13, 11, panel, lambda t, v: (326 + 9 * t, 169 + 13 * v))
for i in range(7):
    for j in (0.043, 0.967):
        line(lambda t: patch((i + 0.19 + 0.59 * t) / 7, j) - X, 1.23, linen, 5, 4)
# A single plank of dark cherry with a fine crack along the grain.
# The paddle is almost flat in section. Its handle is round.
b.bone = "Peel"
path = curve(
    [(242, 1146, 161), (231, 856, 184), (223, 567, 202), grip, (211, 237, 241)]
)
baton(
    path,
    lambda t, v: 11.47 + 0.64 * cos(tau * v * 4 + t * 17),
    lambda t, v: (219 + 6 * sin(v * tau), 578 + 114 * t),
    39,
    14,
)
orb(path(0), 11, 9, 11, hemp, 13)
for i in range(4):
    line(
        lambda t: path(t)
        + V(
            (11 * cos(i * pi * 0.5 + t * 0.731), 0, 11 * sin(i * pi * 0.5 + t * 0.731))
        ),
        1.17,
        hemp,
        27,
        4,
    )


def paddle(t, v):
    a = t * tau
    x, y, w, h = rows(
        [
            (196, 9, 0, 0),
            (196, 11, 41, 3),
            (196, 18, 53, 5),
            (196, 33, 59, 6),
            (196, 71, 61, 8),
            (198, 151, 64, 9),
            (199, 182, 61, 11),
            (201, 192, 56, 11),
            (204, 207, 28, 11),
            (207, 226, 16, 11),
            (211, 244, 12, 11),
            (211, 271, 11, 11),
        ],
        v,
    )
    return V((x + w * sin(a), y, 241 + h * cos(a) * (1 + 0.063 * sin(17 * a))))


grid(
    "Peel",
    paddle,
    47,
    42,
    panel,
    lambda t, v: (paddle(t, v).x, max(16, paddle(t, v).y)),
)
for j in range(3):
    line(
        lambda t: V((212 + 13 * sin(t * tau), 264 + 3 * j, 241 + 13 * cos(t * tau))),
        1.81,
        iron if j % 2 else hemp,
        21,
    )
for i in (0, 0.5):
    for j in range(9):
        u = i + (j - 4) * 0.036
        line(
            lambda t: paddle(u + 0.003 * sin(t * 8 + j), t * 0.799 + 0.067)
            + Z * (0.51 - i * 2),
            (0.81, 0.07),
            suede if j % 2 else hemp,
            24,
            4,
        )
# Flour glazes the score marks and the little stamped figures below.
b.bone = "Crust"
crust = enamel("Caramelised", (0.206, 0.071, 0.017))


def bun(t, v):
    a = t * tau
    w = sin(v * pi)
    h = (49 + 1.11 * sin(19 * a + 13 * v) + 2.13 * cos(7 * a + 6 * v)) * w
    return V(loaf) + V((h * sin(a), -53 * cos(v * pi), h * cos(a)))


grid(
    "Loaf",
    bun,
    47,
    26,
    panel,
    lambda t, v: (502 + 39 * sin(t * tau) * sin(v * pi), 452 - 41 * cos(v * pi)),
)
for i in (-1, 0, 1):
    p = curve(
        [
            (462 + 17 * i, 451 - 9 * i, 298),
            (481 + 13 * i, 439 - 9 * i, 319),
            (497 + 16 * i, 427 - 9 * i, 311),
            (512 + 12 * i, 416 - 7 * i, 286),
        ]
    )
    line(p, lambda t: 5.31 * sin(pi * t), crust, 16, 7)
    line(lambda t: p(t) + X * 3 + Z, lambda t: 4.11 * sin(pi * t), satin, 17)
for j in range(83):
    p = bun(rand(-0.219, 0.221), rand(0.127, 0.609))
    orb(p, rand(0.41, 1.67), rand(0.51, 1.11), 1.41, satin if j % 3 else linen, 6)
# Rows of little reversed type. A second strike of the same stamp
# leaves a shallower impression on the underside of the loaf.
for i in range(8):
    for j in range(3):
        t = (i - 3.5) * 0.017
        v = 0.523 + j * 0.071
        line(
            [bun(t, v) + Z, bun(t, v + 0.04) + Z, bun(t + 0.011, v + 0.041) + Z],
            1.17,
            crust,
            5,
        )
        if i % 3:
            line([bun(t, v) + Z, bun(t + 0.011, v) + Z], 0.99, crust, 5)
# Linen shirt under an open sleeveless coat. The apron is gathered
# at one hip, fuller over the other, frayed along both lower edges.
b.bone = "Spine"


def shirt(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (386, 246, 61, 37, 47),
            (392, 281, 36, 68, 67),
            (397, 307, 14, 113, 84),
            (402, 354, 7, 139, 97),
            (403, 419, 7, 129, 109),
            (406, 484, -2, 126, 129),
            (404, 554, -9, 128, 138),
            (403, 603, -16, 123, 127),
        ],
        v,
    )
    f = 3.73 * cos(17 * a + 6 * v) + 2.87 * sin(29 * a - 9 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Shirt", shirt, 79, 39, panel, lambda t, v: (405 + 16 * sin(t * tau), 304 + 51 * v)
)
for s in (-1, 1):

    def coat(t, v):
        u = s * (0.053 - 0.019 * cos(v * 6) + t * 0.479)
        p = shirt(u, v * 0.833 + 0.106)
        return p + V((9 * sin(tau * u), 2 * sin(7 * tau * t), 17 * cos(tau * u)))

    grid(
        "Jacket",
        coat,
        41,
        24,
        panel,
        lambda t, v: (319 + 17 * sin(3 * tau * t), 336 + 123 * v),
    )
    for j in range(3):
        line(lambda t: coat(0.013 * j, t), 2.11, suede if j != 1 else hair, 21)

    def collar(t, v):
        return V(
            (
                397 + s * (29 + 42 * t - 19 * v),
                269 + 26 * v + 44 * t,
                94 + 21 * t + 7 * cos(tau * v) + 12 * v,
            )
        )

    grid("Collar", collar, 17, 9, panel, lambda t, v: (371 + 23 * v, 293 + 21 * t))
    line(lambda t: collar(t, 1), 1.47, linen, 15)
    p = curve(
        [(401 + 63 * s, 278, 64), (405 + 72 * s, 313, 106), (410 + 54 * s, 384, 148)]
    )

    def strap(t, v):
        return p(t) + V(((v - 0.5) * 21, 0, 3 * cos(v * tau)))

    grid("Apron strap", strap, 23, 6, panel, lambda t, v: (344 + 8 * v, 318 + 51 * t))
    for j in (0, 1):
        line(lambda t: strap(t, j), 1.16, suede, 16)


def bib(t, v):
    u = t * 2 - 1
    return V(
        (
            414 + u * (61 + 66 * v) - 11 * v,
            352 + 169 * v + 16 * (1 - u * u),
            137
            + 31 * v
            - u * u * (14 + 21 * v)
            + 6 * cos(29 * t + 4 * v)
            + 4 * sin(14 * t - 5 * v),
        )
    )


grid("Bib", bib, 39, 21, panel, lambda t, v: (376 + 74 * t, 372 + 129 * v))
for j in (0, 1):
    line(lambda t: bib(j, t), 1.47, linen, 21)
    line(lambda t: bib(t, j), 1.91, linen, 36)
b.bone = "Jacket"


def skirt(t, v):
    a = t * tau
    r = 141 + 41 * v + 13 * cos(13 * a + v * 9)
    return V(
        (406 + r * sin(a), 512 + 165 * v + 14 * cos(a * 6), -26 + (r + 17) * cos(a))
    )


grid("Hem", skirt, 69, 18, panel, lambda t, v: (289 + 17 * sin(t * tau), 546 + 69 * v))
b.bone = "Apron"


def apron(t, v):
    u = t * 2 - 1
    r = 149 + 34 * v + 9 * sin(37 * t + v * 5) + 3 * cos(77 * t - v * 11)
    return V(
        (
            405 + r * sin(u * 1.171),
            512
            + v * (287 + 53 * u + 21 * cos(3 * tau * t) + 11 * sin(11 * tau * t))
            + 9 * v**4 * cos(t * 28 * tau),
            6 + r * cos(u * 1.171) + 17 * v,
        )
    )


grid("Flour sack", apron, 81, 39, panel, lambda t, v: (354 + 143 * t, 563 + 201 * v))
for j in range(51):
    p = apron(j / 51, 0.946)
    q = apron(j / 51, 1)
    line(
        [p, q, q + D * rand(4, 23) + X * 5], (3.41, 0.03), suede if j % 3 else linen, 6
    )


def patch(t, v):
    return apron(0.763 + 0.136 * t, 0.742 + 0.181 * v) + Z * 5


grid("Repair", patch, 13, 11, panel, lambda t, v: (514 + 23 * t, 744 + 42 * v))
for j in (0, 1):
    for i in range(8):
        line(lambda t: patch((i + 0.113 + 0.597 * t) / 8, j) + Z, 1.21, hair, 5, 4)
        line(lambda t: patch(j, (i + 0.219 + 0.576 * t) / 8) + Z, 1.19, hair, 5, 4)
b.bone = "Root"
for j in range(3):
    line(
        lambda t: V(
            (
                401 + 146 * sin(t * tau),
                524 + 11 * cos(t * tau) + 6 * sin(21 * t * tau + 2.094 * j),
                1 + (152 + 6 * cos(21 * t * tau + 2.094 * j)) * cos(t * tau),
            )
        ),
        5.11,
        linen if j != 1 else suede,
        141,
    )
b.bone = "Knot"
p = V((394, 531, 173))
orb(p, 16, 14, 18, suede, 14)
for s in (-1, 1):
    line(
        [p, p + X * s * 41 + D * 31, p + X * s * 33 + D * 52, p],
        (8.33, 6.16),
        linen,
        24,
        8,
    )
b.bone = "Tie"
for j in (-1, 1):

    def tie(t, v):
        return V(
            (
                394 + j * v * 21 + (t - 0.5) * 19,
                537 + v * (116 - 23 * j),
                177 + 3 * sin(17 * t) + 8 * cos(v * 11),
            )
        )

    grid("Tie", tie, 11, 17, panel, lambda t, v: (381 + 16 * t, 589 + 44 * v))
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([a.lerp(e, -0.171), a, a.lerp(e, 0.643), e])
    upper = baton(
        path,
        lambda t, v: 46
        + 11 * sin(t * pi)
        + 6 * sin(v * tau * 13 + 4 * t)
        + 3.11 * cos(21 * t + 7 * tau * v),
        lambda t, v: (265 + 17 * sin(v * tau), 323 + 67 * t),
        23,
        29,
    )
    b.bone = "Cuff" + k
    for i in range(4):

        def cuff(t, v):
            u = 0.694 + 0.066 * i + 0.027 * sin(t * 3 * tau) + 0.067 * v
            return path(u).lerp(upper(u, t), 1.12 + 0.176 * sin(v * pi))

        grid(
            "Rolled sleeve",
            cuff,
            37,
            7,
            panel,
            lambda t, v: (274 + 11 * sin(tau * t), 334 + 39 * v),
        )
        line(lambda t: cuff(t, 0.31), 1.26, linen, 31)
    b.bone = "Forearm" + k
    path = curve([e, e.lerp(w, 0.391) + X * 6, w])
    wrist = baton(
        path,
        lambda t, v: 33 - 13 * t + 1.91 * cos(tau * v * 7 - t * 4),
        lambda t, v: (191 + 17 * sin(tau * v), 433 - 66 * t),
        21,
        19,
    )
    for i in range(64):
        t = rand(0.176, 0.893)
        v = rand(0.01, 0.991)
        p = wrist(t, v)
        q = wrist(t + 0.103, v)
        line([p, q + Z * 4 + X * s * 3], (1.11, 0.07), tips if i % 3 else under, 6)
    b.bone = "Sleeve" + k
    for j in range(3):
        p = e + D * 42 + X * s * j * 7
        line(
            [p, p + D * 17 + Z * 9, p + D * (31 + 6 * j) - Z * 6],
            (3.11, 0.07),
            linen,
            9,
        )
    b.bone = "Hand" + k
    orb(w, 22, 22, 22, under, 13)
    m = V((197, 339, 251)) if s < 0 else V((511, 497, 301))
    path = curve([w - D * 3, w.lerp(m, 0.436), m, m - X * 9 * s])
    baton(
        path,
        lambda t, v: (19.71 + 4.91 * sin(pi * t) + 1.64 * cos(5 * tau * v + 7 * t))
        * (1 - t**9),
        lambda t, v: (211 + 12 * sin(v * tau), 317 + 43 * t),
        19,
        17,
    )
    for i in range(5):
        u = i - 1.5
        if s < 0:
            p = m + D * 13 * u
            h = p + V((19, -6, 3))
            q = h + V((14, 4, -6))
            r = q + V((2, 2, -13))
            if i == 4:
                p = w - D * 17
                h = V((199, 319, 216))
                q = h + X * 23 - D * 12
                r = q + X * 9 + D * 12
        else:
            p = m + V((-5 * u, 8 * u, 8 * u))
            h = p + V((-22, -7, 8))
            q = h + V((-16, -11, -8))
            r = q + V((-6, -9, -11))
            if i == 4:
                p = w + Z * 14
                h = p - X * 13 - D * 19
                q = h - X * 23
                r = q - D * 17
        path = curve([w.lerp(p, 0.457), p, h, q, r])
        baton(
            path,
            lambda t, v: (8.61 - 0.41 * t + 1.07 * cos(t * 8 * pi)) * (1 - t**16),
            lambda t, v: (206 + 6 * sin(tau * v), 322 + 26 * t),
            21,
            11,
        )
        for j in range(7):
            p0 = path(0.179 + 0.051 * j)
            line([p0 + Z * 8, p0 + Z * 9 + X * 6], (0.97, 0.04), satin, 5, 4)
        line([q + Z * 6, r + Z * 2, r + X * (-7 * s) - Z * 3], (3.19, 0.21), tips, 8)
# Balloon breeches tuck into wrapped puttees above worn court shoes.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 19, a, e], (61, 41), hair, 21, 17)
    b.bone = "Breeches" + k
    path = curve([a + D * 7, a + D * 63, a.lerp(e, 0.46), e, e + D * 33])

    def radius(t, v):
        return (
            63
            + 21 * sin(t * pi)
            + 9 * cos(v * 13 * tau + 7 * t)
            + 5 * cos(27 * t + v * tau * 4)
            - 31 * t**7
        )

    baton(path, radius, lambda t, v: (251 + 17 * sin(tau * v), 793 + 101 * t), 39, 39)
    orb(e, 54, 61, 53, suede, 18)
    b.bone = "Calf" + k
    path = curve(
        [e - D * 37, e, e.lerp(w, 0.319) - Z * 7, e.lerp(w, 0.742) - Z * 24, w]
    )
    gaiter = baton(
        path,
        lambda t, v: 43 - 16 * t + 3 * cos(t * 52 + v * tau),
        lambda t, v: (291 + 23 * sin(v * tau), 934 + 114 * t),
        31,
        21,
    )
    for i in range(7):

        def wrap(t, v):
            u = 0.341 + 0.081 * i + 0.097 * t + 0.071 * v
            return path(u).lerp(gaiter(u, t), 1.04 + 0.073 * cos(6 * v))

        grid(
            "Puttee",
            wrap,
            21,
            8,
            panel,
            lambda t, v: (288 + 21 * sin(t * tau), 974 + 19 * v),
        )
        line(lambda t: wrap(t, 0), 2.16, suede, 19)
    b.bone = "Foot" + k

    def boot(t, v):
        a = t * tau
        y, d, r, h = rows(
            [
                (1041, 0, 31, 31),
                (1072, -1, 39, 41),
                (1097, 8, 37, 51),
                (1114, 26, 42, 71),
                (1127, 43, 47, 93),
                (1149, 53, 49, 106),
                (1161, 52, 48, 104),
                (1171, 52, 49, 106),
                (1172, 51, 0, 0),
            ],
            v,
        )
        return V(
            (
                w.x + r * sin(a) + (7 if s < 0 else 26) * (v + 0.63 * cos(a)),
                y,
                w.z + d + h * cos(a),
            )
        )

    grid(
        "Leather",
        boot,
        43,
        26,
        panel,
        lambda t, v: (303 + 29 * sin(tau * t), 1063 + 101 * v),
    )
    for j in range(3):
        line(lambda t: boot(t, 0.749 + 0.041 * j), 2.71, hair if j % 2 else suede, 37)
    for i in range(21):
        line(lambda t: boot((i + 0.21 + 0.51 * t) / 21, 0.803), 0.897, linen, 6, 4)
    for j in range(5):
        for i in (-1, 1):
            p = boot(i * 0.069, 0.173 + 0.064 * j)
            q = boot(-i * 0.069, 0.227 + 0.064 * j)
            orb(p, 4.63, 3.81, 4.73, brass, 9)
            line([p, p.lerp(q, 0.51) + Z * 11, q], 1.891, hemp, 7)
    p = boot(0, 0.161)
    for i in (-1, 1):
        line(
            [
                p,
                p + X * 24 * i - D * 9,
                p + X * 29 * i + D * 4,
                p,
                p + D * 51 + X * 23 * i + Z * 29,
            ],
            2.414,
            suede,
            19,
        )
finish(body, rig, None)
groups = body.vertex_groups
for g in ("EarTip.-1", "EarTip.1"):
    groups.new(name=g)
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1172 - v.co.z * S
    s = 1 if label.endswith(".1") else -1
    if label == "Spine" and y > 377:
        other = "Root"
        t = (y - 377) / 137
    elif label in ("Apron", "Jacket"):
        other = "Root"
        t = (634 - y) / 117
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[s][-1])
        t = (0.136 - (v.co - w).length) / 0.096
    elif label.startswith("Ear."):
        other = label.replace("Ear.", "EarTip.")
        d = (world(ears[s][-1]) - world(ears[s][-2])).normalized()
        t = 0.5 + (v.co - world(ears[s][-2])).dot(d) / 0.077
    elif label.startswith("Breeches."):
        other = "Root"
        t = (739 - y) / 157
    elif label == "Head" and y > 227:
        other = "Jaw"
        t = (y - 227) / 14
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=108, Move=53, Attack=94, Hit=24, Victory=109, Yield=83)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.037, 0.318, 0.37, 0.614)
    listen = beat("Idle", 0.437, 0.711, 0.796, 0.992)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    tuck = act(0, 17, 29, 41)
    wind = act(12, 31, 34, 48)
    drive = act(30, 46, 52, 72)
    swing = act(34, 50, 50, 71)
    follow = act(50, 63, 66, 87)
    recover = act(63, 77, 79, 93)
    flinch = beat("Hit", 0, 0.221, 0.331, 0.696)
    stagger = beat("Hit", 0.261, 0.564, 0.619, 0.997)
    breakloaf = beat("Victory", 0, 0.297, 0.386, 0.57)
    show = beat("Victory", 0.329, 0.551, 0.777, 0.994)
    trip = beat("Yield", 0, 0.133, 0.176, 0.361)
    sink = beat("Yield", 0.116, 0.553)
    bow = beat("Yield", 0.39, 0.886)
    shift = V(
        (
            0.013 * breath
            - 0.039 * step
            + 0.043 * tuck
            + 0.071 * wind
            - 0.037 * drive
            + 0.021 * recover
            - 0.064 * flinch
            + 0.039 * stagger
            - 0.049 * breakloaf
            + 0.036 * show
            - 0.076 * trip
            + 0.037 * sink,
            0.009 * breath
            + 0.017 * step
            + 0.031 * tuck
            + 0.034 * wind
            - 0.319 * drive
            - 0.051 * follow
            + 0.036 * recover
            + 0.044 * flinch
            - 0.039 * stagger
            - 0.021 * breakloaf
            + 0.018 * show
            + 0.033 * trip
            - 0.061 * sink,
            -0.004 * abs(breath)
            - 0.021 * rock
            - 0.031 * step**2
            - 0.027 * tuck
            - 0.018 * wind
            - 0.119 * drive
            - 0.031 * follow
            - 0.021 * flinch
            - 0.036 * stagger
            - 0.036 * breakloaf
            - 0.013 * show
            - 0.027 * trip
            - 0.177 * sink
            - 0.039 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.021 * breath
        + 0.051 * sniff
        - 0.029 * listen
        + 0.046 * step
        + 0.076 * tuck
        - 0.137 * wind
        + 0.214 * drive
        + 0.117 * follow
        - 0.083 * recover
        - 0.171 * flinch
        + 0.124 * stagger
        + 0.13 * breakloaf
        - 0.163 * show
        - 0.087 * trip
        + 0.199 * sink
        + 0.212 * bow
    )
    yaw = (
        0.093 * listen
        + 0.112 * step
        - 0.114 * tuck
        - 0.363 * wind
        + 0.551 * drive
        + 0.139 * follow
        - 0.19 * recover
        + 0.179 * flinch
        - 0.16 * stagger
        - 0.17 * breakloaf
        + 0.259 * show
        - 0.133 * trip
        + 0.178 * bow
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.041 * step
            + 0.127 * wind
            - 0.086 * drive
            + 0.093 * flinch
            - 0.096 * show
            - 0.129 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.094 * sniff
            - 0.281 * listen
            - 0.054 * step
            + 0.123 * tuck
            + 0.231 * wind
            - 0.413 * drive
            - 0.177 * follow
            + 0.189 * recover
            + 0.116 * flinch
            - 0.197 * stagger
            + 0.194 * breakloaf
            - 0.231 * show
            + 0.107 * bow,
        )
        @ Q(
            X,
            0.023 * breath
            + 0.136 * sniff
            - 0.061 * listen
            + 0.037 * step
            + 0.091 * tuck
            + 0.151 * wind
            - 0.176 * drive
            + 0.135 * follow
            - 0.13 * flinch
            + 0.083 * stagger
            + 0.156 * breakloaf
            - 0.181 * show
            + 0.217 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.027 * breath
            + 0.093 * sniff
            + 0.045 * step
            + 0.109 * wind
            + 0.151 * drive
            + 0.137 * flinch
            + 0.126 * breakloaf
            + 0.161 * show * (1 + 0.49 * sin(5 * p))
            + 0.083 * bow,
        ),
    )
    key(
        "Breathe",
        Q(
            X,
            0.046 * breath
            + 0.096 * sniff * sin(7 * p)
            + 0.073 * step
            + 0.081 * wind
            + 0.13 * drive
            + 0.123 * flinch
            + 0.129 * show
            - 0.117 * sink,
        ),
    )
    key(
        "Cap",
        Q(
            Y,
            0.034 * breath
            + 0.061 * listen
            - 0.073 * step
            + 0.131 * wind
            - 0.141 * drive
            + 0.114 * follow
            - 0.13 * flinch
            + 0.173 * show
            - 0.097 * bow,
        ),
    )
    key(
        "Apron",
        Q(
            X,
            0.026 * breath
            - 0.121 * step
            - 0.186 * drive
            + 0.151 * follow
            + 0.13 * flinch
            - 0.158 * show
            - 0.227 * sink,
        ),
    )
    key(
        "Knot",
        Q(
            Y,
            0.091 * breath
            - 0.127 * step
            + 0.139 * wind
            - 0.179 * drive
            + 0.149 * flinch
            + 0.139 * show
            - 0.119 * bow,
        ),
    )
    key(
        "Tie",
        Q(
            X,
            0.059 * breath
            + 0.214 * step
            - 0.179 * wind
            + 0.283 * drive
            - 0.234 * follow
            + 0.219 * flinch
            - 0.219 * show
            + 0.263 * bow,
        ),
    )
    key(
        "Jacket",
        Q(
            X,
            0.036 * breath
            + 0.071 * step
            + 0.123 * wind
            - 0.161 * drive
            + 0.093 * flinch
            - 0.123 * show
            - 0.14 * sink,
        ),
    )
    blink = (
        beat("Idle", 0.341, 0.371, 0.379, 0.426)
        + act(24, 27, 28, 31)
        + beat("Hit", 0, 0.117, 0.319, 0.493)
        + beat("Victory", 0.153, 0.186, 0.214, 0.259)
        + bow
    )
    # Cradle the bread in his left hand and cant the peel clear of
    # both ears on the backswing. The loaf stays with him when he falls.
    cradle = Q(
        X,
        0.091 * sniff
        + 0.093 * step
        + 0.181 * tuck
        - 0.127 * wind
        - 0.217 * drive
        + 0.116 * recover
        + 0.183 * flinch
        - 0.113 * breakloaf
        + 0.191 * show
        + 0.301 * bow,
    ) @ Q(
        Z,
        0.091 * breath
        + 0.107 * step
        + 0.219 * wind
        - 0.217 * drive
        + 0.109 * flinch
        - 0.341 * show
        + 0.39 * bow,
    )
    bread = (
        world(cage)
        + shift
        + spine @ (world(loaf) - world(cage))
        + V(
            (
                0.017 * step
                - 0.043 * tuck
                - 0.071 * wind
                + 0.039 * drive
                + 0.061 * flinch
                - 0.103 * breakloaf
                - 0.038 * show
                - 0.067 * bow,
                -0.013 * sniff
                + 0.024 * step
                + 0.012 * wind
                + 0.016 * drive
                - 0.051 * flinch
                - 0.123 * breakloaf
                - 0.037 * show
                - 0.061 * bow,
                0.017 * breath
                + 0.026 * step
                + 0.107 * tuck
                + 0.113 * wind
                + 0.061 * drive
                + 0.033 * follow
                + 0.079 * flinch
                + 0.211 * breakloaf
                + 0.289 * show
                - 0.083 * bow,
            )
        )
    )
    key("Crust", cradle, bread - world(loaf))
    lift = (
        0.021 * breath
        + 0.03 * listen
        + 0.071 * abs(step)
        + 0.109 * tuck
        + 0.218 * wind
        + 0.069 * flinch
        + 0.077 * breakloaf
        + 0.106 * show
        - 0.026 * bow
    )
    carry = world(grip) + V(
        (
            -0.039 * listen
            - 0.033 * step
            - 0.09 * tuck
            - 0.153 * wind
            - 0.055 * follow
            - 0.046 * recover
            - 0.131 * flinch
            - 0.073 * show
            - 0.169 * sink,
            0.018 * breath
            - 0.16 * step
            + 0.043 * tuck
            + 0.227 * wind
            - 0.241 * follow
            - 0.077 * recover
            + 0.14 * flinch
            - 0.141 * breakloaf
            + 0.174 * show
            - 0.163 * bow,
            lift,
        )
    )
    rotation = (
        Q(
            Z,
            0.079 * step
            + 0.173 * wind
            + 0.513 * swing
            + 0.111 * follow
            + 0.137 * flinch
            - 0.291 * show
            - 0.217 * bow,
        )
        @ Q(
            Y,
            -0.039 * breath
            + 0.083 * step
            - 0.161 * tuck
            - 0.641 * wind
            + 0.053 * swing
            - 0.271 * follow
            - 0.221 * flinch
            - 0.233 * show
            - 0.364 * sink,
        )
        @ Q(
            X,
            0.051 * breath
            + 0.13 * step
            + 0.174 * tuck
            - 0.418 * wind
            + 1.983 * swing
            + 0.73 * follow
            + 0.311 * recover
            - 0.169 * flinch
            + 0.163 * breakloaf
            - 0.131 * show
            + 1.319 * sink,
        )
    )
    goal = V((0, -1.62, 1.13)) - rotation @ (world(peel) - world(grip))
    carry = carry.lerp(goal, swing)
    carry[2] = max(
        carry[2], 0.021 - (rotation @ (world((242, 1146, 161)) - world(grip)))[2]
    )
    key("Peel", rotation, carry - world(grip))
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.057 * breath
                    + 0.111 * sniff
                    - 0.183 * listen
                    + 0.127 * step
                    - 0.141 * wind
                    + 0.113 * drive
                    - 0.127 * recover
                    + 0.179 * flinch
                    - 0.123 * breakloaf
                    + 0.164 * show
                    + 0.076 * bow
                ),
            )
            @ Q(
                X,
                0.073 * breath
                - 0.113 * sniff
                + 0.163 * listen * s
                + 0.129 * step
                - 0.217 * wind
                + 0.161 * drive
                - 0.146 * follow
                - 0.271 * flinch
                + 0.114 * stagger
                - 0.171 * show
                - 0.421 * sink,
            ),
        )
        key(
            "EarTip" + k,
            Q(
                X,
                s
                * (
                    -0.071 * breath
                    + 0.147 * sniff
                    - 0.213 * listen
                    + 0.124 * step
                    + 0.216 * wind
                    - 0.264 * swing
                    + 0.191 * recover
                    + 0.219 * flinch
                    + 0.231 * show
                    + 0.271 * bow
                ),
            ),
        )
        key(
            "Lid" + k,
            Q(
                X,
                0.067 * sniff
                + 0.074 * step
                + 0.117 * drive
                + 0.146 * stagger
                + 0.107 * show
                - 0.271 * blink,
            ),
            -Z * (0.014 * blink),
        )
        key(
            "Whisker" + k,
            Q(
                Y,
                s
                * (
                    0.071 * breath
                    + 0.129 * sniff * sin(p * 7)
                    + 0.081 * step
                    - 0.119 * wind
                    + 0.137 * drive
                    + 0.127 * flinch
                    - 0.131 * show
                    + 0.171 * bow
                ),
            ),
        )
        key(
            "Cuff" + k,
            Q(
                Y,
                s
                * (
                    0.026 * breath
                    + 0.063 * step
                    - 0.104 * wind
                    + 0.087 * drive
                    + 0.091 * flinch
                    - 0.093 * show
                    + 0.064 * sink
                ),
            ),
        )
        key(
            "Breeches" + k,
            Q(
                Y,
                s
                * (
                    -0.021 * breath
                    + 0.039 * step
                    - 0.071 * drive
                    + 0.049 * flinch
                    - 0.061 * show
                    - 0.087 * bow
                ),
            ),
        )
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                target = (
                    carry + rotation @ (w - world(grip))
                    if s < 0
                    else bread + cradle @ (w - world(loaf))
                )
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.103 * s * step - 0.153 * drive * (s > 0),
                        0.093 * max(0, -s * step),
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
                        0.039 * breath
                        + 0.119 * step
                        + 0.217 * wind
                        - 0.191 * drive
                        + 0.167 * recover
                        + 0.201 * flinch
                        - 0.163 * show
                        + 0.119 * bow,
                    ),
                )
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
