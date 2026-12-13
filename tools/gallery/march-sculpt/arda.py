"""Arda Ducket. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the mill rule, paddle tail and smock independently.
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
    "Arda Ducket", bpy.data.armatures.new("Miller of the Lower Sluice")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("A measure of water", bpy.data.meshes.new("Arda Ducket"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1651)
rand = rng.uniform
panel = paint(
    "Arda Ducket's register",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/arda_ducket.png",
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
S = 533


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1171 - y) / S))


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
root = (397, 529, -28)
cage = (395, 346, 47)
neck = (382, 196, 84)
arms = {
    -1: ((265, 294, 89), (209, 479, 176), (377, 561, 299)),
    1: ((537, 321, -31), (666, 459, 103), (572, 389, 286)),
}
legs = {
    -1: ((294, 571, 37), (267, 818, 117), (268, 1098, 41)),
    1: ((493, 563, -61), (526, 824, -21), (521, 1092, -163)),
}
rule = (486, 454, 335)
endpoints = [V((374, 662, 353)), V((599, 245, 317))]
ears = {-1: (315, 88, 93), 1: (463, 79, 17)}
tail = [
    (351, 597, -146),
    (304, 733, -226),
    (171, 873, -233),
    (103, 973, -196),
    (131, 1056, -139),
    (207, 1096, -111),
]
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (434, 158, 186), "Head")
joint("Nose", (453, 102, 202), "Head")
joint("Bib", (403, 290, 173), "Spine")
joint("Rule", rule)
joint("Cord", endpoints[-1], "Rule")
joint("Apron", (404, 419, 143), "Root")
joint("Knot", (391, 441, 213), "Root")
joint("Skirt", root, "Root")
for i in range(len(tail) - 1):
    joint(
        "Tail" if not i else f"Tail.{i}",
        tail[i],
        "Root" if not i else ("Tail" if i == 1 else f"Tail.{i-1}"),
        tail[i + 1],
    )
for s in (-1, 1):
    k = "." + str(s)
    joint("Ear" + k, ears[s], "Head")
    joint("Lid" + k, (421 + s * 47, 83, 163), "Head")
    joint("Whisker" + k, (452 + s * 17, 123, 207), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Rule")
    joint("Cuff" + k, arms[s][1], "Arm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Panel" + k, root, "Root")
    joint("Tie" + k, (391, 441, 213), "Knot")
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.006, 0.002, 0.001), 0, 0.54)
jet = enamel("Jet bead", (0.008, 0.003, 0.002), 0, 0.121)
fur = enamel("Guard hair", (0.182, 0.081, 0.031))
tips = enamel("Tawny", (0.089, 0.036, 0.011))
under = enamel("Winter coat", (0.307, 0.151, 0.069))
satin = enamel("Cream", (0.421, 0.284, 0.169))
earpink = enamel("Ear", (0.206, 0.066, 0.043))
hair = enamel("Umber", (0.073, 0.036, 0.016))
nose = enamel("Nose", (0.129, 0.048, 0.027), 0, 0.371)
amber = enamel("Hazel", (0.109, 0.033, 0.006), 0, 0.183)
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


velvet = enamel("Forest velvet", (0.014, 0.027, 0.011), 0, 0.744)
claw = enamel("Horn", (0.067, 0.029, 0.013), 0.021, 0.396)
russet = enamel("Incisor", (0.402, 0.086, 0.013), 0.031, 0.338)
water = enamel("Wet edge", (0.601, 0.446, 0.239), 0.21, 0.157)


# Broad masseter muscles give the head its weight. The almost
# horizontal profile breaks sharply at the nose and the two incisors.
def skull(x, y, d):
    a = 0.477
    return V(
        (391 + x * cos(a) + d * sin(a), y - 0.061 * x, 84 + d * cos(a) - x * sin(a))
    )


b.bone = "Spine"


def neckfur(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (374, 91, 54, 43, 48),
            (363, 134, 49, 89, 89),
            (361, 177, 41, 103, 104),
            (367, 222, 36, 114, 119),
            (384, 251, 33, 117, 128),
            (395, 291, 47, 119, 143),
            (405, 343, 31, 121, 141),
        ],
        v,
    )
    f = 3.16 * sin(13 * a + 4 * v) + 1.87 * cos(26 * a - 4 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Ruff",
    neckfur,
    69,
    31,
    panel,
    lambda t, v: (312 + 19 * sin(3 * t * tau), 123 + 73 * v),
)
for i in range(193):
    t = rand(-0.416, 0.416)
    v = rand(0.244, 0.709)
    p = neckfur(t, v)
    q = neckfur(t + 0.031, v + 0.133)
    line(
        [p, p.lerp(q, 0.436) + Z * 5, q + Z * 8],
        (rand(0.76, 2.41), 0.077),
        [tips, hair, fur, under][i % 4],
        6,
    )
b.bone = "Head"


def visage(t, v):
    a = t * tau
    y, d, r, h = rows(
        [
            (39, -11, 1, 1),
            (43, -9, 31, 37),
            (52, -7, 61, 58),
            (70, -4, 79, 77),
            (87, -1, 91, 91),
            (103, 7, 99, 99),
            (119, 13, 106, 104),
            (139, 11, 107, 101),
            (158, 8, 99, 94),
            (176, 14, 86, 89),
            (193, 7, 69, 77),
            (202, 3, 44, 41),
            (208, 2, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    u = abs(x)
    brow = 6.91 * peak(u, 53, 23) * peak(y, 76, 7)
    hollow = -9.81 * peak(u, 52, 16) * peak(y, 86, 8)
    cheek = 7.31 * peak(u, 57, 27) * peak(y, 117, 16)
    jowl = 6.43 * peak(u, 37, 11) * peak(y, 136, 19)
    nose = 21 * peak(u, 3, 23) * peak(y, 99, 21)
    return skull(
        x,
        y,
        d
        + h * cos(a)
        + max(0, cos(a)) ** 0.446 * (brow + hollow + cheek + jowl + nose),
    )


def guard(t, v):
    p = visage(t, v)
    a = tau * t
    f = max(0, min(1, (cos(a) + 0.23) / 0.791))
    return (
        blend(327 + 21 * sin(a * 4), max(297, min(473, p.x)), f),
        blend(133 + 29 * v, max(51, min(183, p.y)), f),
    )


grid("Miller", visage, 137, 81, panel, guard)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"
    for i in range(151):
        u = rand(0.11, 0.341) * s
        v = rand(0.096, 0.819)
        p = visage(u, v)
        q = visage(u + s * 0.031, v + 0.093)
        line(
            [p, p.lerp(q, 0.517) + X * s * 3, q + X * s * 6],
            (rand(0.451, 1.41), 0.069),
            [hair, fur, under, tips][i % 4],
            6,
        )

    def orbit(t, v):
        u = 2 * t - 1
        return skull(
            s * (52 + 11 * u),
            86 - 0.81 * u + (v - 0.5) * 13.42 * sin(t * pi) ** 0.57,
            72 - 8.36 * u - 5.77 * u * u,
        )

    grid("Eye", orbit, 24, 11, black)

    def iris(t, v):
        x = 5.74 * sin(t * tau) * v
        y = 5.81 * cos(t * tau) * v
        return skull(s * (52 + x), 85.93 + y, 74.51 - 0.79 * x - 2.41 * v * v)

    grid("Iris", iris, 31, 9, amber)
    grid("Pupil", lambda t, v: iris(t, 0.719 * v) + Z * 0.61, 23, 9, jet)
    orb(iris(0.947, 0.477) + Z * 1.19, 0.931, 0.981, 0.946, flare, 11)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid" + k

        def lid(t, v):
            return orbit(t, j) + V(
                (
                    s * v * (2 * t - 1) * 4.41,
                    (2 * j - 1) * v * 8.91,
                    1.71 - 7.11 * v + 2.33 * sin(pi * v),
                )
            )

        grid("Lid", lid, 23, 7, panel, lambda t, v: (366 + 11 * t, 76 + 22 * j + v * 3))
        line(
            lambda t: lid(t, 0),
            lambda t: 1.41 * sin(pi * t) ** 0.53,
            black if not j else tips,
            21,
        )
        line(
            lambda t: lid(t, 0.436),
            lambda t: 1.27 * sin(pi * t) ** 0.44,
            fur if not j else under,
            21,
        )
    b.bone = "Ear" + k

    def pinna(t, v):
        a = t * tau
        return skull(
            s * (84 + 18 * cos(a) * v),
            83 + 24 * sin(a) * v,
            7 + 13 * cos(a) * s + 17 * v * v,
        )

    grid(
        "Ear",
        pinna,
        31,
        11,
        panel,
        lambda t, v: (311 + 11 * cos(t * tau) * v, 79 + 14 * sin(t * tau) * v),
    )
    for i in range(3):
        line(
            lambda t: pinna(t, 0.76 + 0.093 * i),
            3.41 - i * 0.73,
            tips if i % 2 == 0 else under,
            29,
        )
    for i in range(23):
        p = pinna(i / 23, 1)
        line([p, p - D * 4 + X * s * 7], (0.961, 0.037), fur if i % 3 else satin, 5)
b.bone = "Head"


def cleft(t, v):
    return skull(
        24 * (t * 2 - 1),
        155 + (v - 0.5) * 15 * sin(pi * t) ** 0.567,
        115 - 19 * (2 * t - 1) ** 2,
    )


grid("Mouth", cleft, 19, 9, black)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"

    # Rounded rectangular front teeth with a bright cutting edge.
    def incisor(t, v):
        a = t * tau
        cx = 5.14 * abs(sin(a)) ** 0.53 * (1 if sin(a) > 0 else -1)
        x = 5.73 * s + cx * (1 - 0.236 * v**9)
        return skull(x, 142 + 24 * v, 118 + 3.31 * sin(pi * v) + 4.73 * cos(a))

    grid("Incisor", incisor, 21, 11, russet)
    line(lambda t: incisor(t, 1), 1.31, hemp, 17)

    def pad(t, v):
        a = tau * t
        x = s * (19 + 21.11 * sin(a) * sin(pi * v))
        return skull(x, 124 - 28 * cos(pi * v), 102 + 29 * cos(a) * sin(pi * v))

    grid(
        "Muzzle",
        pad,
        33,
        23,
        panel,
        lambda t, v: (429 + 17 * sin(t * tau), 113 + 24 * v),
    )
    for j in range(53):
        u = rand(-0.11, 0.246)
        v = rand(0.244, 0.719)
        p = pad(u, v)
        line(
            [p, p + X * s * 4 + Z * 2, pad(u + 0.071, v + 0.129) + X * s * 4],
            (0.931, 0.039),
            under if j % 3 else tips,
            6,
        )
    b.bone = "Whisker" + k
    for j in range(19):
        p = pad(rand(0.033, 0.171), rand(0.249, 0.557))
        q = p + V((s * rand(51, 106), rand(-16, 49), rand(-13, 44)))
        line(
            [p, p.lerp(q, 0.31) - D * 11 + Z * 4, p.lerp(q, 0.61) - D * 13 + Z * 9, q],
            (0.41, 0.036),
            satin if j % 3 else hair,
            14,
        )
        orb(p, 1.13, 1.18, 1.33, tips, 6)
b.bone = "Head"
orb(skull(-22, 122, 131), 3.61, 3.27, 3.94, hair, 13)
orb(skull(-22, 121, 135), 0.89, 0.91, 0.74, under)
b.bone = "Nose"


def nosepad(t, v):
    a = t * tau
    return skull(
        24 * sin(a) * sin(pi * v),
        103 - 17 * cos(pi * v),
        122 + 14 * cos(a) * sin(pi * v),
    )


grid(
    "Nose", nosepad, 31, 21, panel, lambda t, v: (451 + 17 * sin(t * tau), 89 + 11 * v)
)
for s in (-1, 1):
    p = skull(s * 14, 105, 134)
    orb(p, 6, 4.74, 4.68, black, 13)
    line(
        [p - X * s * 7 - D, p - X * s * 3 - D * 6, p + X * s * 6 - D * 3],
        (2.43, 0.96),
        hair,
        11,
    )
line(
    [skull(0, 110, 133), skull(0, 125, 132), skull(0, 147, 121)], (2.91, 1.21), hair, 11
)
b.bone = "Jaw"
for j in range(41):
    p = skull(rand(-23, 23), rand(163, 171), rand(93, 107))
    line([p, p + D * 9 - Z * 7], (1.31, 0.089), tips if j % 3 else under, 6)
# Beaver tail. The broad axis is transverse near the hip, twisting
# toward the observer as the tail curls under the apron. Align each
# lozenge with the long axis of the paddle.
b.bone = "Tail"
path = curve(tail)


def paddle(t, v):
    d = (path(min(1, t + 0.001)) - path(max(0, t - 0.001))).normalized()
    across = d.cross(Z).normalized()
    normal = across.cross(d)
    w = rows(
        [(26,), (41,), (51,), (66,), (76,), (83,), (87,), (77,), (62,), (46,), (0,)], t
    )[0]
    return (
        path(t)
        + w * across * sin(tau * v)
        + (13 + 7 * sin(pi * t)) * normal * cos(tau * v)
    )


grid(
    "Tail", paddle, 63, 37, panel, lambda t, v: (79 + 26 * sin(tau * v), 919 + 104 * t)
)
for s in (0, 0.5):
    for i in range(27):
        a = 0.196 + 0.027 * i
        for j in range(12):
            u = s + (j - 5.5 + 0.5 * (i % 2)) * 0.029

            def scale(t, v):
                p = paddle(a + 0.0131 * cos(t * tau) * v, u + 0.0139 * sin(t * tau) * v)
                return p + Z * ((1 - 4 * s) * (1.73 - 1.71 * v * v))

            grid("Scale", scale, 6, 2, claw if (i + j) % 3 else hair)
b.bone = "Rule"
lo, hi = endpoints
axis = (hi - lo).normalized()
side = Z.cross(axis).normalized()


def timber(t, v):
    u, w = rows(
        [
            (-15, 7),
            (15, 7),
            (18, 4),
            (18, -4),
            (15, -7),
            (-15, -7),
            (-18, -4),
            (-18, 4),
            (-15, 7),
        ],
        v,
    )
    return lo.lerp(hi, t) + side * u + Z * w


grid("Mill rule", timber, 57, 16, panel, lambda t, v: (timber(t, v).x, timber(t, v).y))
for j in (0, 1):
    line(lambda t: timber(j, t), 1.23, suede, 21)
    grid(
        "End",
        lambda t, v: endpoints[j] + side * (t - 0.5) * 32 + Z * (v - 0.5) * 12,
        3,
        3,
        suede,
    )
for i in range(53):
    p = lo.lerp(hi, (i + 0.5) / 53) - side * 15 + Z * 8
    line([p, p + side * (17 if i % 5 == 0 else 9)], 1.13, hair, 6, 4)
for i in range(29):
    q = lo.lerp(hi, rand(0.04, 0.913)) + side * rand(-13, 14) + Z * 7
    orb(q, 0.791, 1.83, 0.731, water, 7)
p = lo.lerp(hi, 0.973) + Z * 8
orb(p, 4, 4, 1, black)
braid(p, 4, 4, 1.14, hair, 14)
b.bone = "Cord"
for j in (0, 1):
    line(
        [
            p + X * j * 2,
            p + Z * 13 + X * 6,
            p + X * 16 + D * 9,
            p + X * 19 + D * 43 - Z * 4,
        ],
        1.79,
        hemp,
        19,
    )
orb(p + X * 18 + D * 43 - Z * 4, 4.13, 6.13, 4.13, hemp)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([a.lerp(e, -0.23), a, a.lerp(e, 0.611), e])
    upper = baton(
        path,
        lambda t, v: 53
        + 19 * sin(pi * t)
        + 7 * cos(v * 9 * tau + 7 * t)
        + 3.19 * sin(v * 19 * tau - 4 * t),
        lambda t, v: (241 + 26 * sin(v * tau), 279 + 133 * t),
        29,
        31,
    )

    def patch(t, v):
        return upper(0.37 + 0.183 * t, 0.147 + 0.09 * v) + X * s * 4

    grid("Darn", patch, 11, 9, panel, lambda t, v: (212 + 18 * t, 348 + 27 * v))
    b.bone = "Cuff" + k
    for j in range(3):

        def cuff(t, v):
            u = 0.756 + 0.064 * j + 0.031 * sin(tau * 3 * t) + 0.081 * v
            return path(u).lerp(upper(u, t), 1.09 + 0.161 * sin(v * pi))

        grid(
            "Cuff",
            cuff,
            43,
            7,
            panel,
            lambda t, v: (286 + 21 * sin(t * tau), 412 + 34 * v),
        )
        line(lambda t: cuff(t, 0.47), 1.43, linen, 39)
    b.bone = "Forearm" + k
    path = curve([e, e.lerp(w, 0.441) + Z * 13, w])
    lower = baton(
        path,
        lambda t, v: 52 - 24 * t + 3.19 * cos(11 * tau * v - t * 3),
        lambda t, v: (314 + 19 * sin(tau * v), 497 + 33 * t),
        27,
        24,
    )
    for j in range(126):
        u = rand(0.133, 0.899)
        v = rand(0, 1)
        p = lower(u, v)
        q = lower(u + 0.089, v)
        line(
            [p, p.lerp(q, 0.49) + Z * 3, q + Z * 4],
            (rand(0.51, 1.44), 0.073),
            [tips, hair, fur][j % 3],
            7,
        )
    b.bone = "Hand" + k
    p = V((418, 578, 367)) if s < 0 else V((546, 362, 343))
    path = curve([w - Z * 16, w, p, p + side * (-14 * s)])
    baton(
        path,
        lambda t, v: (26 + 7 * sin(t * pi) + 2.63 * cos(7 * tau * v + 3 * t))
        * (1 - t**7),
        lambda t, v: (406 + 12 * sin(tau * v), 551 + 32 * t),
        19,
        17,
    )
    for j in range(5):
        start = p + axis * (j - 1.5) * 13
        mid = start + side * (-14 * s) + Z * 6
        end = mid + side * (-11 * s) - Z * 19
        if j == 4:
            start = w + axis * 29
            mid = start + Z * 23
            end = mid - side * 19 * s
        path = curve([w.lerp(start, 0.421), start, mid, end])
        baton(
            path,
            lambda t, v: 9.71 - 4 * t + 1.11 * sin(t * 13 + v * tau * 4),
            lambda t, v: (408 + 7 * sin(tau * v), 571 + 17 * t),
            19,
            11,
        )
        line([mid + Z * 5, end, end - Z * 9], (5.41, 0.071), claw, 11)
        line([w + Z * 21, start + Z * 9, mid + Z * 7], (1.41, 0.31), tips, 11)
b.bone = "Spine"


def coat(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (382, 219, 13, 119, 126),
            (391, 254, 17, 156, 146),
            (396, 305, 24, 184, 163),
            (399, 346, 21, 179, 159),
            (404, 416, 13, 147, 149),
            (406, 461, -11, 171, 176),
            (405, 541, -26, 179, 183),
        ],
        v,
    )
    f = 6 * cos(16 * a + 7 * v) + 3.11 * sin(31 * a - 6 * v)
    return V(
        (
            x + (r + f) * sin(a),
            y + (1 - v) ** 4 * (77 * max(0, cos(a)) ** 2),
            d + (h + f) * cos(a),
        )
    )


grid(
    "Smock",
    coat,
    81,
    39,
    panel,
    lambda t, v: (424 + 17 * sin(4 * tau * t), 308 + 86 * v),
)
for j in range(4):
    line(lambda t: coat(t, 0.011 + 0.019 * j), 3.13, linen if j % 3 else suede, 61)
for s in (-1, 1):
    for j in (0, 1):
        line(
            lambda t: coat(s * (0.139 + 0.009 * j), 0.11 + 0.587 * t),
            3.61,
            suede if j else hair,
            21,
        )
b.bone = "Bib"
for s in (-1, 1):
    for j in range(4):
        p = V((448 + s * 17, 302 + 22 * j, 196 - j * 5))
        q = V((448 - s * 17, 314 + 22 * j, 195 - j * 5))
        line([p, p.lerp(q, 0.47) + Z * (9 + 3 * s), q], 2.14, hemp, 11)
        braid(p, 4, 4, 1.47, brass, 13)
        line([p - Z * 31, p], 2.61, suede, 6)
b.bone = "Root"
for i in range(4):
    line(
        lambda t: V(
            (
                403 + 169 * sin(t * tau),
                416 + 9 * i + 7 * cos(t * 23 + i),
                13 + 184 * cos(t * tau),
            )
        ),
        8.31,
        linen if i % 3 else suede,
        97,
    )
b.bone = "Knot"
p = V((391, 441, 213))
orb(p, 19, 17, 19, suede, 13)
for s in (-1, 1):
    line(
        [
            p,
            p + X * 21 * s + D * 31,
            p + X * 37 * s + D * 46,
            p + X * 31 * s + D * 17,
            p,
        ],
        8.41,
        linen,
        21,
        9,
    )
    b.bone = "Tie." + str(s)

    def ribbon(t, v):
        return V(
            (
                391 + s * 29 * v + (t - 0.5) * 21,
                441 + (136 + 23 * s) * v,
                213 + 7 * cos(9 * t) + 13 * sin(13 * v),
            )
        )

    grid("Tie", ribbon, 13, 21, panel, lambda t, v: (382 + 16 * t, 463 + 64 * v))
    b.bone = "Knot"
b.bone = "Apron"


def apron(t, v):
    u = t * 2 - 1
    r = 176 + 53 * v + 11 * cos(t * 27 - 7 * v) + 3.61 * sin(t * 69 + 7 * v)
    return V(
        (
            437 + r * sin(0.849 * u) + 17 * v,
            428 + v * (489 - 47 * u + 6 * sin(t * 41) + 7 * cos(t * 97)),
            16 + r * cos(0.849 * u),
        )
    )


grid("Apron", apron, 77, 43, panel, lambda t, v: (369 + 181 * t, 647 + 236 * v))


def mend(t, v):
    return apron(0.681 + 0.181 * t, 0.573 + 0.173 * v) + Z * 6


grid("Mend", mend, 11, 11, panel, lambda t, v: (539 + 22 * t, 736 + 36 * v))
for j in (0, 1):
    for i in range(9):
        line(lambda t: mend(j, (i + 0.16 + 0.67 * t) / 9), 1.41, hair, 6)
        line(lambda t: mend((i + 0.17 + 0.63 * t) / 9, j), 1.39, hair, 6)
    line(lambda t: apron(j, t), 2.61, suede, 36)
for i in range(49):
    p = apron(i / 49, 0.947)
    q = apron(i / 49, 1)
    line([p, q, q + D * rand(5, 21)], (3.91, 0.11), linen if i % 3 else suede, 7)
b.bone = "Skirt"


def skirt(t, v):
    a = t * tau
    w = 146 + 104 * v + 14 * cos(a * 19 + 7 * v) + 6 * cos(a * 31 - v * 7)
    y = (
        427
        + v * 644
        + v**4 * (16 * sin(9 * a) + 9 * cos(a * 31) + 7 * cos(51 * a) - 19 * cos(a))
    )
    return V((399 + w * sin(a), y, -31 + (w + 17 * v) * cos(a)))


grid(
    "Petticoat",
    skirt,
    121,
    41,
    panel,
    lambda t, v: (373 + 49 * sin(tau * t * 5), 961 + 76 * v),
)
for s in (-1, 1):
    b.bone = "Panel." + str(s)

    def outer(t, v):
        a = t * pi
        r = 171 + 92 * v + 17 * cos(13 * a - 5 * v) + 5 * sin(29 * a + 6 * v)
        y = 417 + v * (579 + 34 * sin(5 * a) + 11 * cos(29 * a) + 7 * sin(49 * a))
        return V((403 + r * sin(a) * s, y, -13 + r * cos(a)))

    grid(
        "Skirt",
        outer,
        63,
        37,
        panel,
        lambda t, v: (263 + 29 * sin(7 * pi * t), 649 + 261 * v),
    )
    for i in range(3):
        line(lambda t: outer(t, 0.951 + 0.019 * i), 2.13, suede if i % 2 else hair, 57)
    for j in range(2):

        def darn(t, v):
            return (
                outer(0.23 + 0.19 * j + 0.111 * t, 0.594 + 0.099 * j + 0.164 * v)
                + X * s * 6
            )

        grid("Darn", darn, 13, 9, panel, lambda t, v: (224 + 27 * t, 723 + 36 * v))
        for h in (0, 1):
            for i in range(9):
                line(lambda t: darn(h, (i + 0.13 + 0.61 * t) / 9), 1.21, hemp, 5)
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
        lambda t, v: (274 + 17 * sin(tau * v), 1103 + 36 * t),
        21,
        19,
    )
    b.bone = "Foot" + k
    path = curve(
        [w - D * 19, w, w + V((7, 1138 - w.y, 29)), w + V((19, 1146 - w.y, 67))]
    )
    heel = baton(
        path,
        lambda t, v: 20.21 + 4.66 * t + 1.11 * sin(tau * v * 9),
        lambda t, v: (263 + 11 * sin(tau * v), 1106 + 31 * t),
        24,
        19,
    )
    for i in range(5):
        u = i - 2
        p = w + V((17 + u * 17, 1141 - w.y, 69))
        q = p + V((13 + u * 3, 16, 42 - 7 * abs(u)))
        path = curve([p - Z * 19, p, p.lerp(q, 0.513) - D * 3, q, q + Z * 7])
        baton(
            path,
            lambda t, v: (12.71 - 2.41 * t) * (1 - t**9),
            lambda t, v: (268 + 7 * sin(tau * v), 1136 + 21 * t),
            21,
            13,
        )
        nail = V((q.x + 6, 1171, q.z + 21))
        line([q - D * 2, q.lerp(nail, 0.41) - D * 3, nail], (7.41, 0), suede, 11, 8)
    for j in range(61):
        u = rand(0.171, 0.741)
        v = rand(0, 1)
        p = heel(u, v)
        q = heel(u + 0.121, v)
        line([p, q + Z * 3], (1.27, 0.044), tips if j % 3 else under, 6)
finish(body, rig, None)
groups = body.vertex_groups

for i in range(1, 5):
    groups.new(name=f"Tail.{i}")
points = list(map(world, tail))


def tailname(i):
    return f"Tail.{i}" if i else "Tail"


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1171 - v.co.z * S
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    s = 1 if label.endswith(".1") else -1
    if label in ("Spine", "Bib") and y > 341:
        other = "Root"
        t = (y - 341) / 138
    elif label.startswith("Panel.") or label in ("Apron", "Skirt"):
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
        f = max(0, min(3.999999, nearest[1] - 0.5))
        i = int(f)
        groups[label].add([v.index], 0, "REPLACE")
        label = tailname(i)
        other = tailname(i + 1)
        t = f - i
    elif label == "Head" and y > 151:
        other = "Jaw"
        t = (y - 151) / 12
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=102, Move=54, Attack=87, Hit=25, Victory=101, Yield=79)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.071, 0.219, 0.297, 0.643)
    turn = beat("Idle", 0.293, 0.616, 0.733, 0.986)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 87, b / 87, c / 87, d / 87)

    sight = act(0, 19, 23, 39)
    load = act(13, 27, 31, 42)
    drive = act(25, 41, 46, 61)
    point = act(29, 44, 44, 57)
    recoil = act(48, 61, 66, 86)
    slap = act(49, 58, 58, 76)
    flinch = beat("Hit", 0, 0.281, 0.31, 0.731)
    duck = beat("Hit", 0.268, 0.557, 0.613, 0.993)
    measure = beat("Victory", 0, 0.331, 0.49, 0.61)
    glory = beat("Victory", 0.34, 0.59, 0.76, 0.996)
    trip = beat("Yield", 0, 0.164, 0.179, 0.399)
    sink = beat("Yield", 0.09, 0.529)
    fold = beat("Yield", 0.379, 0.856)
    shift = V(
        (
            0.009 * breath
            + 0.054 * step
            - 0.039 * sight
            - 0.047 * load
            + 0.073 * drive
            - 0.021 * recoil
            + 0.053 * flinch
            - 0.039 * duck
            + 0.031 * measure
            - 0.033 * glory
            + 0.081 * trip
            - 0.039 * sink,
            0.011 * breath
            - 0.013 * sniff
            + 0.021 * step
            + 0.019 * sight
            + 0.026 * load
            - 0.427 * drive
            - 0.051 * recoil
            + 0.051 * flinch
            - 0.036 * duck
            + 0.019 * measure
            + 0.024 * glory
            + 0.041 * trip
            - 0.076 * sink,
            -0.005 * abs(breath)
            - 0.006 * sniff
            - 0.023 * rock
            - 0.027 * step**2
            - 0.029 * sight
            - 0.019 * load
            - 0.156 * drive
            - 0.026 * recoil
            - 0.017 * flinch
            - 0.041 * duck
            - 0.031 * measure
            - 0.017 * glory
            - 0.019 * trip
            - 0.169 * sink
            - 0.039 * fold,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.023 * breath
        + 0.069 * sniff
        - 0.031 * turn
        + 0.043 * step
        - 0.07 * sight
        - 0.103 * load
        + 0.184 * drive
        + 0.137 * recoil
        - 0.163 * flinch
        + 0.167 * duck
        + 0.117 * measure
        - 0.16 * glory
        - 0.107 * trip
        + 0.14 * sink
        + 0.163 * fold
    )
    yaw = (
        0.111 * turn
        + 0.089 * step
        + 0.137 * sight
        + 0.211 * load
        - 0.544 * drive
        - 0.157 * recoil
        + 0.221 * flinch
        - 0.143 * duck
        + 0.139 * measure
        - 0.273 * glory
        - 0.119 * trip
        + 0.151 * fold
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.041 * step
            + 0.116 * load
            - 0.097 * drive
            + 0.117 * flinch
            - 0.099 * glory
            + 0.121 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Bib",
        Q(
            X,
            0.031 * breath
            + 0.041 * step
            + 0.051 * sight
            - 0.06 * drive
            + 0.053 * flinch
            - 0.071 * glory
            + 0.063 * sink,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.141 * sniff
            - 0.263 * turn
            - 0.071 * step
            - 0.271 * sight
            - 0.137 * load
            + 0.211 * drive
            + 0.079 * recoil
            + 0.183 * flinch
            - 0.196 * duck
            - 0.247 * measure
            + 0.23 * glory
            + 0.17 * fold,
        )
        @ Q(
            X,
            0.033 * breath
            + 0.093 * sniff
            - 0.067 * turn
            + 0.037 * step
            + 0.171 * sight
            + 0.047 * load
            - 0.136 * drive
            + 0.131 * recoil
            - 0.099 * flinch
            + 0.124 * duck
            + 0.117 * measure
            - 0.199 * glory
            + 0.171 * fold,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.027 * breath
            + 0.109 * sniff * (1 + 0.49 * sin(7 * p))
            + 0.041 * step
            + 0.117 * drive
            + 0.166 * flinch
            + 0.071 * measure
            + 0.133 * glory
            + 0.091 * fold,
        ),
    )
    key(
        "Nose",
        Q(
            X,
            0.047 * breath
            + 0.083 * sniff * sin(7 * p)
            + 0.061 * step
            + 0.11 * sight
            + 0.097 * drive
            + 0.127 * flinch
            + 0.103 * glory
            - 0.092 * sink,
        ),
    )
    key(
        "Knot",
        Q(
            Y,
            0.057 * breath
            + 0.116 * step
            + 0.167 * load
            - 0.21 * drive
            + 0.184 * flinch
            - 0.13 * glory
            + 0.139 * fold,
        ),
    )
    key(
        "Apron",
        Q(
            X,
            0.033 * breath
            + 0.097 * step
            - 0.171 * drive
            + 0.131 * flinch
            - 0.143 * glory
            - 0.167 * sink,
        ),
        Z * (0.067 * drive + 0.041 * sink),
    )
    lift = (
        0.039 * rock
        + 0.151 * drive
        + 0.046 * duck
        + 0.16 * sink
        + 0.04 * fold
        + 0.033 * load
    )
    key(
        "Skirt",
        Q(X, 0.051 * step - 0.181 * drive + 0.069 * recoil - 0.117 * sink),
        Z * lift,
    )
    blink = (
        beat("Idle", 0.527, 0.557, 0.568, 0.603)
        + act(26, 28, 29, 32)
        + beat("Hit", 0, 0.13, 0.299, 0.516)
        + beat("Victory", 0.297, 0.33, 0.343, 0.387)
        + fold
    )
    angle = (
        Q(
            Z,
            0.039 * turn
            + 0.071 * step
            + 0.271 * sight
            - 0.191 * load
            + 0.107 * recoil
            + 0.247 * flinch
            - 0.211 * measure
            + 0.243 * glory
            - 0.217 * fold,
        )
        @ Q(
            X,
            0.041 * breath
            + 0.119 * step
            - 0.131 * sight
            + 0.281 * load
            + 1.649 * point
            + 0.216 * recoil
            - 0.116 * flinch
            - 0.129 * measure
            + 0.221 * glory
            + 0.137 * fold,
        )
        @ Q(
            Y,
            0.074 * sniff
            + 0.073 * step
            - 0.437 * sight
            + 0.319 * load
            - 0.479 * point
            + 0.227 * recoil
            + 0.176 * flinch
            + 0.741 * measure
            - 0.39 * glory
            + 0.61 * fold,
        )
    )
    carry = (
        world(rule)
        + shift
        + V(
            (
                0.019 * step
                - 0.093 * sight
                + 0.109 * load
                - 0.126 * recoil
                + 0.093 * flinch
                - 0.057 * measure
                + 0.091 * glory
                - 0.047 * fold,
                0.031 * step
                + 0.039 * sight
                + 0.173 * load
                + 0.027 * recoil
                + 0.109 * flinch
                - 0.039 * measure
                - 0.043 * glory
                + 0.067 * fold,
                0.027 * breath
                + 0.041 * step
                + 0.191 * sight
                + 0.051 * load
                - 0.091 * recoil
                + 0.106 * flinch
                - 0.093 * duck
                + 0.191 * measure
                + 0.343 * glory
                - 0.089 * fold,
            )
        )
    )
    goal = V((0, -1.51, 1.16)) - angle @ (world(endpoints[1]) - world(rule))
    carry = carry.lerp(goal, point)
    key("Rule", angle, carry - world(rule))
    key(
        "Cord",
        angle.inverted()
        @ Q(
            X,
            0.069 * breath
            + 0.187 * step
            + 0.319 * load
            - 0.441 * point
            + 0.319 * recoil
            + 0.317 * flinch
            - 0.241 * measure
            + 0.331 * glory
            - 0.221 * fold,
        ),
    )
    for i in range(5):
        drift = sin(p - i * 0.413) - sin(-i * 0.413)
        key(
            "Tail" if not i else f"Tail.{i}",
            Q(
                Z,
                0.036 * drift
                + 0.063 * turn
                + 0.106 * load
                - 0.084 * drive
                + 0.131 * slap
                + 0.09 * flinch
                - 0.081 * glory
                + 0.096 * fold,
            )
            @ Q(
                Y,
                0.021 * drift
                + 0.117 * drive * (i == 0)
                + 0.029 * slap
                + 0.053 * glory
                - 0.031 * flinch
                + 0.136 * sink * (i == 0),
            ),
            Z * (lift if i == 0 else 0),
        )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.047 * breath
                    + 0.159 * sniff
                    - 0.146 * turn
                    + 0.097 * step
                    - 0.123 * load
                    + 0.171 * drive
                    - 0.137 * recoil
                    + 0.19 * flinch
                    - 0.119 * measure
                    + 0.133 * glory
                    + 0.111 * fold
                ),
            ),
        )
        key(
            "Lid" + k,
            Q(
                X,
                0.059 * sniff
                + 0.069 * step
                + 0.123 * drive
                + 0.136 * duck
                + 0.097 * glory
                - 0.171 * blink,
            ),
            -Z * (0.019 * blink),
        )
        key(
            "Whisker" + k,
            Q(
                Y,
                s
                * (
                    0.067 * breath
                    + 0.123 * sniff * sin(6 * p)
                    + 0.071 * step
                    - 0.164 * load
                    + 0.126 * drive
                    + 0.137 * flinch
                    - 0.123 * glory
                    + 0.193 * fold
                ),
            ),
        )
        key(
            "Cuff" + k,
            Q(
                X,
                0.037 * breath
                + 0.036 * turn
                + 0.079 * step
                - 0.151 * load
                + 0.114 * drive
                + 0.127 * flinch
                - 0.163 * glory
                - 0.131 * sink,
            ),
        )
        key(
            "Tie" + k,
            Q(
                Y,
                s
                * (
                    0.084 * breath
                    + 0.149 * step
                    - 0.211 * load
                    + 0.319 * drive
                    + 0.121 * flinch
                    - 0.314 * glory
                    - 0.236 * fold
                ),
            ),
        )
        key(
            "Panel" + k,
            Q(
                Y,
                s
                * (
                    -0.017 * breath
                    + 0.033 * step
                    - 0.067 * drive
                    + 0.053 * flinch
                    - 0.053 * glory
                    - 0.069 * fold
                ),
            )
            @ Q(
                X,
                0.039 * step
                - 0.116 * drive
                + 0.057 * recoil
                + 0.036 * flinch
                - 0.079 * fold,
            ),
            Z * (lift + 0.049 * drive + 0.029 * flinch),
        )
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                target = carry + angle @ (w - world(rule))
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.091 * s * step - 0.214 * drive * (s > 0),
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
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
