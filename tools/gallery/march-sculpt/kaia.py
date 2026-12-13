"""Kaia Whet. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the stone mitts, embroidered robe and spotted tail independently.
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
    "Kaia Whet", bpy.data.armatures.new("Warden of the cooling arch")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Banked embers", bpy.data.meshes.new("Kaia Whet"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1793)
rand = rng.uniform
panel = paint(
    "Kaia Whet's register",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/kaia_whet.png",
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
S = 543


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1176 - y) / S))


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
root = (397, 532, -7)
cage = (411, 336, 13)
neck = (404, 127, 56)
arms = {
    -1: ((281, 278, 63), (223, 449, 146), (346, 405, 265)),
    1: ((515, 266, -44), (591, 433, 67), (566, 415, 237)),
}
legs = {
    -1: ((329, 548, 55), (302, 836, 104), (293, 1117, 119)),
    1: ((474, 548, -47), (531, 837, 39), (533, 1117, -37)),
}
tail = [
    (371, 687, -189),
    (267, 804, -273),
    (121, 956, -257),
    (51, 998, -197),
    (44, 1061, -94),
    (56, 1113, -49),
    (91, 1122, 11),
]
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (422, 108, 146), "Head")
joint("Nose", (458, 80, 181), "Head")
joint("Medal", (433, 215, 147), "Spine")
joint("Hood", (389, 81, -37), "Head")
joint("Stays", (421, 308, 116), "Spine")
joint("Skirt", root, "Root")
joint("Train", root, "Root")
for i in range(len(tail) - 1):
    joint(
        "Tail" if not i else f"Tail.{i}",
        tail[i],
        "Root" if not i else ("Tail" if i == 1 else f"Tail.{i-1}"),
        tail[i + 1],
    )
for s in (-1, 1):
    k = "." + str(s)
    joint("Lid" + k, (421 + s * 42, 66, 131), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2])
    joint("Mitt" + k, arms[s][2], "Hand" + k)
    joint("Drape" + k, (403 + s * 133, 304, 51), "Spine")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Panel" + k, root, "Root")
    joint("Mantle" + k, arms[s][0], "Arm" + k)
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.004, 0.003, 0.002), 0, 0.52)
jet = enamel("Jet bead", (0.006, 0.004, 0.002), 0, 0.121)
wet = enamel("Wet obsidian", (0.021, 0.017, 0.013), 0, 0.327)
throat = enamel("Ash", (0.049, 0.037, 0.027), 0, 0.371)
amber = enamel("Molten amber", (0.514, 0.167, 0.006), 0.04, 0.179, 0.039)
lemon = enamel("Sulphur", (0.744, 0.352, 0.019), 0.023, 0.281)
flare = enamel("Hearth glow", (0.947, 0.813, 0.547), light=0.73)
silk = enamel("Peat", (0.051, 0.035, 0.021))
hemp = enamel("Cord", (0.171, 0.072, 0.023))
linen = enamel("Weft", (0.293, 0.167, 0.071))
suede = enamel("Suede", (0.107, 0.061, 0.031))


# Labial fold cuts a thin crescent across the tapered snout. High-set
# orbital ridges enclose two dark glass pupils in radial amber irises.
def skull(x, y, z):
    a = 0.529
    return V(
        (396 + x * cos(a) + z * sin(a), y - 0.038 * x, 56 + z * cos(a) - x * sin(a))
    )


b.bone = "Spine"


def neckskin(t, v):
    a = tau * t
    r = 56 + 28 * v + 2.73 * sin(v * 19) + 2.16 * cos(13 * a + 4 * v)
    return V((397 + r * sin(a), 86 + 144 * v, 28 + r * cos(a)))


grid("Neck", neckskin, 54, 23, wet)
for i in range(23):
    t = rand(-0.347, 0.347)
    v = rand(0.23, 0.77)
    rw = rand(2, 6)
    rh = rand(3, 9)

    def fleck(u, w):
        angle = t + w * cos(tau * u) * rw / 442
        p = neckskin(angle, v + w * sin(tau * u) * rh / 144)
        return p + V((sin(tau * angle), 0, cos(tau * angle))) * (0.79 + 0.33 * (1 - w))

    grid("Throat marking", fleck, 13, 4, lemon if i % 4 else amber)
b.bone = "Head"


def mask(t, v):
    a = t * tau
    y, z, r, h = rows(
        [
            (29, -18, 1, 1),
            (31, -11, 37, 39),
            (39, -9, 59, 61),
            (54, 3, 74, 84),
            (68, 11, 81, 96),
            (81, 16, 84, 104),
            (94, 19, 87, 103),
            (103, 16, 83, 96),
            (114, 11, 72, 81),
            (121, 6, 59, 61),
            (129, 0, 31, 38),
            (132, -9, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    f = 12 * peak(abs(x), 51, 19) * peak(y, 49, 13)
    return skull(x, y - f, z + (h + f) * cos(a))


grid("Mantle skin", mask, 96, 49, wet)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"
    for i in range(61):
        p = mask(s * rand(0.043, 0.311), rand(0.242, 0.714))
        orb(p, rand(0.6, 2.47), rand(0.81, 2.47), 1.53, throat)
    for i in range(27):
        t = rand(0.031, 0.289)
        p = mask(s * t, rand(0.372, 0.631))
        r = rand(0.91, 3.19) * (1 + 0.79 * t)
        orb(p, r, r * 1.13, r * 0.71, lemon if i % 4 else amber)

    def socket(t, v):
        a = t * tau
        u = 18 * cos(a) * v
        return skull(
            s * (52 + u), 66 + 15 * sin(a) * v - u * 0.163, 94 - 0.693 * u - 13 * v * v
        )

    grid("Orbit", socket, 39, 17, black)
    for i in range(2):
        line(lambda t: socket(t, 1.011 + 0.211 * i), 4.09 + 1.39 * i, wet, 39, 9)

    def iris(t, v):
        a = t * tau
        x = 11.51 * cos(a) * v
        return skull(
            s * (52 + x), 66 + 11.39 * sin(a) * v, 97 - 0.693 * x - 4.77 * v * v
        )

    grid("Iris", iris, 39, 11, amber)
    for j in range(31):
        a = j / 31
        line(
            [iris(a, 0.441) + Z * 0.48, iris(a, rand(0.721, 0.991)) + Z * 0.51],
            (0.819, 0.113),
            lemon if j % 3 else brass,
            5,
        )
    grid("Round pupil", lambda t, v: iris(t, 0.639 * v) + Z * 1.03, 31, 11, jet)
    orb(iris(0.609, 0.537) + Z * 2.34, 1.73, 1.69, 1.81, flare)
    orb(iris(0.044, 0.567) + Z * 2.19, 0.819, 1.09, 0.71, flare)
    b.bone = "Lid" + k

    def lid(t, v):
        return socket(0.5 + 0.5 * t, 1.016 + 0.497 * v) + Z * 3.41

    grid("Lowering lid", lid, 23, 7, wet)
    line(lambda t: lid(t, 0.016), 1.84, throat, 27)
    b.bone = "Nose"
    p = skull(s * 23, 84, 116)
    orb(p, 5.83, 4.11, 5.31, throat)
    orb(p + Z * 3.09, 3.41, 2.63, 4.03, jet)
b.bone = "Head"


def lip(t):
    a = (2 * t - 1) * 1.337
    return skull(85 * sin(a), 102 + 3 * cos(a * 4), 19 + 105 * cos(a))


line(lip, 2.73, black, 53, 8)
line(lambda t: lip(t) - D * 3, 1.41, throat, 49)
b.bone = "Jaw"


def mandible(t, v):
    a = (2 * t - 1) * 1.337
    r = 1 - 0.571 * v**2
    return skull(
        85 * sin(a) * r,
        103 + 3 * cos(a * 4) * (1 - v) + 29 * sin(pi * 0.5 * v),
        19 + 105 * cos(a) * r - 32 * v * v,
    )


grid("Jaw", mandible, 59, 13, wet)
for i in range(2):
    line(lambda t: mandible(t, 0.117 * i), 1.17, throat, 51)


# Wet felt hangs in long narrow folds. The woven band carries a
# continuous vine of paired leaves with a pointed break at the waist.
def border(path, w, stitches):
    def seam(t, v):
        p = path(t)
        u = (path(min(1, t + 0.001)) - path(max(0, t - 0.001))).normalized().cross(Z)
        return p + u * ((v - 0.5) * w) + Z * (2.71 * sin(pi * v))

    grid(
        "Brocade",
        seam,
        stitches * 2,
        9,
        panel,
        lambda t, v: (409 + 14 * v, 712 + 91 * t),
    )
    for j in (0.019, 0.981):
        line(lambda t: seam(t, j), 1.47, hemp, stitches * 2)
    for i in range(stitches):
        for j in (0, 1):
            line(
                lambda t: seam((i + 0.711 * t) / stitches, 0.5 + (j - 0.5) * 0.761 * t)
                + Z * 1.13,
                (1.83, 0.711),
                brass,
                4,
            )


b.bone = "Spine"


def robe(t, v):
    a = t * tau
    r = rows(
        [
            (59, 56),
            (99, 91),
            (143, 124),
            (151, 137),
            (143, 123),
            (113, 117),
            (124, 121),
        ],
        v,
    )
    f = 3.19 * sin(21 * a + 7 * v) + 7.43 * sin(a * 11 - 3 * v)
    return V((403 + (r[0] + f) * sin(a), 166 + 307 * v, 21 + (r[1] + f) * cos(a)))


grid(
    "Cassock", robe, 87, 49, panel, lambda t, v: (303 + 21 * cos(t * tau), 269 + 73 * v)
)
b.bone = "Stays"
border(
    curve([(337, 173, 77), (397, 206, 149), (463, 243, 177), (501, 281, 161)]), 31, 17
)
border(
    curve([(471, 173, 64), (487, 237, 183), (451, 286, 176), (407, 331, 154)]), 28, 19
)
for i in range(5):

    def belt(t, v):
        a = t * tau
        r = 144 + 4 * sin(a * 13 - v * 4) + 11 * sin(pi * v)
        return V(
            (
                404 + r * sin(a),
                314 + i * 16 + 31 * v + 29 * cos(a + i * 0.71),
                19 + r * cos(a),
            )
        )

    grid(
        "Sash",
        belt,
        71,
        13,
        panel,
        lambda t, v: (446 + 23 * sin(t * tau), 343 + 27 * v),
    )
    line(lambda t: belt(t, 0.116), 1.93, hemp, 49)
b.bone = "Medal"
for i in range(3):
    line(
        [(475, 208 + i * 8, 182), (486, 204 + i * 8, 179), (490, 201 + i * 8, 169)],
        2.49,
        gold,
        9,
    )
b.bone = "Skirt"


def skirt(t, v):
    a = tau * t
    r = 119 + 103 * v + 13 * cos(a * 19 + 3 * v) + 5 * sin(a * 37 - 4 * v)
    return V(
        (
            403 + r * sin(a),
            388 + 737 * v + 11 * cos(a * 7) * v,
            11 + (r - 13 * v) * cos(a),
        )
    )


grid(
    "Underdress",
    skirt,
    151,
    49,
    panel,
    lambda t, v: (442 + 28 * sin(t * tau * 9), 553 + 527 * v),
)
for j in (0.923, 0.99):
    line(lambda t: skirt(t, j), 3.19, hemp, 177)
b.bone = "Train"
border(lambda t: skirt(0.011 + 0.023 * t, t * 0.939) + Z * 13, 29, 59)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Panel" + k

    def panelcut(t, v):
        a = s * (0.061 + 0.163 * v + 3.19 * t)
        f = 7 * sin(a * 16 + 3 * v) + 4.41 * cos(a * 33 - 4 * v)
        r = 143 + 119 * v + f
        return V(
            (
                403 + 41 * (1 - t) ** 4 + r * sin(a),
                371 + (443 + 231 * sin(pi * t) + 27 * cos(7 * a)) * v,
                r * cos(a),
            )
        )

    grid(
        "Overrobe",
        panelcut,
        83,
        41,
        panel,
        lambda t, v: (326 + 27 * cos(t * tau * 5), 633 + 194 * v),
    )
    border(lambda v: panelcut(0.003, v) + Z * 7, 31, 36)
    border(lambda t: panelcut(t * 0.216, 0.981) + Z * 5, 21, 17)
    b.bone = "Drape" + k

    def fall(t, v):
        a = s * (0.641 + 2.57 * t + 0.227 * v)
        r = 157 + 137 * v + 11 * cos(a * 17 - v * 4) + 4.71 * sin(a * 31)
        return V(
            (
                403 + r * sin(a),
                191 + v * (691 + 123 * sin(t * 4) + 17 * cos(a * 9) + 9 * sin(a * 31)),
                r * cos(a) - 46 * v,
            )
        )

    grid(
        "Cape",
        fall,
        87,
        31,
        panel,
        lambda t, v: (245 + 23 * sin(3 * t * tau), 583 + 179 * v),
    )
    for i in range(121):
        t = rand(0.01, 0.99)
        line(
            [fall(t, 0.963), fall(t, 1), fall(t, 1) + D * rand(2, 33)],
            (rand(0.89, 3.24), 0.04),
            silk if i % 3 else hemp,
            6,
        )
b.bone = "Hood"


def hood(t, v):
    y, r, gap = rows(
        [
            (9, 0.1, 0),
            (12, 39, 0),
            (19, 74, 0),
            (31, 98, 0),
            (44, 106, 1.056),
            (72, 109, 1.41),
            (117, 113, 1.33),
            (173, 121, 1.17),
            (226, 147, 1.07),
            (273, 161, 0.891),
            (341, 184, 0.674),
        ],
        v,
    )
    a = gap + t * (tau - 2 * gap)
    f = (4 * sin(13 * a + v * 3) + 1.53 * cos(a * 19)) * min(1, 11 * v)
    return V(
        (392 + (r + f) * sin(a), y + 7 * sin(a * 7) * v, 29 + (r + f) * cos(a) - 36 * v)
    )


grid(
    "Cowl",
    hood,
    107,
    43,
    panel,
    lambda t, v: (282 + 11 * sin(5 * t * tau), 177 + 138 * v),
)
for i in range(2):
    line(lambda t: hood(t, 0.298 + i * 0.004), 2.67, hemp if i else silk, 99)
    for j in (0, 1):
        line(
            lambda t: hood(abs(j - i * 0.011), 0.3 + 0.7 * t),
            2.13,
            hemp if i else silk,
            61,
        )
for s in (-1, 1):

    def edge(t, v):
        p = curve(
            [
                (395 + s * 54, 31, 114),
                (398 + s * 89, 67, 62),
                (391 + s * 111, 158, 77),
                (403 + s * 98, 251, 139),
                (426 + s * 71, 341, 176),
                (448 + s * 39, 403, 146),
            ]
        )(t)
        return p + V((s * (v - 0.5) * 46, 0, 11 * sin(v * 3 * pi + 7 * t)))

    grid("Hood edge", edge, 47, 17, panel, lambda t, v: (269 + 16 * v, 101 + 211 * t))
    line(lambda t: edge(t, 0.023), 2.91, hemp, 37)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([a.lerp(e, -0.233), a, a.lerp(e, 0.647), e, e.lerp(w, 0.163)])
    upper = baton(
        path,
        lambda t, v: 51 + 7 * cos(7 * v * tau + 11 * t) + 3 * cos(21 * v * tau - 4 * t),
        lambda t, v: (302 + 23 * sin(tau * v), 276 + 71 * t),
        39,
        34,
    )
    b.bone = "Mantle" + k
    for i in range(2):

        def flap(t, v):
            f = 0.013 + 0.593 * v + 0.177 * i
            return path(f).lerp(upper(f, t), 1.39 + 0.271 * v)

        grid(
            "Mantle",
            flap,
            39,
            17,
            panel,
            lambda t, v: (291 + 19 * sin(t * tau), 231 + 114 * v),
        )
        line(lambda t: flap(t, 0.971), 2.81, silk, 41)
    b.bone = "Forearm" + k
    path = curve([e.lerp(w, -0.241), e, e.lerp(w, 0.51), w])
    lower = baton(
        path,
        lambda t, v: 49
        + 13 * t
        + 8 * cos(11 * v * tau + 7 * t)
        + 6.31 * cos(24 * t + 4 * v * tau),
        lambda t, v: (318 + 23 * cos(tau * v), 358 + 29 * t),
        39,
        31,
    )
    for j in range(3):
        line(
            lambda t: lower(0.417 + 0.173 * j + 0.043 * cos(14 * t), t),
            2.31,
            hemp if j == 2 else silk,
            37,
        )
    b.bone = "Sleeve" + k

    def bell(t, v):
        r = 57 - 27 * v + 6 * sin(7 * t * tau - v * 3)
        return e + V(
            (
                r * sin(t * tau) + s * 13 * v,
                -33 + v * (361 + 31 * cos(5 * t * tau) + 9 * sin(27 * t * tau)),
                r * cos(t * tau) - 36 * v,
            )
        )

    grid(
        "Sleeve",
        bell,
        61,
        23,
        panel,
        lambda t, v: (263 + 21 * sin(t * tau), 505 + 103 * v),
    )
    line(lambda t: bell(t, 0.981), 2.19, silk, 51)
    b.bone = "Hand" + k
    orb(w, 59, 59, 56, throat, 23)
    line(
        lambda t: w + V((61 * sin(t * tau), -13, 57 * cos(t * tau))), 8.31, brass, 37, 9
    )
    b.bone = "Mitt" + k

    # Shattered basalt, bevelled in eight planes around a lancet relief.
    def mitt(t, v):
        h, r, z = rows(
            [
                (-21, 41, 0),
                (0, 54, 6),
                (31, 58, 14),
                (91, 59, 32),
                (135, 54, 44),
                (151, 39, 49),
                (154, 1, 49),
            ],
            v,
        )
        x, d = rows(
            [
                (-0.71, 1),
                (0.71, 1),
                (1, 0.67),
                (1, -0.66),
                (0.61, -1),
                (-0.61, -1),
                (-1, -0.73),
                (-1, 0.64),
                (-0.71, 1),
            ],
            t,
        )
        return w + V((x * r - 0.241 * s * h, h, z + d * r))

    grid(
        "Stone mitt",
        mitt,
        8,
        6,
        panel,
        lambda t, v: (379 + 31 * cos(t * tau), 447 + 86 * v),
    )
    for i in range(2):

        def arch(t):
            x, y = rows(
                [
                    (-31, 117),
                    (-31, 57),
                    (-19, 41),
                    (0, 27),
                    (19, 41),
                    (31, 57),
                    (31, 117),
                ],
                t,
            )
            return w + V(
                (
                    x * (1 - 0.249 * i) - 0.241 * s * y,
                    y + 11 * i,
                    66 + 0.287 * y + 4 * i,
                )
            )

        line(arch, 3.41 if not i else 2.01, hemp if not i else silk, 23)
    line(
        [
            w - D * 7,
            w - X * s * 51 + D * 29 + Z * 16,
            w - X * s * 77 + D * 59 + Z * 29,
            w - X * s * 76 + D * 83 + Z * 43,
        ],
        (23, 16),
        throat,
        17,
        8,
    )
    for i in range(27):
        p = mitt(rand(0.01, 0.216), rand(0.347, 0.671))
        line(
            [p, p + D * 4 + X * s * 3, p + D * rand(6, 16) - X * s * 3],
            (0.96, 0.11),
            hemp if i % 5 == 0 else silk,
            5,
        )
b.bone = "Tail"
path = curve(tail)


def radius(t):
    return (72 - 57 * t) * (1 - t**24)


def point(t, v):
    p = path(t)
    axis = (path(t + 0.001) - path(t - 0.001)).normalized()
    u = axis.cross(Y).normalized()
    w = u.cross(axis)
    return p + radius(t) * (u * cos(v * tau) + w * sin(v * tau))


grid("Tail", point, 94, 27, wet)
for i in range(73):
    t = rand(0.071, 0.969)
    p = point(t, rand(0, 1))
    r = radius(t) * rand(0.061, 0.181)
    orb(p, r, r * 1.33, r, lemon if i % 4 == 0 else throat, 7)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 31, a, e], (36, 31), silk, 19, 11)
    b.bone = "Calf" + k
    line([e - D * 17, e.lerp(w, 0.537) - Z * 14, w], (32, 21), wet, 23, 14)
    b.bone = "Foot" + k
    orb(w + D * 14 + Z * 21, 41, 31, 51, wet, 19)
    for j in range(4):
        u = j - 1.5
        p = w + V((u * 19, 31, 43))
        q = p + V((7 * u + 7, 14, 61 - 12 * abs(u)))
        line([w, p, p.lerp(q, 0.751) - D * 6, q], (17, 11), wet, 18, 9)
        orb(q, 12, 15, 17, wet, 12)
        orb(p - D * 13, 3, 3, 3, throat)
finish(body, rig, None)
groups = body.vertex_groups
groups.new(name="Root")
for i in range(1, 6):
    groups.new(name=f"Tail.{i}")
points = list(map(world, tail))


def tailname(i):
    return f"Tail.{i}" if i else "Tail"


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1176 - v.co.z * S
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    s = 1 if label.endswith(".1") else -1
    if label in ("Spine", "Stays") and y > 397:
        other = "Root"
        t = (y - 397) / 138
    elif label.startswith("Panel.") or label in ("Train", "Skirt"):
        other = "Root"
        t = (671 - y) / 221
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[s][-1])
        t = (0.123 - (v.co - w).length) / 0.073
    elif label == "Tail":
        nearest = None
        for i, (p, q) in enumerate(zip(points, points[1:])):
            axis = q - p
            u = max(0, min(1, (v.co - p).dot(axis) / axis.length_squared))
            dist = (v.co - p - axis * u).length
            if not nearest or dist < nearest[0]:
                nearest = (dist, i + u)
        f = max(0, min(4.999999, nearest[1] - 0.5))
        i = int(f)
        groups[label].add([v.index], 0, "REPLACE")
        label = tailname(i)
        other = tailname(i + 1)
        t = f - i
    elif label == "Head" and y > 103:
        other = "Jaw"
        t = (y - 103) / 14
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=127, Move=56, Attack=96, Hit=28, Victory=111, Yield=86)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    look = beat("Idle", 0.074, 0.261, 0.441, 0.814)
    sniff = beat("Idle", 0.321, 0.481, 0.529, 0.77)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    draw = act(0, 21, 25, 39)
    twist = act(16, 34, 37, 49)
    drive = act(31, 47, 55, 73)
    strike = act(38, 49, 49, 68)
    ring = act(49, 54, 57, 71)
    reel = act(57, 73, 77, 94)
    flinch = beat("Hit", 0, 0.241, 0.299, 0.648)
    duck = beat("Hit", 0.219, 0.516, 0.636, 0.997)
    count = beat("Victory", 0, 0.24, 0.334, 0.533)
    salute = beat("Victory", 0.297, 0.506, 0.774, 0.996)
    trip = beat("Yield", 0, 0.149, 0.171, 0.311)
    sink = beat("Yield", 0.091, 0.571)
    bow = beat("Yield", 0.37, 0.897)
    shift = V(
        (
            0.011 * breath
            + 0.047 * step
            + 0.031 * draw
            - 0.047 * twist
            + 0.047 * drive
            - 0.037 * reel
            - 0.071 * flinch
            + 0.039 * duck
            + 0.033 * count
            - 0.041 * salute
            + 0.071 * trip
            - 0.063 * sink,
            0.007 * breath
            - 0.017 * sniff
            + 0.017 * step
            + 0.031 * draw
            + 0.027 * twist
            - 0.501 * drive
            - 0.041 * reel
            + 0.063 * flinch
            - 0.029 * duck
            + 0.031 * count
            + 0.017 * salute
            + 0.043 * trip
            - 0.069 * sink,
            -0.005 * abs(breath)
            - 0.007 * sniff
            - 0.021 * rock
            - 0.031 * step**2
            - 0.026 * draw
            - 0.027 * twist
            - 0.209 * drive
            - 0.031 * reel
            - 0.026 * flinch
            - 0.041 * duck
            - 0.027 * count
            - 0.016 * salute
            - 0.018 * trip
            - 0.171 * sink
            - 0.041 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.023 * breath
        + 0.061 * sniff
        - 0.031 * look
        + 0.053 * step
        + 0.093 * draw
        - 0.109 * twist
        + 0.184 * drive
        + 0.091 * reel
        - 0.14 * flinch
        + 0.176 * duck
        + 0.138 * count
        - 0.191 * salute
        - 0.143 * trip
        + 0.161 * sink
        + 0.196 * bow
    )
    yaw = (
        -0.103 * look
        + 0.097 * step
        + 0.171 * draw
        + -0.233 * twist
        + 0.296 * drive
        - 0.197 * reel
        + 0.214 * flinch
        - 0.161 * duck
        + 0.171 * count
        - 0.223 * salute
        - 0.217 * trip
        + 0.146 * bow
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.051 * step
            - 0.096 * twist
            + 0.11 * drive
            + 0.121 * flinch
            - 0.091 * salute
            + 0.173 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Stays",
        Q(
            X,
            0.033 * breath
            + 0.051 * step
            + 0.071 * draw
            - 0.077 * drive
            + 0.063 * flinch
            - 0.091 * salute
            + 0.076 * sink,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.267 * look
            + 0.116 * sniff
            - 0.049 * step
            - 0.131 * draw
            + 0.074 * twist
            - 0.493 * drive
            + 0.147 * reel
            + 0.121 * flinch
            - 0.263 * duck
            - 0.281 * count
            + 0.138 * salute
            + 0.137 * bow,
        )
        @ Q(
            X,
            0.027 * breath
            + 0.171 * sniff
            - 0.074 * look
            + 0.036 * step
            + 0.126 * draw
            + 0.081 * twist
            - 0.162 * drive
            + 0.131 * reel
            - 0.127 * flinch
            + 0.118 * duck
            + 0.191 * count
            - 0.161 * salute
            + 0.241 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.021 * breath
            + 0.043 * sniff
            + 0.041 * step
            + 0.097 * drive
            + 0.113 * flinch
            + 0.074 * count * (1 + 0.63 * sin(6 * p))
            + 0.154 * salute
            + 0.072 * bow,
        ),
    )
    key(
        "Nose",
        Q(
            X,
            0.017 * breath
            + 0.071 * sniff * sin(6 * p)
            + 0.061 * step
            + 0.081 * twist
            + 0.096 * drive
            + 0.103 * flinch
            + 0.111 * salute
            - 0.086 * sink,
        ),
    )
    key(
        "Medal",
        Q(
            Y,
            0.039 * breath
            + 0.087 * step
            - 0.097 * draw
            + 0.121 * twist
            - 0.137 * drive
            + 0.146 * flinch
            - 0.177 * salute
            + 0.059 * bow,
        ),
    )
    blink = (
        beat("Idle", 0.641, 0.691, 0.719, 0.787)
        + act(29, 32, 33, 36)
        + beat("Hit", 0, 0.104, 0.291, 0.519)
        + beat("Victory", 0.151, 0.197, 0.263, 0.331)
        + bow
    )
    # Brace with the right arm. The left mitt drags through the apex
    # before the whole torso drops. Palm and basalt travel together.
    key(
        "Hood",
        Q(
            X,
            0.038 * breath
            + 0.057 * step
            - 0.081 * twist
            + 0.131 * strike
            - 0.123 * ring
            + 0.163 * flinch
            - 0.093 * salute
            + 0.117 * bow,
        ),
    )
    lift = 0.056 * rock + 0.209 * drive + 0.043 * duck + 0.171 * sink + 0.087 * bow
    key(
        "Skirt",
        Q(X, 0.033 * step - 0.141 * drive + 0.064 * reel - 0.09 * sink),
        Z * lift,
    )
    key(
        "Train",
        Q(
            X,
            0.036 * step
            - 0.049 * twist
            - 0.148 * drive
            + 0.061 * reel
            + 0.071 * flinch
            - 0.081 * salute
            - 0.087 * bow,
        ),
        Z * (lift + 0.059 * drive + 0.037 * bow),
    )
    for i in range(6):
        lag = sin(p - i * 0.53) - sin(-i * 0.53)
        lash = (
            0.059 * lag * float(name in ("Idle", "Move"))
            + 0.062 * look
            - 0.057 * twist
            + 0.065 * drive
            - 0.076 * reel
            + 0.141 * flinch
            + 0.123 * count
            - 0.197 * salute
            + 0.162 * bow
        )
        key(
            "Tail" if not i else f"Tail.{i}",
            Q(Z, lash * cos(i * 0.47)) @ Q(Y, 0.11 * lash * sin(i * 0.91)),
            (
                Z * (lift + 0.053 * drive + 0.039 * bow + 0.031 * flinch)
                if not i
                else V((0, 0, 0))
            ),
        )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Lid" + k,
            Q(
                X,
                0.041 * sniff
                + 0.071 * step
                + 0.081 * drive
                + 0.121 * duck
                + 0.097 * salute
                - 0.189 * blink,
            ),
            -Z * (0.031 * blink),
        )
        key(
            "Mantle" + k,
            Q(
                X,
                0.033 * breath
                + 0.037 * look
                + 0.084 * step
                - 0.151 * twist
                + 0.139 * drive
                + 0.127 * flinch
                - 0.213 * salute
                - 0.121 * sink,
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
                    - 0.077 * drive
                    + 0.056 * flinch
                    - 0.063 * salute
                    - 0.073 * bow
                ),
            )
            @ Q(
                X,
                0.044 * step
                - 0.117 * drive
                + 0.061 * reel
                + 0.037 * flinch
                - 0.071 * bow,
            ),
            Z * (lift + 0.036 * drive + 0.027 * flinch),
        )
        key(
            "Drape" + k,
            Q(
                Y,
                s
                * (
                    0.017 * breath
                    + 0.029 * step
                    - 0.067 * twist
                    - 0.113 * drive
                    + 0.107 * flinch
                    - 0.047 * salute
                    - 0.077 * bow
                ),
            ),
            Z * (lift + 0.037 * drive + 0.029 * bow),
        )
        key("Mitt" + k, Q())
        w = world(arms[s][-1])
        liftarm = (
            0.213 * draw + 0.659 * twist + 0.051 * ring + 0.107 * reel
            if s < 0
            else 0.119 * draw + 0.164 * twist + 0.286 * drive
        )
        swing = Q(
            X,
            0.059 * breath
            + 0.169 * step * s
            - 0.991 * liftarm
            - 0.177 * reel
            + 0.135 * flinch
            - 0.261 * count
            - 0.273 * salute
            + 0.171 * bow,
        ) @ Q(
            Y,
            s
            * (
                0.049 * look
                + 0.066 * step
                - 0.147 * twist
                + 0.077 * flinch
                - 0.138 * salute
                + 0.117 * bow
            ),
        )
        target = (
            w
            + shift
            + V(
                (
                    s
                    * (
                        0.047 * step
                        - 0.039 * draw
                        + 0.057 * twist
                        + 0.137 * drive
                        - 0.069 * count
                        + 0.073 * salute
                        - 0.037 * bow
                    ),
                    s * 0.117 * step
                    + 0.047 * draw
                    + 0.021 * twist
                    + 0.087 * reel
                    + 0.063 * flinch
                    - 0.029 * count
                    + 0.017 * salute
                    - 0.041 * bow,
                    0.027 * breath
                    + 0.041 * step
                    + liftarm
                    + 0.117 * flinch
                    + 0.063 * duck
                    + 0.179 * count
                    + 0.311 * salute
                    - 0.137 * bow,
                )
            )
        )
        if s < 0:
            swing = swing.slerp(Q(X, -0.71), strike)
            target = target.lerp(
                V((0, -1.38, 0.81)) - swing @ (world((383.114, 559, 314)) - w), strike
            )
        key("Hand" + k, swing, target - w)
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.079 * s * step - 0.241 * drive * (s < 0),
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
                        + 0.197 * twist
                        - 0.217 * drive
                        + 0.139 * reel
                        + 0.183 * flinch
                        - 0.193 * salute
                        + 0.133 * bow,
                    ),
                )
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
